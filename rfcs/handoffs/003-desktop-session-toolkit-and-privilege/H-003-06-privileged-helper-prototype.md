# Handoff H-003-06 — Privileged Helper prototype (VT-012)

| Field | Value |
|---|---|
| Handoff | H-003-06 |
| RFC | [RFC 003](../../accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2, 5.3, 5.4, 5.5, 5.7, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-012 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.3) |
| Issued by | Architecture role, 2026-12-23 |
| For | Implementation and testing role |
| Depends on | H-003-02: the guest with the profile (`vt015-d`) and its display manager configuration. H-003-03: the guests that suspend and hibernate (`vt013-a`, `vt013-b`) and their procedure files. H-003-05: the build host with the Rust toolchain (`vt017-b`) and the procedure files of its port build |
| Review request | `.git-exclude/review-requests/H-003-06-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Write a small daemon of two process roles in Rust, as [KOS-SEC-03](../../../docs/src/security/privilege-trust.md), sections 5 and 6, describe the Privileged Helper, and show on OpenBSD 8.0 the mechanisms on which that design depends: the identity of the peer, authentication through BSD Authentication without a terminal, the restriction of both processes, one operation of each kind, the session record of the display manager, and the change of a password without a terminal. The record is the evidence with which gate G1 decides ADR-0008 and ADR-0028.

## 2. Background

1. ADR-0008 recommends one privilege-separated daemon with a fixed catalog of operations and is Proposed. Its section 6 ends: if VT-012 shows that a daemon cannot authenticate through BSD Authentication, cannot identify its peer, or cannot determine the local session user as specified, the decision is not accepted in its present form.
2. No part of the helper exists. KOS-SEC-03 names VT-012 for each statement that rests on the behavior of the release and was not observed: sections 4.4, 4.5, 5.4, 5.5, 5.6, and 6.4.
3. VT-013 requested suspend and hibernation through a stand-in; the request through the helper was left to this task (header of ADR-0008). It also found that a suspend which the kernel refuses returns no error to the requester.
4. VT-017 found that no promise of `pledge(2)` allows `mlock(2)`, and that a program which `pledge(2)` ends leaves a core file that held typed text (record of VT-017, sections 4.13 and 4.15). Both concern a daemon that holds passwords.
5. Facts that I checked on 2026-12-23. Verify each before you rely on it.
   - `security/pizauth/distinfo` of the release ports tree records, among 249 crates, `libc` 0.2.186, `pledge` 0.4.2, `unveil` 0.3.2, `nix` 0.31.2, `syslog` 7.0.0, and `log` 0.4.29.
   - `usr.bin/passwd/local_passwd.c` reads the passwords with `readpassphrase(3)` and the flag `RPP_ECHO_OFF` alone. Whether the call then reads the standard input of a process without a terminal is what row K-4 observes.
   - The display manager configuration of VT-015 (`validation/vt-015/profile/etc/kulea/xenodm/xenodm-config`) names `GiveConsole` and `TakeConsole` of the release as the startup and reset programs of the console display, a setup program of the profile, and does not set the resource `autoLogin`.
6. The graphical dialog that asks for the password, the catalog as a whole, the limits of class A, the journal, and the formal model are not subjects of this task.

## 3. Requirements that apply

ADR-0008, section 8, items 1 to 4, and item 6 as far as the header of ADR-0008 passes it on; ADR-0028, section 8, item 2; KOS-SEC-03, sections 4.4, 4.5, 5.1 to 5.9, and 6.2; KOS-ARC-03, the rules CR-2 to CR-4 and the statement on the panic hook; KOS-SEC-04, the assumptions A2 to A4 of the helper; KOS-SEC-05, the row WF-08 of the workflow tests; NFR-SEC-006, NFR-SEC-007, NFR-SEC-012.

## 4. Scope

### 4.1 Change scope

`validation/vt-012/` (procedure files, the source of the prototype, its port directory, the record, the evidence) and the row of VT-012 in `validation/README.md`.

### 4.2 Non-change scope

Everything else: the documents, the RFCs, the files of earlier tasks, and the recorded states of their guests. The profile files of VT-015 are copied, not edited.

## 5. Required work

### Design that is fixed

1. **One program, `vt012-helperd`,** in Rust, built as a package through the module `devel/cargo` on the build host, with the network blocked, as the port of VT-017 was. Its crates are a part of the list of `security/pizauth/distinfo`; the record states each crate and why it is needed.
2. **`unsafe` code in one module only.** The calls that the crates do not offer (`getpeereid(3)`, `auth_userokay(3)`, the change of identity and of the root directory, the creation of the processes) are in one module, which stands for the platform library (CR-4). Every other module forbids `unsafe` code. The record lists each `unsafe` block with the call that it wraps.
3. **Two process roles** as KOS-SEC-03, section 5.1: the executor as root owns the socket `/var/run/kulea/helper.sock`; for each accepted connection it executes its own program file again as a request parser, which changes its root directory to `/var/empty` and its identity to `_kuleahelper`, takes the promise `stdio`, and only then reads from the client.
4. **A request grammar** that follows the eight principles of KOS-SEC-03, section 5.4, for the operations of this Handoff and no others. Its text is a file of the task. The choice of the encoding is yours; state it and why (RFC 003, section 5.3, rule 2).
5. **The operations,** one of each kind that ADR-0008, section 8, item 2, names. Each is taken from the catalog and does what its entry says, except where this list says less:

   | Kind | Operation of the catalog | In the prototype |
   |---|---|---|
   | A tool that is a compiled program | OP-05, suspend or hibernate | `zzz(8)` and `ZZZ(8)`, class A |
   | A tool that is a shell script | OP-20, turn off remote login | `rcctl disable sshd` and `rcctl stop sshd`, class B; the rule of the firewall is left out |
   | The atomic replacement of a configuration file | OP-32, turn on automatic sign-in | The setting of the display manager configuration of the profile, class C; which file is replaced is yours to state |
   | A password change | OP-14, change the password of another account | `passwd(1)` for a standard account, class B |

6. **Authentication** as KOS-SEC-03, section 5.5, items 1 to 4: a request of class B or C is answered with `authentication-required`, the client sends the password on the same connection, and the executor verifies it with `auth_userokay(3)`. The limit of failed attempts and the period of class B are implemented as far as the rows W-1 and D-3 need them.
7. **The session record** as KOS-SEC-03, section 6.2: two programs of the task, named as the startup and the reset program of the console display, write and remove `/var/run/kulea/session` and then execute the program of the release; the setup program removes the record too. The extension for video devices is left out.
8. **A client for the tests,** a program of the command line that sends one request and prints the response. No graphical program is written.
9. **Test passwords** are words that occur nowhere else in the guest, one for each account, so that a search finds each where it is exposed. They are stated in the record.
10. **Two guests for the session,** one at a time: one from `vt015-d` for the rows of the session, and one from a guest of VT-013 for row K-1. The build host is the one of VT-017.

### WP-1 Inputs

1. The list of the crates, each checked against its `distinfo` file, as in VT-017.
2. The text of the request grammar, and a note on each choice that the specification leaves open.
3. The packages that the guests need beyond those of their base states. I expect none.

### WP-2 The guests

The build host and the two session guests, each from a recorded state, with the stages and the checksums in the record. The service account `_kuleahelper` with the identifier 60100 and the service script `kulea_helperd` come from the package.

### WP-3 The rows

| Row | What is shown | Asked by |
|---|---|---|
| H-1 | The package is built on the build host with the network blocked, from the crates of the list alone; the versions; the tests of level 1 pass; a line of `unsafe` code outside the one module is refused | RFC 003 §5.3; CR-4 |
| H-2 | The package installs the service account, its group, and the service script. After `pkg_delete`, the record states what is left: the account, the group, the directory `/var/run/kulea`, files | KOS-PMG-04 (VT-012) |
| G-1 | The parser accepts each request of the grammar and refuses, with the connection closed: an unknown operation, an unknown, a missing, and a repeated field, a message of 4097 octets, and a second valid encoding of a request. For every accepted request, encoding it again gives the same octets. These are tests of level 1 | KOS-SEC-03 §5.4 |
| D-1 | The two process roles in a running system: for one open connection, the processes with their identities, their root directories, their promises, and their open descriptors; the parser ends with its connection; a fifth connection is closed | ADR-0008 §8.1; KOS-SEC-03 §5.1, §5.2 |
| D-2 | `getpeereid(3)` returns the account of the peer for: a program of the session that the display manager started, a program of a start entry, a terminal of the session, the same account signed in at the text console, the same account through `su -l` from another account, and another account. Each is served or refused as KOS-SEC-03, sections 5.3 and 6.3, state | ADR-0008 §8.1; KOS-SEC-03 §6.4 |
| D-3 | `auth_userokay(3)` from the executor, a daemon without a terminal: the password of the administrator who requests is accepted, a wrong one refused, the password of another administrator refused. An account whose class asks for another authentication style: what the call returns. What the call executes, and which promises and paths it needs | ADR-0008 §8.1; ADR-0028 §8.2; KOS-SEC-04 A2 |
| D-4 | The role is read at the time of the request: an account is removed from `wheel` between two requests on one connection, and the second is refused with `refused-not-administrator` | ADR-0028 §8.2 |
| D-5 | The parser holds `stdio` and nothing else: built with a feature for the test, it tries to open a file, to create a socket, and to create a process after it has pledged. For each: what the kernel does, what the executor and the client see, and what is left on the disk | ADR-0008 §8.1; KOS-SEC-04 A4 |
| S-1 | The sets of the executor: the promises and paths that it needs to start, to serve a request, to authenticate, and for each of the four operations. The record compares them with the initial set of KOS-SEC-03, section 5.6, and names each promise that is added and each that is not needed. Search first, then fix the sets once, then run every row once with them | ADR-0008 §8.2; NFR-SEC-006 |
| S-2 | The executor with the final sets does not open a network connection: built with a feature for the test, it tries, and the record states what the kernel does and what is left | KOS-SEC-03 §5.6, item 1 |
| S-3 | `mlock(2)` in the parser and in the executor under their sets, on the buffer of a secret: what the call returns or does | KOS-SEC-03 §5.7; record of VT-017 |
| P-1 | A panic in the parser, and one in the executor, each caused by a feature for the test, in the package as the module builds it: the hook records the event and ends the process; what the other process and the client see; whether a core file is written, where, with which mode, and whether it holds a test password | KOS-ARC-03, CR-3 |
| K-1 | OP-05 through the helper, in a guest that suspends: suspend and hibernate are requested by the client in the session, the guest sleeps and wakes, and the session is locked on resume. With a suspend that the kernel refuses: what the helper can read back, and what it answers | ADR-0008 §8.6 and header |
| K-2 | OP-20 through the helper: the service is disabled and stopped, and the state read back is in the response | ADR-0008 §8.2 |
| K-3 | OP-32 through the helper: the file is replaced by a new file in the same directory and a rename; a reader of the file sees the old or the new content and never a part; the content is read back. Then row R-2 uses the setting | ADR-0008 §8.2; KOS-SEC-03 §5.9, item 3 |
| K-4 | OP-14 through the helper: `passwd(1)` for the account, without a controlling terminal, the new password on its standard input. Does it set the password? The read-back is a check with `auth_userokay(3)`. The record states what `passwd(1)` reads, in which order, and what it writes. If it does not work, the record states the method that replaces it, and no more | ADR-0008 §8.4; KOS-SEC-03 §4.5 |
| K-5 | Not through the helper: `passwd(1)` started by a program of the session user, without a controlling terminal, with the current and the new password on its standard input. A wrong current password, and a new password that the rules of the class refuse | KOS-SEC-03 §4.4 |
| K-6 | During K-4 and K-5 and during every authentication, no test password is in an argument list or an environment of a process, in a log, or in a file other than the password database | NFR-SEC-007; KOS-SEC-03 §5.7 |
| L-1 | Every request of the rows has a record in the system log, with the operation, the account, and the result, and without a secret | ADR-0008 §6, rule 7 |
| R-1 | The session record: the environment that the startup and the reset program receive from `xenodm(1)`, the order of the programs, the content, the owner, and the mode of the record during the session, its absence at the sign-in window and after sign-out, and the program of the release executed unchanged (the devices of the console as in VT-015) | ADR-0008 §8.3; KOS-SEC-03 §6.2 |
| R-2 | The same with automatic sign-in | ADR-0008 §8.3 |
| R-3 | After an abnormal end of the session (its first process is killed; the X server is killed): is the reset program run, and is the record removed before the sign-in window appears | ADR-0008 §8.3 |
| R-4 | After an abnormal end of `xenodm(1)` itself: what is left, for how long, and what a client of the recorded account is given meanwhile; the state after the display manager starts again | ADR-0008 §8.3; KOS-SEC-03 §6.3, item 3 |
| R-5 | A connection that stays open: a program of the first account keeps its connection, the account signs out, a second account signs in. A request on the old connection is refused, and the second account is served | KOS-PMG-04 (VT-012); KOS-SEC-03 §6.2, item 6 |
| R-6 | After a restart of the guest there is no record and no socket of an earlier run before the helper starts | KOS-SEC-03 §6.2, item 5; §5.9, item 8 |
| W-1 | A restart of the helper while an authentication is in progress, and while a period of class B is active: afterwards no period is active, the pending request was not performed, and the next request of class B asks for authentication | KOS-SEC-05, WF-08 |
| X-1 | A descriptor process: the executor executes its program file again; the process changes to `_kuleahelper`, retrieves a signed file with `ftp(1)` from a server on the loopback interface of the guest, verifies it with `signify(1)` and a named key, then takes `stdio` and passes one typed message to the executor. The promises and paths before and after; a file with a wrong signature is refused. The key is made in the guest and stays there | KOS-PMG-04 (VT-012); KOS-SEC-03 §5.1, §5.6 |

### WP-4 The record

`validation/vt-012/record.md`, in the form of the earlier records: the question, the result, the environment, the artifacts, the procedure, the observations with the proposed consequences for the documents, the differences from this Handoff, the limits, and the coverage of the rows.

## 6. Required evidence

1. For each row, the output of its run as the test wrote it, under `validation/vt-012/evidence/`.
2. The traces (`ktrace`) that show a refused call, for the rows D-5, S-2, S-3, and P-1.
3. The lines of the system log for row L-1.
4. A capture of the locked session for row K-1, and of the sign-in window for row R-3.
5. For row K-6, the search and where it looked.

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row of WP-3 has one result of RFC 003, section 5.2, and each that is not "Shown" names what is missing or what was tried.
2. Another person can build the package again from the record, the committed files, and the local copy.
3. The rows ran with the final package and the final sets. A row that ran with an earlier build is run again.
4. The three questions of ADR-0008, section 6, last paragraph, are answered in the result of the record, each with its rows.
5. `sh validation/vt-032/90-check.sh` passes; the evidence of VT-032 and `sh validation/vt-044/98-evidence.sh` give the results that they gave before; the recorded states of earlier tasks are unchanged.

## 9. Prohibited shortcuts

1. Do not retrieve a crate from the registry of Rust or from any server that the Handoff of VT-017 does not name. Do not let the build reach a network.
2. Do not run a process role without its restrictions to make a row pass. A promise or a path that seems too wide is a finding; record it and go on.
3. Do not change the authentication styles, the class, or the files of BSD Authentication of the guest to make row D-3 pass.
4. Do not pass a password in an argument, in the environment, or through a file, in the prototype or in a test.
5. Do not use `doas(1)`, `su(1)`, polkit, or a set-user-ID program of your own in the place of the helper for an operation of a row.
6. Do not add an operation, a field, or a feature that no row needs (RFC 003, section 5.3, rule 3).
7. Do not build or run the prototype on the host.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. Output of the kernel or of the compiler that describes a processor is not copied.
2. No number of processors or threads of the host is written in a file. A number of parallel jobs is a fixed number, and its comment does not relate it to the host.
3. No program of the host outside rule 7 of RFC 001, section 5.1. Ask before you use one.
4. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time.
5. Every wait has an end, stated in the procedure before the run. A run that passes it is stopped and recorded; it is repeated once at most, and only for a cause of the rig. A guest that stops answering is stopped at once and reported.
6. Figures of the host stay in the work area. Lines on a pause of the guard are not copied; one neutral note stands in their place.
7. Accounts and passwords of the guest are test data and are stated in the record. No hash of a password, no key, and no checksum of a key is committed. The key of row X-1 is deleted with the guest.
8. A guest has no route to the internet or to the local network. The server of row X-1 listens on the loopback interface of the guest only.
9. **The work can be stopped within two hours** (project owner, 2026-12-16). A stopping point at least every two hours: what is done is in the work area or committed, and a short note at the top of the review request says where the work stands. The state of a series of runs is kept in the work area, not under `/tmp`, and one command starts the series again and skips the runs that have a result. No single wait is longer than two hours.
10. **A finding that looks like a vulnerability of software that the project does not maintain** is reported in the review request and nowhere else. It is not committed, and it is not described outside the working copy, which includes a query to a search service (KOS-OPS-05, section 5.6). Stop and ask before you go on with that row.

## 11. Known risks

1. **`passwd(1)` may not read a password without a terminal.** Then K-4 and K-5 are "Shown not to hold", and the record states the replacing method for K-4 without building it.
2. **`auth_userokay(3)` may need more than the initial set of the executor,** or a group, or a terminal. D-3 and S-1 state what; this is one of the three questions of ADR-0008.
3. **The programs of the display manager may not run in every case** that R-3 and R-4 create. That is a result, not a failure of the task.
4. **A guest that suspends is slow to prepare,** as VT-013 showed. Row K-1 comes last, uses the procedures of VT-013, and is one suspend and one hibernation.
5. **The module builds with `panic = 'unwind'`** (KOS-ARC-03, TC-7). Row P-1 is run with the package, not with a development build.
6. **A root process that the kernel ends may leave a core file** that holds a password. P-1 and D-5 look for it.
7. **The sets of a tool are not those of the executor:** a program that the executor executes is not restricted by its promises (KOS-SEC-03, section 5.6, item 3). S-1 states for each operation what the executor itself needs, and that the tool ran without restriction.

## 12. Questions and stop conditions

Stop and write a question when:

1. the build needs a crate, or a version of a crate, that no `distinfo` file of the release records;
2. the daemon cannot authenticate through BSD Authentication, cannot identify its peer, or cannot determine the local session user as specified, in a way that a change of the prototype does not resolve: report it at once, because ADR-0008 then names another alternative, and that is not decided in this Handoff;
3. the specification cannot be carried out as written (RFC 003, section 5.3, rule 2);
4. a row needs a change of a file of the rig, a package that the mirror does not hold, or anything of the host;
5. a guest stops answering;
6. constraint 10 of section 10 applies;
7. an instruction of this Handoff contradicts RFC 003, RFC 001, or a document. Check the fixed design against ADR-0008 and KOS-SEC-03 before the first build, and ask at once if they differ.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-003-06-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, on the branch `main`, with messages of the form `validation: VT-012 <what>`. The source of the prototype and its port directory are a commit of their own, before the first build that uses them.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. The branch `embargo/vt-017-a6` is not touched.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. The review is answered in `.git-exclude/reviewed/H-003-06-review.md`.
6. **Report in five parts,** each at the top of the review request, each small enough to be reviewed in one sitting:
   - Part 1 after WP-1: the crates, the grammar, and the choices, before any build. Go on without waiting when every crate is recorded and no stop condition applies.
   - Part 2: the rows H-1, H-2, G-1, P-1, and D-1 to D-5.
   - Part 3: the rows S-1 to S-3, K-2 to K-6, and L-1.
   - Part 4: the rows R-1 to R-6 and W-1.
   - Part 5: the rows K-1 and X-1, with the record complete.
7. Delete files by name. `git clean` is not used in the shared working tree.
