# Handoff H-005-05 — The release upgrade rehearsal (VT-008)

| Field | Value |
|---|---|
| Handoff | H-005-05 |
| RFC | [RFC 005](../../accepted/005-updates-upgrade-repository-offline-packages.md), sections 4.3, 5.1 to 5.8, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-008 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.2) |
| Issued by | Architecture role, 2026-12-29 |
| For | Implementation and testing role |
| Depends on | H-005-01: the conditions of a run, the measurement of "changes nothing", and the invocations of `pkg_add -u` and `syspatch(8)` (record of VT-007). H-005-03: the test ports and how a signer is read (record of VT-009). H-005-04: what the exit status of `pkg_add(1)` does not tell (record of VT-010) |
| Review request | `.git-exclude/review-requests/H-005-05-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Upgrade an installed system of OpenBSD 7.9 that carries the deviations of the project to OpenBSD 8.0 with the unmodified `sysupgrade(8)`, without and with disk encryption, and complete it with a script that follows the steps U6 to U9 of [KOS-ARC-06](../../../docs/src/architecture/packages-updates.md), section 5.3. The record is the evidence for the release upgrade workflow (KOS-ARC-06, section 5), for entry DEV-09 of the deviation register ([ADR-0017](../../../docs/src/adr/0017-configuration-management.md)), for NFR-CMP-003, and for the first estimate of the intervals of [ADR-0002](../../../docs/src/adr/0002-baseline-and-release-alignment.md).

It is the last Handoff of RFC 005 and the largest. It is divided into six parts (section 13).

## 2. Background

1. **What the rehearsal is.** No release of kulea OS exists for OpenBSD 7.9. A system of OpenBSD 7.9 with the profile of VT-015, the deviations, and test packages stands in its place (RFC 005, sections 5.3 and 5.4). The rehearsal shows the mechanism of the upgrade and what the tools of OpenBSD do in it. Where an entry of the register or a step cannot be carried out on OpenBSD 7.9 as it is written for 8.0, the record states what was done in its place.
2. **The specification** is KOS-ARC-06, section 5: the steps U1 to U9 (5.3), the completion at the first start (5.4), the configuration merge (5.5), and interruption (5.6). The Privileged Helper and the Update Manager do not exist. A job of the rig stands for the helper in the steps U1 to U3. The release descriptor does not exist; the target is given to the job.
3. **Two prototypes** are written from the specification, only as far as the rows need (RFC 005, section 5.3; RFC 003, section 5.3): a script that applies the deviations, and the completion script. Where the specification leaves open what a script needs, that is a finding and a proposed consequence, and the script states the choice that it makes.
4. Facts that I checked on 2026-12-29 in the sources of OpenBSD 8.0 of the local copy. **The tools that run before the restart are those of 7.9: read them in the guest before you rely on any of this.**
   - The list of the `base` set of 8.0 names the four public keys `openbsd-79-*.pub` in `/etc/signify`. This is the question of RFC 005, section 5.5, item 2; it is answered in the guest (row K-1), not from this line.
   - `sysupgrade(8)` computes the next release, takes the mirror from `/etc/installurl`, refuses at 90 % of `/usr` without `-f`, verifies `SHA256.sig` with the key that the file names, keeps in `/home/_sysupgrade` the files that match the list, and retrieves the others. Without `-R` it falls back to the directory of the installed release when the list of the next release cannot be retrieved.
   - When the key is not in `/etc/signify`, the tool retrieves a bundle of keys from one fixed host. The rig does not serve that host.
   - The tool writes `/auto_upgrade.conf` with the answer that the directory holds no `SHA256.sig` and that the installation continues without verification. The upgrade environment therefore does not verify the sets again.
   - Without `-k` it writes `/etc/rc.firsttime` with the removal of the sets. It calls `fw_update(8)` for the fixed firmware host and ignores its result. It installs `bsd.rd` as `/bsd.upgrade` with mode 700.
   - The installation script schedules `sysmerge -b` in `/etc/rc.sysmerge` and adds `fw_update` to `/etc/rc.firsttime`. `/etc/rc` runs `rc.sysmerge` before the network daemons, and `rc.firsttime` after them and before the package scripts and `xenodm(1)`.
5. **The local copy holds OpenBSD 8.0 only.** Everything of 7.9 is new (RFC 005, section 4.3, item 4).
6. **No guest of the rig has an encrypted disk yet.** How the installation makes one without manual input, and how the passphrase reaches the boot loader, are yours to establish (section 11, risk 2).
7. The private test keys of VT-009 are deleted. This task generates its own (design item 4).
8. Not a subject of this Handoff: the state after a loss of power in the upgrade environment (step U4) and the recovery with an installation kernel, which are VT-006; the passphrase operations and hibernation with encryption, which are VT-005; the template of the partitions, which is VT-004; a Tier 1 machine.

## 3. Requirements that apply

KOS-PMG-04, exit evidence of VT-008; NFR-CMP-003; FR-UPD-008 to FR-UPD-015; KOS-ARC-06, sections 5.2 to 5.6; [KOS-ARC-02](../../../docs/src/architecture/openbsd-integration.md), section 5 (step 8) and sections 6.2 and 6.3; [KOS-ARC-08](../../../docs/src/architecture/configuration.md), section 6.6; ADR-0002, section 8, item 2; [ADR-0013](../../../docs/src/adr/0013-storage-layout-and-disk-encryption.md), section 8, item 7; ADR-0017, section 6, item 6; [KOS-SEC-04](../../../docs/src/security/formal-methods.md), section 6.7 (invariant I11); [KOS-SEC-06](../../../docs/src/security/supply-chain.md), section 3.

## 4. Scope

### 4.1 Change scope

`validation/vt-008/` (procedure files, the two prototypes, the test ports, the record, the evidence) and a row for VT-008 in `validation/README.md`.

### 4.2 Non-change scope

Everything else. The files of the rig and of the earlier tasks are imported and not changed. The recorded states of the earlier guests are copied and not changed. No document under `docs/` is changed. If a row needs a change of a file of the rig, stop (section 12).

## 5. Required work

### Design that is fixed

1. **The inputs of OpenBSD 7.9** are retrieved under RFC 001, section 5.2, into the local copy beside 8.0, and verified in a guest of OpenBSD 8.0 with the public keys of 7.9 that row K-1 finds. Nothing of 7.9 is used before it is verified. What is retrieved: of the release directory for amd64 the file sets, the kernels, the signed list, and what the installation of the rig needs; the base patches; the ports tree if design item 4 needs it; and the packages of design item 3 with what they need.
2. **Two guests of OpenBSD 7.9**, installed as the rig installs a guest, with the disk size and the automatic layout of the earlier guests: `vt008-p` without disk encryption and `vt008-e` with it. The passphrase is test data and is stated in the record. A guest of 7.9 is isolated like every guest.
3. **The system that is upgraded** has, in this order: every base patch of 7.9; the packages of the profile as the record of VT-015 lists them, under the names that 7.9 has; the test packages of the series 79; the deviations. No application of ADR-0030 is installed. The record states every difference in names and versions from the profile of VT-015.
4. **Test packages and keys.** The key pairs `kuleatest-79-pkg`, `kuleatest-80-pkg`, and `kuleatest-81-pkg` are generated in a build guest of this task, a copy of `vt032-build`. The test ports are those of VT-009, copied into `validation/vt-008/`, in two versions:

   | Series | Signed with | Content |
   |---|---|---|
   | 79 | `kuleatest-79-pkg` | The test daemon, and a configuration package that delivers the public keys of 79 and 80, the apply script, and the completion script |
   | 80 | `kuleatest-80-pkg` | The same in a higher version, with the public keys of 80 and 81, and with one default of the project changed: the test ruleset of `/etc/pf.conf` |

   State where the packages of the series 79 are built, and show that they install on 7.9. The packages of VT-009 are not used on these guests, since their key is another one of the same name. The repository of each series is a directory of the service of the rig.
5. **The apply script** has the modes `install`, `update`, and `check` with the six rules and the record of delivered defaults of KOS-ARC-08, section 6.3, for the entries DEV-01 to DEV-09. It has test content where the content of the product does not exist: a ruleset that is not the shipped one for DEV-01, the test keys for DEV-05, and hook scripts that only write a line for DEV-06 and DEV-07. The service rules of rule 3 are left out; the record says so.
6. **The completion script** is a shell script that uses programs of the base system only. It carries out the steps U6 to U9 as KOS-ARC-06, section 5.4, writes them, with the state file of section 5.6. Its commands for the packages are those of the record of VT-007, and it judges each step by reading back the installed packages and their signers, not by the exit status of `pkg_add(1)` (records of VT-009 and VT-010).
7. **A recorded disk state before each step.** The state "Armed", after step U3 and before the restart, is recorded once for each guest, and the rows that vary the upgrade start from it.
8. **The conditions of a run, what is recorded, and "changes nothing"** are the design items 4, 5, and 6 of H-005-01, for every command that the job or the completion script runs on the installed system. What the upgrade environment prints is taken from the console of the guest.
9. **Durations, data, and space** follow RFC 005, section 5.7. Space is read for each filesystem before and after each step; for `/home`, `/usr`, and `/usr/local` also the largest use during the step, with the means stated.

### WP-1 Inputs and preparation

| Row | What is observed | For |
|---|---|---|
| K-1 | Where the public keys of OpenBSD 7.9 are taken from: whether the installed and verified system of 8.0 holds them in `/etc/signify`, and which. **If it does not hold the key of the file sets, of the packages, or of the base patches, stop** (RFC 005, section 5.5, item 2) | RFC 005 §5.5 |
| K-2 | The list and the size of what is retrieved, before the retrieval, and the verification of each file with the keys of K-1, with the command | RFC 005 §4.3 |
| K-3 | The keys in `/etc/signify` of the installed 7.9: whether it holds the key of the file sets of 8.0, so that `sysupgrade(8)` needs no bundle | KOS-ARC-02 §5 step 2 |
| P-1 | The system of design item 3: the base patches installed, the packages with their signers, and the space of each filesystem. The differences of names and versions from the profile of VT-015 | KOS-PMG-04; ADR-0013 §8 item 7 |
| P-2 | The deviations on 7.9: for each entry DEV-01 to DEV-09 what the mode `install` of the apply script did, and what its mode `check` reports. For each entry that cannot be applied as written, what was done in its place | KOS-ARC-02 §6.2 |
| P-3 | The reference file of `/etc/pf.conf` in the `etc` set of 7.9 and in that of 8.0: whether they differ, and in which lines | ADR-0017 §6 item 6 |

### WP-2 The upgrade without disk encryption

| Row | What is observed | For |
|---|---|---|
| U-1 | The prerequisites that the job evaluates (KOS-ARC-06, section 5.2): the use of `/usr` against the limit of 90 % on the system of P-1, and the free space of `/home` and of `/usr/local` | ADR-0013 §8 item 7; KOS-ARC-06 §5.2 |
| U-2 | Step U2, `sysupgrade -n -R 8.0` as a daemon runs it, or what the tool of 7.9 offers in its place: both outputs, the exit status, the requests and their sum, the duration; then `/home/_sysupgrade` with owner and mode of the directory and of each file, `/bsd.upgrade`, `/auto_upgrade.conf`, and `/etc/rc.firsttime`; the call for firmware without a route to its host, with its duration; and every path that differs | KOS-ARC-06 §5.3 U2 |
| U-3 | The same when the list of 8.0 cannot be retrieved, with `-R` and without it: the outputs, the exit status, and what differs afterwards | KOS-ARC-06 §5.3, last paragraph |
| U-4 | Step U3: the start of the completion script appended to `/etc/rc.firsttime`, and the content of the file before the restart. Whether the file exists when `sysupgrade(8)` ran with `-k` | KOS-ARC-06 §5.3 U3 |
| U-5 | Step U4: the restart into `/bsd.upgrade` without input, the mode of `/bsd.upgrade` afterwards, what the upgrade environment prints, its duration, and that it restarts by itself. Whether anything was asked | KOS-ARC-06 §5.3 U4 |
| U-6 | Step U5: the order at the first start, from the console and the logs: `sysmerge -b`, the network daemons, `/etc/rc.firsttime`, the package scripts, and `xenodm(1)`. The `fw_update` of that start without a route to its host, with its duration. Where the output of `rc.firsttime` and the report of `sysmerge -b` arrive | KOS-ARC-06 §5.3 U5 |
| U-7 | **Between the new base system and the end of the package update.** With the completion script held back: the running release; which programs of the packages of 7.9 run, by one command for each of the test daemon, a program of the desktop, and the session that `xenodm(1)` starts; what `pkg_info` and `pkg_add -n -u` say; and the keys in `/etc/signify` | KOS-PMG-04; KOS-ARC-06 §5.4 |
| U-8 | Step U6: the update of the official packages. The outputs, the status, the requests and their sum, the duration, the space of `/usr/local` and of `/var` before, after, and at its largest. Every installed package against the packages of 8.0 that the profile needs; the packages that have no version in 8.0, and what names them | KOS-ARC-06 §5.2 (room in `/usr/local`), §5.4 items 4 and 6 |
| U-9 | Step U7: the update of the test packages from the repository of the series 80, with the key of 80 that the series 79 installed. The signer of every installed package afterwards. Whether the test daemon runs the new version | KOS-ARC-06 §5.4 item 4; KOS-SEC-06 §3 |
| U-10 | Steps U8 and U9: the apply script of the series 80 in the mode `update`, the second `sysmerge -b`, the check, and the record of completion. The state file after each step. That the script scheduled its next run before its first change and removed it after its last step | KOS-ARC-06 §5.4 items 2, 5, 6; KOS-SEC-04 I11 |
| U-11 | **The whole sequence from the state "Armed" in one run, without input**, to the sign-in screen: whether it completes, its duration by step, and every action that was needed by hand and that no step of KOS-ARC-06, section 5.3, names | NFR-CMP-003; KOS-ARC-02 §5 step 8 |
| U-12 | On the result of U-11: the base conformance test of VT-027 and the check of VT-044 as they are, with the sets of 8.0. The number of differences and of objects without a rule, and their list by directory. No rule is written for them | ADR-0002 §8 item 2 |
| U-13 | On the result of U-11: the keys in `/etc/signify`, among them the test keys of 79, 80, and 81 and the keys of OpenBSD of earlier releases; `syspatch -c` with the service; and whether the session of VT-015 starts | KOS-SEC-06 §3; FR-UPD-011 |

### WP-3 The configuration merge

Each case starts from the state "Armed" and ends after the first start. The completion script is held back until the report of the first `sysmerge -b` is read.

| Row | What is observed | For |
|---|---|---|
| M-1 | With DEV-09 in place: the report of `sysmerge -b`, complete, with the place where it arrives and its form; `/etc/pf.conf` before and after the start, and after step U8 | KOS-ARC-06 §5.5; ADR-0017 |
| M-2 | Without `/etc/sysmerge.ignore`: the same. Whether `/etc/pf.conf` is reported, and whether it is reported again by a second run and after step U8 has replaced the file | ADR-0017 §6 item 6; KOS-ARC-08 §6.6 item 3 |
| M-3 | For each entry DEV-01 to DEV-09: the file before the upgrade, after the first start, and after step U8, against the table of KOS-ARC-02, section 6.3 | KOS-ARC-02 §6.3 |
| M-4 | A file of the `etc` set that an administrator changed and that 8.0 changes too; name the file that you chose and why. What the report says, whether a second run says the same, and what the completion script records for the Update Manager | KOS-ARC-06 §5.5 items 3 and 4; FR-UPD-014 |
| M-5 | A custom ruleset in `/etc/pf.conf` with DEV-09 in place and the default of the series 80 changed: the file is kept, and the completion script records it | KOS-ARC-06 §5.5 item 4 |

### WP-4 Disk encryption

| Row | What is observed | For |
|---|---|---|
| E-1 | How the encrypted guest is installed, and its disklabel and volume | KOS-PMG-04 |
| E-2 | The sequence of U-11 on `vt008-e`: whether it completes; at which starts the passphrase is asked, and by what; whether the upgrade environment asks for anything; the duration by step | NFR-CMP-003; KOS-ARC-06 §5.2, last paragraph |
| E-3 | On the result: the rows U-12 and U-13 | ADR-0002 §8 item 2 |

### WP-5 Space, refusals, and interruptions

| Row | What is observed | For |
|---|---|---|
| S-1 | One table of the space that the upgrade needs, from the rows above: `/home/_sysupgrade`, `/`, `/usr`, `/usr/local`, and `/var`, each before, at its largest, and after | KOS-PMG-04; ADR-0013 §8 item 7 |
| S-2 | A full download filesystem: `/home` filled so that the sets do not fit. What `sysupgrade(8)` prints and returns, what it leaves, and what a second run does after space is freed | KOS-PMG-04 |
| S-3 | `/usr` at 90 % or more: the refusal, and what differs afterwards | KOS-ARC-06 §5.2 |
| S-4 | No room in `/usr/local` for step U6: what the completion script finds, and the state it records | KOS-ARC-06 §5.2, §5.6 |
| I-1 | No network at the first start: the completion script waits its bounded time, records the pending step, schedules itself, and the start goes on to the sign-in screen. Then a start with the network | KOS-ARC-06 §5.4 item 3 |
| I-2 | Power removed during step U2, while a set is retrieved: the state, and a second request | KOS-ARC-06 §5.6, first line |
| I-3 | Power removed during step U6 and during step U7, each once, at a point that you name: the state at the next start, and whether the completion script continues to "Complete" without input | KOS-ARC-06 §5.6, last line; FR-UPD-013 |
| I-4 | Step U4 did not take place: the state "Armed" with `/bsd.upgrade` not executable at the restart. What the system starts, and what the completion script records | KOS-ARC-06 §5.6, fourth line |
| T-1 | The working time of the rehearsal: for each part, the hours of work from its start to its report, and the hours that a second rehearsal with the files of this task would need, as an estimate with its reasons | ADR-0002 |

The points of I-2 and I-3 are a fixed list. The record says that a point outside the list is not covered.

### WP-6 The record

`validation/vt-008/record.md`, in the form of the earlier records, with the state "In progress" until the last part. Its result contains: one table of the steps U2 to U9 with the result, the duration, and the data of each, for both guests; the table of row S-1; the table of the entries DEV-01 to DEV-09 of row M-3; the table of outcomes of H-005-01, design item 7, for `sysupgrade(8)` and for the completion script; and the proposed consequences, each with the section that it changes. The coverage table has the rows above.

## 6. Required evidence

1. For each row, the files of H-005-01, design item 5, under `validation/vt-008/evidence/`, and the console of the guest for the upgrade environment and for each start.
2. For row K-2 the list of the files with their sizes and the command of the verification with its output.
3. For each refusal and each interruption, the list of the paths that differ, also when it is empty.
4. The state file of the completion script after each step.
5. Both prototypes and the test ports, as they were run.

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row has one result of RFC 003, section 5.2, for each of its cases, and each that is not "Shown" names what is missing or what was tried.
2. The record says of every figure that it is a value of the rig and of this system, and no figure is called a requirement of the product.
3. Each place where a prototype does something that the specification does not say is listed as a finding.
4. Another person can repeat each row from the record, the committed files, and the local copy, with test keys of their own.
5. `sh validation/vt-032/90-check.sh` passes; `sh validation/vt-044/98-evidence.sh` gives the result that it gave before; the recorded states of earlier tasks are unchanged.

## 9. Prohibited shortcuts

1. Do not alter a tool or a file of OpenBSD, on either release. `sysupgrade(8)` is run without `-f`, and no verification is waived by an option or a variable.
2. Do not use a file of 7.9 that is not verified with a key of row K-1. Do not take a key of 7.9 from a mirror, from a web page, or from the bundle that `sysupgrade(8)` names.
3. Do not give a guest a route or a name service. The fixed hosts of `fw_update(8)` and `sysupgrade(8)` are not served.
4. Do not help the upgrade by hand and leave it out of the record. Every action by hand is a line of row U-11.
5. Do not take an exit status, a message, or the completion mark of the script as the result of a row. The result is what the state afterwards shows.
6. Do not replace a case that you could not produce by a reading of the source. The case is then "Not determined", with what was tried.
7. Do not write a rule for the conformance test so that row U-12 passes.
8. Do not commit a file of OpenBSD, a package, a key, or a disk state.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. Output that describes a processor is not copied; this includes the messages of a kernel on the console of the upgrade environment and at each start.
2. No number of processors or threads of the host is written in a file.
3. No program of the host outside rule 7 of RFC 001, section 5.1. Ask before you use one.
4. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time. A retrieval runs at the lowest priority too.
5. Every wait has an end, stated in the procedure before the run. A step that does not end within its wait is stopped, and that is the observation of the row.
6. Figures of the host stay in the work area. Lines on a pause of the guard are not copied; one neutral note stands in their place. A duration is stated without the pauses, and a timed step that a pause touched is taken again.
7. **Keys.** As in H-005-03, section 10, item 7. The private keys stay in the build guest, which is deleted by name when this Handoff is closed. The passphrase of `vt008-e` and the accounts of the guests are test data and are stated in the record.
8. **The work can be stopped within two hours.** A stopping point at least every two hours; the state of a series of runs and the recorded disk states are kept in the work area; one command starts a series again and skips the runs that have a result. A step that would take longer than one hour is reported before it is started.
9. **A finding that looks like a vulnerability of a tool of OpenBSD** is reported in the review request and nowhere else. It is not committed, and it is not described outside the working copy, which includes a query to a search service (KOS-OPS-05, section 5.6). Stop and ask before you go on with that row.
10. **The release that the guests run before the upgrade has published errata.** A guest of 7.9 exists for this task only, is never given a route, and is deleted by name when the Handoff is closed, with its recorded states.

## 11. Known risks

1. **A mirror that OpenBSD lists may no longer hold all of 7.9**, or the retrieval may be large. The list and the size are reported before anything is retrieved (row K-2, section 12).
2. **The rig may not be able to install an encrypted guest without manual input, or to give the passphrase to the boot loader.** Report the means that you found in Part 1. If it needs a change of a file of the rig, stop. The rows of WP-2, WP-3, and WP-5 do not wait for it.
3. **The profile of VT-015 may not install on 7.9 under the same names**, or a package may be missing. The differences are stated; a package that 7.9 does not have is left out and named.
4. **`sysupgrade(8)` of 7.9 may differ from the facts of section 2**, for example in the option `-R`. The row is then run as that tool allows, and the difference is a finding, since the first upgrade of the product runs the tool of 8.0.
5. **The reference file of `/etc/pf.conf` may be the same in both releases** (row P-3). The pending state of row M-2 then does not arise by itself. Say so, and produce it in a second case with a changed reference file in a copy of the `etc` set that only the comparison of `sysmerge(8)` reads; the record states that this case is made.
6. **The packages of 7.9 may not run on the base system of 8.0**, so that the session does not start in row U-7. That is the observation.
7. **A pause of the guard may fall into the upgrade environment or into a start.** The run is judged from the console and the logs. A run in which a wait of the procedure ended because of a pause counts for nothing and is repeated.
8. **The specification may leave more open than a script can fill** (RFC 005, risk 8). Each such place is a finding with a proposed consequence, and the work goes on with the choice that the script states.
9. **The upgrade is long, twice.** The recorded state "Armed" and the recorded state after step U5 keep a repeated case short.

## 12. Questions and stop conditions

Stop and write a question when:

1. row K-1 does not find a key of 7.9 in the verified system of 8.0;
2. the sum of row K-2 is 4 GB or more, or a file is on no listed mirror, or a file does not verify;
3. a row needs a change of a file of the rig or anything of the host;
4. a row would need a file from a fixed host of a tool of OpenBSD;
5. a guest stops answering, or an upgrade leaves a guest that does not start and the row did not intend it;
6. constraint 9 of section 10 applies;
7. an instruction of this Handoff contradicts RFC 005, RFC 001, or a document.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-005-05-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, on the branch `main`, with messages of the form `validation: VT-008 <what>`.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. The branch `embargo/vt-017-a6` is not touched.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. **Report in six parts,** each at the top of the review request, each small enough to be reviewed in one sitting:
   - Part 1: the rows K-1 and K-2 before the retrieval; the means for the encrypted guest; where the packages of the series 79 are built; your reading of the profile on 7.9. Go on without waiting when no stop condition applies.
   - Part 2: the rows K-3 and P-1 to P-3, with the two prototypes as files.
   - Part 3: the rows U-1 to U-7.
   - Part 4: the rows U-8 to U-13 and WP-3.
   - Part 5: WP-4.
   - Part 6: WP-5, with the record complete.
6. Delete files by name. `git clean` is not used in the shared working tree.
