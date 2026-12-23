//! The cases of the tests of rows D-5, S-2, S-3, and P-1, built only with the
//! feature `trial`. The account name of a request selects a case, so that the
//! grammar is that of the prototype.

use vt012_helperd::channel::{ToExecutor, encode_to_executor};
use vt012_helperd::grammar::Operation;
use vt012_platform as platform;

use crate::report;

fn named(operation: &Operation) -> &str {
    match operation {
        Operation::SetPassword { account, .. } | Operation::AutoSignIn { account } => {
            account.as_str()
        }
        _ => "",
    }
}

fn outcome<T, E: std::fmt::Display>(what: &str, result: Result<T, E>) {
    match result {
        Ok(_) => report::warning(&format!("trial: {what}: succeeded")),
        Err(cause) => report::warning(&format!("trial: {what}: error: {cause}")),
    }
}

#[allow(clippy::panic)]
pub fn in_parser(request: &ToExecutor) {
    let ToExecutor::Request(operation) = request else {
        return;
    };
    match named(operation) {
        "trialopen" => {
            report::warning("trial: the parser opens a file");
            outcome("open", std::fs::File::open("/etc/myname"));
        }
        "trialsocket" => {
            report::warning("trial: the parser creates a socket");
            outcome("socket", std::net::UdpSocket::bind("127.0.0.1:0"));
        }
        "trialfork" => {
            report::warning("trial: the parser creates a process");
            outcome("process", std::process::Command::new("/bin/ls").spawn());
        }
        "trialmlockp" => {
            report::warning("trial: the parser locks the buffer of the secret");
            outcome("mlock", platform::lock_memory(&encode_to_executor(request)));
        }
        "trialpanicp" => panic!("trial"),
        _ => {}
    }
}

#[allow(clippy::panic)]
pub fn in_executor(operation: &Operation) {
    match named(operation) {
        "trialnet" => {
            report::warning("trial: the executor opens a network connection");
            outcome("connect", std::net::TcpStream::connect("127.0.0.1:22"));
        }
        "trialmlockx" => {
            report::warning("trial: the executor locks the buffer of the secret");
            if let Operation::SetPassword { new_password, .. } = operation {
                outcome("mlock", platform::lock_memory(new_password.value()));
            }
        }
        "trialpanicx" => panic!("trial"),
        _ => {}
    }
}
