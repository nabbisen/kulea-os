//! VT-017: a small GTK 4 program. A prototype of a validation task; it never
//! becomes a component of the product (RFC 001, section 5.1, rule 6).
#![forbid(unsafe_code)]

mod confine;
mod core;
#[cfg(feature = "inspect")]
mod inspect;
#[cfg(feature = "trial")]
mod trial;
mod ui;

#[cfg(feature = "trial")]
use trial::{chosen, means};

use std::process::ExitCode;

fn main() -> ExitCode {
    let arguments: Vec<String> = std::env::args().skip(1).collect();
    let inspecting = matches!(arguments.first().map(String::as_str), Some("inspect" | "control"));
    let probe = match arguments.as_slice() {
        _ if inspecting => None,
        [] => None,
        [one] => match crate::core::Probe::parse(one) {
            Some(p) => Some(p),
            None => return usage(),
        },
        _ => return usage(),
    };

    let xdg = std::env::var("XDG_DATA_HOME").ok();
    let home = std::env::var("HOME").ok();
    let Some(data_dir) = crate::core::data_dir(xdg.as_deref(), home.as_deref()) else {
        eprintln!("vt017-proto: no data directory");
        return ExitCode::from(70);
    };
    if let Err(e) = std::fs::create_dir_all(&data_dir) {
        eprintln!("vt017-proto: {}: {e}", data_dir.display());
        return ExitCode::from(70);
    }

    #[cfg(feature = "inspect")]
    if inspecting {
        return inspect::run(&arguments, data_dir);
    }
    #[cfg(not(feature = "inspect"))]
    if inspecting {
        return usage();
    }

    let (place, sets) = chosen(&data_dir);
    match probe {
        Some(p) => {
            // The same initialization and the same two calls as in a run of the
            // window, then the one operation (row S-5).
            // At the place of the final package the two calls come first; at a
            // later place (a trial) the toolkit is initialized before them.
            if place == crate::core::Place::Start {
                confine::apply(&sets);
                gtk::init().expect("the toolkit could not be initialized");
            } else {
                gtk::init().expect("the toolkit could not be initialized");
                confine::apply(&sets);
            }
            println!("{}", confine::probe(p));
            ExitCode::SUCCESS
        }
        None => {
            let sets = std::rc::Rc::new(sets);
            let first = sets.clone();
            let apply: Box<dyn Fn()> = Box::new(move || confine::apply(&first));
            let later: Box<dyn Fn()> = Box::new(move || confine::apply_later(&sets));
            let code = ui::run(data_dir, place, apply, later, means());
            ExitCode::from(code.get())
        }
    }
}

fn usage() -> ExitCode {
    eprintln!("usage: vt017-proto [read|write|exec|network]");
    ExitCode::from(64)
}

/// The means by which "Save" gives its message.
#[cfg(not(feature = "trial"))]
fn means() -> Vec<crate::core::Means> {
    crate::core::SAVE_MEANS.to_vec()
}

/// The place and the sets of the final package.
#[cfg(not(feature = "trial"))]
fn chosen(data_dir: &std::path::Path) -> (crate::core::Place, confine::Sets) {
    // The renderer is set before the toolkit exists and before any thread.
    std::env::set_var("GSK_RENDERER", crate::core::RENDERER);
    (crate::core::PLACE, confine::Sets::fixed(data_dir))
}
