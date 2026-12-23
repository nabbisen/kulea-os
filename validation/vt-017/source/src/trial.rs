//! Only in the build with the feature `trial` (never in the package): the
//! sets and the place of the two calls are given at the start, so that the
//! trials of rows S-1 to S-4 need one build. The environment holds:
//!   VT017_PLACE     start, init, before, or after
//!   VT017_ONLY      unveil, pledge, or none: only that call is made, or neither
//!                   (row S-5, and the trials that read the program unconfined)
//!   VT017_FIXED     the sets of the final package instead of the two below; then
//!                   VT017_DROP (paths, comma) takes paths out of them and
//!                   VT017_PATHS adds some
//!   VT017_PROMISES  the promises of pledge(2), one string
//!   VT017_PROMISES2 the promises of the second call of pledge(2), made when the
//!                   window is shown (row S-6); empty: no second call
//!   VT017_PATHS     path:permissions pairs, separated by commas
//!   VT017_MEANS     how "Save" gives its message: label, medium, high, alert,
//!                   or notification (row A-5); unset: as the package
//!   VT017_WINDOW    "password": the window of row A-6 instead of the window of
//!                   the prototype, with the sets and the calls given above;
//!                   "entry": the same window with a GtkEntry whose visibility
//!                   is off in the place of the password field (section 14.7)
//!   VT017_EXPECT    row A-6: the test text of the password field; the program
//!                   writes whether the field holds it, never the text
//! The data directory is added with "rwc".

use std::path::Path;
use std::rc::Rc;

use gtk::glib;
use gtk::prelude::*;

use crate::confine::Sets;
use crate::core::{self, text, Means, Place};

pub fn means() -> Vec<Means> {
    match std::env::var("VT017_MEANS").ok().and_then(|w| crate::core::means_of(&w)) {
        Some(one) => vec![one],
        None => crate::core::SAVE_MEANS.to_vec(),
    }
}

/// The place and the sets of a run; for row A-6, the run of its window.
pub fn chosen(data_dir: &Path) -> (Place, Sets) {
    let (place, sets) = of_environment(data_dir);
    // The window of row A-6 is started here and not in main.rs: no line of the
    // code of the package moves, and the row asks that the program of the
    // package stays byte for byte the same.
    if matches!(std::env::var("VT017_WINDOW").as_deref(), Ok("password" | "entry")) {
        std::process::exit(password_window(place, sets));
    }
    (place, sets)
}

fn of_environment(data_dir: &Path) -> (Place, Sets) {
    let fixed = std::env::var("VT017_FIXED").is_ok();
    let place = match std::env::var("VT017_PLACE").as_deref() {
        Ok("start") => Place::Start,
        Ok("init") => Place::AfterInit,
        Ok("before") => Place::BeforeShow,
        Ok("after") => Place::AfterShow,
        _ if fixed => crate::core::PLACE,
        _ => Place::AfterShow,
    };
    if fixed {
        // The sets of the final package, as the package computes them, less the
        // paths named in VT017_DROP and with the promises of VT017_PROMISES and
        // VT017_PROMISES2 where they are set (the costs of a path, row S-6).
        let mut sets = Sets::fixed(data_dir);
        let drop = std::env::var("VT017_DROP").unwrap_or_default();
        sets.paths.retain(|(p, _)| !drop.split(',').any(|d| !d.is_empty() && d == p));
        for pair in std::env::var("VT017_PATHS").unwrap_or_default().split(',').filter_map(|p| p.split_once(':')) {
            sets.paths.push((pair.0.to_string(), pair.1.to_string()));
        }
        if let Ok(promises) = std::env::var("VT017_PROMISES") {
            sets.promises = promises;
        }
        if let Ok(later) = std::env::var("VT017_PROMISES2") {
            sets.later = later;
        }
        // the sets, as the program computes them (the trials record them)
        eprintln!("vt017-proto: sets: promises {:?} later {:?} paths {:?}", sets.promises, sets.later, sets.paths);
        let only = std::env::var("VT017_ONLY").unwrap_or_default();
        sets.unveil = only != "pledge" && only != "none";
        sets.pledge = only != "unveil" && only != "none";
        return (place, sets);
    }
    let promises = std::env::var("VT017_PROMISES").unwrap_or_default();
    let mut paths: Vec<(String, String)> = std::env::var("VT017_PATHS")
        .unwrap_or_default()
        .split(',')
        .filter_map(|pair| pair.split_once(':'))
        .map(|(p, m)| (p.to_string(), m.to_string()))
        .collect();
    paths.push((data_dir.to_string_lossy().into_owned(), "rwc".to_string()));
    let later = std::env::var("VT017_PROMISES2").unwrap_or_default();
    let only = std::env::var("VT017_ONLY").unwrap_or_default();
    let (unveil, pledge) = (only != "pledge" && only != "none", only != "unveil" && only != "none");
    (place, Sets { promises, paths, unveil, pledge, later })
}

/// Row A-6 (H-003-05, section 14.6; ADR-0024, section 8, item 4): a window with
/// an ordinary text field and a password field of GTK 4, each with a visible
/// label related to it as its label. The two calls are made at the places of the
/// package: before the toolkit exists, and once when the window is shown.
fn password_window(place: Place, sets: Sets) -> i32 {
    assert!(place == core::PLACE && place == Place::Start, "row A-6 runs with the place of the package");
    let sets = Rc::new(sets);
    crate::confine::apply(&sets);
    gtk::init().expect("the toolkit could not be initialized");
    let app = gtk::Application::builder()
        .application_id("org.example.vt017proto")
        .flags(gtk::gio::ApplicationFlags::NON_UNIQUE)
        .build();
    app.connect_activate(move |app| {
        let window = password_form(app);
        let (sets, called) = (sets.clone(), std::cell::Cell::new(false));
        window.connect_map(move |_| {
            if !called.replace(true) {
                let sets = sets.clone();
                glib::idle_add_local_once(move || crate::confine::apply_later(&sets));
            }
        });
        window.present();
    });
    i32::from(app.run().get())
}

fn password_form(app: &gtk::Application) -> gtk::ApplicationWindow {
    let name = gtk::Entry::builder().hexpand(true).build();
    // Variant 1 of the row (section 14.7): a GtkEntry whose visibility is off and
    // whose input purpose is a password, in the place of the password field.
    let password: gtk::Widget = if std::env::var("VT017_WINDOW").as_deref() == Ok("entry") {
        gtk::Entry::builder().visibility(false).input_purpose(gtk::InputPurpose::Password).hexpand(true).build().upcast()
    } else {
        gtk::PasswordEntry::builder().show_peek_icon(true).hexpand(true).build().upcast()
    };

    let content = gtk::Box::new(gtk::Orientation::Vertical, 6);
    content.set_margin_top(12);
    content.set_margin_bottom(12);
    content.set_margin_start(12);
    content.set_margin_end(12);
    for (words, field) in [("Name", name.upcast_ref::<gtk::Widget>()), ("Password", &password)] {
        let label = gtk::Label::builder().label(words).xalign(0.0).width_chars(8).build();
        label.set_mnemonic_widget(Some(field));
        field.update_relation(&[gtk::accessible::Relation::LabelledBy(&[label.upcast_ref()])]);
        let row = gtk::Box::new(gtk::Orientation::Horizontal, 6);
        row.append(&label);
        row.append(field);
        content.append(&row);
    }

    // The proof that the field holds what was typed while its content is hidden:
    // the number of characters and whether they are the expected ones. The text
    // itself is never written.
    let expected = std::env::var("VT017_EXPECT").unwrap_or_default();
    let editable = password.clone().dynamic_cast::<gtk::Editable>().expect("the field is an editable");
    editable.connect_changed(move |field| {
        let held = field.text();
        eprintln!(
            "vt017-proto: password field: {} characters; the expected text: {}",
            held.chars().count(),
            if held == expected { "yes" } else { "no" }
        );
    });

    gtk::ApplicationWindow::builder()
        .application(app)
        .title(text::TITLE)
        .default_width(420)
        .child(&content)
        .build()
}
