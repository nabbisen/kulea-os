//! The executor (KOS-SEC-03, sections 5.1 to 5.9), as root: the socket, the
//! peers, the parsers, the class of each request, authentication, and the log.
//! It never reads an octet from a client.

use std::fs;
use std::io::{self, Read, Write};
use std::os::fd::{AsFd, OwnedFd};
use std::os::unix::fs::PermissionsExt;
use std::os::unix::net::{UnixListener, UnixStream};
use std::process::Child;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

use vt012_helperd::channel::{TO_EXECUTOR, ToExecutor, decode_to_executor, encode_to_parser};
use vt012_helperd::grammar::{
    OP_AUTO_SIGN_IN, OP_POWER, Operation, Response, ResultCode, Secret, Wiped,
};
use vt012_platform as platform;

use crate::{PARSER_ROLE, operations, report};

pub(crate) const PROGRAM: &str = "/usr/local/sbin/vt012-helperd";
const DIRECTORY: &str = "/var/run/kulea";
const SOCKET: &str = "/var/run/kulea/helper.sock";
const SESSION: &str = "/var/run/kulea/session";

const CONNECTIONS: usize = 4;
const IDLE: Duration = Duration::from_secs(30);
const AUTHENTICATION: Duration = Duration::from_secs(120);
const PERIOD: Duration = Duration::from_secs(300);
const ATTEMPTS: u8 = 3;

/// The promises of the executor: the initial set of KOS-SEC-03, section 5.6,
/// each of which the search of row S-1 found a call for.
const PROMISES: &std::ffi::CStr = c"stdio rpath wpath cpath fattr proc exec getpw unix";

/// The paths that the executor unveils, with the permissions, as fixed after the
/// search of row S-1. The account database is not listed: the promise `getpw`
/// opens it.
const PATHS: &[(&std::ffi::CStr, &std::ffi::CStr)] = &[
    (c"/usr/local/sbin/vt012-helperd", c"x"),
    (c"/usr/libexec/auth", c"x"),
    (c"/usr/bin/passwd", c"x"),
    (c"/usr/sbin/zzz", c"x"),
    (c"/usr/sbin/ZZZ", c"x"),
    (c"/sbin/swapctl", c"x"),
    (c"/usr/sbin/rcctl", c"x"),
    (c"/bin/ksh", c"x"),
    (c"/etc/login.conf", c"r"),
    (c"/etc/login.conf.db", c"r"),
    (c"/etc/login.conf.d", c"r"),
    (c"/etc/kulea/xenodm", c"rwc"),
    (c"/usr/local/share/vt012", c"r"),
    (c"/var/run/kulea", c"r"),
    (c"/dev/null", c"rw"),
];

/// The local session user and the time of the sign-in, from the record that
/// the programs of the display manager write (section 6.2).
#[derive(Clone, Copy)]
struct Session {
    user: u32,
    since: u64,
}

fn session() -> Option<Session> {
    let text = fs::read_to_string(SESSION).ok()?;
    let mut words = text.split_ascii_whitespace();
    let user = words.next()?.parse().ok()?;
    let display = words.next()?;
    let since = words.next()?.parse().ok()?;
    if !display.starts_with(':') || words.next().is_some() {
        return None;
    }
    Some(Session { user, since })
}

struct Pending {
    operation: Operation,
    failures: u8,
    since: Instant,
}

struct Connection {
    user: u32,
    name: String,
    channel: UnixStream,
    parser: Child,
    record: Wiped,
    filled: usize,
    pending: Option<Pending>,
    since: Instant,
}

impl Connection {
    fn deadline(&self) -> Instant {
        match &self.pending {
            Some(pending) => pending.since + AUTHENTICATION,
            None => self.since + IDLE,
        }
    }
}

/// An authorization period of class B.
struct Period {
    user: u32,
    signed_in: u64,
    begun: Instant,
    begun_clock: SystemTime,
}

impl Period {
    /// Time during which the computer is suspended counts, so the clock of the
    /// system is asked as well.
    fn holds(&self) -> bool {
        let clock = self.begun_clock.elapsed().unwrap_or(PERIOD);
        self.begun.elapsed() < PERIOD && clock < PERIOD
    }
}

struct Executor {
    listener: UnixListener,
    connections: Vec<Connection>,
    ended: Vec<Child>,
    periods: Vec<Period>,
}

pub fn run() {
    report::start("executor");
    let listener = match start() {
        Ok(listener) => listener,
        Err(cause) => report::fatal("executor", "start", &cause),
    };
    let mut executor = Executor {
        listener,
        connections: Vec::new(),
        ended: Vec::new(),
        periods: Vec::new(),
    };
    loop {
        if let Err(cause) = executor.turn() {
            report::fatal("executor", "loop", &cause);
        }
    }
}

fn start() -> io::Result<UnixListener> {
    platform::disable_core_files()?;
    match fs::create_dir(DIRECTORY) {
        Err(cause) if cause.kind() != io::ErrorKind::AlreadyExists => return Err(cause),
        _ => {}
    }
    fs::set_permissions(DIRECTORY, fs::Permissions::from_mode(0o755))?;
    match fs::remove_file(SOCKET) {
        Err(cause) if cause.kind() != io::ErrorKind::NotFound => return Err(cause),
        _ => {}
    }
    let listener = UnixListener::bind(SOCKET)?;
    fs::set_permissions(SOCKET, fs::Permissions::from_mode(0o666))?;
    listener.set_nonblocking(true)?;
    platform::daemonize()?;
    for (path, permissions) in PATHS {
        match platform::unveil(path, permissions) {
            // A directory above the path does not exist: nothing to permit.
            Err(cause) if cause.kind() != io::ErrorKind::NotFound => return Err(cause),
            _ => {}
        }
    }
    platform::unveil_lock()?;
    platform::pledge(PROMISES)?;
    report::information("started");
    Ok(listener)
}

impl Executor {
    /// Waits for one event or one end of time, and handles it.
    fn turn(&mut self) -> io::Result<()> {
        let now = Instant::now();
        let mut limit = self
            .connections
            .iter()
            .map(|c| c.deadline().saturating_duration_since(now))
            .min();
        if !self.ended.is_empty() {
            let soon = Duration::from_millis(100);
            limit = Some(limit.map_or(soon, |d| d.min(soon)));
        }
        let milliseconds = limit.map(|d| i32::try_from(d.as_millis() + 1).unwrap_or(i32::MAX));
        let mut descriptors = vec![self.listener.as_fd()];
        descriptors.extend(self.connections.iter().map(|c| c.channel.as_fd()));
        let ready = platform::wait_readable(&descriptors, milliseconds)?;
        // From the last to the first, so that a removal moves nothing that is
        // still to be handled.
        for (index, readable) in ready.iter().skip(1).enumerate().rev() {
            if *readable && !self.receive(index) {
                self.close(index, "the connection ended");
            }
        }
        let now = Instant::now();
        for index in (0..self.connections.len()).rev() {
            if self.connections.get(index).is_some_and(|c| c.deadline() <= now) {
                self.close(index, "the time for the connection ended");
            }
        }
        if ready.first() == Some(&true) {
            self.accept();
        }
        self.ended.retain_mut(|child| matches!(child.try_wait(), Ok(None)));
        Ok(())
    }

    fn accept(&mut self) {
        let Ok((stream, _)) = self.listener.accept() else {
            return;
        };
        if self.connections.len() >= CONNECTIONS {
            report::warning("connection refused: four connections are open");
            return;
        }
        if let Err(cause) = self.admit(stream) {
            report::warning(&format!("connection refused: {cause}"));
        }
    }

    /// Takes the identity of the peer from the kernel, decides whether it is
    /// served, and starts its parser.
    fn admit(&mut self, stream: UnixStream) -> io::Result<()> {
        let user = platform::peer_user(&stream)?;
        if session().map(|s| s.user) != Some(user) {
            return Err(io::Error::other(format!(
                "user {user} is not the local session user"
            )));
        }
        let account = platform::user_by_number(user)?
            .filter(|a| !a.name.contains([':', '/']))
            .ok_or_else(|| io::Error::other(format!("no usable account for user {user}")))?;
        stream.set_nonblocking(false)?;
        let (channel, theirs) = UnixStream::pair()?;
        channel.set_nonblocking(true)?;
        let parser = platform::spawn_role(
            PROGRAM,
            PARSER_ROLE,
            OwnedFd::from(stream),
            OwnedFd::from(theirs),
        )?;
        self.connections.push(Connection {
            user,
            name: account.name,
            channel,
            parser,
            record: Wiped::zeroed(TO_EXECUTOR),
            filled: 0,
            pending: None,
            since: Instant::now(),
        });
        Ok(())
    }

    /// Reads from the channel of a parser. `false` closes the connection.
    fn receive(&mut self, index: usize) -> bool {
        let Some(connection) = self.connections.get_mut(index) else {
            return true;
        };
        let Some(rest) = connection.record.get_mut(connection.filled..) else {
            return false;
        };
        match connection.channel.read(rest) {
            Ok(0) => return false,
            Ok(count) => connection.filled += count,
            Err(cause) if cause.kind() == io::ErrorKind::WouldBlock => return true,
            Err(_) => return false,
        }
        if connection.filled < TO_EXECUTOR {
            return true;
        }
        let message = decode_to_executor(&connection.record);
        connection.filled = 0;
        platform::wipe(&mut connection.record);
        match message {
            Some(message) => self.handle(index, message),
            None => {
                report::error("internal error: a record of a parser cannot be accepted");
                false
            }
        }
    }

    /// One message of a parser. `false` closes the connection.
    fn handle(&mut self, index: usize, message: ToExecutor) -> bool {
        let session = session();
        self.periods
            .retain(|p| p.holds() && session.is_some_and(|s| s.user == p.user && s.since == p.signed_in));
        let Some(connection) = self.connections.get_mut(index) else {
            return true;
        };
        if matches!(message, ToExecutor::Violation) {
            report::warning(&format!(
                "connection closed: user {} broke the request grammar",
                connection.user
            ));
            return false;
        }
        // Invariant I1 of WF-08: the peer is the session user at each receipt.
        let Some(session) = session.filter(|s| s.user == connection.user) else {
            report::warning(&format!(
                "connection closed: user {} is not the local session user",
                connection.user
            ));
            return false;
        };
        connection.since = Instant::now();
        match message {
            ToExecutor::Request(operation) => {
                if connection.pending.is_some() {
                    report::error("internal error: a request while one is pending");
                    return false;
                }
                #[cfg(feature = "trial")]
                crate::trial::in_executor(&operation);
                self.request(index, session, operation)
            }
            ToExecutor::Authenticate { password } => self.authenticate(index, session, &password),
            ToExecutor::Violation => false,
        }
    }

    fn request(&mut self, index: usize, session: Session, operation: Operation) -> bool {
        let Some(connection) = self.connections.get_mut(index) else {
            return true;
        };
        let class = class(&operation);
        if class != 'A' && !is_administrator(&connection.name, connection.user) {
            let response = Response::of(ResultCode::RefusedNotAdministrator);
            record(connection, &operation, "none", response.result.name(), 0);
            return answer(connection, &response);
        }
        let period = self
            .periods
            .iter()
            .any(|p| p.user == session.user && p.signed_in == session.since);
        if class == 'C' || (class == 'B' && !period) {
            connection.pending = Some(Pending {
                operation,
                failures: 0,
                since: Instant::now(),
            });
            return answer(connection, &Response::of(ResultCode::AuthenticationRequired));
        }
        let authorization = if class == 'A' { "none" } else { "period" };
        self.perform(index, &operation, authorization, 0)
    }

    fn authenticate(&mut self, index: usize, session: Session, password: &Secret) -> bool {
        let Some(connection) = self.connections.get_mut(index) else {
            return true;
        };
        let Some(mut pending) = connection.pending.take() else {
            report::error("internal error: an authentication without a request");
            return false;
        };
        if !check_password(&connection.name, password) {
            pending.failures += 1;
            report::warning(&format!(
                "authentication failed for user {}, attempt {}",
                connection.user, pending.failures
            ));
            let response = Response::of(ResultCode::AuthenticationFailed);
            if pending.failures < ATTEMPTS {
                connection.pending = Some(pending);
            } else {
                record(
                    connection,
                    &pending.operation,
                    "none",
                    response.result.name(),
                    pending.failures,
                );
            }
            connection.since = Instant::now();
            return answer(connection, &response);
        }
        let class = class(&pending.operation);
        // The role is read again: it is that of the time of the operation.
        if !is_administrator(&connection.name, connection.user) {
            let response = Response::of(ResultCode::RefusedNotAdministrator);
            record(
                connection,
                &pending.operation,
                "password",
                response.result.name(),
                pending.failures,
            );
            return answer(connection, &response);
        }
        if class == 'B' {
            self.periods.push(Period {
                user: session.user,
                signed_in: session.since,
                begun: Instant::now(),
                begun_clock: SystemTime::now(),
            });
        }
        self.perform(index, &pending.operation, "password", pending.failures)
    }

    /// Runs the operation, records it, and answers.
    fn perform(&mut self, index: usize, operation: &Operation, authorization: &str, failures: u8) -> bool {
        let response = operations::perform(operation);
        if operation.code() == OP_POWER && response.result == ResultCode::Ok {
            self.periods.clear();
        }
        let Some(connection) = self.connections.get_mut(index) else {
            return true;
        };
        record(connection, operation, authorization, response.result.name(), failures);
        connection.since = Instant::now();
        answer(connection, &response)
    }

    fn close(&mut self, index: usize, why: &str) {
        if index >= self.connections.len() {
            return;
        }
        let mut connection = self.connections.remove(index);
        if let Some(pending) = connection.pending.take() {
            record(
                &connection,
                &pending.operation,
                "none",
                &format!("dropped ({why})"),
                pending.failures,
            );
        }
        // Dropping the channel ends the parser.
        drop(connection.channel);
        if matches!(connection.parser.try_wait(), Ok(None)) {
            self.ended.push(connection.parser);
        }
    }
}

fn class(operation: &Operation) -> char {
    match operation.code() {
        OP_POWER => 'A',
        OP_AUTO_SIGN_IN => 'C',
        _ => 'B',
    }
}

/// An administrator is a member of `wheel` (ADR-0028), read at each request.
fn is_administrator(name: &str, user: u32) -> bool {
    let Ok(Some((group, members))) = platform::group_by_name(c"wheel") else {
        return false;
    };
    members.iter().any(|m| m == name)
        || matches!(platform::user_by_number(user), Ok(Some(a)) if a.group == group)
}

fn check_password(name: &str, password: &Secret) -> bool {
    let Ok(name) = std::ffi::CString::new(name) else {
        return false;
    };
    let mut terminated = password.terminated();
    platform::check_password(&name, &mut terminated)
}

fn answer(connection: &mut Connection, response: &Response) -> bool {
    connection
        .channel
        .write_all(&encode_to_parser(response))
        .is_ok()
}

/// The log record of a request (section 5.8), written when the request ends.
/// It names no secret.
fn record(connection: &Connection, operation: &Operation, authorization: &str, result: &str, failures: u8) {
    let parameter = match operation {
        Operation::Power { action } => format!(" action={}", action.name()),
        Operation::SetPassword { account, .. } | Operation::AutoSignIn { account } => {
            format!(" account={}", account.as_str())
        }
        Operation::RemoteLoginOff => String::new(),
    };
    let time = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_secs());
    let line = format!(
        "operation=OP-{:02} user={} name={} class={} authorization={authorization} result={result}{parameter} failures={failures} time={time}",
        operation.code(),
        connection.user,
        connection.name,
        class(operation),
    );
    if result == "ok" {
        report::information(&line);
    } else {
        report::warning(&line);
    }
}
