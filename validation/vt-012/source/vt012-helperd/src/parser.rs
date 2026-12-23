//! The request parser (KOS-SEC-03, section 5.1): one for each connection, as
//! `_kuleahelper`, with the root directory `/var/empty` and the promise
//! `stdio`. It reads what the client sends; it holds no other data.

use std::io::{self, Read, Write};
use std::os::fd::AsFd;
use std::os::unix::net::UnixStream;

use vt012_helperd::channel::{
    TO_PARSER, ToExecutor, decode_to_parser, encode_to_executor,
};
use vt012_helperd::grammar::{
    ClientMessage, HelperMessage, MAX_BODY, MAX_MESSAGE, ResultCode, VERSION, Wiped,
    decode_client, encode_client, encode_helper,
};
use vt012_platform as platform;

use crate::report;

/// Attempts to authenticate for one pending request (KOS-SEC-03, 5.5, item 5).
const ATTEMPTS: u8 = 3;

enum State {
    Hello,
    Idle,
    Pending { operation: u16, failures: u8 },
}

enum Incoming {
    Message(Wiped),
    Closed,
    Violation,
}

/// Why the loop of the parser ends.
enum End {
    Closed,
    Violation,
}

pub fn run() {
    report::start("parser");
    if let Err(cause) = confine() {
        report::fatal("parser", "restriction", &cause);
    }
    let Some((mut client, mut channel)) = platform::parser_streams() else {
        std::process::exit(1);
    };
    if let Err(cause) = platform::pledge(c"stdio") {
        report::fatal("parser", "pledge", &cause);
    }
    if matches!(serve(&mut client, &mut channel), End::Violation) {
        // The executor records it; a channel that is gone needs no record.
        let _ = channel.write_all(&encode_to_executor(&ToExecutor::Violation));
    }
    std::process::exit(0);
}

/// Everything that needs a promise or root, before anything is read.
fn confine() -> io::Result<()> {
    let account = platform::user_by_name(c"_kuleahelper")?
        .ok_or_else(|| io::Error::other("no account _kuleahelper"))?;
    platform::enter_root(c"/var/empty")?;
    platform::drop_identity(account.user, account.group)?;
    platform::close_standard_error();
    Ok(())
}

fn serve(client: &mut UnixStream, channel: &mut UnixStream) -> End {
    let mut state = State::Hello;
    loop {
        let message = match read_message(client, channel) {
            Incoming::Message(message) => message,
            Incoming::Closed => return End::Closed,
            Incoming::Violation => return End::Violation,
        };
        if more_input(client) {
            return End::Violation;
        }
        let Some(decoded) = decode_client(&message) else {
            return End::Violation;
        };
        if encode_client(&decoded).as_slice() != message.as_slice() {
            return End::Violation;
        }
        drop(message);
        let (request, operation) = match (&state, decoded) {
            (State::Hello, ClientMessage::Hello { version: VERSION }) => {
                let reply = encode_helper(&HelperMessage::Hello { version: VERSION });
                if client.write_all(&reply).is_err() {
                    return End::Closed;
                }
                state = State::Idle;
                continue;
            }
            (State::Idle, ClientMessage::Request(operation)) => {
                let code = operation.code();
                (ToExecutor::Request(operation), code)
            }
            (State::Pending { operation, .. }, ClientMessage::Authenticate { password }) => {
                (ToExecutor::Authenticate { password }, *operation)
            }
            _ => return End::Violation,
        };
        #[cfg(feature = "trial")]
        crate::trial::in_parser(&request);
        let record = encode_to_executor(&request);
        drop(request);
        if channel.write_all(&record).is_err() {
            return End::Closed;
        }
        drop(record);
        let mut answer = [0u8; TO_PARSER];
        if channel.read_exact(&mut answer).is_err() {
            return End::Closed;
        }
        let Some(response) = decode_to_parser(&answer, operation) else {
            return End::Closed;
        };
        if more_input(client) {
            return End::Violation;
        }
        let result = response.result;
        let reply = encode_helper(&HelperMessage::Response(response));
        if client.write_all(&reply).is_err() {
            return End::Closed;
        }
        state = match (result, &state) {
            (ResultCode::AuthenticationRequired, _) => State::Pending {
                operation,
                failures: 0,
            },
            (ResultCode::AuthenticationFailed, State::Pending { failures, .. })
                if failures + 1 < ATTEMPTS =>
            {
                State::Pending {
                    operation,
                    failures: failures + 1,
                }
            }
            _ => State::Idle,
        };
    }
}

/// Reads one message. The channel becomes readable only when the executor has
/// closed it, because the executor sends nothing that was not asked for.
fn read_message(client: &mut UnixStream, channel: &UnixStream) -> Incoming {
    let mut message = Wiped::zeroed(MAX_MESSAGE);
    let mut filled = 0;
    let mut wanted = 2;
    while filled < wanted {
        let Ok(ready) = platform::wait_readable(&[client.as_fd(), channel.as_fd()], None) else {
            return Incoming::Closed;
        };
        if ready.get(1) == Some(&true) {
            return Incoming::Closed;
        }
        if ready.first() != Some(&true) {
            continue;
        }
        let Some(rest) = message.get_mut(filled..wanted) else {
            return Incoming::Closed;
        };
        match client.read(rest) {
            Ok(0) => return Incoming::Closed,
            Ok(count) => filled += count,
            Err(cause) if cause.kind() == io::ErrorKind::Interrupted => {}
            Err(_) => return Incoming::Closed,
        }
        if filled == 2 && wanted == 2 {
            let Some(&[high, low]) = message.get(..2) else {
                return Incoming::Closed;
            };
            let body = usize::from(u16::from_be_bytes([high, low]));
            if body == 0 || body > MAX_BODY {
                return Incoming::Violation;
            }
            wanted = 2 + body;
        }
    }
    message.truncate(filled);
    Incoming::Message(message)
}

/// Whether the client has sent more than the message that is being answered.
fn more_input(client: &mut UnixStream) -> bool {
    let ready = platform::wait_readable(&[client.as_fd()], Some(0));
    if !matches!(ready.as_deref(), Ok([true])) {
        return false;
    }
    let mut octet = [0u8; 1];
    matches!(client.read(&mut octet), Ok(1))
}
