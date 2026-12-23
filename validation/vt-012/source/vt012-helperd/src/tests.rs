//! Tests of level 1 (row G-1).

#![allow(clippy::unwrap_used, clippy::indexing_slicing, clippy::panic)]

use crate::channel::*;
use crate::grammar::*;

fn account(name: &str) -> Account {
    Account::new(name.as_bytes()).unwrap()
}

fn secret(value: &str) -> Secret {
    Secret::new(value.as_bytes()).unwrap()
}

fn accepted() -> Vec<(&'static str, ClientMessage)> {
    vec![
        ("hello", ClientMessage::Hello { version: 1 }),
        (
            "suspend",
            ClientMessage::Request(Operation::Power {
                action: Action::Suspend,
            }),
        ),
        (
            "hibernate",
            ClientMessage::Request(Operation::Power {
                action: Action::Hibernate,
            }),
        ),
        (
            "set password",
            ClientMessage::Request(Operation::SetPassword {
                account: account("alice"),
                new_password: secret("eight characters or more"),
            }),
        ),
        (
            "remote login off",
            ClientMessage::Request(Operation::RemoteLoginOff),
        ),
        (
            "automatic sign-in",
            ClientMessage::Request(Operation::AutoSignIn {
                account: account("alice"),
            }),
        ),
        (
            "authentication",
            ClientMessage::Authenticate {
                password: secret("x"),
            },
        ),
    ]
}

/// A message of the given kind with a header and fields, as they are given.
fn message(kind: u8, header: &[u8], fields: &[(u8, &[u8])]) -> Vec<u8> {
    let mut body = vec![kind];
    body.extend_from_slice(header);
    for (tag, value) in fields {
        body.push(*tag);
        body.extend_from_slice(&(value.len() as u16).to_be_bytes());
        body.extend_from_slice(value);
    }
    let mut out = (body.len() as u16).to_be_bytes().to_vec();
    out.extend(body);
    out
}

#[track_caller]
fn refused(what: &str, bytes: &[u8]) {
    assert!(decode_client(bytes).is_none(), "accepted: {what}");
}

#[test]
fn each_message_is_accepted_and_encodes_to_the_same_octets() {
    for (name, value) in accepted() {
        let bytes = encode_client(&value);
        let read = decode_client(&bytes).unwrap_or_else(|| panic!("refused: {name}"));
        assert_eq!(encode_client(&read).as_slice(), bytes.as_slice(), "{name}");
    }
}

#[test]
fn an_unknown_operation_is_refused() {
    for operation in [0u16, 6, 13, 21, 33, 0x0500, 0xffff] {
        refused("operation", &message(2, &operation.to_be_bytes(), &[]));
    }
}

#[test]
fn an_unknown_a_missing_and_a_repeated_field_are_refused() {
    let op14 = 14u16.to_be_bytes();
    let name: &[u8] = b"alice";
    let word: &[u8] = b"password";
    refused("unknown field", &message(2, &op14, &[(2, name), (4, word), (9, word)]));
    refused("unknown field of another message", &message(2, &op14, &[(2, name), (4, word), (5, word)]));
    refused("missing field", &message(2, &op14, &[(2, name)]));
    refused("no field", &message(2, &op14, &[]));
    refused("repeated field", &message(2, &op14, &[(2, name), (2, name), (4, word)]));
    refused("repeated last field", &message(2, &op14, &[(2, name), (4, word), (4, word)]));
    refused("field where none is", &message(2, &20u16.to_be_bytes(), &[(2, name)]));
}

#[test]
fn a_second_encoding_is_refused() {
    let op14 = 14u16.to_be_bytes();
    let name: &[u8] = b"alice";
    let word: &[u8] = b"password";
    refused("fields in another order", &message(2, &op14, &[(4, word), (2, name)]));
    refused("enumeration of two octets", &message(2, &5u16.to_be_bytes(), &[(3, &[0, 1])]));
    refused("version of one octet", &message(1, &[], &[(1, &[1])]));
    refused("version of three octets", &message(1, &[], &[(1, &[0, 0, 1])]));
    let mut trailing = message(2, &20u16.to_be_bytes(), &[]);
    trailing.push(0);
    refused("octet after the message", &trailing);
    trailing[1] += 1;
    refused("octet after the last field", &trailing);
}

#[test]
fn lengths_outside_the_limits_are_refused() {
    let long = vec![b'a'; 4090];
    let whole = message(2, &14u16.to_be_bytes(), &[(2, b"a"), (4, &long)]);
    assert!(whole.len() > MAX_MESSAGE);
    refused("too long", &whole);
    let exactly = vec![b'x'; 4097 - 6];
    let bytes = message(3, &[], &[(5, &exactly)]);
    assert_eq!(bytes.len(), 4097);
    refused("message of 4097 octets", &bytes);
    refused("length zero", &[0, 0]);
    refused("nothing", &[]);
    refused("one octet", &[0]);
}

#[test]
fn values_outside_their_types_are_refused() {
    let op32 = 32u16.to_be_bytes();
    for name in [
        &b""[..], b"1a", b"_kuleahelper", b"-a", b"A", b"a b", b"a:b", b"a/b", b"a\0", &[b'a'; 32],
    ] {
        refused("account", &message(2, &op32, &[(2, name)]));
    }
    for value in [&b""[..], b"a\nb", b"a\rb", b"a\0", &[b'a'; 1024]] {
        refused("secret", &message(3, &[], &[(5, value)]));
    }
    for action in [0u8, 3, 255] {
        refused("action", &message(2, &5u16.to_be_bytes(), &[(3, &[action])]));
    }
    refused("unknown kind", &message(4, &[], &[]));
    refused("kind of the helper", &message(0x82, &[], &[(1, &[0])]));
    assert!(decode_client(&message(3, &[], &[(5, &[b'a'; 1023])])).is_some());
    assert!(decode_client(&message(2, &op32, &[(2, &[b'a'; 31])])).is_some());
}

/// Whatever a changed message is read as, it encodes to the changed octets.
#[test]
fn every_accepted_message_has_one_encoding() {
    let mut state = 0x9e37_79b9_7f4a_7c15u64;
    let mut next = move |bound: usize| {
        state ^= state << 13;
        state ^= state >> 7;
        state ^= state << 17;
        (state % bound as u64) as usize
    };
    let mut accepted_changes = 0;
    for (_, value) in accepted() {
        let original = encode_client(&value).to_vec();
        for _ in 0..40_000 {
            let mut bytes = original.clone();
            for _ in 0..1 + next(3) {
                match next(4) {
                    0 => {
                        let at = next(bytes.len());
                        bytes[at] = next(256) as u8;
                    }
                    1 => {
                        let at = next(bytes.len());
                        bytes.insert(at, next(8) as u8);
                    }
                    2 if bytes.len() > 1 => {
                        bytes.remove(next(bytes.len()));
                    }
                    _ => {
                        let length = (bytes.len() - 2) as u16;
                        bytes[..2].copy_from_slice(&length.to_be_bytes());
                    }
                }
            }
            if let Some(read) = decode_client(&bytes) {
                accepted_changes += 1;
                assert_eq!(encode_client(&read).as_slice(), bytes.as_slice());
            }
        }
    }
    assert!(accepted_changes > 0);
}

#[test]
fn records_to_the_executor() {
    for (name, value) in accepted() {
        let message = match value {
            ClientMessage::Hello { .. } => continue,
            ClientMessage::Request(operation) => ToExecutor::Request(operation),
            ClientMessage::Authenticate { password } => ToExecutor::Authenticate { password },
        };
        let record = encode_to_executor(&message);
        assert_eq!(record.len(), TO_EXECUTOR, "{name}");
        assert!(decode_to_executor(&record).is_some(), "{name}");
        let mut unused = record.to_vec();
        unused[TO_EXECUTOR - 1] = 1;
        assert!(decode_to_executor(&unused).is_none(), "{name}: unused octet");
        assert!(decode_to_executor(&record[1..]).is_none(), "{name}: short");
    }
    assert!(decode_to_executor(&encode_to_executor(&ToExecutor::Violation)).is_some());
    assert!(decode_to_executor(&[0; TO_EXECUTOR]).is_none());
}

#[test]
fn responses() {
    let mut remote = Response::of(ResultCode::Ok);
    remote.enabled = Some(false);
    remote.running = Some(false);
    let mut sign_in = Response::of(ResultCode::Ok);
    sign_in.account = Some(account("alice"));
    let mut power = Response::of(ResultCode::Ok);
    power.exit_status = Some(0);
    for (operation, response) in [
        (OP_POWER, power),
        (OP_REMOTE_LOGIN_OFF, remote),
        (OP_AUTO_SIGN_IN, sign_in),
        (OP_SET_PASSWORD, Response::invalid(TAG_NEW_PASSWORD)),
        (OP_SET_PASSWORD, Response::of(ResultCode::AuthenticationRequired)),
    ] {
        let record = encode_to_parser(&response);
        assert_eq!(decode_to_parser(&record, operation), Some(response.clone()));
        let bytes = encode_helper(&HelperMessage::Response(response.clone()));
        match decode_helper(&bytes) {
            Some(HelperMessage::Response(read)) => assert_eq!(read, response),
            _ => panic!("response not read"),
        }
    }
    for code in 0..10 {
        assert_eq!(ResultCode::from_code(code).map(ResultCode::code), Some(code));
    }
    assert!(ResultCode::from_code(10).is_none());
}
