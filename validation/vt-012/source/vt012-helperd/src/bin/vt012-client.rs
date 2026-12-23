//! The client of the tests of VT-012. It reads one command from each line of
//! its standard input, sends the message, and prints the answer. A password is
//! the line after its command, so that it stands in no argument and no
//! environment.
//!
//! suspend | hibernate | remote-login-off
//! set-password NAME        then a line with the new password
//! auto-sign-in NAME
//! authenticate             then a line with the password
//! wait SECONDS

use std::io::{BufRead, Read, Write};
use std::os::unix::net::UnixStream;
use std::time::Duration;

use vt012_helperd::grammar::{
    Account, Action, ClientMessage, HelperMessage, Operation, Response, Secret, VERSION,
    decode_helper, encode_client,
};

const SOCKET: &str = "/var/run/kulea/helper.sock";

fn say(line: &str) {
    println!("{line}");
    // A test that reads the answer while the client runs needs it at once.
    let _ = std::io::stdout().flush();
}

fn stop(status: i32, line: &str) -> ! {
    say(line);
    std::process::exit(status);
}

fn exchange(stream: &mut UnixStream, message: &ClientMessage) -> HelperMessage {
    let closed = "closed by the helper";
    if stream.write_all(&encode_client(message)).is_err() {
        stop(1, closed);
    }
    let mut octets = vec![0u8; 2];
    if stream.read_exact(&mut octets).is_err() {
        stop(1, closed);
    }
    let Some(&[high, low]) = octets.get(..2) else {
        stop(1, closed);
    };
    let mut body = vec![0u8; usize::from(u16::from_be_bytes([high, low]))];
    if stream.read_exact(&mut body).is_err() {
        stop(1, closed);
    }
    octets.extend(body);
    decode_helper(&octets).unwrap_or_else(|| stop(2, "a message that cannot be read"))
}

fn describe(r: &Response) -> String {
    let mut line = format!("result={}", r.result.name());
    if let Some(v) = r.parameter {
        line += &format!(" parameter={v}");
    }
    if let Some(v) = r.exit_status {
        line += &format!(" exit-status={v}");
    }
    if let Some(v) = r.enabled {
        line += &format!(" enabled={v}");
    }
    if let Some(v) = r.running {
        line += &format!(" running={v}");
    }
    if let Some(v) = &r.account {
        line += &format!(" account={}", v.as_str());
    }
    line
}

fn main() {
    let mut stream = match UnixStream::connect(SOCKET) {
        Ok(stream) => stream,
        Err(cause) => stop(2, &format!("cannot connect: {cause}")),
    };
    if !matches!(
        exchange(&mut stream, &ClientMessage::Hello { version: VERSION }),
        HelperMessage::Hello { version: VERSION }
    ) {
        stop(2, "no hello reply");
    }
    say("connected");
    let mut lines = std::io::stdin().lock().lines();
    while let Some(Ok(line)) = lines.next() {
        let mut words = line.split_ascii_whitespace();
        let Some(command) = words.next() else {
            continue;
        };
        let word = words.next().unwrap_or("");
        let account =
            || Account::new(word.as_bytes()).unwrap_or_else(|| stop(2, "not an account name"));
        let mut secret = || {
            lines
                .next()
                .and_then(Result::ok)
                .and_then(|l| Secret::new(l.as_bytes()))
                .unwrap_or_else(|| stop(2, "no password"))
        };
        let message = match command {
            "suspend" => ClientMessage::Request(Operation::Power {
                action: Action::Suspend,
            }),
            "hibernate" => ClientMessage::Request(Operation::Power {
                action: Action::Hibernate,
            }),
            "remote-login-off" => ClientMessage::Request(Operation::RemoteLoginOff),
            "set-password" => ClientMessage::Request(Operation::SetPassword {
                account: account(),
                new_password: secret(),
            }),
            "auto-sign-in" => ClientMessage::Request(Operation::AutoSignIn { account: account() }),
            "authenticate" => ClientMessage::Authenticate { password: secret() },
            "wait" => {
                let seconds = word.parse().unwrap_or(0);
                std::thread::sleep(Duration::from_secs(seconds));
                say(&format!("waited {seconds} s"));
                continue;
            }
            _ => stop(2, "unknown command"),
        };
        match exchange(&mut stream, &message) {
            HelperMessage::Response(response) => say(&describe(&response)),
            HelperMessage::Hello { .. } => stop(2, "a second hello reply"),
        }
    }
}
