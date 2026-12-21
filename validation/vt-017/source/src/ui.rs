//! The window, built from the state of `core`. Every decision is made in
//! `core`; this module connects the controls to it.

use std::cell::{Cell, RefCell};
use std::path::PathBuf;
use std::rc::Rc;

use gtk::glib;
use gtk::prelude::*;

use crate::core::{self, text, Form, Place};

/// Build the application and run it. `confine` is called once, at `place`.
pub fn run(data_dir: PathBuf, place: Place, confine: Box<dyn Fn()>) -> glib::ExitCode {
    let confine = Rc::new(confine);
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
        let window = build(app, data_dir.clone());
        fire(Place::BeforeShow);
        window.present();
        let after = fire.clone();
        glib::idle_add_local_once(move || after(Place::AfterShow));
    });
    app.run()
}

pub(crate) fn build(app: &gtk::Application, data_dir: PathBuf) -> gtk::ApplicationWindow {
    let form = Rc::new(RefCell::new(Form::default()));

    let entry = gtk::Entry::builder().hexpand(true).build();
    entry.update_property(&[gtk::accessible::Property::Label(text::TEXT_FIELD)]);
    let save = gtk::Button::with_label(text::SAVE);
    let clear = gtk::Button::with_label(text::CLEAR);
    let append = gtk::CheckButton::with_label(text::APPEND);
    let names: Vec<&str> = core::ENTRIES.iter().map(|e| e.0).collect();
    let list = gtk::DropDown::from_strings(&names);
    list.update_property(&[gtk::accessible::Property::Label(text::FILE_LIST)]);
    let status = gtk::Label::builder()
        .label(text::READY)
        .xalign(0.0)
        .wrap(true)
        .max_width_chars(40)
        .accessible_role(gtk::AccessibleRole::Status)
        .build();

    let buttons = gtk::Box::new(gtk::Orientation::Horizontal, 6);
    buttons.append(&save);
    buttons.append(&clear);
    let content = gtk::Box::new(gtk::Orientation::Vertical, 6);
    content.set_margin_top(12);
    content.set_margin_bottom(12);
    content.set_margin_start(12);
    content.set_margin_end(12);
    content.append(&entry);
    content.append(&list);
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
        // Save: the result is given by the status line, a label with the role
        // of a status whose text changes (row A-4).
        let (form, status) = (form.clone(), status.clone());
        save.connect_clicked(move |_| {
            let result = core::save(&data_dir, &form.borrow());
            status.set_label(&core::saved_message(&result));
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
