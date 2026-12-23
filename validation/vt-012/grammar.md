# VT-012: request grammar of the prototype, protocol version 1

The grammar of the prototype for the operations OP-05, OP-14, OP-20, and OP-32 of [KOS-SEC-03](../../docs/src/security/privilege-trust.md), section 4.3, and no others. It follows the principles of section 5.4 of that document. It is a file of a validation task and not the interface of a product.

## 1. Messages

The connection is a local stream socket. Every message, in both directions, is:

```text
message = length body
length  = 2 octets, unsigned, most significant first; the number of octets of body, 1 to 4094
body    = kind content
kind    = 1 octet
```

A whole message is at most 4096 octets. A length of 0 or above 4094 is refused when the two octets have been read, before any octet of a body.

```text
content of 0x01 hello           = version
content of 0x02 request         = operation field*
content of 0x03 authentication  = password
content of 0x81 hello reply     = version
content of 0x82 response        = field*

operation = 2 octets, most significant first
field     = tag length value
tag       = 1 octet
length    = 2 octets, most significant first; the number of octets of value
```

`version` and `password` in the lines above are fields, written as every field is.

The fields of a message stand in ascending order of their tags. Each field of the table of the message appears exactly once. No other field appears, and nothing follows the last field.

## 2. Types

| Type | Octets of the value |
|---|---|
| version | Exactly 2: an unsigned integer. The only accepted value is 1. |
| enumeration | Exactly 1: one of the listed values. |
| account | 1 to 31: the first is `a` to `z`, each further one is `a` to `z`, `0` to `9`, `_`, or `-` (the syntax of the account name of OP-13). |
| secret | 1 to 1023: any octet except 0x00, 0x0A, and 0x0D. |

## 3. Messages of the client

| Message | Operation | Fields: tag, name, type |
|---|---|---|
| hello | none | 1 version (version) |
| request, OP-05 | 0x0005 | 3 action (enumeration: 1 `suspend`, 2 `hibernate`) |
| request, OP-14 | 0x000E | 2 account (account), 4 new password (secret) |
| request, OP-20 | 0x0014 | none |
| request, OP-32 | 0x0020 | 2 account (account) |
| authentication | none | 5 password (secret) |

## 4. Messages of the helper

The hello reply has the field 1 version. A response has the fields of this table.

| Tag | Name | Type | Present when |
|---|---|---|---|
| 1 | result | enumeration: 0 `ok`, 1 `authentication-required`, 2 `authentication-failed`, 3 `refused-not-administrator`, 4 `refused-invalid`, 5 `refused-precondition`, 6 `refused-limit`, 7 `refused-busy`, 8 `failed`, 9 `failed-verification` | Always |
| 2 | parameter | 1 octet: the tag of the refused field of the request | `refused-invalid` |
| 3 | exit status | 1 octet: the exit status of the tool; 255 when a signal ended it | `failed`; and `ok` of OP-05 |
| 4 | enabled | enumeration: 0 no, 1 yes | OP-20 with `ok`, `failed`, `failed-verification` |
| 5 | running | enumeration: 0 no, 1 yes | As tag 4 |
| 6 | account | account | OP-32 with `ok`, `failed`, `failed-verification`, when the file holds the setting |

## 5. The conversation

1. The client sends hello first, once. The helper answers with its hello reply. Another version closes the connection.
2. After that the client and the helper alternate: one request or authentication message, then one response. The client sends nothing before the response has arrived.
3. After the response `authentication-required` the request is pending, and the next message of the client is an authentication message. After the response `authentication-failed` the request is still pending for at most two further attempts: after the third failure the request is dropped, and the next message is a request.
4. After every other response the next message is a request.

## 6. Violations

The helper closes the connection, without a response, at the first of:

1. a length outside 1 to 4094;
2. an unknown kind, or a kind that the state of the conversation does not allow;
3. an unknown operation;
4. an unknown, a missing, or a repeated field, a field out of order, or octets after the last field;
5. a value that does not have the form of its type;
6. octets that arrive before the response to the previous message;
7. a message that is accepted by the rules above and that the parser would not encode into the same octets.

A rule that depends on the state of the system is not a rule of the grammar. The executor checks it and answers `refused-invalid`, `refused-precondition`, or `refused-not-administrator` ([`design.md`](./design.md), section 2.5).

## 7. Between the parser and the executor

The typed messages have a fixed layout: every value stands at a fixed offset, the unused octets are zero, and a record is read whole. The executor checks every value again. A record that it cannot accept is an internal error: it closes the connection (KOS-SEC-03, section 5.9, item 6).

Parser to executor, 1061 octets:

| Offset | Octets | Content |
|---|---|---|
| 0 | 1 | Kind: 2 request, 3 authentication, 4 violation |
| 1 | 2 | Operation |
| 3 | 1 | Action |
| 4 | 1 | Length of the account name |
| 5 | 31 | Account name |
| 36 | 2 | Length of the secret |
| 38 | 1023 | Secret |

Executor to parser, 38 octets:

| Offset | Octets | Content |
|---|---|---|
| 0 | 1 | Kind: 1 response |
| 1 | 1 | Result |
| 2 | 1 | Parameter |
| 3 | 1 | Exit status |
| 4 | 1 | Enabled |
| 5 | 1 | Running |
| 6 | 1 | Length of the account name |
| 7 | 31 | Account name |

The executor ends a connection by closing its end of the channel. The parser then closes the connection of the client and ends. Which fields of a response are present follows from the result and from the operation, as section 4 states.
