//! Row X-1, built only with the feature `trial`: a descriptor process
//! (KOS-SEC-03, section 5.1). The executor executes its own program file
//! again. That process gives up root before it reads anything, retrieves a
//! signed file with ftp(1) from a server on the loopback interface, verifies it
//! with signify(1) and a named key, takes the promise `stdio`, parses the
//! verified text, and sends one typed record to the executor.
//!
//! The text is `release N` and a line end. The record is five octets: the
//! outcome, and N, most significant octet first.

use std::fs;
use std::io::{self, Write};
use std::os::unix::fs::DirBuilderExt;
use std::process::{Command, Stdio};

use vt012_platform as platform;

use crate::report;

pub const ROLE: &str = "descriptor";
pub const RECORD: usize = 5;

const SOURCE: &str = "http://127.0.0.1/vt012/descriptor.sig";
const KEY: &str = "/etc/signify/vt012.pub";

/// The outcomes of the record.
pub const VERIFIED: u8 = 0;
const NOT_RETRIEVED: u8 = 1;
const NOT_VERIFIED: u8 = 2;
const NOT_ACCEPTED: u8 = 3;

pub fn run() {
    report::start("descriptor");
    let Some((_, mut channel)) = platform::parser_streams() else {
        std::process::exit(1);
    };
    match work() {
        Ok((outcome, number)) => {
            let mut record = [outcome, 0, 0, 0, 0];
            if let Some(rest) = record.get_mut(1..) {
                rest.copy_from_slice(&number.to_be_bytes());
            }
            if channel.write_all(&record).is_err() {
                std::process::exit(1);
            }
        }
        Err(cause) => report::fatal("descriptor", "restriction", &cause),
    }
}

/// Runs a program of the base system with a fixed environment and no output.
fn succeeds(program: &str, arguments: &[&str]) -> bool {
    let status = Command::new(program)
        .args(arguments)
        .env_clear()
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .status();
    match status {
        Ok(status) => status.success(),
        Err(cause) => {
            report::error(&format!("cannot start {program}: {cause}"));
            false
        }
    }
}

fn work() -> io::Result<(u8, u32)> {
    let account = platform::user_by_name(c"_kuleahelper")?
        .ok_or_else(|| io::Error::other("no account _kuleahelper"))?;
    platform::drop_identity(account.user, account.group)?;

    let directory = format!("/tmp/vt012-descriptor.{}", std::process::id());
    fs::DirBuilder::new().mode(0o700).create(&directory)?;
    let name = std::ffi::CString::new(directory.as_str()).map_err(io::Error::other)?;
    platform::unveil(c"/usr/bin/ftp", c"x")?;
    platform::unveil(c"/usr/bin/signify", c"x")?;
    platform::unveil(c"/etc/signify/vt012.pub", c"r")?;
    platform::unveil(&name, c"rwc")?;
    platform::unveil(c"/dev/null", c"rw")?;
    platform::unveil_lock()?;
    platform::pledge(c"stdio rpath wpath cpath proc exec")?;

    let signed = format!("{directory}/descriptor.sig");
    let message = format!("{directory}/descriptor");
    let (outcome, text) = if !succeeds("/usr/bin/ftp", &["-V", "-o", &signed, SOURCE]) {
        (NOT_RETRIEVED, String::new())
    } else if !succeeds("/usr/bin/signify", &["-V", "-e", "-p", KEY, "-x", &signed, "-m", &message]) {
        (NOT_VERIFIED, String::new())
    } else {
        (VERIFIED, fs::read_to_string(&message)?)
    };
    for path in [&signed, &message] {
        match fs::remove_file(path) {
            Err(cause) if cause.kind() != io::ErrorKind::NotFound => return Err(cause),
            _ => {}
        }
    }
    if let Err(cause) = fs::remove_dir(&directory) {
        report::warning(&format!("descriptor: the directory stays: {cause}"));
    }
    platform::pledge(c"stdio")?;

    if outcome != VERIFIED {
        return Ok((outcome, 0));
    }
    let number = text
        .strip_prefix("release ")
        .and_then(|rest| rest.strip_suffix('\n'))
        .and_then(|digits| digits.parse::<u32>().ok());
    Ok(number.map_or((NOT_ACCEPTED, 0), |number| (VERIFIED, number)))
}
