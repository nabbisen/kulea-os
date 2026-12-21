//! Only in the build with the feature `trial` (never in the package): the
//! sets and the place of the two calls are given at the start, so that the
//! trials of rows S-1 to S-4 need one build. The environment holds:
//!   VT017_PLACE     start, init, before, or after
//!   VT017_ONLY      unveil, pledge, or none: only that call is made, or neither
//!                   (row S-5, and the trials that read the program unconfined)
//!   VT017_PROMISES  the promises of pledge(2), one string
//!   VT017_PATHS     path:permissions pairs, separated by commas
//! The data directory is added with "rwc".

use std::path::Path;

use crate::confine::Sets;
use crate::core::Place;

pub fn chosen(data_dir: &Path) -> (Place, Sets) {
    let place = match std::env::var("VT017_PLACE").as_deref() {
        Ok("start") => Place::Start,
        Ok("init") => Place::AfterInit,
        Ok("before") => Place::BeforeShow,
        _ => Place::AfterShow,
    };
    let promises = std::env::var("VT017_PROMISES").unwrap_or_default();
    let mut paths: Vec<(String, String)> = std::env::var("VT017_PATHS")
        .unwrap_or_default()
        .split(',')
        .filter_map(|pair| pair.split_once(':'))
        .map(|(p, m)| (p.to_string(), m.to_string()))
        .collect();
    paths.push((data_dir.to_string_lossy().into_owned(), "rwc".to_string()));
    let only = std::env::var("VT017_ONLY").unwrap_or_default();
    let (unveil, pledge) = (only != "pledge" && only != "none", only != "unveil" && only != "none");
    (place, Sets { promises, paths, unveil, pledge })
}
