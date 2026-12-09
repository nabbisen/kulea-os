# Handoff H-001-03 — Base conformance procedure (VT-027)

| Field | Value |
|---|---|
| Handoff | H-001-03 |
| RFC | [RFC 001](../../accepted/001-validation-environment-and-baseline-facts.md), section 5.5, and sections 5.1, 5.2, and 7 |
| Validation task | VT-027 (`docs/src/project/backlog.md`, section 3.6) |
| Issued by | Architecture role, 2026-12-09 |
| For | Implementation and testing role |
| Depends on | H-001-01: the rig and the verified copy of OpenBSD 8.0. H-001-02: the extracted release sources in the work area. |
| Review request | `.git-exclude/review-requests/H-001-03-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Build the procedure that compares an installed system with the official file sets of OpenBSD 8.0 and explains every difference, and show that it works.

The distribution model of kulea OS promises a base system that is identical to the official file sets, except for what the mechanisms of OpenBSD itself change (ADR-0001, NFR-CMP-001). This procedure is the test of that promise. Here it is run on an unmodified OpenBSD 8.0. Later it is run on every kulea OS system that is released.

The result is a validation record and the procedure files. No document is changed.

## 2. Background

Read before you start:

1. RFC 001, sections 5.1, 5.2, 5.5, and 7.
2. `docs/src/architecture/openbsd-integration.md` (KOS-ARC-02), sections 3.2 and 6.1.
3. `validation/vt-032/record.md`, sections 5, 6.3, and 8, and the procedure files `lib.sh`, `rig.py`, `30-guest.sh`, `serve.py`, and `40-install.py`.
4. `validation/vt-039/50-installed.py`, as an example of a session in an installed guest, and `validation/vt-039/extract.py`, as an example of reading an archive as data.

What the rig gives you, and no more:

| Direction | Channel |
|---|---|
| Into a guest | Key events, and files that the service of the rig offers at `http://10.0.2.100/` from the directory `served/` of the work area |
| Out of a guest | Text on the first serial port, stored in `serial.log` of the run |

The transfer with a second disk belongs to H-001-04 and is not needed here (section 5, WP-3).

## 3. Requirements that apply

| Source | Requirement |
|---|---|
| RFC 001, section 5.5 | What the procedure does, the classes, the two states, the repeated run, the deliberate change |
| RFC 001, section 5.1 | Form and rules of the validation record |
| RFC 001, section 5.2, rules 5 and 6 | A file of the release directory is verified before it is used. Base patches are verified in the guest by the tools of OpenBSD. |
| RFC 001, section 7 | Security rules of the work |
| KOS-ARC-02, section 3.2 | The mechanisms of the baseline release that change installed files |
| KOS-ARC-02, section 6.1, rule 6 | The test fails on a difference that is neither such a mechanism nor an entry of the deviation register |

## 4. Scope

### 4.1 Change scope

| Location | What is created |
|---|---|
| `.git-exclude/work/phase1/mirror/pub/OpenBSD/syspatch/8.0/amd64/` | The base patches of OpenBSD 8.0. Not tracked by git. |
| `.git-exclude/work/phase1/` | A new guest for this task, its patched copy, the runs, the reference list, and the measurements. Not tracked by git. |
| `validation/vt-027/record.md` | The record of VT-027 |
| `validation/vt-027/` | The procedure files, the rules of the mechanisms, the empty deviation list, and the evidence that the record cites |
| `validation/README.md` | The entry of VT-027 |

### 4.2 Non-change scope

1. Nothing under `docs/` and `rfcs/`. What the work shows about a document is proposed in section 9 of the record.
2. The files of `validation/vt-032/` and `validation/vt-039/` are used as they are. Adding files to `served/` is not a change. A change that this work needs in a procedure file of the rig is a difference and is stated. A change of the guest definition in `30-guest.sh` needs an answer first (section 12).
3. The guests of the earlier tasks (`run1` to `run9`, `try1` to `try3`) are not written to.
4. The trees under `.git-exclude/projects/` and the extracted release under `release/` are read only.

## 5. Required work

Each step is one command, run from the top directory of the repository, in POSIX shell or Python 3 with the standard library, as in the earlier tasks. The file names below are suggestions.

### Design that is fixed

1. **The guest measures, the host judges.** A guest reports facts about its files. The reference, the comparison, the rules, and the result stay on the host. A guest never receives the reference and never decides a result.
2. **The file sets are read as data on the host.** They are verified with `signify -C` immediately before they are read. Nothing of them is executed.
3. **The patch archives are not unpacked on the host** (RFC 001, section 5.2, rule 6). What they contain is measured in the guest, after the guest has verified them.
4. **What a guest sends is untrusted text.** The host accepts a measurement only when its line count and SHA-256 agree with the two values that the guest prints after it, and rejects a line that it cannot parse. A path is written so that a line cannot be misread, also when the name contains a space, a newline, or a character outside printable ASCII.

### WP-1 Base patches in the local copy

1. Retrieve `syspatch/8.0/amd64/SHA256.sig` and every file that it names from the mirror of H-001-01, through a staging directory, as `validation/vt-039/15-errata.sh` does for the source patches.
2. A file enters the local copy only when the signature of `SHA256.sig` is valid for the key `openbsd-80-syspatch.pub` and the checksum of the file agrees. Take the key from the extracted release sources (`etc/signify/` in `release/src`), which were verified with the base key. This check does not replace the verification in the guest.
3. Offer the directory to the guest below `served/pub/OpenBSD/syspatch/8.0/amd64/`, as hard links or copies. The service refuses a path that leaves its root.
4. State in the record the date of the retrieval and the list of patches, and compare the list with the 35 source patches of VT-039. Where an erratum has no binary patch, or the numbers differ, say what was found.

### WP-2 Reference list

1. Input: the file sets that the installation of WP-5 selected, and the kernels `bsd`, `bsd.mp`, and `bsd.rd`. Take the selection and the kernel that becomes `/bsd` from the installation, not from an assumption, and state both.
2. For every member of a set, write one line: path, type (file, directory, symbolic link), permission bits including the set-user-ID, set-group-ID, and sticky bits, numeric owner, numeric group, and for a file its size and SHA-256, for a symbolic link its target. A hard link is a file with the content of its target.
3. The sets contain the archives `var/sysmerge/etc.tgz` and `var/sysmerge/xetc.tgz`. The installation script extracts them to the root directory. Their members are part of the reference, marked with their origin.
4. Report every path that occurs more than once with different attributes, and state which occurrence the installed system is compared with and why.
5. The reference list stays in the work area. The record states its SHA-256 and its counts by set and type. For orientation: the eight sets have 23950 members.

### WP-3 Measurement

1. The measuring program is one script for the tools of the OpenBSD base system. The rig offers it; the guest retrieves it, prints its SHA-256, and runs it as root. The host compares that checksum with the file it offered.
2. It measures every object of the local filesystems: the attributes of WP-2, item 2, for every path, and the SHA-256 of every regular file. It does not follow symbolic links and does not leave the local filesystems.
3. It writes the measurement to the serial port between two marker lines, followed by its line count and SHA-256. A measurement of the whole system is a few megabytes of text and takes minutes at the speed of the serial port. Measure the time and state it.
4. A measurement that fails the check of design rule 4 is not used. If the channel fails repeatedly, stop (section 12). Do not work around it with a second channel.

### WP-4 Comparison and classification

1. **Comparison.** For every path of the reference: missing, or the list of the attributes that differ (type, owner, group, mode, content, link target). This is the list of RFC 001, section 5.5, item 1.
2. **Classes.** Each difference gets exactly one class: one of the mechanisms of RFC 001, section 5.5, item 2 (kernel and library relinking, `syspatch(8)`, `sysmerge(8)`, the installer, the first start), an entry of the deviation list, or "not explained".
3. **Rules of the mechanisms.** The mechanisms are a file of rules that is versioned with the procedure. A rule has: the mechanism, the path, the attributes that it allows to differ, the check that it requires, and the place in the release sources that shows that the mechanism writes this file (file and lines in `release/src`). The quality of the procedure is the quality of these rules:
   1. A rule names a path. A pattern is allowed only where the mechanism itself works on a pattern, and the rule says so. No rule covers a directory of programs or libraries.
   2. A rule allows only the attributes that the mechanism changes. A relinked library with another owner is not explained by relinking.
   3. Where the mechanism leaves a trace that can be checked, the rule checks it:

      | Mechanism | Check |
      |---|---|
      | Kernel relinking | The SHA-256 of `/bsd` is the one recorded in `/var/db/kernel.SHA256`. |
      | Library relinking | The path is one that `reorder_libs` of `/etc/rc` relinks, and its content differs between two starts of the same disk state (WP-5). |
      | `syspatch(8)` | The content is that of the member of the newest installed patch that contains the path, as measured in the guest (WP-6). |
      | The installer, the first start | The path and the source lines. Where the response file determines the content, compare it. |

   4. A file that keeps changing while the system runs, such as a log file of the sets, is assigned to the program that writes it, with its source. If the classes of the RFC do not fit such a file, do not stretch a class: stop (section 12).
4. **Deviation list.** The procedure reads a list of registered deviations: path, attribute, expected value, and the entry of KOS-ARC-02, section 6.2. The versioned list is empty. A difference that agrees with an entry is a registered deviation. An entry that agrees with no difference is reported and fails the procedure, because the system does not match the register.
5. **Result.** The procedure prints the counts by class and the list of all differences with class and rule, and ends with a failure status when one difference is not explained.
6. **Objects that no set contains** are counted by directory and listed in the work area. They are not classified in this task. The record states the counts and what a classification would need (section 9 of the record), because KOS-ARC-02 also counts an added file as a deviation.

### WP-5 Runs

Install a new guest for this task with `40-install.py` and the response file as committed. This is the standard installation. Its disk image after the run is state A: installed, started once.

| Run | Start | What is done | What it shows |
|---|---|---|---|
| A-1 | State A, writes do not reach the image | Two measurements in one session | Result on a new installation; repeatability within a session |
| A-2 | State A again, writes do not reach the image | One measurement | Repeatability across two starts of the same state |
| Patch | A copy of the image of state A, written to | Name the local copy in `/etc/installurl` as `http://10.0.2.100/pub/OpenBSD`. Run `syspatch` until it has nothing more to install. Restart, wait until the kernel relinking has ended, shut down. The result is state B. | That the guest installs every patch from the local copy and verifies it |
| B-1, B-2 | State B, as A-1 and A-2 | As A-1 and A-2, and the measurement of WP-6 in one of them | Result after all published base patches |
| D | State A, writes do not reach the image | The changes of WP-7, then one measurement | Detection |

Repeatability means:

1. Two measurements of one session differ only in files that a rule assigns to a program that writes while the system runs.
2. Two starts of the same state give the same paths with the same classes. Their content differs in the relinked files and in the files of item 1, and in no other file.

State for the patch run: whether `/etc/installurl` existed and what it contained, the complete output of `syspatch`, and the output of `syspatch -l`. The address needs no name resolution. This closes proposal C-9 of the VT-032 record for base patches.

### WP-6 Content of the installed patches

In state B, for each installed patch, the guest retrieves the archive from the local copy, verifies it against the signed checksum list with `signify(1)` and the key in `/etc/signify`, and measures its members in the form of WP-2. The result leaves the guest as in WP-3. Use a filesystem with room and remove the files afterwards. The rule for `syspatch(8)` rests on this measurement.

### WP-7 Detection

In run D, change three files of the sets that no rule names:

1. the content of one file (RFC 001, section 5.5, item 5);
2. the mode of a second;
3. remove a third.

The procedure has to report all three as not explained and end with a failure status. Then run the comparison on the same measurement with a deviation list that registers the first change: that one is reported as a registered deviation, and the other two still fail.

### WP-8 Record

`validation/vt-027/record.md` in the form of RFC 001, section 5.1, as the two earlier records. In addition to the usual sections it contains:

1. for state A and state B: the count of reference paths, of identical paths, and of differences by class;
2. the table of the rules, each with its mechanism, its check, and its source;
3. the result of the two repeatability comparisons, with the files that differ;
4. the result of the detection;
5. the list of installed patches;
6. the load of the host before each run (section 10, item 5);
7. in section 9, what the work shows about KOS-ARC-02, section 3.2: a mechanism that the table lacks, or a file that it names and that did not differ.

The complete list of differences with their classes is evidence in the repository. KOS-ARC-02, section 3.2, calls it an output of this task.

## 6. Required evidence

| No. | Evidence | File |
|---|---|---|
| E-1 | The base patches: name, size, SHA-256, result of the host check, date | Text file |
| E-2 | The reference list: SHA-256, counts by set and type, paths that occur more than once | Text file |
| E-3 | For each measurement: run, time needed, line count, SHA-256, result of the check | Text file |
| E-4 | For state A and state B: every difference with its attributes, class, and rule | Text files |
| E-5 | The two repeatability comparisons for each state | Text file |
| E-6 | Output of `syspatch` and of `syspatch -l` in the guest | Text file |
| E-7 | The detection: the three changes and the two results of the procedure | Text file |
| E-8 | Objects that no set contains, counted by directory | Text file |

## 7. Document updates

`validation/README.md` and the files under `validation/vt-027/` only.

## 8. Acceptance criteria

1. On state A and on state B, every path of the reference is identical or has exactly one class, and no difference is "not explained".
2. Every rule names its mechanism, its allowed attributes, its check, and its source in the release, and meets section 5, WP-4, item 3.
3. State B has every base patch of the local copy installed, by `syspatch(8)` in the guest, from the local copy.
4. Both repeatability comparisons hold for both states.
5. The three changes of WP-7 are reported, and the procedure ends with a failure status.
6. A person with the record, the procedure files, and the work area can repeat every step with one command.
7. The committed files contain no file of OpenBSD, no archive, and none of the private information named in RFC 001, section 5.1, rule 5.

## 9. Prohibited shortcuts

1. Do not write a rule to make a difference disappear. A rule is written from the release source that changes the file. A difference without such a source is a finding.
2. Do not widen a rule to a directory or a pattern because it is shorter.
3. Do not compare in the guest, and do not give the reference to a guest.
4. Do not unpack a patch archive on the host.
5. Do not take the list of installed sets, the kernel of `/bsd`, or the list of relinked libraries from memory or from a document. The installation and the release sources decide.
6. Do not use a measurement that failed its check, and do not repair one by hand.
7. Do not give a guest a route beyond the service of the rig.
8. Do not write an observation that was not made.

## 10. Security, privacy, and resource constraints

1. RFC 001, section 7, applies completely. No `sudo`, no host package, one guest at a time.
2. Programs that read a set or the output of a guest run with `python3 -I` and without the directory of those files in their search paths.
3. Before each commit, run `sh validation/vt-032/90-check.sh`. The repository is public.
4. **The processor model of the host is not published.** This is a decision of the project owner of 2026-12-09 (VT-032 record, section 7, item 6). It covers every committed file: no processor name, no sensor or chip name, no temperature reading, no feature list. The record may say that the limits of item 5 were kept.
5. **Guest runs are heavy runs** under the resource rules of the team: lowest scheduling priority (`nice -n 19`, and `ionice -c 3`), the load check before the start, and the heat guard. State the load average before each run in the record. The rig recognizes a waiting guest by an unchanged display (VT-032 record, section 8, item 5). If a run fails in a way that points to timing under the lower priority, report it and do not drop the priority on your own.
6. The passwords of the guest are those of the committed response file. No other secret enters a guest.

Language and continuous integration: the procedure files are POSIX shell and Python 3 with the standard library on the host, and `sh(1)`, `ksh(1)`, and the tools of the base system in a guest (RFC 001, section 5.1, rule 7). The Rust rules of the team do not apply to it. No pipeline exists yet, so nothing is watched after a push.

## 11. Known risks

| Risk | What to do |
|---|---|
| A difference has no mechanism in the release sources. | This is a result, not an obstacle. Stop and report it (section 12). |
| The same path is delivered by more than one archive. | WP-2, item 4. |
| A file of the sets changes while the system runs, so two measurements differ. | WP-4, item 3.4, and the first repeatability comparison. |
| `syspatch(8)` first updates itself, or refuses to run while the kernel is being relinked. | Run it again until nothing is left. Record each call. |
| The measurement over the serial port is slow or loses text. | Measure and state the time. A measurement that fails its check is repeated. Repeated failure is a stop condition. |
| A patch replaces a file that is then relinked at the next start. | The relinking rule applies, with its own check. State the case in the record. |

## 12. Questions and stop conditions

Stop and write a question when:

1. a verification fails;
2. a difference fits no mechanism, or only a class that would have to be stretched;
3. the serial channel fails its check repeatedly;
4. the work would need a change of the guest definition, a second channel, or something that section 9 forbids;
5. `syspatch(8)` does not install a patch from the local copy;
6. an instruction of this Handoff contradicts RFC 001 or a document.

Write the question as `.git-exclude/tasks/architect/H-001-03-question-NN.md` with: what you were doing, what you found, the options you see, and what you need. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files under `validation/`, one commit for each completed work package where that is practical, with messages of the form `validation: VT-027 <what>`.
2. Before each commit, run the check of section 10, item 3, and confirm with `git status` that no file outside `validation/` is staged.
3. **Do not push before the review.** The repository is public, and a published record cannot be withdrawn. One wrong statement of the VT-039 record was found only after its push.
4. When the work is complete, write the review request at the path in the header. It contains: the Handoff and RFC; a summary of what was done; the files created; the decisions you took and why; every difference from this Handoff; the commands run with their results; the checks that failed, were skipped, or were not run; the known limitations; the open questions; and what you want the review to look at.
5. The architecture role reviews the local commits and answers in `.git-exclude/reviewed/H-001-03-review.md`. After the review has accepted the work, push to `main`.
