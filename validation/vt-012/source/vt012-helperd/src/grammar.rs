//! The messages between a client and the helper (grammar.md, sections 1 to 6).
//! A decoder returns `None` for every violation.

use std::ops::{Deref, DerefMut};

use vt012_platform as platform;

pub const MAX_MESSAGE: usize = 4096;
pub const MAX_BODY: usize = MAX_MESSAGE - 2;
pub const VERSION: u16 = 1;
pub const MAX_SECRET: usize = 1023;
pub const MAX_ACCOUNT: usize = 31;

const HELLO: u8 = 0x01;
const REQUEST: u8 = 0x02;
const AUTHENTICATION: u8 = 0x03;
const HELLO_REPLY: u8 = 0x81;
const RESPONSE: u8 = 0x82;

const TAG_VERSION: u8 = 1;
pub const TAG_ACCOUNT: u8 = 2;
pub const TAG_ACTION: u8 = 3;
pub const TAG_NEW_PASSWORD: u8 = 4;
const TAG_PASSWORD: u8 = 5;

const TAG_RESULT: u8 = 1;
const TAG_PARAMETER: u8 = 2;
const TAG_EXIT_STATUS: u8 = 3;
const TAG_ENABLED: u8 = 4;
const TAG_RUNNING: u8 = 5;
const TAG_STATE_ACCOUNT: u8 = 6;

/// A buffer that is overwritten when it is dropped. It does not grow past the
/// capacity with which it was made.
pub struct Wiped(Vec<u8>);

impl Wiped {
    pub fn with_capacity(capacity: usize) -> Self {
        Wiped(Vec::with_capacity(capacity))
    }

    pub fn zeroed(length: usize) -> Self {
        Wiped(vec![0; length])
    }
}

impl Deref for Wiped {
    type Target = Vec<u8>;

    fn deref(&self) -> &Vec<u8> {
        &self.0
    }
}

impl DerefMut for Wiped {
    fn deref_mut(&mut self) -> &mut Vec<u8> {
        &mut self.0
    }
}

impl Drop for Wiped {
    fn drop(&mut self) {
        let capacity = self.0.capacity();
        self.0.resize(capacity, 0);
        platform::wipe(&mut self.0);
    }
}

/// A password: 1 to 1023 octets without NUL, line feed, and carriage return.
pub struct Secret(Wiped);

impl Secret {
    pub fn new(value: &[u8]) -> Option<Secret> {
        if value.is_empty() || value.len() > MAX_SECRET {
            return None;
        }
        if value.iter().any(|b| matches!(b, 0 | b'\n' | b'\r')) {
            return None;
        }
        let mut buffer = Wiped::with_capacity(value.len());
        buffer.extend_from_slice(value);
        Some(Secret(buffer))
    }

    pub fn value(&self) -> &[u8] {
        &self.0
    }

    /// A copy with a final NUL, for a call of the C library.
    pub fn terminated(&self) -> Wiped {
        let mut copy = Wiped::with_capacity(self.0.len() + 1);
        copy.extend_from_slice(&self.0);
        copy.push(0);
        copy
    }
}

/// An account name: `[a-z][a-z0-9_-]{0,30}`.
#[derive(Clone, PartialEq, Eq, Debug)]
pub struct Account(String);

impl Account {
    pub fn new(value: &[u8]) -> Option<Account> {
        let (first, rest) = value.split_first()?;
        if value.len() > MAX_ACCOUNT || !first.is_ascii_lowercase() {
            return None;
        }
        let allowed =
            |b: &u8| b.is_ascii_lowercase() || b.is_ascii_digit() || *b == b'_' || *b == b'-';
        if !rest.iter().all(allowed) {
            return None;
        }
        String::from_utf8(value.to_vec()).ok().map(Account)
    }

    pub fn as_str(&self) -> &str {
        &self.0
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Action {
    Suspend,
    Hibernate,
}

impl Action {
    pub fn code(self) -> u8 {
        match self {
            Action::Suspend => 1,
            Action::Hibernate => 2,
        }
    }

    pub fn from_code(code: u8) -> Option<Action> {
        match code {
            1 => Some(Action::Suspend),
            2 => Some(Action::Hibernate),
            _ => None,
        }
    }

    pub fn name(self) -> &'static str {
        match self {
            Action::Suspend => "suspend",
            Action::Hibernate => "hibernate",
        }
    }
}

pub const OP_POWER: u16 = 5;
pub const OP_SET_PASSWORD: u16 = 14;
pub const OP_REMOTE_LOGIN_OFF: u16 = 20;
pub const OP_AUTO_SIGN_IN: u16 = 32;

/// An operation of the catalog (KOS-SEC-03, section 4.3) with its parameters.
pub enum Operation {
    Power { action: Action },
    SetPassword { account: Account, new_password: Secret },
    RemoteLoginOff,
    AutoSignIn { account: Account },
}

impl Operation {
    pub fn code(&self) -> u16 {
        match self {
            Operation::Power { .. } => OP_POWER,
            Operation::SetPassword { .. } => OP_SET_PASSWORD,
            Operation::RemoteLoginOff => OP_REMOTE_LOGIN_OFF,
            Operation::AutoSignIn { .. } => OP_AUTO_SIGN_IN,
        }
    }
}

pub enum ClientMessage {
    Hello { version: u16 },
    Request(Operation),
    Authenticate { password: Secret },
}

/// The fields of the content of a message, with their tags in ascending order.
fn fields(mut rest: &[u8]) -> Option<Vec<(u8, &[u8])>> {
    let mut list: Vec<(u8, &[u8])> = Vec::new();
    while !rest.is_empty() {
        let (&tag, after) = rest.split_first()?;
        let (length, after) = after.split_first_chunk::<2>()?;
        let (value, after) = after.split_at_checked(usize::from(u16::from_be_bytes(*length)))?;
        if list.last().is_some_and(|(last, _)| *last >= tag) {
            return None;
        }
        list.push((tag, value));
        rest = after;
    }
    Some(list)
}

/// The kind and the content of a whole message.
fn open(message: &[u8]) -> Option<(u8, &[u8])> {
    let (length, body) = message.split_first_chunk::<2>()?;
    let length = usize::from(u16::from_be_bytes(*length));
    if length == 0 || length > MAX_BODY || length != body.len() {
        return None;
    }
    body.split_first().map(|(&kind, content)| (kind, content))
}

/// Writes a message. Every value that the types of this file can hold fits.
fn write(kind: u8, header: &[u8], list: &[(u8, &[u8])]) -> Wiped {
    let mut message = Wiped::with_capacity(MAX_MESSAGE);
    message.extend_from_slice(&[0, 0, kind]);
    message.extend_from_slice(header);
    for (tag, value) in list {
        message.push(*tag);
        message.extend_from_slice(&(value.len() as u16).to_be_bytes());
        message.extend_from_slice(value);
    }
    let length = (message.len() - 2) as u16;
    for (to, from) in message.iter_mut().zip(length.to_be_bytes()) {
        *to = from;
    }
    message
}

pub fn decode_client(message: &[u8]) -> Option<ClientMessage> {
    let (kind, content) = open(message)?;
    match kind {
        HELLO => match fields(content)?.as_slice() {
            [(TAG_VERSION, value)] => {
                let version = u16::from_be_bytes(<[u8; 2]>::try_from(*value).ok()?);
                Some(ClientMessage::Hello { version })
            }
            _ => None,
        },
        REQUEST => {
            let (operation, rest) = content.split_first_chunk::<2>()?;
            let operation = match (u16::from_be_bytes(*operation), fields(rest)?.as_slice()) {
                (OP_POWER, [(TAG_ACTION, [action])]) => Operation::Power {
                    action: Action::from_code(*action)?,
                },
                (OP_SET_PASSWORD, [(TAG_ACCOUNT, account), (TAG_NEW_PASSWORD, password)]) => {
                    Operation::SetPassword {
                        account: Account::new(account)?,
                        new_password: Secret::new(password)?,
                    }
                }
                (OP_REMOTE_LOGIN_OFF, []) => Operation::RemoteLoginOff,
                (OP_AUTO_SIGN_IN, [(TAG_ACCOUNT, account)]) => Operation::AutoSignIn {
                    account: Account::new(account)?,
                },
                _ => return None,
            };
            Some(ClientMessage::Request(operation))
        }
        AUTHENTICATION => match fields(content)?.as_slice() {
            [(TAG_PASSWORD, password)] => Some(ClientMessage::Authenticate {
                password: Secret::new(password)?,
            }),
            _ => None,
        },
        _ => None,
    }
}

pub fn encode_client(message: &ClientMessage) -> Wiped {
    match message {
        ClientMessage::Hello { version } => {
            write(HELLO, &[], &[(TAG_VERSION, &version.to_be_bytes())])
        }
        ClientMessage::Request(operation) => {
            let header = operation.code().to_be_bytes();
            match operation {
                Operation::Power { action } => {
                    write(REQUEST, &header, &[(TAG_ACTION, &[action.code()])])
                }
                Operation::SetPassword {
                    account,
                    new_password,
                } => write(
                    REQUEST,
                    &header,
                    &[
                        (TAG_ACCOUNT, account.as_str().as_bytes()),
                        (TAG_NEW_PASSWORD, new_password.value()),
                    ],
                ),
                Operation::RemoteLoginOff => write(REQUEST, &header, &[]),
                Operation::AutoSignIn { account } => write(
                    REQUEST,
                    &header,
                    &[(TAG_ACCOUNT, account.as_str().as_bytes())],
                ),
            }
        }
        ClientMessage::Authenticate { password } => {
            write(AUTHENTICATION, &[], &[(TAG_PASSWORD, password.value())])
        }
    }
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum ResultCode {
    Ok,
    AuthenticationRequired,
    AuthenticationFailed,
    RefusedNotAdministrator,
    RefusedInvalid,
    RefusedPrecondition,
    RefusedLimit,
    RefusedBusy,
    Failed,
    FailedVerification,
}

const RESULTS: [(ResultCode, &str); 10] = [
    (ResultCode::Ok, "ok"),
    (ResultCode::AuthenticationRequired, "authentication-required"),
    (ResultCode::AuthenticationFailed, "authentication-failed"),
    (ResultCode::RefusedNotAdministrator, "refused-not-administrator"),
    (ResultCode::RefusedInvalid, "refused-invalid"),
    (ResultCode::RefusedPrecondition, "refused-precondition"),
    (ResultCode::RefusedLimit, "refused-limit"),
    (ResultCode::RefusedBusy, "refused-busy"),
    (ResultCode::Failed, "failed"),
    (ResultCode::FailedVerification, "failed-verification"),
];

impl ResultCode {
    pub fn code(self) -> u8 {
        RESULTS.iter().zip(0..).find(|((r, _), _)| *r == self).map_or(u8::MAX, |(_, n)| n)
    }

    pub fn from_code(code: u8) -> Option<ResultCode> {
        RESULTS.get(usize::from(code)).map(|(r, _)| *r)
    }

    pub fn name(self) -> &'static str {
        RESULTS.iter().find(|(r, _)| *r == self).map_or("", |(_, n)| *n)
    }
}

#[derive(Clone, PartialEq, Eq, Debug)]
pub struct Response {
    pub result: ResultCode,
    pub parameter: Option<u8>,
    pub exit_status: Option<u8>,
    pub enabled: Option<bool>,
    pub running: Option<bool>,
    pub account: Option<Account>,
}

impl Response {
    pub fn of(result: ResultCode) -> Response {
        Response {
            result,
            parameter: None,
            exit_status: None,
            enabled: None,
            running: None,
            account: None,
        }
    }

    pub fn invalid(parameter: u8) -> Response {
        Response {
            parameter: Some(parameter),
            ..Response::of(ResultCode::RefusedInvalid)
        }
    }
}

pub enum HelperMessage {
    Hello { version: u16 },
    Response(Response),
}

pub fn encode_helper(message: &HelperMessage) -> Wiped {
    match message {
        HelperMessage::Hello { version } => {
            write(HELLO_REPLY, &[], &[(TAG_VERSION, &version.to_be_bytes())])
        }
        HelperMessage::Response(r) => {
            let result = [r.result.code()];
            let parameter = r.parameter.map(|v| [v]);
            let exit_status = r.exit_status.map(|v| [v]);
            let enabled = r.enabled.map(|v| [u8::from(v)]);
            let running = r.running.map(|v| [u8::from(v)]);
            let mut list: Vec<(u8, &[u8])> = vec![(TAG_RESULT, &result)];
            if let Some(v) = &parameter {
                list.push((TAG_PARAMETER, v));
            }
            if let Some(v) = &exit_status {
                list.push((TAG_EXIT_STATUS, v));
            }
            if let Some(v) = &enabled {
                list.push((TAG_ENABLED, v));
            }
            if let Some(v) = &running {
                list.push((TAG_RUNNING, v));
            }
            if let Some(account) = &r.account {
                list.push((TAG_STATE_ACCOUNT, account.as_str().as_bytes()));
            }
            write(RESPONSE, &[], &list)
        }
    }
}

/// For the client of the tests.
pub fn decode_helper(message: &[u8]) -> Option<HelperMessage> {
    let (kind, content) = open(message)?;
    let list = fields(content)?;
    match (kind, list.as_slice()) {
        (HELLO_REPLY, [(TAG_VERSION, value)]) => {
            let version = u16::from_be_bytes(<[u8; 2]>::try_from(*value).ok()?);
            Some(HelperMessage::Hello { version })
        }
        (RESPONSE, [(TAG_RESULT, [result]), rest @ ..]) => {
            let mut response = Response::of(ResultCode::from_code(*result)?);
            for (tag, value) in rest {
                match (*tag, *value) {
                    (TAG_PARAMETER, [v]) => response.parameter = Some(*v),
                    (TAG_EXIT_STATUS, [v]) => response.exit_status = Some(*v),
                    (TAG_ENABLED, [v @ (0 | 1)]) => response.enabled = Some(*v == 1),
                    (TAG_RUNNING, [v @ (0 | 1)]) => response.running = Some(*v == 1),
                    (TAG_STATE_ACCOUNT, v) => response.account = Some(Account::new(v)?),
                    _ => return None,
                }
            }
            Some(HelperMessage::Response(response))
        }
        _ => None,
    }
}
