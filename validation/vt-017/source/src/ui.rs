//! The window, built from the state of `core`. Every decision is made in
//! `core`; this module connects the controls to it.

use std::cell::{Cell, RefCell};
use std::path::PathBuf;
use std::rc::Rc;

use gtk::glib;
use gtk::prelude::*;

use crate::core::{self, text, Form, Means, Place};

/// Build the application and run it. `confine` is called once, at `place`;
/// `later` is called once when the window is shown.
pub fn run(
    data_dir: PathBuf,
    place: Place,
    confine: Box<dyn Fn()>,
    later: Box<dyn Fn()>,
    means: Vec<Means>,
) -> glib::ExitCode {
    let confine = Rc::new(confine);
    let later: Rc<dyn Fn()> = Rc::from(later);
    let done = Rc::new(Cell::new(false));
    let fire = {
        let (confine, done) = (confine.clone(), done.clone());
        move |at: Place| {
            if at == place && !done.replace(true) {
                confine();
            }
        }
    };

    fire(Place::Start);
    gtk::init().expect("the toolkit could not be initialized");
    fire(Place::AfterInit);

    let app = gtk::Application::builder()
        .application_id("org.example.vt017proto")
        .flags(gtk::gio::ApplicationFlags::NON_UNIQUE)
        .build();
    app.connect_activate(move |app| {
        let window = build(app, data_dir.clone(), &means);
        fire(Place::BeforeShow);
        // The second call of pledge(2) (row S-6): once the window is mapped,
        // at the next idle moment, once.
        let (later, called) = (later.clone(), Rc::new(Cell::new(false)));
        window.connect_map(move |_| {
            if !called.replace(true) {
                let later = later.clone();
                glib::idle_add_local_once(move || later());
            }
        });
        window.present();
        let after = fire.clone();
        glib::idle_add_local_once(move || after(Place::AfterShow));
    });
    app.run()
}

pub(crate) fn build(app: &gtk::Application, data_dir: PathBuf, means: &[Means]) -> gtk::ApplicationWindow {
    let form = Rc::new(RefCell::new(Form::default()));

    let entry = gtk::Entry::builder().hexpand(true).build();
    entry.update_property(&[gtk::accessible::Property::Label(text::TEXT_FIELD)]);
    // A visible label beside each of the text field and the drop-down, related
    // to the control as its label (H-003-05, section 14.3, item 3).
    let entry_label = gtk::Label::builder().label(text::TEXT_FIELD).xalign(0.0).width_chars(6).build();
    entry_label.set_mnemonic_widget(Some(&entry));
    entry.update_relation(&[gtk::accessible::Relation::LabelledBy(&[entry_label.upcast_ref()])]);
    let save = gtk::Button::with_label(text::SAVE);
    let clear = gtk::Button::with_label(text::CLEAR);
    let append = gtk::CheckButton::with_label(text::APPEND);
    let names: Vec<&str> = core::ENTRIES.iter().map(|e| e.0).collect();
    let list = gtk::DropDown::from_strings(&names);
    list.set_hexpand(true);
    let list_label = gtk::Label::builder().label(text::FILE_LIST).xalign(0.0).width_chars(6).build();
    list_label.set_mnemonic_widget(Some(&list));
    list.update_relation(&[gtk::accessible::Relation::LabelledBy(&[list_label.upcast_ref()])]);
    // the role of the line: a status (an alert only in a trial of row A-5)
    #[cfg(any(test, feature = "trial"))]
    let role = if means.contains(&Means::Alert) {
        gtk::AccessibleRole::Alert
    } else {
        gtk::AccessibleRole::Status
    };
    #[cfg(not(any(test, feature = "trial")))]
    let role = gtk::AccessibleRole::Status;
    let status = gtk::Label::builder()
        .label(text::READY)
        .xalign(0.0)
        .wrap(true)
        .max_width_chars(40)
        .accessible_role(role)
        .build();

    let buttons = gtk::Box::new(gtk::Orientation::Horizontal, 6);
    buttons.append(&save);
    buttons.append(&clear);
    let content = gtk::Box::new(gtk::Orientation::Vertical, 6);
    content.set_margin_top(12);
    content.set_margin_bottom(12);
    content.set_margin_start(12);
    content.set_margin_end(12);
    let entry_row = gtk::Box::new(gtk::Orientation::Horizontal, 6);
    entry_row.append(&entry_label);
    entry_row.append(&entry);
    let list_row = gtk::Box::new(gtk::Orientation::Horizontal, 6);
    list_row.append(&list_label);
    list_row.append(&list);
    content.append(&entry_row);
    content.append(&list_row);
    content.append(&append);
    content.append(&buttons);
    content.append(&status);

    let window = gtk::ApplicationWindow::builder()
        .application(app)
        .title(text::TITLE)
        .default_width(420)
        .child(&content)
        .build();

    {
        let form = form.clone();
        entry.connect_changed(move |e| form.borrow_mut().text = e.text().to_string());
    }
    {
        let form = form.clone();
        append.connect_toggled(move |c| form.borrow_mut().append = c.is_active());
    }
    {
        let form = form.clone();
        list.connect_selected_notify(move |d| form.borrow_mut().entry = d.selected() as usize);
    }
    {
        // Save: the result is given by the means of the package (row A-5); the
        // status line is a label whose text changes.
        let (form, status) = (form.clone(), status.clone());
        let means = means.to_vec();
        #[cfg(any(test, feature = "trial"))]
        let app = app.clone();
        save.connect_clicked(move |_| {
            let message = core::saved_message(&core::save(&data_dir, &form.borrow()));
            for means in &means {
                match means {
                    Means::Label => status.set_label(&message),
                    Means::AnnounceMedium => status.announce(&message, gtk::AccessibleAnnouncementPriority::Medium),
                    #[cfg(any(test, feature = "trial"))]
                    Means::AnnounceHigh => status.announce(&message, gtk::AccessibleAnnouncementPriority::High),
                    #[cfg(any(test, feature = "trial"))]
                    Means::Alert => status.set_label(&message),
                    #[cfg(any(test, feature = "trial"))]
                    Means::Notification => {
                        app.send_notification(Some("saved"), &gtk::gio::Notification::new(&message));
                    }
                }
            }
        });
    }
    {
        // Clear: the dialog of the toolkit asks first; the result is given by
        // the announce call of the accessibility interface (row A-3).
        let (window2, entry, status) = (window.clone(), entry.clone(), status.clone());
        let form = form.clone();
        clear.connect_clicked(move |_| {
            let dialog = gtk::AlertDialog::builder()
                .modal(true)
                .message(text::CLEAR_QUESTION)
                .detail(text::CLEAR_DETAIL)
                .buttons([text::CLEAR_CANCEL, text::CLEAR_CONFIRM])
                .cancel_button(0)
                .default_button(0)
                .build();
            let (entry, status, form) = (entry.clone(), status.clone(), form.clone());
            dialog.choose(Some(&window2), gtk::gio::Cancellable::NONE, move |answer| {
                if answer.ok() == Some(1) {
                    core::clear(&mut form.borrow_mut());
                    entry.set_text("");
                    status.announce(text::CLEARED, gtk::AccessibleAnnouncementPriority::Medium);
                }
            });
        });
    }
    window
}
