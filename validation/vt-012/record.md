# VT-012 Privileged Helper prototype

| Item | Value |
|---|---|
| Task | VT-012 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3) |
| RFC and Handoff | [RFC 003](../../rfcs/done/003-desktop-session-toolkit-and-privilege.md), sections 5.2 to 5.5 and 5.7; [H-003-06](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-06-privileged-helper-prototype.md) |
| Date | 2026-12-23. The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. |
| Carried out by | The developer role |
| State | Complete. Every row has a result. Reviewed and accepted on 2026-12-23; the decisions are in section 11. |
| Result | 26 rows Shown, 1 Shown not to hold (L-1: a request that does not end has no record). The three questions of ADR-0008, section 6, are each answered with yes (section 2.1). Two findings ask for a decision: automatic sign-in (R-2) and an abnormal end of `xenodm(1)` (R-4). |

## 1. Question

Whether the Privileged Helper of [KOS-SEC-03](../../docs/src/security/privilege-trust.md) can be built and run on the release as specified: its two processes under `pledge(2)` and `unveil(2)`, its authentication through BSD Authentication, the identification of its peer, the determination of the local session user, and the operations of the prototype. H-003-06 turns this into the rows of its WP-3.

## 2. Result

The words of a result are those of RFC 003, section 5.2: Shown, Shown not to hold, Not observable in the rig, Not determined.

| Row | Result | In one line |
|---|---|---|
| H-1 | Shown | The package builds in the build host with the build account cut off from the network, from one crate of the list; a line of `unsafe` outside the platform library is refused |
| H-2 | Shown | The package brings the program, the client, the two session programs, the service script, and the account `_kuleahelper` (60100). Removal leaves the account, the group, and `/var/run/kulea` |
| G-1 | Shown | The requests of the grammar are accepted; 16 other messages close the connection without a response |
| P-1 | Shown | A panic is logged with role, file, and line, and ends that process. No core file |
| D-1 | Shown | Two processes with the specified identity, root directory, promises, and descriptors; the fifth connection is closed |
| D-2 | Shown | `getpeereid(3)` gives the user of each client; the session user is served, others are refused |
| D-3 | Shown | `auth_userokay(3)` works from the daemon without a terminal, for the password of the requester only |
| D-4 | Shown | The role is read at the time of each request |
| D-5 | Shown | After `pledge(2)` the parser is ended by the kernel when it opens a file, makes a socket, or forks |
| S-1 | Shown | Every step runs with the nine promises of the initial set |
| S-2 | Shown | The executor is ended when it makes a network socket |
| S-3 | Shown | `mlock(2)` ends a pledged process, parser or executor |
| K-1 | Shown | Suspend and hibernation through the helper lock the session. A suspend that the kernel refuses without an error is answered `ok` |
| K-2 | Shown | `sshd` disabled and stopped; the state is read back |
| K-3 | Shown | The configuration file is replaced in one step; a reader sees the old or the new one, whole |
| K-4 | Shown | `passwd(1)` without a controlling terminal sets the password from its standard input |
| K-5 | Shown | It works as the session user too. A password that the rules refuse is accepted on the fourth attempt |
| K-6 | Shown | No test password was found outside the password database, with the limits of section 9 |
| L-1 | Shown not to hold | A request that ends normally has a record without a secret. One during which the helper is restarted or ended has none |
| R-1 | Shown | The record exists for the time of the session only; both programs of the release run unchanged |
| R-2 | Shown | The same with automatic sign-in. A sign-out signs the named account in again, with no sign-in window |
| R-3 | Shown | The reset program runs, and the record is gone before the sign-in window |
| R-4 | Shown | Session, record, and service to the account stay until the session is signed out. `xenodm` cannot be started again while the left X server runs |
| R-5 | Shown | A request on the old connection is refused; the second account is served |
| R-6 | Shown | After a restart there is no directory, socket, or record before the helper starts |
| W-1 | Shown | After a restart no period is active and the pending request was not performed |
| X-1 | Shown | The process gives up root, parses only what `signify(1)` verified, and ends at `stdio` |

### 2.1 The three questions of ADR-0008, section 6

| Question | Answer | Rows |
|---|---|---|
| Can a daemon authenticate through BSD Authentication? | Yes, for a login class whose authentication style is the password. For another style `auth_userokay(3)` runs that program and returns false | D-3, D-4, S-1 |
| Can it identify its peer? | Yes, with `getpeereid(3)`, for which the executor keeps the promise `unix` | D-2, S-1 |
| Can it determine the local session user as specified? | Yes, from the session record: at sign-in and sign-out, with automatic sign-in, at an abnormal end of a session, and after a restart. After an abnormal end of `xenodm(1)` the account stays the session user as long as its session runs | R-1 to R-6 |

## 3. Environment

| Item | Value |
|---|---|
| Build host | `vt017-b` of VT-017, started with `snapshot` for every build, so that its recorded state is not written. The ports tree of the snapshot gets one line in `infrastructure/db/user.list` for `_kuleahelper` ([ADR-0021](../../docs/src/adr/0021-packaging-of-kulea-software.md), section 6, rule 7) |
| Session guest | `vt012-s`, a copy of `vt015-d` with the package, the test accounts, and the profile entries (`10-guest.py`). Every row starts it with `snapshot` |
| Recorded state of `vt012-s` | `vt012-s.qcow2` SHA-256 `bdc53ecee3bea96ad80f59b544b44b7d3b8624673d90eb1a9dc22bec1b8c2fa2`, `vt012-s.vars.fd` SHA-256 `6f8b09c473f8041e0ea56e739d98d5d29ddf10cd9808fc87695e37d6fae7f2af`, base `vt032-g.qcow2` |
| Suspending guest | `vt012-k`, a copy of `vt013-a` with the package (`10-guest.py`). Row K-1 starts it with `snapshot`: for suspend with the ACPI table of VT-013, for hibernation with 2048 MB of memory, and once without the table |
| Recorded state of `vt012-k` | `vt012-k.qcow2` SHA-256 `36902d6dabc9058b18ad75e1d08e55ba276f544c78aa28ef02c5e3ea52a4936b`, `vt012-k.vars.fd` SHA-256 `a8a349fc9ff9ced0904455fd15f39997817cb9cc41247637fce60396861c9342`, base `vt032-g.qcow2` |
| Compiler | `rustc` 1.98.1 and `cargo` of the release tree |
| Crates | `libc` 0.2.186, from the list of `security/pizauth/distinfo` ([`crates.txt`](./evidence/crates.txt)). No other |

## 4. Artifacts

| File | What it is |
|---|---|
| [`design.md`](./design.md) | The choices, the guests, the sets, and the check of the design |
| [`grammar.md`](./grammar.md) | The encoding of requests and responses |
| [`source/`](./source/) | The source of the prototype. `unsafe` is in the platform library only |
| [`port/`](./port/) | The port directory |
| [`10-crates.py`](./10-crates.py), [`40-port.py`](./40-port.py), [`50-build.py`](./50-build.py) | The crate, the distribution file, and the build |
| [`10-guest.py`](./10-guest.py), [`20-rows.py`](./20-rows.py), `job-*`, `t-*` | The guests and the rows |
| [`60-evidence.py`](./60-evidence.py) | Copies the evidence of the last run of each row |

## 5. Procedure

Each command runs from the project root. A command that starts a guest runs under the heat guard, `python3 -I -B validation/vt-027/guard.py LABEL -- COMMAND`, one guest at a time.

1. `10-crates.py`, then `40-port.py`: the crate is compared with the release tree; the distribution file is made.
2. `50-build.py vt017-b build` and `50-build.py vt017-b unsafe`: row H-1.
3. `10-guest.py --copy`, `20-rows.py h2`, `10-guest.py install`; for `vt012-k`, `10-guest.py --copy vt012-k` and `10-guest.py install vt012-k`.
4. `20-rows.py RUN` for each row.
5. `60-evidence.py RUN...`.

The rows D-5, P-1, S-2, S-3, and X-1 run with the flavor `trial` of the package, which adds requests that make a process panic, open a file, make a socket or a process, lock memory, or start the descriptor process. It differs in nothing else. Every other row runs with the package.

## 6. Observations

### 6.1 Build and package (H, G)

**H-1.** The build and its 9 level-1 tests pass; `portcheck` and `port-lib-depends-check` pass; a build that tries to reach a network is stopped by `pf(4)` ([`port-build.txt`](./evidence/port-build.txt)). A line of `unsafe` added to the grammar module stops the build: `usage of an unsafe block`, `-F unsafe-code` ([`port-unsafe.txt`](./evidence/port-unsafe.txt)).

**H-2.** Installed: `/usr/local/sbin/vt012-helperd`, `/usr/local/bin/vt012-client`, two programs under `/usr/local/libexec/vt012`, two files under `/usr/local/share/vt012`, `/etc/rc.d/kulea_helperd`, and the account and group `_kuleahelper` 60100. After `pkg_delete` the account, the group, and `/var/run/kulea` with the socket file are left (`h2-*`).

**G-1.** Accepted: the five requests and the authentication message. Closed without a response: 16 messages with an unknown operation, a wrong or missing or repeated field, 4097 octets, or a second encoding of a value. `syslogd(8)` writes the 16 equal records as one and "last message repeated 15 times" (`g1-*`).

### 6.2 The processes (D, P)

**D-1.** The executor runs as `root` in `/` with descriptors 0 to 2 on `/dev/null`, the listening socket, and one channel for each connection. The parser of a connection runs as `_kuleahelper`, root and working directory `/var/empty`, promise `stdio`, with two descriptors, and ends with its connection. A fifth connection is closed before the first reply (`d1-*`).

**D-2.** Served: a start entry of the session, a program started by a keyboard shortcut of the desktop, a shell in a terminal of the session, the same account at the text console `ttyC1`, and `su -l` to that account. Refused, without a parser: another administrator and `root` (`d2-*`).

**D-3.** With the default class the own password is accepted; a wrong password and the password of another administrator are refused. The library runs `/usr/libexec/auth/login_passwd`, which takes `stdio rpath tty id`, then `stdio rpath`, and reads `/etc/spwd.db`. For two further runs the requester was put into a class with the style `skey`, and then `yubikey`, in the snapshot of the run: the library runs that program, which looks for its own database, and returns false. `login_skey` takes `stdio rpath wpath flock sendfd proc tty` (`d3-*`).

**D-4.** On one connection, within the period of class B: after `usermod -S ''` removed the requester from `wheel`, the next request is `refused-not-administrator` (`d4-*`).

**D-5.** Opening a file, making a UDP socket, and spawning a program each end the parser with `SIGABRT` (`PLDG` `rpath`, `inet`, `proc`). The client sees the connection closed; the executor sees the end of the channel and goes on. The parser leaves no record of its own end. No core file, and nothing else on disk (`d5-*`).

**P-1.** A panic in the parser: one record with role, file, and line; that connection closes, others stay. A panic in the executor: one record; every connection closes and no process of the helper is left; the socket file stays, so that a client gets "Connection refused" until the service is started again. No core file (`p1-*`).

*Added at the review by the architecture role, and corrected with version 0.15.0 after the developer role read it:* "no core file" says two different things in these rows. In P-1 the panic hook ends the process with `exit` (`source/vt012-helperd/src/report.rs`). A process that ends in this way writes no core file, whatever the settings are, so P-1 shows nothing about core dumps being disabled. In D-5 (the parser) and S-2 (the executor) the kernel ended the process with a signal, and no core file was found. For these the executor had set the limit of the core file size to zero when it started (`design.md`, section 2.11, item 2), as KOS-SEC-03, section 5.7, item 4, asks, and the guest had `kern.nosuidcoredump=1`. The rows do not show which of the two prevented the file, or what such a process leaves without them.

### 6.3 The sets of the executor (S)

**S-1.** Compared with the initial set of KOS-SEC-03, section 5.6, `stdio rpath wpath cpath fattr proc exec getpw unix`: no name is added and none is left out. The search ran with the initial sets and found no refused call; two paths were then narrowed (`design.md`, section 4), and every row ran with the result. The trace is one trace of all steps (`s1-final-*`); the column "step" below is taken from the source.

| Step | Promises that the step needs | Paths |
|---|---|---|
| Start | none: the socket is made and the sets are applied before the first connection | |
| Serving a connection | `stdio`; `unix` (accept, peer identity); `rpath` (session record); `getpw`; `proc exec` (the parser) | own program `x`, `/var/run/kulea` `r`, `/dev/null` `rw` |
| Authentication | `stdio`, `getpw`, `rpath` (login class), `proc exec` | `/usr/libexec/auth` `x`, `/etc/login.conf`, `.db`, `.d` `r` |
| OP-05 | `proc exec` | `zzz`, `ZZZ`, `swapctl` `x` |
| OP-14 | `proc exec`, `getpw` | `/usr/bin/passwd` `x` |
| OP-20 | `proc exec` | `/usr/sbin/rcctl`, `/bin/ksh` `x` |
| OP-32 | `rpath wpath cpath fattr`, `getpw` | `/etc/kulea/xenodm` `rwc`, `/usr/local/share/vt012` `r` |

In S-1 hibernation was refused before `ZZZ` ran, because the swap area of that guest is smaller than its memory. K-1 runs it.

**S-2.** `socket(AF_INET)` in the final-set executor: `PLDG` `"inet"`, `SIGABRT` (`s2-*`). This binds the executor only: the programs that it executes run without its promises and paths.

**S-3.** `mlock(2)` on the buffer of a secret ends the parser, and in another connection the executor: `PLDG mlock`, `SIGABRT`. The limit of locked memory of the classes plays no part (`s3-*`).

### 6.4 The operations and the passwords (K)

**K-1.** In `vt012-k` the client of the session asked for OP-05. Suspend: the helper answered `ok`, the guest slept, the host woke it after 10 s, and the session was locked. Hibernate: the same; the guest powered off and resumed from the image. The lock is read from the screen saver after the resume, and the unlock dialog is shown after one key ([suspend](./evidence/captures/k1-suspend-sleep-k1-locked.png), [hibernate](./evidence/captures/k1-hibernate-hib-k1-locked.png)). With `apmd(8)` stopped, `zzz(8)` ends with status 1 and the helper answered `failed`. In a guest without the wake-up table, where the kernel does not suspend (VT-013, row P-1), **the helper answered `ok`**: the exit status of `zzz(8)`, which is all that it reads back, was 0. `apmd(8)` logged `system suspending` and no resume, and the session was locked (`k1-suspend-*`, `k1-hibernate-*`, `k1-refused-*`).

**K-2.** `sshd` was enabled, started, and listening on port 22. After OP-20 `rcctl get` and `rcctl check` report it off, `sshd_flags=NO` is in `/etc/rc.conf.local`, and nothing listens. A second request on the disabled service gives the same answer (`k2-*`). The rule of the firewall is not part of the prototype.

**K-3.** 20 changes, between two accounts, while a program read the file without pause: 389000 reads, no error, three different contents, each whole, and 20 changes of the inode. The executor makes `xenodm-config.new` beside the file, sets the mode, calls `fsync(2)`, and renames it. Refused without a write: an account that does not exist, an account below 1000, and a file that differs from the packaged one by another line (`k3-*`). When the setting takes effect is row R-2.

**K-4.** The executor starts `passwd std1` with no controlling terminal and writes the new password twice. `passwd(1)` writes `Changing password for std1.` and `New password:` to standard error, reads one octet at a time to the end of the line, writes `Retype new password:`, reads the second line, and writes `passwd: password updated successfully`. It reads `login.conf`, `shells`, and `spwd.db`, writes `/etc/ptmp`, and runs `pwd_mkdb(8)`, which writes the databases. `auth_userokay(3)` then accepts the new password. A password of digits only is not set; the helper answers `failed-verification`. The helper itself refuses 7 characters, an administrator, and `root` (`k4-*`).

**K-5.** A program of the session without a controlling terminal, current and new password on standard input. A wrong current password: `Permission denied`, status 1, unchanged. A new password that the rules refuse, or a repetition that differs: `Password unchanged`, **status 0**. After three refusals `passwd(1)` accepts the next line whatever it is: a password of two characters was set. This is `passwordtries` of `login.conf(5)`, 3 by default (`k5-*`).

**K-6.** Run again with an authentication that fails and succeeds, OP-14, OP-32, and K-5: a process list with environments, sampled all the time; a trace of every program that `xenodm(1)` and the helper execute, with arguments and environments; and a search of every regular file below `/` and of the swap area for each test password. Only the control word, which the test put into an environment and a file, was found (`k6-*`).

### 6.5 Records (L-1)

**L-1.** A request that the executor brought to an end has a record with the operation, the account of the requester, the class, the kind of authorization, the result, and the account or action it concerns; failed authentications have their own lines. A connection of another user is recorded as refused, without an operation, since nothing was read. No record holds a password (`l1-*`).

The executor writes this record when the request ends. **A request that does not end has none:** one that waits for its authentication when the helper is restarted (W-1: the helper that was stopped wrote `started` and nothing else, `w1-w1-log.txt`), and one during which the executor panics (P-1, the line of the panic only) or is ended by the kernel (S-2, S-3).

### 6.6 The session record (R, W)

**R-1.** At the sign-in window there is no record. During the session the record holds the user ID, the display, and the time, owner `root`, mode 0644, in a directory of mode 0755. After the sign-out there is no record at the sign-in window. The programs run in this order: `Xsetup_0`, `session-start`, `GiveConsole`, `Xsession`, `session-reset`, `TakeConsole`, `Xsetup_0`. The startup and the reset program receive `DISPLAY`, `HOME`, `LOGNAME`, `PATH`, `SHELL`, `USER`, `WINDOWPATH`, and `XAUTHORITY`. Each replaces itself with the program of the release, which gets the same environment and in addition `PWD=/`. `/dev/console` is `root` with mode 0600 before, the account with 0600 during, and `root` with 0622 after the session (`r1-*`).

**R-2.** OP-32 was carried out for the account `second` while `tester` was signed in. At the sign-out of `tester`, with the display manager running on, `second` was signed in within one second: `session-reset`, `TakeConsole`, `session-start`, `GiveConsole`, and `Xsession` ran with the environments of R-1, and the record named `second`. `Xsetup_0` did not run. After a restart of the display manager `second` was signed in again. **At the sign-out of `second` it was signed in at once again**: no sign-in window appeared, so that no other account could sign in at the display. Under automatic sign-in `/dev/console` has the mode 0622 during the session, not 0600 (`r2-*`, [`r2-window-after-second.png`](./evidence/captures/r2-window-after-second.png)).

**R-3.** The first process of the session, `xfce4-session`, was killed, and in a new session the X server. Both times `session-reset` ran and then `TakeConsole`, before `Xsetup_0` of the next sign-in window, and there was no record when the window appeared. After the X server was killed, the record was already gone when the new X server was seen (`r3-*`).

**R-4.** The main process of `xenodm` was killed during a session. The X server, the `xenodm` process of the display, and the session went on; the record stayed and `/dev/console` stayed with the account. A client of the account was served OP-05 after 10, 60, and 300 s: nothing changed by itself. `rcctl restart xenodm` returned 0, and the new `xenodm` ended at once, since the old X server held the display (`session disabled`). When the session was then signed out, `session-reset` ran and the record was removed. The X server stayed, no `xenodm` process was left, and no sign-in window appeared ([`r4-window-after-logout.png`](./evidence/captures/r4-window-after-logout.png)). A second start of `xenodm`, with no session left, ended in the same way (`r4-*`). Not tried: ending the X server by hand, or a restart of the computer, which would end it.

**R-5.** A request of class B of `tester` waited for its authentication while `tester` signed out and `second` signed in. The password that the client then sent on the old connection was not accepted: the executor closed the connection (`user 1000 is not the local session user`) and recorded the request as dropped, and `sshd` still ran. `second` was served, and a new connection of `tester` was refused (`r5-*`).

**R-6.** The guest was restarted during a session, with the service disabled. Before the restart `/var/run/kulea` held the socket and the record. After it the directory did not exist and no process of the helper ran. After the start of the service there was a socket and no record, and `tester`, not yet signed in, was refused (`r6-*`).

**W-1.** A restart while a request of class B waited for its authentication closed the connection; `sshd` still ran, and the next request of class B asked for authentication. A restart during an active period, in which two requests had turned `sshd` off, was followed by a request that asked for authentication again (`w1-*`).

### 6.7 The descriptor process (X)

**X-1.** The executor executes its own program file with the role `descriptor`. The process changes to `_kuleahelper`, unveils `ftp` and `signify` (`x`), the key (`r`), a directory of its own below `/tmp` (`rwc`), and `/dev/null` (`rw`), and takes `stdio rpath wpath cpath proc exec`; after the verification it takes `stdio` and sends five octets to the executor. A file signed with the named key was accepted (`release 42`). A file signed with another key and a signed file whose text was changed were not verified, and with no file on the server nothing was retrieved. No directory was left. `ftp` and `signify` run under their own promises and not under the paths of the process (`x1-*`). The request that starts the process here was not authorized, and the operation was not carried out.

## 7. Rows that are not Shown

**L-1, Shown not to hold.** [KOS-SEC-03](../../docs/src/security/privilege-trust.md), section 5.8, asks for one record for every request that reaches the executor, and ADR-0008, section 6, rule 7, for a record of every request. The prototype writes the record at the end of a request, so that the requests named in section 6.5 have none. What is missing is a record written before the executor waits or acts; the prototype was not changed to try it.

## 8. Differences

| Difference | Reason |
|---|---|
| D-3 put the requester into a login class with another authentication style, in the snapshot of that run | To have an account "whose class asks another style". No file of BSD Authentication is changed for the other parts of the row |
| D-2: the program "of the session started by the display manager" is one started by a keyboard shortcut of the desktop; "from another account" through `su -l` is from `root` | `su -l` from `root` asks no password |
| The build host is `vt017-b` itself with `snapshot`, not a copy | Its state is not written |
| R-6: the first run passed its wait of 600 s by a defect of its job, which wrote the signal to the host into a file, and was run again with the job corrected (H-003-06, section 10, item 5, allows a repetition for a cause of the rig) | The run had no result for the row |

## 9. Limits

- K-6: the process list is sampled; a process of very short life can be missed there, and is covered by the traces only if `xenodm(1)` or the helper is its ancestor. Memory is not searched.
- S-1: one trace for all steps.
- W-1 (added at the review by the architecture role, and corrected with version 0.15.0 after the developer role read it): the helper was restarted while a request waited for its password, which the client had been asked for and had not sent, and during an active period. Not run: a restart while a password is being checked, and a restart during an operation in execution. The row WF-08 of KOS-SEC-05 names "an authentication in progress, and one operation of each class in execution".
- K-1: a guest of the rig, not hardware. That it slept is the event of the emulator.
- R-3: the two ends tried are those of the row. The `xenodm` process of the display was not killed.
- R-4: not tried whether ending the left X server by hand lets `xenodm(1)` start again.
- The prototype does not implement the limits of class A, the lock after failed attempts, the journal, or the firewall rule of OP-20 (`design.md`, section 2.14).

## 10. Proposed consequences

| No. | For | Proposal |
|---|---|---|
| 1 | KOS-SEC-03, section 5.8 | The executor records an abnormal end of a parser. A process that the kernel kills writes nothing (D-5, S-3) |
| 2 | KOS-SEC-03, section 5.8 | If one line for each request is meant, the records need to differ, for example by a sequence number: `syslogd(8)` writes equal lines once with a count (G-1) |
| 3 | KOS-SEC-03, section 5.6 | State that the sets of the executor do not bind the programs it executes (S-2) |
| 4 | KOS-SEC-03, section 5.7 | If secrets are to be kept out of swap, the buffer is locked before `pledge(2)`; not tried (S-3) |
| 5 | KOS-SEC-03, section 4.4, and the login classes | The classes set `passwordtries=0`; without it `passwd(1)` accepts a refused password on the fourth attempt (K-5). Not tried with that value |
| 6 | KOS-SEC-03, section 4.4 | Settings does not take the exit status of `passwd(1)` for the result (K-5) |
| 7 | KOS-ARC-08, section 4.1 | OP-32 takes effect at the next end of a session, not only at the next start of the display manager (R-2) |
| 8 | KOS-ARC-04, section 4, and OP-32 | Decide whether a sign-out under automatic sign-in may sign the same account in again. It does so as specified, and then no sign-in window appears (R-2) |
| 9 | KOS-ARC-04, section 4 | Nothing that a session needs is done by `Xsetup_0` alone: it does not run under automatic sign-in (R-2) |
| 10 | KOS-SEC-03, section 5.8 | The executor writes a record when it accepts a request, before it waits for an authentication or acts, and another with the result. A record written only at the end is lost with the process (L-1) |
| 11 | KOS-SEC-03, section 6.3, item 3 | State that a start of the display manager does not end the eligibility after an abnormal end of `xenodm`: the start fails while the left X server runs, and the record stays until the session ends or the computer is restarted. Decide whether something ends the left session and server (R-4) |
| 12 | KOS-SEC-03, section 4.3, OP-05 | State that `ok` says that the request was passed on, not that the computer slept, and that a component does not tell the user otherwise (K-1) |

## 11. Decisions

Decided by the architecture role and approved by the project owner with version 0.14.0 of the project (`CHANGELOG.md`). The numbers are those of section 10. ADR-0008 and ADR-0028 stay Proposed; gate G1 decides them.

| Consequence | Decision |
|---|---|
| The rows as a whole | The headers of ADR-0008 and ADR-0028 record the results. The three conditions of ADR-0008, section 6, are met, and alternative B is not evaluated again. KOS-PMG-03: RSK-11. |
| 1, 2, 10 (the log records) | KOS-SEC-03, section 5.8: a record when a request is accepted and another with its result; a sequence number in each record; a record of the abnormal end of a parser. L-1 stays Shown not to hold for the prototype, which is not changed. |
| 3 (the sets do not bind the tools) | No change: KOS-SEC-03, section 5.6, item 3, states it. Item 2 of that section records that the initial set is sufficient for the four operations. |
| 4 (secrets and swap) | KOS-SEC-03, section 5.7: stated as it is. Whether a buffer is locked before `pledge(2)` is an open question for gate G1. |
| 5 (`passwordtries`) | KOS-SEC-03, section 2.2, and the header of ADR-0028: the class has to set it. The behavior is the documented one of the release. The value 0 was not tried and is set with the class at gate G1. |
| 6 (the exit status of `passwd(1)`) | KOS-SEC-03, sections 4.4 and 4.5: the result is a verification afterwards, not the exit status. |
| 7 (when OP-32 takes effect) | KOS-ARC-08, section 4.1: corrected. |
| 8, 9 (a sign-out under automatic sign-in; the setup program) | KOS-ARC-04, section 10: a limitation. KOS-SEC-03, section 6.2. Whether the product offers automatic sign-in in this form, and whether the profile turns off the rereading of the configuration, are open questions for gate G1. |
| 11 (an abnormal end of the display manager) | KOS-SEC-03, section 6.3, item 3: corrected. KOS-ARC-04, section 10: a limitation. What ends the remaining server is an open question for gate G1. |
| 12 (`ok` of a suspend) | KOS-SEC-03, section 5.9, item 4: taken as proposed. |
| `design.md`, F-3 (`nobody` as a target of OP-14 and OP-32) | No change yet. The entries of the catalog are made exact when the catalog is specified for the implementation. |
| The encoding of the requests | KOS-SEC-03, section 5.4: the encoding of the prototype is named as an input and not as the encoding of the helper. |
| A class with another authentication style | KOS-SEC-03, section 5.5: stated. Consequence 5 of ADR-0008, section 7, already says that such an account uses `doas(1)`. |
