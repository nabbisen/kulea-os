# RFC 002 — Classification of the installed objects that no file set contains

**Status.** Implemented
**Tracks.** Validation task VT-044 (KOS-PMG-04, section 3.6), in the first group of Phase 1. Related decision: ADR-0001 (Accepted). Related requirement: NFR-CMP-001.
**Touches.** The new directory `validation/vt-044/`. After the review of the record: KOS-ARC-02, section 3.2, and the header of ADR-0001 (section 14).

## 1. Summary

The base conformance test of VT-027 judges the files of the official file sets. It does not judge anything else on the system. This RFC plans the work that closes the gap: every object of a newly installed OpenBSD 8.0 that no file set contains is assigned to the mechanism of the release that creates it, with a check and a source, or it fails the test.

The work is one validation task with one record. It reuses the rig, the installed guests, and the method of VT-027.

## 2. Motivation

ADR-0001 promises a base system that is identical to the official file sets. KOS-ARC-02, section 6.1, counts a file that the project adds to a directory of the base system as a deviation, and its rule 6 lets the test fail on a deviation that is not registered.

The record of VT-027 shows that the test cannot do this yet:

1. A new installation holds 1,348 objects that no file set contains, and 1,455 after all base patches. They are counted and not judged.
2. A new program in a directory of the base system passes the test, also one with set-user-ID (record of VT-027, section 8, item 1).
3. The same holds for a device node with other access rights, and for a file added to `/etc`.

So the test shows today that nothing of the sets was changed. It does not show that nothing was added.

## 3. Goals and non-goals

**Goals**

1. Every object of the local filesystems of a standard installation of OpenBSD 8.0 has exactly one result: identical to the sets or explained (VT-027), created by a mechanism of the release with a rule of this task, registered as a deviation, or not explained. An object that is not explained fails the test.
2. The result holds after the first start and after all published base patches.
3. A rule checks as much as its mechanism determines: type, access rights, and owner always, and the content where the release sources and the response file determine it.
4. The record shows with deliberate additions that the test fails on them.
5. The record states which areas of a system the test treats as closed, and how it treats the others.

**Non-goals**

1. The files of installed packages. A standard installation has none. The record states how they would be assigned, and the work is left to a task that has packages (section 11, question 1).
2. A system in use. The test judges an installation as it is delivered, not a system that an administrator and users have changed.
3. A system that hides objects from its own tools. The guest measures itself, as in VT-027.
4. A kulea OS system. None exists. The deviation register is empty.
5. No product component is produced (RFC 001, section 5.1, rule 6).

## 4. Scope

### 4.1 What is produced

1. `validation/vt-044/` with the record, the rules for objects outside the sets, the procedure files, and the evidence.
2. The entry of VT-044 in `validation/README.md`.

### 4.2 What must not change

1. The files of `validation/vt-027/` and its evidence. The record of VT-027 stays reproducible as published. Common code is imported, not copied and not edited.
2. The guests of VT-027. Their disk images are started so that writes do not reach them.
3. No OpenBSD artifact, and no document under `docs/`, during the work.

### 4.3 Resources

The host and the work area of RFC 001. No new resource.

## 5. Design

Sections 5.1 and 5.2 of RFC 001 apply: the form of the record, the work area, and the verified local copy.

### 5.1 One result for every object

The comparison of VT-027 reads a reference list, a measurement, rules, and a deviation list. This task adds a second kind of rule, for an object that the reference does not hold.

| Object | Judged by | Fails when |
|---|---|---|
| In the reference | VT-027, unchanged | A difference has no rule and no register entry |
| Not in the reference | A rule of this task, or an entry of the deviation list | No rule and no entry accepts it |

A rule for an added object names: the mechanism, the path, the type, the access rights, the owner and group, the check of the content where one exists, and the place in the release sources that creates the object. The rules of VT-027 on patterns apply: a rule names one path, and a pattern is allowed only where the mechanism itself works on one.

A directory of programs, libraries, or shared data is **closed**. An object there that no file set holds passes only when it equals a member of an installed patch, or when a rule names exactly its path. No pattern reaches into a closed directory, so every other added object there fails. Rules of this kind are needed for the files that relinking leaves beside its products (section 5.2).

### 5.2 What a new installation holds

The table groups the 1,348 objects of state A by a first reading of their paths. It is not a result. The work establishes each assignment from the release sources.

| Group | Objects | First reading of the writer | What can be checked |
|---|---|---|---|
| Device nodes below `/dev` | 1,262 | The installer runs the script `MAKEDEV` of the sets. | Type, device numbers, access rights, and owner of every node, against what the same script creates in an empty directory of the guest |
| Keys and random seeds | About 15 | The start script creates the host keys of `sshd`, `iked`, and `isakmpd` and other secrets at the first start. | Existence, type, access rights, owner, and form. Never the content. |
| Output of the installer | About 20 | Files in `/etc` and `/var/db`, the home directory of the user from the skeleton directory of the sets, mail files | Content where the response file or a file of the sets determines it |
| Mount points | 4 | The disk layout of the installer | Type, access rights, owner |
| State of the running system | About 40 | Sockets, process files, databases that the start script rebuilds, the lease of the network interface, the mail queue | Writer, type, access rights, owner |
| Products of the relinking | 6 | The working files of the kernel relinking, the saved dynamic linker | Named in the record of VT-027, section 6.4 |

After the base patches there are 107 more: for each of the 35 patches a directory, a rollback archive, and a signature file below `/var/syspatch`, and the two files of a program that a patch adds. A file that a patch adds has to equal the member of the patch, as VT-027 requires for a file that a patch replaces.

### 5.3 Measurement

1. The guest measures and the host judges. The guest receives no reference and no rule.
2. The states A and B of VT-027 are used. A new measurement is made where this task needs a fact that the stored measurements lack, for example the device nodes that `MAKEDEV` creates in an empty directory.
3. A value that only a tool of the guest can compute is reported by the guest and compared by the host, as VT-027 does for the account databases.
4. Two starts of each state are compared, because many of these objects are written at every start.

### 5.4 Areas of a system

The record states for each area how the test treats it. The proposal:

| Area | Treatment |
|---|---|
| Directories of programs, libraries, and shared data of the base system and of X | Closed |
| `/etc`, `/var`, `/root` | Each added object needs a rule |
| `/dev` | The nodes that `MAKEDEV` creates, with rules for the nodes that a sign-in changes |
| `/tmp`, `/var/run` | Each object needs a rule by its writer |
| `/home` | The home directory of the user of the response file, from the skeleton directory |
| `/usr/local` | Only what the sets contain. Package files are non-goal 1. |

### 5.5 Demonstration that the test fails

Additions that the record has to show as "not explained", each ending the procedure with a failure status:

1. a program with set-user-ID in a closed directory;
2. a file in `/etc`;
3. a device node with other access rights, and an added device node with the numbers of a disk;
4. a file in `/usr/local/bin`;
5. a key file with wider access rights.

At least three of them are made in a guest, as run D of VT-027. The others may be shown on changed copies of a measurement.

### 5.6 The record

`validation/vt-044/record.md`, in the form of RFC 001, section 5.1. It contains the count of objects by result for both states, the table of the rules with their sources, the demonstration of section 5.5, the statement of section 5.4, and the limits.

## 6. Compatibility and migration

Not applicable. No product and no installation exists.

## 7. Security

Section 7 of RFC 001 applies completely: no administrator rights on the host, isolated guests, verified inputs, no secret in a guest, nothing private published. In addition:

1. **Keys of a guest stay in the guest.** The content of a private key, a seed, or a password file does not leave the guest for this task. What VT-027 already carries stays in the work area.
2. **No checksum of a key, a seed, or a password file is committed.** The committed evidence states for such a file only that it exists, with its type, access rights, owner, and size.
3. **Nothing that describes the host is committed**, as in Handoff H-001-04, section 10.

The threat model of the product does not change. The task makes one of its controls testable: an addition to the base system.

## 8. Operation

No effect. The work area stays temporary.

## 9. Verification

The evidence is the record. The architecture role reviews it against the exit evidence of VT-044 in KOS-PMG-04, section 3.6, with checks of its own, as for VT-027: the counts recomputed, the source of every rule read, and changed copies of the measurements tried against the test.

## 10. Alternatives

| Alternative | Why not |
|---|---|
| Judge only closed directories and ignore `/etc`, `/var`, and `/dev`. | A device node with other access rights, or a start file added to `/etc`, gives the same control over a system as an added program. |
| A list of allowed paths without checks and sources. | It records what one installation held. It cannot tell a file of the release from a file that was there when the list was made. |
| Compare with a second installation instead of with rules. | It shows that two installations agree. It explains nothing, and a change that is present in both passes. |
| Leave the task until a kulea OS system exists. | The rules for the unmodified release are the base of the deviation register. Without them the first kulea OS system cannot be tested. |

## 11. Risks and open questions

| No. | Risk or question | Effect | Handling |
|---|---|---|---|
| 1 | Files of packages are not judged. A kulea OS system installs packages. | The test stays incomplete for `/usr/local` | The record states the assignment through the package database as a design. The architecture role proposes a task to the project owner when the rig has packages (H-001-04). |
| 2 | Owners and access rights of device nodes change with a sign-in. | More rules, each with its source | A rule names the program that changes the node. |
| 3 | The content of many state files cannot be derived. | These files are checked by writer, type, access rights, and owner only | Stated as a limit, with the list of the files. |
| 4 | A pattern rule is written too wide. | An added object passes | The review tries additions inside every pattern. |
| 5 | Another response file gives other objects. | The rules hold for one installation | Stated as a limit, as in VT-027. |
| 6 | The amount of work is not estimated. | No date | The architecture role reports after the Handoff. |

## 12. Acceptance criteria

1. The record of VT-044 exists in the form of RFC 001, section 5.1, with the state Complete.
2. On state A and on state B, every object of the local filesystems has exactly one result, and none is "not explained".
3. Every rule names its mechanism, the attributes it requires, its check, and its source in the release.
4. The additions of section 5.5 are reported, and the procedure fails on each.
5. The evidence of VT-027 is unchanged when its own procedure is run again.
6. Every proposed consequence of the record is decided.
7. The committed files contain no private information of the host, no OpenBSD artifact, and nothing that section 7 excludes.

## 13. Work breakdown

One Handoff, H-002-01, in `handoffs/002-objects-outside-the-file-sets/`. It depends on H-001-03, which is complete. It is issued after this RFC is accepted. The guests of the rig run one at a time, so it is carried out when the rig is free of H-001-04.

## 14. Effect on documents and releases

| Document | Change |
|---|---|
| KOS-ARC-02, section 3.2 | The statement that the test does not yet judge objects outside the sets, and the mechanisms that this task adds to the table |
| ADR-0001, header | The result of VT-044 |
| `rfcs/README.md` | The state of this RFC |

## History

| Date | Change |
|---|---|
| 2026-12-10 | Proposed. |
| 2026-12-10 | Accepted by the project owner. Moved to `accepted/`. |
| 2026-12-10 | Section 5.1: the definition of a closed directory corrected by the architecture role. The accepted text allowed no rule in such a directory. That contradicted section 5.2: relinking leaves files there (`/usr/libexec/ld.so.save`, and the working files of the kernel relinking). |
| 2026-12-12 | Implemented. The record of VT-044 is complete and reviewed, and its consequences are decided with documentation baseline 1.0.3 (section 12). Moved to `done/`. |
