//! The log of the system, the panic hook (CR-3), and the end after an error
//! that leaves no way to go on.

use vt012_platform as platform;

/// Opens the log and sets the panic hook. The hook records the place of a
/// panic, never its message, which could hold data, and ends the process.
pub fn start(role: &'static str) {
    platform::open_log(c"kulea-helperd");
    std::panic::set_hook(Box::new(move |info| {
        let place = info
            .location()
            .map_or_else(String::new, |l| format!("{}:{}", l.file(), l.line()));
        platform::log(platform::LOG_ERR, &format!("panic in the {role} at {place}"));
        std::process::exit(70);
    }));
}

pub fn error(line: &str) {
    platform::log(platform::LOG_ERR, line);
}

pub fn warning(line: &str) {
    platform::log(platform::LOG_WARNING, line);
}

pub fn information(line: &str) {
    platform::log(platform::LOG_INFO, line);
}

pub fn fatal(role: &str, what: &str, cause: &std::io::Error) -> ! {
    error(&format!("the {role} ends: {what}: {cause}"));
    std::process::exit(1);
}
