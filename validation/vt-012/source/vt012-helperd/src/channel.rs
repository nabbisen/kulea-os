//! The records of fixed layout between a parser and the executor (grammar.md,
//! section 7). A decoder returns `None` for a record that it cannot accept.

use crate::grammar::{
    Account, Action, OP_AUTO_SIGN_IN, OP_POWER, OP_REMOTE_LOGIN_OFF, OP_SET_PASSWORD, Operation,
    Response, ResultCode, Secret, Wiped,
};

pub const TO_EXECUTOR: usize = 1061;
pub const TO_PARSER: usize = 38;

const KIND_REQUEST: u8 = 2;
const KIND_AUTHENTICATION: u8 = 3;
const KIND_VIOLATION: u8 = 4;
const KIND_RESPONSE: u8 = 1;

pub enum ToExecutor {
    Request(Operation),
    Authenticate { password: Secret },
    Violation,
}

/// Kind, operation, action, account (length and 31 octets), secret (length and
/// 1023 octets).
fn layout(kind: u8, operation: u16, action: u8, account: &[u8], secret: &[u8]) -> Wiped {
    let mut record = Wiped::with_capacity(TO_EXECUTOR);
    record.push(kind);
    record.extend_from_slice(&operation.to_be_bytes());
    record.push(action);
    record.push(account.len() as u8);
    record.extend_from_slice(account);
    record.resize(36, 0);
    record.extend_from_slice(&(secret.len() as u16).to_be_bytes());
    record.extend_from_slice(secret);
    record.resize(TO_EXECUTOR, 0);
    record
}

pub fn encode_to_executor(message: &ToExecutor) -> Wiped {
    match message {
        ToExecutor::Request(operation) => {
            let code = operation.code();
            match operation {
                Operation::Power { action } => {
                    layout(KIND_REQUEST, code, action.code(), &[], &[])
                }
                Operation::SetPassword {
                    account,
                    new_password,
                } => layout(
                    KIND_REQUEST,
                    code,
                    0,
                    account.as_str().as_bytes(),
                    new_password.value(),
                ),
                Operation::RemoteLoginOff => layout(KIND_REQUEST, code, 0, &[], &[]),
                Operation::AutoSignIn { account } => {
                    layout(KIND_REQUEST, code, 0, account.as_str().as_bytes(), &[])
                }
            }
        }
        ToExecutor::Authenticate { password } => {
            layout(KIND_AUTHENTICATION, 0, 0, &[], password.value())
        }
        ToExecutor::Violation => layout(KIND_VIOLATION, 0, 0, &[], &[]),
    }
}

/// Reads a record. A record is accepted only when it equals the record that
/// would be written for what was read, so unused octets are zero.
pub fn decode_to_executor(record: &[u8]) -> Option<ToExecutor> {
    if record.len() != TO_EXECUTOR {
        return None;
    }
    let kind = *record.first()?;
    let operation = u16::from_be_bytes(<[u8; 2]>::try_from(record.get(1..3)?).ok()?);
    let action = *record.get(3)?;
    let length = usize::from(*record.get(4)?);
    let account = record.get(5..36)?.get(..length)?;
    let length = usize::from(u16::from_be_bytes(
        <[u8; 2]>::try_from(record.get(36..38)?).ok()?,
    ));
    let secret = record.get(38..)?.get(..length)?;
    let message = match (kind, operation) {
        (KIND_REQUEST, OP_POWER) => ToExecutor::Request(Operation::Power {
            action: Action::from_code(action)?,
        }),
        (KIND_REQUEST, OP_SET_PASSWORD) => ToExecutor::Request(Operation::SetPassword {
            account: Account::new(account)?,
            new_password: Secret::new(secret)?,
        }),
        (KIND_REQUEST, OP_REMOTE_LOGIN_OFF) => ToExecutor::Request(Operation::RemoteLoginOff),
        (KIND_REQUEST, OP_AUTO_SIGN_IN) => ToExecutor::Request(Operation::AutoSignIn {
            account: Account::new(account)?,
        }),
        (KIND_AUTHENTICATION, 0) => ToExecutor::Authenticate {
            password: Secret::new(secret)?,
        },
        (KIND_VIOLATION, 0) => ToExecutor::Violation,
        _ => return None,
    };
    if encode_to_executor(&message).as_slice() != record {
        return None;
    }
    Some(message)
}

pub fn encode_to_parser(response: &Response) -> [u8; TO_PARSER] {
    let mut record = [0u8; TO_PARSER];
    let account = response.account.as_ref().map_or("", Account::as_str);
    let head = [
        KIND_RESPONSE,
        response.result.code(),
        response.parameter.unwrap_or(0),
        response.exit_status.unwrap_or(0),
        u8::from(response.enabled.unwrap_or(false)),
        u8::from(response.running.unwrap_or(false)),
        account.len() as u8,
    ];
    for (to, from) in record.iter_mut().zip(head.iter().chain(account.as_bytes())) {
        *to = *from;
    }
    record
}

/// The response of the grammar for a record. Which fields are present follows
/// from the result and from the operation of the request.
pub fn decode_to_parser(record: &[u8; TO_PARSER], operation: u16) -> Option<Response> {
    let [kind, result, parameter, exit_status, enabled, running, length, account @ ..] = record;
    if *kind != KIND_RESPONSE {
        return None;
    }
    let mut response = Response::of(ResultCode::from_code(*result)?);
    let performed = matches!(
        response.result,
        ResultCode::Ok | ResultCode::Failed | ResultCode::FailedVerification
    );
    if response.result == ResultCode::RefusedInvalid {
        response.parameter = Some(*parameter);
    }
    if response.result == ResultCode::Failed
        || (response.result == ResultCode::Ok && operation == OP_POWER)
    {
        response.exit_status = Some(*exit_status);
    }
    if performed && operation == OP_REMOTE_LOGIN_OFF {
        response.enabled = Some(*enabled != 0);
        response.running = Some(*running != 0);
    }
    if performed && operation == OP_AUTO_SIGN_IN && *length != 0 {
        response.account = Some(Account::new(account.get(..usize::from(*length))?)?);
    }
    Some(response)
}
