# VT-012: inputs of the prototype

Written before the first build. It states the crates, the choices that the specification leaves open, the packages of the guests, and what the check of the design against the documents found. The request grammar is [`grammar.md`](./grammar.md). The record of the task states what the runs showed and which of these choices changed.

"Source" below is the source of the release: the `src`, `xenocara`, and `ports` trees of OpenBSD 8.0.

## 1. Crates

| Crate | Version | List of the release | Why it is needed |
|---|---|---|---|
| `libc` | 0.2.186 | `security/pizauth` | The declarations of the calls of the platform library. `auth_userokay(3)` is not among them; the platform library declares it itself. |

[`10-crates.py`](./10-crates.py) compares the archive with the size and the checksum of `distinfo` and reads its manifest ([`evidence/crates.txt`](./evidence/crates.txt)). The crate has no dependency that is not optional. Its build script runs the compiler for its version number; the other programs that it can run are for other targets (CR-11 of [KOS-ARC-03](../../docs/src/architecture/languages-toolchain.md)).

One crate is enough. A crate that is needed for a few lines of logic is not added (KOS-ARC-03, section 7, item 5):

| Not taken | Instead |
|---|---|
| `pledge`, `unveil` | The platform library wraps the declarations of `libc` (KOS-ARC-03, TC-10). |
| `nix` | It would offer safe forms of a number of the calls, and it would put itself and its dependencies into a process that runs as root. |
| `zeroize` | `explicit_bzero(3)`. |
| `syslog`, `log` | `syslog(3)`, which KOS-SEC-03, section 5.8, names, and which `libc` declares. |
| A crate for serialization | The encoding is written by hand (section 2.2). |

## 2. Choices

### 2.1 Structure

A Cargo workspace of two packages. `vt012-platform` is a library of one source file: it stands for the platform library of CR-4 and holds every `unsafe` block, one call in each, with a comment on its soundness. `vt012-helperd` holds the helper (`vt012-helperd`) and the client of the tests (`vt012-client`), with the lint `unsafe_code` at the level `forbid`. The record lists each block and its call.

### 2.2 Encoding

A message is a length, a kind, and fields of tag, length, and value, in the fixed order of their tags ([`grammar.md`](./grammar.md)). The reasons:

1. Exactly one encoding follows from the fixed order and the fixed length of each type. No number is written as text, and nothing is quoted or escaped.
2. The decoder and the encoder are small enough to be read in one sitting, and need no crate.

The parser still encodes each accepted message again and compares the octets (KOS-SEC-03, section 5.4).

### 2.3 Files and account

| Path | Content |
|---|---|
| `/usr/local/sbin/vt012-helperd` | The helper, both roles. The executor starts a parser by executing this fixed path. |
| `/usr/local/bin/vt012-client` | The client of the tests |
| `/etc/rc.d/kulea_helperd` | Service script |
| `/usr/local/libexec/vt012/session-start`, `session-reset` | The two programs of the session record |
| `/usr/local/share/vt012/xenodm-config`, `Xsetup_0` | The packaged display manager configuration and the setup program of the profile |
| `/var/run/kulea/helper.sock`, `/var/run/kulea/session` | Socket and session record |

The account and the group `_kuleahelper` have the identifier 60100, the login class `daemon`, the home directory `/var/empty`, and the shell `/sbin/nologin`. The packing list marks the identifier as required, and the build host registers the account by one line in the account registry of its ports tree, both as ADR-0021, section 6, rule 7, states.

### 2.4 Processes

1. The executor becomes a daemon with `daemon(3)`. It then has no controlling terminal, and neither have the tools that it starts.
2. The parser has the connection of the client as descriptor 0 and the channel to the executor as descriptor 1, and closes descriptor 2: two descriptors (KOS-SEC-03, section 5.1, item 3).
3. Before it reads, the parser looks up its account, changes its root directory to `/var/empty`, sets groups, group, and user, and takes the promise `stdio`.

### 2.5 Requests

The order of the checks is that of WF-08: the peer is the local session user (when the connection is accepted, and again for each message), then the role for class B and C, then authentication, then the parameters, then the operation, then the read-back. A peer that is not the session user gets no parser.

| Operation | Rules on the state of the system | State read back |
|---|---|---|
| OP-05 | `hibernate` only when the swap space (`swapctl -sk`) is not smaller than the physical memory (`hw.physmem64`). The margin of the swap rule is not established (VT-005), so none is added. | Exit status of `zzz(8)` or `ZZZ(8)` |
| OP-14 | The account exists, has a user ID of 1000 or higher, and is not a member of `wheel`. The new password is UTF-8 of 8 or more characters. | A check with `auth_userokay(3)` and the new password |
| OP-20 | None | `rcctl get sshd status`, `rcctl check sshd` |
| OP-32 | The account exists and has a user ID of 1000 or higher. The present file equals the packaged file, with or without the one line of the setting; otherwise `refused-precondition`. | The line of the file |

### 2.6 The file of OP-32

`/etc/kulea/xenodm/xenodm-config`, which [KOS-ARC-08](../../docs/src/architecture/configuration.md), section 4.1, names. The setting is the line `DisplayManager._0.autoLogin:` with the account, added at the end; a present line is replaced.

### 2.7 Authentication

1. `auth_userokay(3)` with the name of the requester from the account database, no style and no type, so that the list `auth` of the login class applies. A name that contains `:` or `/` is refused, because the function splits such a name.
2. Three attempts for a pending request. The refusal after five failures in a row is not implemented: no row needs it.
3. The period of class B lasts five minutes, for the account and the time of its sign-in. It ends with a new session record, with a suspend or hibernation through OP-05, and with a restart of the helper.

### 2.8 Limits of the socket

Four connections, 30 seconds of idle time, and 120 seconds for an authentication are implemented (KOS-SEC-03, section 5.2). A connection with a pending request is not idle. Row R-5 therefore keeps a request of class B pending while the sessions change.

### 2.9 Session record

One line: the numeric user ID, the display name, and the time of the sign-in in seconds since 1970. The two programs are `ksh(1)` scripts. Each writes or removes the record and then executes `GiveConsole` or `TakeConsole` with the same environment. The setup program of the copy of the profile removes the record.

### 2.10 Log records

`syslog(3)`, facility `authpriv`, program `kulea-helperd`. One record for each request, when it ends: operation, user ID and name of the requester, class, kind of authorization (`none`, `password`, `period`), result, the logged parameter of the operation, and the number of failed attempts. Failures and refused connections have a higher priority than successes.

### 2.11 Secrets and faults

1. A secret lies in a buffer of fixed size, which `explicit_bzero(3)` overwrites when the operation ends, in both processes.
2. The executor sets the limit of the core file size to zero when it starts; the parser and the tools inherit it (KOS-SEC-03, section 5.7, item 4).
3. The panic hook records the file and the line, never the message of the panic, and ends the process.
4. The prototype does not call `mlock(2)`. Row S-3 observes the call with a feature for the test.

### 2.12 Features for the tests

One Cargo feature, `trial`, gives a second package (the flavor `trial` of the port). The account name of a request selects a case, so the grammar stays as it is: `trialopen`, `trialsocket`, `trialfork` in the parser (D-5), `trialnet` in the executor (S-2), `trialmlockp` and `trialmlockx` (S-3), `trialpanicp` and `trialpanicx` (P-1), `p` for the parser and `x` for the executor. `trialfetch` starts the descriptor process of X-1 (section 2.15).

### 2.13 Test passwords

The client reads each password from its standard input. A test file holds each password in two parts, which are joined when the test runs. A search for a whole password (K-6) then finds only what the software under test exposed. The password of the session user is changed in the session guest to such a word.

### 2.14 Not implemented

No row needs: the result `refused-busy` (the executor runs one operation at a time and answers other connections after it), `refused-limit` and the limits of class A, the lock after five failed attempts, the diagnostic text of a response, the state directory, the journal, the video devices in the two session programs, and the rule of the firewall in OP-20.

### 2.15 The descriptor process (row X-1)

In the flavor `trial` only, because no operation of the prototype needs it. The executor executes its own program file with the role `descriptor`; the executor needs no further promise or path for this. The process

1. takes the identity of `_kuleahelper`;
2. makes a directory of its own below `/tmp`, unveils `ftp(1)` and `signify(1)` with `x`, the public key with `r`, the directory with `rwc`, and `/dev/null`, and takes `stdio rpath wpath cpath proc exec`;
3. retrieves `http://127.0.0.1/vt012/descriptor.sig` with `ftp(1)` and verifies it with `signify -V -e` and the key `/etc/signify/vt012.pub`, both made in the guest;
4. removes the files, takes `stdio`, parses the verified text `release N`, and sends one record of five octets to the executor.

The process keeps the root directory, unlike a parser, because it starts programs. The executor waits for the record, at most 60 s, and serves nothing in that time; a product would not wait so.

## 3. Guests and packages

| Guest | From | For |
|---|---|---|
| `vt017-b` | the build host of VT-017, started with `snapshot` | Build |
| `vt012-s` | a copy of `vt015-d` | Rows of the session |
| `vt012-k` | a copy of a guest of VT-013 | Row K-1 |

No package beyond those of the base states is needed: `ftp(1)`, `signify(1)`, `httpd(8)`, and `ktrace(1)` are in the base system. The recorded states of the earlier tasks stay as they are.

## 4. The sets of the executor, fixed after the search of row S-1

The search ran every operation and an authentication with the initial sets and traced the executor (`ktrace`). No call was refused, and the only errors were for files that need not exist.

- **Promises:** the initial set, unchanged. Each of the nine has a call that needs it.
- **Paths:** two are narrower than in the first source: the directory of the authentication programs has `x` and not `rx`, and `/var/run/kulea` has `r` and not `rwc`, because the socket is made before `unveil(2)` and the executor only reads the session record after it.

The rows run with these sets.

## 5. Check of the design against ADR-0008 and KOS-SEC-03

No difference was found that stops the work. The following was found in the source of the release and in the documents, and is observed in the rows.

| No. | Finding | Where | Observed in |
|---|---|---|---|
| F-1 | `xenodm(1)` reads a changed configuration file again after a child of it ends (`DisplayManager.autoRescan`, `true` by default), and reads `autoLogin` at each start of a display. A change of OP-32 can therefore take effect at the next end of a session, and not only at the next start of the display manager, as KOS-ARC-08, section 4.1, states. A user who signs out would then get the session of the named account. | `app/xenodm/xenodm/dm.c`, `resource.c`; `xenodm(1)` | K-3, R-2 |
| F-2 | With `autoLogin` set, `xenodm(1)` does not run the setup program. No sign-in window is shown then, and the startup program writes the record. | `app/xenodm/greeter/greet.c` | R-2 |
| F-3 | "A user ID of 1000 or higher" (OP-14, OP-32) includes `nobody` (32767), which is not a member of `wheel` and so is a standard account in the sense of ADR-0028. The prototype follows the entry of the catalog as it is written. | KOS-SEC-03, section 4.3 | none |
| F-4 | `getpeereid(3)` is `getsockopt(2)` with `SO_PEERCRED`, which `pledge(2)` permits only with `unix`, `inet`, or `dns`. The executor needs `unix` as long as it accepts connections. | `lib/libc/net/getpeereid.c`, `sys/kern/kern_pledge.c` | S-1 |
| F-5 | `passwd(1)` ends with status 0 when its input ends and no password was changed. Only the read-back shows whether OP-14 changed the password. | `usr.bin/passwd/local_passwd.c` | K-4 |
