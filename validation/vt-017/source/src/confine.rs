//! The two calls that confine the program, and the probes of row S-5.

use std::io::Write;
use std::path::Path;

use crate::core::{self, Probe};

/// The sets that the program runs with: the promises and the paths.
pub struct Sets {
    pub promises: String,
    pub paths: Vec<(String, String)>,
    /// Which of the two calls are made. Both in the final package; the trials
    /// (feature `trial`) can leave one out, to see which of the two refuses an
    /// operation (row S-5).
    pub unveil: bool,
    pub pledge: bool,
}

impl Sets {
    /// The sets of the final package, with the data directory.
    pub fn fixed(data_dir: &Path) -> Sets {
        let mut paths: Vec<(String, String)> = core::PATHS
            .iter()
            .map(|(p, m)| (p.to_string(), m.to_string()))
            .collect();
        paths.extend(core::session_paths(
            std::env::var("DISPLAY").ok().as_deref(),
            std::env::var("XAUTHORITY").ok().as_deref(),
            std::env::var("HOME").ok().as_deref(),
            std::env::var("XDG_RUNTIME_DIR").ok().as_deref(),
        ));
        paths.push((data_dir.to_string_lossy().into_owned(), "rwc".to_string()));
        Sets { promises: core::PROMISES.to_string(), paths, unveil: true, pledge: true }
    }
}

/// `unveil(2)` for every path, then `unveil(2)` locked, then `pledge(2)`. A
/// failure ends the program: it must not run unconfined.
pub fn apply(sets: &Sets) {
    if sets.unveil {
        apply_unveil(sets);
    }
    if sets.pledge {
        apply_pledge(sets);
    }
}

fn apply_unveil(sets: &Sets) {
    for (path, permissions) in &sets.paths {
        if let Err(e) = unveil::unveil(path, permissions) {
            eprintln!("vt017-proto: unveil {path} {permissions}: {e}");
            std::process::exit(70);
        }
    }
    if let Err(e) = unveil::unveil("", "") {
        eprintln!("vt017-proto: unveil lock: {e}");
        std::process::exit(70);
    }
}

fn apply_pledge(sets: &Sets) {
    if let Err(e) = pledge::pledge(sets.promises.as_str(), None::<&str>) {
        eprintln!("vt017-proto: pledge {}: {e}", sets.promises);
        std::process::exit(70);
    }
}

/// Perform the operation of a probe. It returns the line to print: the error
/// that the program received. A refusal by a signal (pledge) ends the program
/// before it returns.
pub fn probe(which: Probe) -> String {
    let outcome: Result<String, String> = match which {
        Probe::ReadOutside => std::fs::read("/etc/hosts")
            .map(|d| format!("read {} bytes of /etc/hosts", d.len()))
            .map_err(|e| e.to_string()),
        Probe::WriteOutside => std::fs::File::create("/tmp/vt017-probe")
            .and_then(|mut f| f.write_all(b"probe"))
            .map(|_| "wrote /tmp/vt017-probe".to_string())
            .map_err(|e| e.to_string()),
        Probe::Exec => std::process::Command::new("/usr/bin/id")
            .output()
            .map(|o| format!("started /usr/bin/id, status {}", o.status))
            .map_err(|e| e.to_string()),
        Probe::Network => std::net::TcpStream::connect(("127.0.0.1", 9))
            .map(|_| "connected to 127.0.0.1 port 9".to_string())
            .map_err(|e| e.to_string()),
    };
    match outcome {
        Ok(done) => format!("probe {which:?}: NOT refused: {done}"),
        Err(error) => format!("probe {which:?}: refused: {error}"),
    }
}
