//! The four operations (KOS-SEC-03, section 4.3): the rules on the state of the
//! system, the tools of the base system, and the state read back. A tool runs
//! without restriction (section 5.6, item 3), with a fixed environment.

use std::fs;
use std::io::{self, Write};
use std::os::unix::fs::{OpenOptionsExt, PermissionsExt};
use std::process::{Command, Stdio};

use vt012_helperd::grammar::{
    Account, Action, Operation, Response, ResultCode, Secret, TAG_ACCOUNT, TAG_NEW_PASSWORD, Wiped,
};
use vt012_platform as platform;

use crate::report;

const CONFIGURATION: &str = "/etc/kulea/xenodm/xenodm-config";
const PACKAGED: &str = "/usr/local/share/vt012/xenodm-config";
const SETTING: &str = "DisplayManager._0.autoLogin:\t";
/// The exit status that stands for a failure without one.
const NO_STATUS: u8 = 255;

pub fn perform(operation: &Operation) -> Response {
    match operation {
        Operation::Power { action } => power(*action),
        Operation::SetPassword {
            account,
            new_password,
        } => set_password(account, new_password),
        Operation::RemoteLoginOff => remote_login_off(),
        Operation::AutoSignIn { account } => automatic_sign_in(account),
    }
}

fn command(program: &str, arguments: &[&str]) -> Command {
    let mut command = Command::new(program);
    command
        .args(arguments)
        .env_clear()
        .env("PATH", "/bin:/sbin:/usr/bin:/usr/sbin")
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null());
    command
}

/// Runs a tool, with `input` on its standard input, and gives its exit status.
/// The output of a tool is not kept: one of them receives a secret.
fn run(program: &str, arguments: &[&str], input: Option<&[u8]>) -> u8 {
    let mut command = command(program, arguments);
    if input.is_some() {
        command.stdin(Stdio::piped());
    }
    let mut child = match command.spawn() {
        Ok(child) => child,
        Err(cause) => {
            report::error(&format!("cannot start {program}: {cause}"));
            return NO_STATUS;
        }
    };
    if let (Some(octets), Some(mut pipe)) = (input, child.stdin.take()) {
        // A tool that ends before it has read says so in its exit status.
        let _ = pipe.write_all(octets);
    }
    match child.wait() {
        Ok(status) => status
            .code()
            .and_then(|c| u8::try_from(c).ok())
            .unwrap_or(NO_STATUS),
        Err(_) => NO_STATUS,
    }
}

fn finished(status: u8) -> Response {
    let result = if status == 0 {
        ResultCode::Ok
    } else {
        ResultCode::Failed
    };
    Response {
        exit_status: Some(status),
        ..Response::of(result)
    }
}

/// Swap space in octets, from `swapctl -sk`, whose first words are "total:" and
/// the number of blocks of 1024 octets.
fn swap_space() -> Option<u64> {
    let output = command("/sbin/swapctl", &["-sk"])
        .stdout(Stdio::piped())
        .output()
        .ok()?;
    let text = String::from_utf8(output.stdout).ok()?;
    let mut words = text.split_ascii_whitespace();
    if words.next()? != "total:" {
        return None;
    }
    words.next()?.parse::<u64>().ok()?.checked_mul(1024)
}

fn power(action: Action) -> Response {
    let program = match action {
        Action::Suspend => "/usr/sbin/zzz",
        Action::Hibernate => {
            let enough = match (swap_space(), platform::physical_memory()) {
                (Some(swap), Ok(memory)) => swap >= memory,
                _ => false,
            };
            if !enough {
                return Response::of(ResultCode::RefusedPrecondition);
            }
            "/usr/sbin/ZZZ"
        }
    };
    finished(run(program, &[], None))
}

/// The user ID of an existing account of 1000 or higher.
fn person(account: &Account) -> Option<u32> {
    let name = std::ffi::CString::new(account.as_str()).ok()?;
    let user = platform::user_by_name(&name).ok().flatten()?.user;
    (user >= 1000).then_some(user)
}

fn accepts(account: &Account, password: &Secret) -> bool {
    let Ok(name) = std::ffi::CString::new(account.as_str()) else {
        return false;
    };
    let mut terminated = password.terminated();
    platform::check_password(&name, &mut terminated)
}

fn set_password(account: &Account, new_password: &Secret) -> Response {
    if person(account).is_none() {
        return Response::invalid(TAG_ACCOUNT);
    }
    let Ok(wheel) = platform::group_by_name(c"wheel") else {
        return Response::of(ResultCode::RefusedPrecondition);
    };
    if wheel.is_some_and(|(_, members)| members.iter().any(|m| m == account.as_str())) {
        return Response::of(ResultCode::RefusedPrecondition);
    }
    let long_enough = std::str::from_utf8(new_password.value()).is_ok_and(|s| s.chars().count() >= 8);
    if !long_enough {
        return Response::invalid(TAG_NEW_PASSWORD);
    }
    // passwd(1) asks twice and reads standard input when it has no terminal.
    let value = new_password.value();
    let mut lines = Wiped::with_capacity(2 * value.len() + 2);
    for _ in 0..2 {
        lines.extend_from_slice(value);
        lines.push(b'\n');
    }
    let status = run("/usr/bin/passwd", &[account.as_str()], Some(&lines));
    drop(lines);
    if status != 0 {
        return Response {
            exit_status: Some(status),
            ..Response::of(ResultCode::Failed)
        };
    }
    // Its status is 0 also when it changed nothing: the read-back decides.
    if accepts(account, new_password) {
        Response::of(ResultCode::Ok)
    } else {
        Response::of(ResultCode::FailedVerification)
    }
}

fn remote_login_off() -> Response {
    let rcctl = "/usr/sbin/rcctl";
    let disable = run(rcctl, &["disable", "sshd"], None);
    let stop = run(rcctl, &["stop", "sshd"], None);
    let enabled = run(rcctl, &["get", "sshd", "status"], None) == 0;
    let running = run(rcctl, &["check", "sshd"], None) == 0;
    let status = if disable != 0 { disable } else { stop };
    let result = if status != 0 {
        ResultCode::Failed
    } else if enabled || running {
        ResultCode::FailedVerification
    } else {
        ResultCode::Ok
    };
    Response {
        exit_status: (status != 0).then_some(status),
        enabled: Some(enabled),
        running: Some(running),
        ..Response::of(result)
    }
}

/// The account of the setting in a display manager configuration that is the
/// packaged file with or without the one line of the setting. `Err` for any
/// other file.
fn setting(present: &str, packaged: &str) -> Result<Option<Account>, ()> {
    let rest = present.strip_prefix(packaged).ok_or(())?;
    if rest.is_empty() {
        return Ok(None);
    }
    let name = rest
        .strip_prefix(SETTING)
        .and_then(|r| r.strip_suffix('\n'))
        .ok_or(())?;
    Account::new(name.as_bytes()).map(Some).ok_or(())
}

/// Writes a new file beside the configuration and renames it over it
/// (section 5.9, item 3).
fn replace(content: &str) -> io::Result<()> {
    let new = format!("{CONFIGURATION}.new");
    match fs::remove_file(&new) {
        Err(cause) if cause.kind() != io::ErrorKind::NotFound => return Err(cause),
        _ => {}
    }
    let mut file = fs::OpenOptions::new()
        .write(true)
        .create_new(true)
        .mode(0o644)
        .open(&new)?;
    file.set_permissions(fs::Permissions::from_mode(0o644))?;
    file.write_all(content.as_bytes())?;
    file.sync_all()?;
    fs::rename(&new, CONFIGURATION)
}

fn automatic_sign_in(account: &Account) -> Response {
    if person(account).is_none() {
        return Response::invalid(TAG_ACCOUNT);
    }
    let read = |path| fs::read_to_string(path);
    let (Ok(packaged), Ok(present)) = (read(PACKAGED), read(CONFIGURATION)) else {
        return Response::of(ResultCode::RefusedPrecondition);
    };
    if setting(&present, &packaged).is_err() {
        return Response::of(ResultCode::RefusedPrecondition);
    }
    let content = format!("{packaged}{SETTING}{}\n", account.as_str());
    if let Err(cause) = replace(&content) {
        report::error(&format!("cannot replace the configuration: {cause}"));
        return Response {
            exit_status: Some(NO_STATUS),
            ..Response::of(ResultCode::Failed)
        };
    }
    let found = read(CONFIGURATION)
        .ok()
        .and_then(|present| setting(&present, &packaged).ok().flatten());
    let result = if found.as_ref() == Some(account) {
        ResultCode::Ok
    } else {
        ResultCode::FailedVerification
    };
    Response {
        account: found,
        ..Response::of(result)
    }
}
