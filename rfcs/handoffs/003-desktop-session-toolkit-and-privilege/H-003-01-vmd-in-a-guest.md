# Handoff H-003-01 — `vmd(8)` on the build host, functional part

| Field | Value |
|---|---|
| Handoff | H-003-01 |
| RFC | [RFC 003](../../accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2, 5.8, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-032, addition (`validation/vt-032/record.md`, O-68; ADR-0019, section 8, item 2) |
| Issued by | Architecture role, 2026-12-12 |
| For | Implementation and testing role |
| Depends on | H-001-05: the build host `vt032-build`, the test port, and the procedure files of step 3 |
| Review request | `.git-exclude/review-requests/H-003-01-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Replace the provisional statement on `vmd(8)` in the record of VT-032, which rests on sources alone, by observations: a guest of `vmd(8)` on OpenBSD 8.0 is installed, started, stopped, and reached by a program, and it builds the test port under the rules of the build host. Build times are not a result of this Handoff.

## 2. Background

The record of VT-032 lists in O-68 what a build host needs of `vmd(8)` and what the sources say to each need. Nothing of it was run, because the rig keeps the virtualization extension of the host away from its guests.

On 2026-12-12 the architecture role started the guest `vt027-a` once, outside the rig, without a network and without a write to its image, and with the virtualization extension and the paging feature that `vmm(4)` needs ("nested or extended paging", `vmm(4)`) passed to it. `vmm(4)` attached and reported a mode. With the extension alone, without the paging feature, it attached and reported the mode "unknown". That `vmd(8)` starts a guest there was not tried.

The kernel of an installed guest of the rig writes to the display. The boot loader accepts `set tty com0` typed on the serial port, and the kernel then writes to the serial port.

## 3. Requirements that apply

- RFC 003, section 5.8 (the design), section 5.2 (one result for every row), and section 7, in particular items 5 and 6.
- RFC 001, section 5.1 (form of a record, rules 1 to 7), section 5.2, and section 7.
- The supplement of BL-012, `.git-exclude/rules/project-instructions-openbsd-hosts.md`.
- The rules of the build host that the record of VT-032 established (O-57 to O-75).

## 4. Scope

### 4.1 Change scope

Files under `validation/vt-032/` only:

1. `30-guest.sh`: one new option (WP-1).
2. New procedure files and new evidence files for this addition.
3. `90-check.sh`: the search of WP-7.
4. `record.md`: a new section, and the header.

### 4.2 Non-change scope

No file under `docs/`. No file of another validation task. No other change to a file of the rig. The image `vt032-build.qcow2` and every other image of an earlier task: the work uses images that have them as their base (WP-2).

## 5. Required work

### Design that is fixed

1. **The variant is an option, and nothing else changes.** Without the new option, `30-guest.sh` prints the same command line as before, byte for byte. With it, only the processor argument differs.
2. **The host is not named.** The option passes the virtualization extension that the host offers and its paging feature. The procedure file finds out which extension that is; it names both in its text and prints neither as a result. No file that is committed lets a reader tell which of the two the host has (WP-7).
3. **The outer guest is the build host as VT-032 left it**, started from an image that has `vt032-build.qcow2` as its base. What this Handoff changes in it is listed in the record: the service of `vmd(8)`, its configuration, the rules of the packet filter, and the files of the inner guest.
4. **The inner guest is installed from the same verified files** as every guest of the rig, which the outer guest receives from the service of the rig and serves on.
5. **One guest of QEMU at a time.** One inner guest at a time.

### WP-1 The variant of the guest definition

Add the option `nested` to `30-guest.sh`. Show design rule 1 with a comparison of the printed command lines, kept in the work area, and state the result in the record.

### WP-2 The outer guest

Start the build host with the option, from a new image on the base `vt032-build.qcow2`, with a second disk for the files of the inner guest. Record whether `vmm(4)` attaches with a mode (yes or no; not the name), and enable `vmd(8)`. State the memory and the processors of the outer guest.

### WP-3 The inner guest

Install OpenBSD 8.0 in a guest of `vmd(8)`, without manual input, as O-68 describes it from the sources: the installation kernel started by `vmd(8)`, the answers from a response file, the file sets from the outer guest. Then start the installed system.

The BIOS image of `vmd(8)` is a firmware file that `fw_update(8)` installs; it is not in the local copy. **Do not retrieve it until the review file says that the project owner has agreed** (section 12, item 2). Until then, do the rows that need no firmware: `vmd(8)` starts a kernel of OpenBSD directly.

### WP-4 The rows

Observe each row. A row has one result of RFC 003, section 5.2.

| Row | What is shown |
|---|---|
| V-1 | `vmm(4)` attaches with a mode in the outer guest, and `vmd(8)` starts |
| V-2 | An inner guest with two processors: what it reports |
| V-3 | The memory of an inner guest: a stated size, and what limits it (`datasize` of the class of `vmd`) with a start above the limit |
| V-4 | A disk in the format `raw` and one in `qcow2` |
| V-5 | A start from a recorded disk state: an image made with `vmctl create -b`, and the base unchanged after the run (by checksum) |
| V-6 | The network of the inner guest: `local interface`, with the address from `vmd(8)` |
| V-7 | How the network is cut off: the rules of the packet filter of the outer guest with which the inner guest reaches the service of the outer guest and nothing else, with an attempt to another destination that is refused and logged |
| V-8 | The installation without manual input (WP-3) |
| V-9 | The console of the inner guest, and a log of it that a program writes |
| V-10 | Start, stop, and wait by a program (`vmctl start`, `stop -f -w`, `wait`), with the status of each, and what happens to a running inner guest when the outer guest shuts down |
| V-11 | The start of a kernel without the BIOS image; and, after the agreement of WP-3, the start of the installed system from its disk with the BIOS image |
| V-12 | The inner guest builds the test port of VT-032 through the ports infrastructure, under the separate fetch and build accounts, with the packet filter rule of the release in place; the package is installed, runs, and is removed |

For V-12, repeat in the inner guest the attempt of the build account to retrieve a file, as `96-build.py` makes it in the outer guest, and record that it is refused.

### WP-5 What the rows do not show

State in the limits: that the inner guest ran inside a guest of QEMU; that no time of this Handoff is a time of a build host; what was not tried (more than one inner guest, a guest with another operating system, a long build).

### WP-6 The record

1. A new section in `validation/vt-032/record.md`, after the existing observations, with the procedure, the coverage table, the observations with their evidence, the differences, and the limits.
2. The statement on `vmd(8)` rewritten from the observations, as a proposed consequence. O-68 stays as it is: it is the record of what the sources say. The new section says for each need whether the observation agrees with it.
3. The proposed consequences for KOS-OPS-01, section 4.2, and for ADR-0019.
4. The header names the addition with its date. The state stays Complete.

### WP-7 The publication check

Extend `90-check.sh` so that it fails when a committed evidence file of this addition contains a name of a virtualization extension, of a paging mode, or of the mode that `vmm(4)` reports, or a line of the kernel messages that lists the features of a processor. The procedure that copies evidence out of the work area replaces such a line by a marker that says a value was withheld. Show with one changed copy that the check fails on such a line.

The text of the record and of the procedure files may name both alternatives side by side. It never says which applies.

## 6. Required evidence

| Evidence | Content |
|---|---|
| The comparison of WP-1 | Stated in the record; the command lines stay in the work area |
| One evidence file for each row V-1 to V-12 | The commands in the guests and their output, filtered as WP-7 requires |
| The configuration | `vm.conf`, the rules of the packet filter, the response file of the inner guest |
| The record | Section, coverage table, limits, proposed consequences |

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row V-1 to V-12 has one result, and every row that is not "Shown" names what is missing or what was tried.
2. Without the option `nested`, the command line of a guest is unchanged.
3. The image `vt032-build.qcow2` has the checksum that it had before the work.
4. `sh validation/vt-032/90-check.sh` passes, and it fails on the changed copy of WP-7.
5. The checks of the earlier evidence of VT-032 and `sh validation/vt-044/98-evidence.sh` give the results that they gave before.
6. No committed file states a time as a property of `vmd(8)`.

## 9. Prohibited shortcuts

1. Do not pass the processor of the host to a guest as it is (`-cpu host`), and do not use another processor model than the one of the rig.
2. Do not answer a row from the sources when the observation fails. The row is then "Not determined", with what was tried.
3. Do not give the inner guest a way to the outer network, and do not relax the isolation of the outer guest.
4. Do not change the host: no module parameter, no setting, no package.
5. Do not copy the root line of `pf-strict.conf` into the rules of a guest that builds (supplement of BL-012).
6. Do not retrieve a file from the network, except under section 12, item 2.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit.
2. Every run of a guest goes through the heat guard, at the lowest priority, as the supplement of BL-012 states. The resource rules are not relaxed. A guest inside a guest is heavy: plan short steps from recorded disk states, so that a pause costs one step and not the run.
3. Figures of the host stay in the work area: load, temperatures, the pauses of the guard, and the clock rate that a guest reports.
4. Passwords and keys of the guests are test data and are stated in the record. No file of the host enters a guest but the verified files of the local copy and the files of the procedure.

## 11. Known risks

1. **`vmd(8)` may not start a guest inside a guest of QEMU**, or the inner guest may stop. Then V-1 is the result, the others are "Not determined", and the record states the messages.
2. **The memory of the outer guest** limits the inner guest. If 4,096 MB do not suffice, the outer guest may get up to 8,192 MB (`KULEA_RIG_MEMORY`); state the value.
3. **The free space of the build host** is small. The files of the inner guest belong on the second disk.
4. **A long pause of the guard** can end a wait of a procedure. Wait for a state, not for a time, where the rig can.

## 12. Questions and stop conditions

Stop and write a question when:

1. `vmm(4)` does not attach with a mode in the outer guest, or `vmd(8)` starts no guest: report at once;
2. the work reaches the BIOS image of `vmd(8)`. It needs a retrieval from the firmware server that `fw_update(8)` of the release names, which the tasks have not used before. The architecture role asks the project owner and writes the answer, with the rules of the retrieval, into the review file;
3. a step would need a change of the host, or administrator rights on it;
4. an evidence line cannot be published without showing the processor of the host, and the row cannot be shown without it;
5. an instruction of this Handoff contradicts RFC 003, RFC 001, or a document.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-003-01-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files under `validation/vt-032/`, with messages of the form `validation: VT-032 <what>`.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. The review is answered in `.git-exclude/reviewed/H-003-01-review.md`.
