# Handoff H-002-01 — Classification of the installed objects that no file set contains (VT-044)

| Field | Value |
|---|---|
| Handoff | H-002-01 |
| RFC | [RFC 002](../../accepted/002-objects-outside-the-file-sets.md), and of [RFC 001](../../accepted/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-044 (`docs/src/project/backlog.md`, section 3.6) |
| Issued by | Architecture role, 2026-12-10 |
| For | Implementation and testing role |
| Depends on | H-001-03: the procedure of VT-027, its two guests, its reference list, and its measurements in the work area. |
| Review request | `.git-exclude/review-requests/H-002-01-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Complete the base conformance test. The procedure of VT-027 shows that no file of the official file sets was changed. It does not show that nothing was added: a program that no set holds passes it, also one with set-user-ID.

After this work, every object of an installed OpenBSD 8.0 has one result. An object that no set holds is assigned to the part of the release that creates it, with a check and a source, or the test fails.

The result is a validation record and procedure files. No document is changed.

**Order of work.** Handoff H-001-04 has priority, because later tasks wait for its answer. The rig runs one guest at a time. Most of this Handoff needs no guest: it works on the stored measurements and the release sources. Do that work when H-001-04 waits, for example for a review. The three guest runs of WP-5 and WP-8 are made when no run of H-001-04 is active.

## 2. Background

Read before you start:

1. RFC 002, completely.
2. `validation/vt-027/record.md`, sections 5, 6.6, 6.7, 8, and 9.2, and the files `rules.txt`, `70-compare.py`, `records.py`, `measure.pl`, `session.py`, and `guard.py`.
3. `docs/src/architecture/openbsd-integration.md` (KOS-ARC-02), sections 3.2 and 6.1.
4. `.git-exclude/reviewed/H-001-03-review.md`: the review of VT-027. The same kind of review follows this work.

What exists in the work area:

| Item | Place |
|---|---|
| Guest of state A, and of state B | `guests/vt027-a`, `guests/vt027-b` |
| Reference list | `reference/vt027-a.txt` |
| Measurements of two starts of each state | `measurements/vt027-a1-A1-1.txt`, `vt027-a2-A2-1.txt`, `vt027-b1-B1-1.txt`, `vt027-b2-B2-1.txt` |
| Members of the 35 patches, measured in the guest | `measurements/vt027-b1-P-*.txt` |
| Objects that no set contains, as lists of paths | `compare/A-objects-in-no-set.txt`, `compare/B-objects-in-no-set.txt` |
| Release sources | `release/src` |

A first reading of the paths of state A by the architecture role, on 2026-12-10. It is not a result, and no rule may rest on it:

| Group | Objects |
|---|---|
| Below `/dev` | 1,262 |
| `/var/db` 16, `/var/run` 15, `/var/spool` 3, `/var/log` 1, `/var/mail` 1 | 36 |
| `/etc`, with `/etc/ssh`, `/etc/iked`, `/etc/isakmpd` | 21 |
| `/home` | 9 |
| `/tmp` | 8 |
| `/usr`: three directories, `ld.so.save`, and five objects of the kernel relinking | 9 |
| `/`, `/bsd.booted`, `/root/.forward` | 3 |

State B has 107 more: 105 below `/var/syspatch`, and the two files of `dbupdate`.

## 3. Requirements that apply

| Source | Requirement |
|---|---|
| RFC 002, sections 5 and 7 | The design and the security rules of this work |
| RFC 002, section 12 | Acceptance criteria |
| RFC 001, section 5.1 | Form and rules of the validation record |
| RFC 001, section 7 | Security rules of the work |
| KOS-PMG-04, section 3.6, VT-044 | Exit evidence of the task |
| KOS-ARC-02, section 6.1 | A file that the project adds to a directory of the base system is a deviation. The test fails on a deviation that is not registered. |

## 4. Scope

### 4.1 Change scope

| Location | What is created |
|---|---|
| `.git-exclude/work/phase1/` | Runs and measurements of this task, with names that begin with `vt044-`. Not tracked by git. |
| `validation/vt-044/` | The record, the procedure files, the rules, the list of areas, and the evidence |
| `validation/README.md` | The entry of VT-044 |

### 4.2 Non-change scope

1. **No file of `validation/vt-027/` is changed**, and none of its evidence. Its code is imported or run. If this work cannot be done without a change there, stop (section 12).
2. The guests `vt027-a` and `vt027-b` are started only so that writes do not reach their images ("snapshot"). Run D of WP-8 does the same.
3. The files of `validation/vt-032/` and `validation/vt-039/` are used as they are. H-001-04 may change the rig while this work runs. State in the record the commit of `validation/vt-032/` that each guest run used.
4. Nothing under `docs/` and `rfcs/`. What the work shows about a document is proposed in section 9 of the record.

## 5. Required work

Each step is one command, run from the top directory of the repository, in POSIX shell or Python 3 with the standard library on the host, and with `sh(1)`, `ksh(1)`, and the tools of the base system in a guest.

### Design that is fixed

1. **One command, one result for every object.** It runs the comparison of VT-027, unchanged, for the paths of the reference, and the judgment of this task for every other object. It ends with a failure status when either part reports "not explained".
2. **A rule states what must be there, not what may differ.** A rule for an added object names: the mechanism, the path, the type, the access rights, the owner, the group, the checks of the content, and the file and lines in `release/src` that create the object. Every one of the four attributes is required by a value or by a named check, for example "owner of the user of the response file".
3. **A rule is written from the source that creates the object.** The order is: take an object, find its writer in the release sources, write the rule. An object whose writer you cannot find is a finding (section 12).
4. **Patterns.** A rule names one path. A pattern is allowed only where the mechanism itself works on a pattern, and the rule says what the pattern is. A pattern matches no more than its mechanism writes.
5. **Closed directories are a versioned list.** The procedure refuses a pattern that can match inside a closed directory. An object there passes only as a member of an installed patch that equals the measured member, or by a rule with exactly its path (RFC 002, section 5.1).
6. **The guest measures, the host judges.** A guest receives no reference, no rule, and no list of areas. A program for a guest is delivered as in VT-027: offered by the service of the rig, its SHA-256 printed by the guest and compared by the host before it runs.
7. **Secrets stay in the guest.** For a private key, a seed, and a password file, no program of this task sends content to the host. Where a rule needs more than the attributes, the guest computes the answer with a tool of the base system and reports the answer only, for example whether a public key belongs to its private key.

### WP-1 Inventory

1. Compute the objects that the reference does not hold from the stored measurements of both states with code of this task. The counts have to be 1,348 and 1,455. If they are not, stop.
2. Evidence: the objects by directory and type.

### WP-2 Areas

1. Write the list of areas as a file that the procedure reads: which directories are closed, and how each other area is treated (RFC 002, section 5.4, as a proposal).
2. Decide each directory from the reference list and the sources, not from its name. State the reason in the file.
3. The list has to cover every directory in which the measurements hold an object. An object in a directory that the list does not cover is "not explained".

### WP-3 Rules for state A

Everything outside `/dev`. For each object: the writer, the rule, the check.

1. **Content that the host can derive is compared.** Examples of what to examine: a file that is a copy of a file of the sets (the files of the home directory), a file whose content the response file determines, a file that records a checksum of another measured file.
2. **Content that the host cannot derive** is checked by its form where the form is fixed, and otherwise by writer, type, access rights, owner, and group. Such a rule says in its note that the content is not checked.
3. **Objects that exist only while the system runs** (sockets, process files, files below `/tmp` and `/var/run`) are assigned to the program that creates them, with the place in its source or its start script.
4. The specifications of `mtree(8)` in the sets may state attributes for some of these paths. Where they do, cite them and compare.

### WP-4 Device nodes

1. In a guest, run the script `MAKEDEV` of the installed system in a new empty directory with the argument that the installer uses, and measure the result with type, device numbers, access rights, owner, and group. Take the argument from the installer source. Remove the directory afterwards. The script is a file of the sets, and VT-027 compares its content.
2. On the host, compare every node of `/dev` with that measurement, in both directions: a node that `/dev` holds and the script does not create, a node that the script creates and `/dev` lacks, and a node with another attribute.
3. Every such difference needs a rule that names the program that changes the node, with its source. Examine what a sign-in on the console changes. The measurements are made while root is signed in there.
4. Objects in `/dev` that are not device nodes get rules as in WP-3.

### WP-5 One session for each state

1. Start `vt027-a` and `vt027-b` once each, with writes that do not reach the image.
2. In each session: one measurement with `measure.pl` of VT-027, unchanged, and then the program of this task for WP-4 and for design rule 7.
3. The judgment of each state is made on this new measurement. The stored measurements of VT-027 are the other starts.
4. Run the comparison of VT-027 on the new measurements. It has to report 35 differences in state A and 140 in state B, all explained. If it does not, stop.

### WP-6 State B

1. **Members of patches.** An object that no set holds and that an installed patch contains has to equal the member of the newest patch that contains it: type, access rights, owner, group, and content. Use the stored measurements of the members.
2. A patch contains members that `syspatch(8)` does not install on this system. State which, and why, from its source.
3. **`/var/syspatch`.** One directory for each installed patch and no other. Establish from the source of `syspatch(8)` what it writes there and what of it can be checked. State what is not checked.

### WP-7 Two starts

For each state, compare the new measurement with the stored ones:

1. the same objects outside the sets, each with the same result and the same rule;
2. an object whose content differs between two starts has a rule that names a writer that writes at every start. List these objects.

### WP-8 Demonstration that the test fails

1. **Run D2.** In state A, with writes that do not reach the image, make the five additions of RFC 002, section 5.5, then measure. Use a copy of a program of the guest for the first. If an addition cannot be made in the guest, show it on a changed copy of a measurement and say why. At least three are made in the guest.
2. The procedure has to report each addition as "not explained" and end with a failure status.
3. **Each one alone.** For each of the five, a copy of the measurement of state A with only that one change makes the procedure fail.
4. **Inside each pattern.** For each rule with a pattern, one object that lies in the directory of the pattern and that the mechanism does not write makes the procedure fail. Use changed copies of a measurement.
5. **Registered deviation.** With a deviation list that registers the added file of `/etc`, that file is reported as a deviation and the others still fail. An entry that matches no object makes the procedure fail.

Changed copies are made by a procedure file. They stay in the work area and are named as copies in the record.

### WP-9 Packages

No guest of this task has a package. Write in the record, in one section, how the files of installed packages could be assigned with the package database of the system, and what that would need. Mark it as a design that was not tried.

### WP-10 Record

`validation/vt-044/record.md` in the form of RFC 001, section 5.1. In addition to the usual sections:

1. for each state: the count of objects outside the sets by result and by mechanism;
2. the table of the rules, each with its mechanism, its required attributes, its checks, and its source;
3. the list of areas with the reasons;
4. the results of WP-7 and WP-8;
5. the limits, among them the list of the objects whose content is not checked;
6. in section 9: what the work shows about KOS-ARC-02, section 3.2, and the proposal for the files of packages.

## 6. Required evidence

| No. | Evidence |
|---|---|
| E-1 | Objects outside the sets by directory and type, for both states |
| E-2 | The list of areas |
| E-3 | For each state: every object outside `/dev` with type, access rights, owner, group, result, and rule |
| E-4 | For each state: the count of device nodes by type and result, and every node that differs from what `MAKEDEV` creates, with its rule |
| E-5 | For each measurement of this task: run, time needed, line count, result of the check. The result of the VT-027 comparison on it. |
| E-6 | The comparison of two starts for each state |
| E-7 | Run D2, the five single changes, the object inside each pattern, and the two results with a deviation list |

**No evidence file of this task has a checksum of a file that no set and no patch holds.** Checksums stay in the work area. An entry of a deviation list pins a file by its checksum by its nature. It is allowed for a file whose content is public and is stated by the entry, and never for a key, a seed, or a password file; the judgment refuses such an entry (review of 2026-12-11).

## 7. Document updates

`validation/README.md` and the files under `validation/vt-044/` only.

## 8. Acceptance criteria

1. On state A and on state B, every object of the local filesystems has exactly one result, and none is "not explained".
2. Every rule meets design rules 2 to 5.
3. Every device node equals what `MAKEDEV` creates, or has a rule with the program that changes it.
4. The comparison of VT-027 gives its recorded results on the new measurements, and `sh validation/vt-027/98-evidence.sh` changes no committed file.
5. WP-8 holds in all five items.
6. The record lists every object whose content is not checked.
7. A person with the record, the procedure files, and the work area can repeat every step with one command.
8. The committed files contain no file of OpenBSD, no checksum that section 6 excludes, and none of the private information of section 10.

## 9. Prohibited shortcuts

1. Do not write a rule from the list of what was found. A list of allowed paths without sources is the alternative that RFC 002 rejects.
2. Do not widen a pattern to a directory, and do not write a rule for a directory "and everything below it".
3. Do not leave an attribute of a rule open because it is inconvenient to derive.
4. Do not copy and change a file of VT-027 to get around section 4.2.
5. Do not let the content or the checksum of a private key, a seed, or a password file leave the work area. Do not write a program for this task that sends such content out of a guest.
6. Do not judge in the guest.
7. Do not give a guest a route beyond the service of the rig.
8. Do not write an observation that was not made.

## 10. Security, privacy, and resource constraints

1. RFC 001, section 7, and RFC 002, section 7, apply completely. No `sudo`, no host package, one guest at a time.
2. Programs that read a measurement run with `python3 -I`. What a guest sends is untrusted text, checked as in VT-027.
3. Before each commit, run `sh validation/vt-032/90-check.sh`. The repository is public.
4. **Nothing that describes the host is committed**: no processor name or count, no sensor or chip name, no temperature, no load figure, no remark on other use of the host. The record says that the resource rules were kept. The figures stay in the work area.
5. **Resource rules.** Guest runs are heavy runs and run under `validation/vt-027/guard.py`. The rules are those of the project owner. They are not relaxed. If a rule blocks the work, write a question.
6. The keys in the guests are test keys of guests without a route to a network. They are still handled as secrets, because the procedure is later run on real systems.

## 11. Known risks

| Risk | What to do |
|---|---|
| An object has no writer in the release sources. | A result, not an obstacle. Stop and report it. |
| The attributes of device nodes depend on who is signed in. | WP-4, item 3. State the sign-in state of each measurement. |
| Many files have content that cannot be derived. | WP-3, item 2, and the list of WP-10, item 5. |
| A pattern is wider than its mechanism. | WP-8, item 4. The review tries more. |
| H-001-04 changes the guest definition, and an object differs because of it. | Section 4.2, item 3. Report the difference; do not write a rule for it without an answer. |
| The typed start of a session is doubled or lost under a pause of the heat guard. | VT-027 record, section 8, item 10. A run that fails for this reason is repeated and reported. |

## 12. Questions and stop conditions

Stop and write a question when:

1. a count of WP-1 or a result of WP-5, item 4, differs from the record of VT-027;
2. an object has no writer in the release sources, or its writer is not part of the release;
3. the work would need a change of a file of `validation/vt-027/`;
4. a rule would need a pattern that reaches into a closed directory;
5. a check would need the content of a secret outside the guest;
6. a verification fails, or a resource rule blocks the work;
7. an instruction of this Handoff contradicts an RFC or a document.

Write the question at the top of the review request, `.git-exclude/review-requests/H-002-01-review-request.md`, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-002-01-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files under `validation/`, one commit for each completed work package where that is practical, with messages of the form `validation: VT-044 <what>`.
2. Before each commit, run the check of section 10, item 3, and confirm with `git status` that no file outside `validation/` is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. If a review removes something from a commit, the architecture role decides how the local history is changed before the push.
4. When the work is complete, write the review request at the path in the header. It contains: the Handoff and RFC; a summary of what was done; the files created; the decisions you took and why; every difference from this Handoff; the commands run with their results; the checks that failed, were skipped, or were not run; the known limitations; the open questions; and what you want the review to look at.
5. The review is answered in `.git-exclude/reviewed/H-002-01-review.md`.
