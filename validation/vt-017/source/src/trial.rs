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
//! The data directory is added with "rwc".

use std::path::Path;

use crate::confine::Sets;
use crate::core::{Means, Place};

pub fn means() -> Vec<Means> {
    match std::env::var("VT017_MEANS").ok().and_then(|w| crate::core::means_of(&w)) {
        Some(one) => vec![one],
        None => crate::core::SAVE_MEANS.to_vec(),
    }
}

pub fn chosen(data_dir: &Path) -> (Place, Sets) {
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
