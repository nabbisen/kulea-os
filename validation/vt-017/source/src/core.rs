//! The state and every decision of the program. This module names no type of
//! the toolkit (KOS-SEC-05, section 2.3, rule 5; ADR-0007, section 6, item 3),
//! so that its tests (level 1) need no display and no toolkit.

use std::fs::OpenOptions;
use std::io::Write;
use std::path::{Path, PathBuf};

/// Interface text. It is English and fixed in the source (the catalogs of
/// ADR-0007, section 6, item 2, are not part of this task).
pub mod text {
    pub const TITLE: &str = "VT-017 prototype";
    pub const TEXT_FIELD: &str = "Text";
    pub const SAVE: &str = "Save";
    pub const CLEAR: &str = "Clear";
    pub const APPEND: &str = "Append to the file";
    pub const FILE_LIST: &str = "File";
    pub const READY: &str = "Ready";
    pub const CLEAR_QUESTION: &str = "Clear the text?";
    pub const CLEAR_DETAIL: &str = "The text in the field is removed. The saved files stay.";
    pub const CLEAR_CANCEL: &str = "Cancel";
    pub const CLEAR_CONFIRM: &str = "Clear";
    pub const CLEARED: &str = "The text was cleared";
}

/// A means by which "Save" gives its message (row A-5).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Means {
    /// The text of the status line, a label with the role of a status.
    Label,
    /// The announce call of the accessibility interface, medium priority.
    AnnounceMedium,
    /// The announce call, high priority (the trials of row A-5 only, as the
    /// two means below).
    #[cfg(any(test, feature = "trial"))]
    AnnounceHigh,
    /// The text of the line, a label that has the role of an alert.
    #[cfg(any(test, feature = "trial"))]
    Alert,
    /// A desktop notification of the application.
    #[cfg(any(test, feature = "trial"))]
    Notification,
}

/// The means of the final package: the status line changes, and the announce
/// call gives the same message with medium priority, because the screen reader
/// does not speak the change of the line (rows A-4 and A-5).
pub const SAVE_MEANS: &[Means] = &[Means::Label, Means::AnnounceMedium];

/// The means that a word names (the trials of row A-5).
#[cfg(any(test, feature = "trial"))]
pub fn means_of(word: &str) -> Option<Means> {
    match word {
        "label" => Some(Means::Label),
        "medium" => Some(Means::AnnounceMedium),
        "high" => Some(Means::AnnounceHigh),
        "alert" => Some(Means::Alert),
        "notification" => Some(Means::Notification),
        _ => None,
    }
}

/// The entries of the drop-down list: the label that is shown, and the name of
/// the file in the data directory.
pub const ENTRIES: [(&str, &str); 3] = [
    ("Note 1", "note-1.txt"),
    ("Note 2", "note-2.txt"),
    ("Note 3", "note-3.txt"),
];

/// The name of the data directory below the data home of the user.
pub const DATA_NAME: &str = "vt017-proto";

/// What the user has entered and chosen.
#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub struct Form {
    pub text: String,
    pub append: bool,
    pub entry: usize,
}

/// The result of a save.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Saved {
    pub file: &'static str,
    pub bytes: usize,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub enum SaveError {
    NoSuchEntry(usize),
    Io(String),
}

/// The data directory: `$XDG_DATA_HOME/vt017-proto`, else
/// `$HOME/.local/share/vt017-proto`. A run of a test gives the program its own
/// directory through `XDG_DATA_HOME` (KOS-SEC-05, section 2.4, rule 1). A value
/// that is empty or not an absolute path is not used.
pub fn data_dir(xdg_data_home: Option<&str>, home: Option<&str>) -> Option<PathBuf> {
    let absolute = |v: &&str| !v.is_empty() && v.starts_with('/');
    if let Some(base) = xdg_data_home.filter(absolute) {
        return Some(Path::new(base).join(DATA_NAME));
    }
    home.filter(absolute)
        .map(|h| Path::new(h).join(".local/share").join(DATA_NAME))
}

/// Write the text of the form, in UTF-8 and exactly as it is, to the file that
/// the entry names: replace the file, or add to it when the form says so.
pub fn save(dir: &Path, form: &Form) -> Result<Saved, SaveError> {
    let (_, file) = ENTRIES
        .get(form.entry)
        .copied()
        .ok_or(SaveError::NoSuchEntry(form.entry))?;
    let mut options = OpenOptions::new();
    options.create(true).write(true);
    if form.append {
        options.append(true);
    } else {
        options.truncate(true);
    }
    let io = |e: std::io::Error| SaveError::Io(e.kind().to_string());
    let mut f = options.open(dir.join(file)).map_err(io)?;
    f.write_all(form.text.as_bytes()).map_err(io)?;
    Ok(Saved { file, bytes: form.text.len() })
}

/// The message of the status line after a save.
pub fn saved_message(result: &Result<Saved, SaveError>) -> String {
    match result {
        Ok(s) => format!("Saved {} bytes to {}", s.bytes, s.file),
        Err(SaveError::NoSuchEntry(_)) => "Not saved: no such file in the list".to_string(),
        Err(SaveError::Io(kind)) => format!("Not saved: {kind}"),
    }
}

/// The text is removed; the choices stay.
pub fn clear(form: &mut Form) {
    form.text.clear();
}

/// The operation that a probe performs after the confinement (WP-3, row S-5).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Probe {
    ReadOutside,
    WriteOutside,
    Exec,
    Network,
}

impl Probe {
    pub fn parse(argument: &str) -> Option<Probe> {
        match argument {
            "read" => Some(Probe::ReadOutside),
            "write" => Some(Probe::WriteOutside),
            "exec" => Some(Probe::Exec),
            "network" => Some(Probe::Network),
            _ => None,
        }
    }
}

/// Where in the start of the program the confinement is applied.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Place {
    /// At the start of the program, before the toolkit is initialized
    Start,
    /// After the initialization of the toolkit, before the application exists
    AfterInit,
    /// After the window and its controls are built, before it is shown
    BeforeShow,
    /// After the window has been shown
    AfterShow,
}

/// The place of the two calls in the final package: the first thing the
/// program does, before the toolkit is initialized (row S-1: the earliest
/// place at which the program still works). The trials (feature `trial`)
/// choose it at the start.
pub const PLACE: Place = Place::Start;

/// The renderer of the toolkit in the final package. The renderer that GTK
/// selects by itself (OpenGL, through Mesa) calls `shmget(2)`, which no promise
/// of `pledge(2)` allows (row S-1); the Cairo renderer needs no such call.
pub const RENDERER: &str = "cairo";

/// The promises of `pledge(2)` in the final package. `proc` is needed by the
/// client library of IBus alone: it checks with `kill(pid, 0)` that the daemon
/// of the bus lives (row S-3; the second call of row S-6 may give it up).
pub const PROMISES: &str = "stdio rpath wpath cpath unix prot_exec flock proc";

/// The promises of the second call of `pledge(2)`, made once the window is
/// shown (row S-6); the call can only reduce the set. Empty: no second call. What
/// stays is what the operations of row T-1 and of the added step of the check box
/// need, without and with Orca, IBus, and fcitx5.
pub const PROMISES_LATER: &str = "stdio rpath wpath cpath";

/// The paths of `unveil(2)` in the final package: the path and its permissions.
/// The data directory ("rwc") and the paths of the session (`session_paths`) are
/// added by the program. A path that a system does not have is left out when
/// the sets are applied. The row that needs each path is in the record.
pub const PATHS: &[(&str, &str)] = &[
    // S-1: the toolkit and the display
    ("/etc/fonts/fonts.conf", "r"),
    ("/etc/fonts/conf.d", "r"),
    ("/etc/fonts/conf.avail", "r"),
    ("/usr/X11R6/lib", "r"),
    // V-1, V-2: the themes (the directory of the kind: the theme is chosen by
    // the session, not by the program)
    ("/usr/local/share/themes", "r"),
    // I-1, I-2: Japanese text in the window needs the fonts of the packages
    ("/usr/local/share/fonts", "r"),
    // S-3, S-4: the modules of the input methods and their client libraries
    ("/usr/local/lib/gtk-4.0/4.0.0/immodules", "r"),
    ("/usr/local/lib/libibus-1.0.so.4.5", "r"),
    ("/usr/local/lib/libFcitx5GClient.so.0.0", "r"),
    ("/etc/machine-id", "r"),
    ("/var/cache/fontconfig", "rw"),
];

/// The paths that depend on the session, from its environment: the socket of
/// the display, the file of the authority of the display, and the directory of
/// the accessibility bus below the runtime directory. A value that is missing,
/// empty, or relative gives no path.
pub fn session_paths(
    display: Option<&str>,
    xauthority: Option<&str>,
    home: Option<&str>,
    runtime_dir: Option<&str>,
    session_bus: Option<&str>,
    ibus_address: Option<&str>,
) -> Vec<(String, String)> {
    let absolute = |v: &&str| !v.is_empty() && v.starts_with('/');
    let mut paths = Vec::new();
    // ":0", ":0.0", and "unix:0" name the socket /tmp/.X11-unix/X0
    if let Some(rest) = display.and_then(|d| d.strip_prefix("unix:").or_else(|| d.strip_prefix(':'))) {
        let number: String = rest.chars().take_while(char::is_ascii_digit).collect();
        if !number.is_empty() {
            paths.push((format!("/tmp/.X11-unix/X{number}"), "rw".to_string()));
        }
    }
    let authority = xauthority
        .filter(absolute)
        .map(str::to_string)
        .or_else(|| home.filter(absolute).map(|h| format!("{h}/.Xauthority")));
    if let Some(file) = authority {
        paths.push((file, "r".to_string()));
    }
    if let Some(dir) = runtime_dir.filter(absolute) {
        paths.push((format!("{}/at-spi", dir.trim_end_matches('/')), "rw".to_string()));
    }
    // the sockets of the session bus (the input methods use it) and of the bus of
    // IBus: their names are chosen when the daemons start (rows I-1, I-2)
    for address in [session_bus, ibus_address].into_iter().flatten() {
        for socket in bus_sockets(address) {
            paths.push((socket, "rw".to_string()));
        }
    }
    paths
}

/// The paths of the sockets in the address of a bus: the alternatives of
/// "unix:path=/tmp/dbus-X,guid=...;unix:path=..." that name a path. A value with
/// an escape ("%"), a relative value, or one with ".." gives no path.
pub fn bus_sockets(address: &str) -> Vec<String> {
    address
        .split(';')
        .filter_map(|alternative| alternative.strip_prefix("unix:"))
        .flat_map(|rest| rest.split(','))
        .filter_map(|pair| pair.strip_prefix("path="))
        .filter(|p| p.starts_with('/') && !p.contains('%') && !p.split('/').any(|c| c == ".."))
        .map(str::to_string)
        .collect()
}

/// The address of the bus of IBus in the content of its file in the directory
/// `ibus/bus` of the configuration: the line "IBUS_ADDRESS=...".
pub fn ibus_address(content: &str) -> Option<&str> {
    content.lines().find_map(|l| l.strip_prefix("IBUS_ADDRESS="))
}

/// The directory of the files of IBus that name the address of its bus, and
/// the end of the name of the file for the display (":0" gives "-unix-0").
pub fn ibus_dir(config_home: Option<&str>, home: Option<&str>) -> Option<String> {
    let base = config_home
        .filter(|v| v.starts_with('/'))
        .map(|v| v.trim_end_matches('/').to_string())
        .or_else(|| home.filter(|v| v.starts_with('/')).map(|h| format!("{}/.config", h.trim_end_matches('/'))))?;
    Some(format!("{base}/ibus/bus"))
}

pub fn ibus_file_end(display: Option<&str>) -> Option<String> {
    let rest = display?.strip_prefix("unix:").or_else(|| display?.strip_prefix(':'))?;
    let number: String = rest.chars().take_while(char::is_ascii_digit).collect();
    (!number.is_empty()).then(|| format!("-unix-{number}"))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn scratch(name: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("vt017-core-{}-{name}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        dir
    }

    fn form(text: &str, append: bool, entry: usize) -> Form {
        Form { text: text.to_string(), append, entry }
    }

    #[test]
    fn a_word_names_a_means() {
        assert_eq!(means_of("label"), Some(Means::Label));
        assert_eq!(means_of("notification"), Some(Means::Notification));
        assert_eq!(means_of("other"), None);
        assert_eq!(SAVE_MEANS, &[Means::Label, Means::AnnounceMedium]);
    }

    #[test]
    fn session_paths_follow_the_environment() {
        assert_eq!(
            session_paths(Some(":0"), None, Some("/home/u"), Some("/tmp/run/user/1000"), None, None),
            vec![
                ("/tmp/.X11-unix/X0".to_string(), "rw".to_string()),
                ("/home/u/.Xauthority".to_string(), "r".to_string()),
                ("/tmp/run/user/1000/at-spi".to_string(), "rw".to_string()),
            ]
        );
        let paths = session_paths(Some("unix:12.1"), Some("/var/x/auth"), Some("/home/u"), None, None, None);
        assert_eq!(paths[0].0, "/tmp/.X11-unix/X12");
        assert_eq!(paths[1].0, "/var/x/auth");
        assert_eq!(paths.len(), 2);
    }

    #[test]
    fn session_paths_leave_out_what_is_not_usable() {
        assert!(session_paths(Some("host:0"), Some("rel"), Some(""), Some("run"), Some("unix:path=rel"), Some("tcp:host=x")).is_empty());
        assert!(session_paths(None, None, None, None, None, None).is_empty());
        assert!(session_paths(Some(":x"), None, None, None, None, None).is_empty());
    }

    #[test]
    fn the_sockets_of_the_buses_are_paths_of_the_session() {
        let paths = session_paths(
            None, None, None, None,
            Some("unix:path=/tmp/dbus-AbC,guid=1234"),
            Some("unix:path=/tmp/dbus-XyZ,guid=5678"),
        );
        assert_eq!(
            paths,
            vec![("/tmp/dbus-AbC".to_string(), "rw".to_string()), ("/tmp/dbus-XyZ".to_string(), "rw".to_string())]
        );
    }

    #[test]
    fn a_bus_address_gives_only_safe_paths() {
        assert_eq!(bus_sockets("unix:abstract=/tmp/dbus-x"), Vec::<String>::new());
        assert_eq!(bus_sockets("unix:path=/tmp/a%20b"), Vec::<String>::new());
        assert_eq!(bus_sockets("unix:path=/tmp/../etc/x"), Vec::<String>::new());
        assert_eq!(bus_sockets("tcp:host=x,port=1"), Vec::<String>::new());
        assert_eq!(bus_sockets("tcp:host=x;unix:path=/tmp/b,guid=1"), vec!["/tmp/b".to_string()]);
    }

    #[test]
    fn the_file_of_ibus_names_the_address() {
        assert_eq!(ibus_address("# x\nIBUS_ADDRESS=unix:path=/tmp/d,guid=1\nIBUS_DAEMON_PID=7\n"), Some("unix:path=/tmp/d,guid=1"));
        assert_eq!(ibus_address("IBUS_DAEMON_PID=7\n"), None);
        assert_eq!(ibus_dir(None, Some("/home/u")), Some("/home/u/.config/ibus/bus".to_string()));
        assert_eq!(ibus_dir(Some("/c/"), Some("/home/u")), Some("/c/ibus/bus".to_string()));
        assert_eq!(ibus_dir(Some("rel"), None), None);
        assert_eq!(ibus_file_end(Some(":0.0")), Some("-unix-0".to_string()));
        assert_eq!(ibus_file_end(Some("host:0")), None);
    }

    #[test]
    fn data_dir_prefers_the_data_home() {
        assert_eq!(
            data_dir(Some("/run/x"), Some("/home/u")),
            Some(PathBuf::from("/run/x/vt017-proto"))
        );
        assert_eq!(
            data_dir(None, Some("/home/u")),
            Some(PathBuf::from("/home/u/.local/share/vt017-proto"))
        );
    }

    #[test]
    fn data_dir_refuses_empty_and_relative_values() {
        assert_eq!(data_dir(Some(""), Some("/home/u")), Some(PathBuf::from("/home/u/.local/share/vt017-proto")));
        assert_eq!(data_dir(Some("rel"), Some("rel")), None);
        assert_eq!(data_dir(None, None), None);
    }

    #[test]
    fn save_writes_the_text_exactly_in_utf8() {
        let dir = scratch("utf8");
        let text = "にほんご \u{65e5}\u{672c}";
        let saved = save(&dir, &form(text, false, 0)).unwrap();
        assert_eq!(saved, Saved { file: "note-1.txt", bytes: text.len() });
        assert_eq!(std::fs::read(dir.join("note-1.txt")).unwrap(), text.as_bytes());
    }

    #[test]
    fn save_replaces_and_appends() {
        let dir = scratch("append");
        save(&dir, &form("one", false, 1)).unwrap();
        save(&dir, &form("two", false, 1)).unwrap();
        assert_eq!(std::fs::read_to_string(dir.join("note-2.txt")).unwrap(), "two");
        save(&dir, &form("three", true, 1)).unwrap();
        assert_eq!(std::fs::read_to_string(dir.join("note-2.txt")).unwrap(), "twothree");
    }

    #[test]
    fn save_refuses_an_entry_that_does_not_exist() {
        let dir = scratch("entry");
        assert_eq!(save(&dir, &form("x", false, 3)), Err(SaveError::NoSuchEntry(3)));
        assert!(std::fs::read_dir(&dir).unwrap().next().is_none());
    }

    #[test]
    fn save_reports_a_missing_directory() {
        let dir = scratch("missing").join("absent");
        let result = save(&dir, &form("x", false, 0));
        assert!(matches!(result, Err(SaveError::Io(_))));
        assert!(saved_message(&result).starts_with("Not saved: "));
    }

    #[test]
    fn messages_name_the_bytes_and_the_file() {
        let ok = Ok(Saved { file: "note-3.txt", bytes: 12 });
        assert_eq!(saved_message(&ok), "Saved 12 bytes to note-3.txt");
        assert_eq!(saved_message(&Err(SaveError::NoSuchEntry(9))), "Not saved: no such file in the list");
    }

    #[test]
    fn clear_removes_the_text_and_keeps_the_choices() {
        let mut f = form("abc", true, 2);
        clear(&mut f);
        assert_eq!(f, form("", true, 2));
    }

    #[test]
    fn probes_are_parsed_by_name() {
        assert_eq!(Probe::parse("read"), Some(Probe::ReadOutside));
        assert_eq!(Probe::parse("write"), Some(Probe::WriteOutside));
        assert_eq!(Probe::parse("exec"), Some(Probe::Exec));
        assert_eq!(Probe::parse("network"), Some(Probe::Network));
        assert_eq!(Probe::parse("other"), None);
    }

    #[test]
    fn the_final_sets_hold_no_promise_to_start_a_program_or_for_a_network() {
        // "proc" is in the first set (the client library of IBus, row S-3) and is
        // recorded there; the promise "exec" is not in any set
        for refused in ["exec", "inet", "dns", "tty", "sendfd", "recvfd"] {
            assert!(
                !PROMISES.split(' ').any(|p| p == refused),
                "the promise {refused} is in the final set"
            );
        }
    }

    #[test]
    fn the_later_promises_are_part_of_the_first() {
        for p in PROMISES_LATER.split(' ').filter(|p| !p.is_empty()) {
            assert!(PROMISES.split(' ').any(|q| q == p), "the later promise {p} is not in the first set");
        }
    }

    #[test]
    fn the_final_paths_are_absolute_and_narrow() {
        for (path, permissions) in PATHS {
            assert!(path.starts_with('/'));
            assert!(!["/", "/home", "/etc", "/tmp"].contains(path), "too wide: {path}");
            assert!(permissions.chars().all(|c| "rwxc".contains(c)));
        }
    }

    #[test]
    fn every_entry_has_its_own_file() {
        let mut names: Vec<_> = ENTRIES.iter().map(|e| e.1).collect();
        names.sort();
        names.dedup();
        assert_eq!(names.len(), ENTRIES.len());
    }
}
