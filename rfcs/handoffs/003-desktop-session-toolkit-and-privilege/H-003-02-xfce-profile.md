# Handoff H-003-02 — Xfce profile integration (VT-015)

| Field | Value |
|---|---|
| Handoff | H-003-02 |
| RFC | [RFC 003](../../accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2 to 5.5, 5.7, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-015 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.4) |
| Issued by | Architecture role, 2026-12-14 |
| For | Implementation and testing role |
| Depends on | H-001-04: the session guest of VT-032 (`vt032-g`), the transfer of files, and the test through the accessibility interface |
| Review request | `.git-exclude/review-requests/H-003-02-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Show on OpenBSD 8.0, in the test rig, whether the Xfce profile operates as the documents describe it: a session that `xenodm(1)` starts through a configuration of the project, with its defaults, its session services, and its limits. Every item that a document or a decision asks of VT-015 gets one result.

## 2. Background

The documents describe the profile from sources, manual pages, and port files. None of it has been run. ADR-0009 is Accepted on the condition of this task, and ADR-0011 and ADR-0016 are decided at gate G1 with its results.

VT-032 has shown that an Xfce session from official packages runs in the rig and that a program of the session is operated through AT-SPI. That session used the configuration of the release. This task uses the configuration that the documents specify.

## 3. Requirements that apply

- RFC 003, section 5.2 (one result for every row), 5.3 (prototypes), 5.4 (what the virtual machine cannot present), 5.5 (inputs), 5.7 (measurements), and 7.
- The specification of the profile: KOS-ARC-04, sections 3 to 5 and 9; KOS-ARC-08, sections 3, 6, and 8; ADR-0009, ADR-0011, ADR-0016, and ADR-0030, each with its section 8.
- The supplement of BL-012, `.git-exclude/rules/project-instructions-openbsd-hosts.md`.

## 4. Scope

### 4.1 Change scope

1. The new directory `validation/vt-015/`: the record, the procedure files, the prototype of the profile configuration, and the evidence.
2. One row for VT-015 in `validation/README.md`.

### 4.2 Non-change scope

No file under `docs/`. No file of another validation task: the procedure files of the rig are imported. If a row needs a change of a file of the rig, write a question first (section 12). No image of an earlier task is written to: the guest of this task is a new image on a base.

## 5. Required work

### Design that is fixed

1. **The specification decides.** The prototype of WP-2 is written from the sections of section 3 and from nothing else. Where they leave a choice open, the record states the choice and why. Where they cannot be carried out as written, that is a finding: stop the row and report it (RFC 003, section 5.3, rule 2).
2. **No file of the base system is changed.** The configuration lives in the directories that the documents assign. The only change outside them is the service flags of `xenodm`, written through `rcctl(8)`. Row S-2 shows it.
3. **Variant A of the session** (KOS-ARC-04, section 5.1) is the configuration of this task: no session tracking. Variant B belongs to VT-013.
4. **An observation has an observer.** A row is shown by a program: the tools of the base system, the accessibility interface, or a capture of the display that the record names. A statement that someone saw it is no evidence.
5. **The rows are those of WP-4.** Do not add a row, and do not leave one out. A thing worth recording that fits no row goes to the observations.

### WP-1 Packages

Add to the local copy, with the procedure of the rig, what the rows need and the copy does not hold: Firefox ESR, which ADR-0030 proposes as the browser; the three candidates that ADR-0030 names for the audio and video player (`mpv`, `vlc`, `parole`); and their dependencies. Packages are verified in the guest by `pkg_add(1)`. State the list with sizes in the record.

ADR-0030 has not selected a player. The rows on the player are observed for each candidate. That is evidence for the selection and no selection.

### WP-2 The prototype of the profile configuration

Under `validation/vt-015/profile/`, with a script that installs it in the guest:

1. the four files of `/etc/kulea/xenodm` (KOS-ARC-04, section 4.2), with the session script of section 4.4. The session record programs belong to VT-012: here the startup and reset entries name the programs of the release, and the record says so;
2. the session start file of the profile and the directory of its defaults, at the location that KOS-ARC-08 assigns, ahead of `/etc/xdg` in the search path;
3. the defaults of KOS-ARC-04, section 3.3, as far as a row needs them: the panel layout, the screen lock, the notifications with their log, the appearance with the variant of increased contrast. Artwork is not part of this task: a plain background.

Rule 6 of RFC 001, section 5.1, applies: these files are evidence, not the start of the configuration package.

### WP-3 The guest

A new image on the base of the session guest of VT-032, with the packages of WP-1 and the prototype of WP-2, and a second account for row A-8. Record its disk state. The rows run from that state, on a snapshot.

### WP-4 The rows

**Sign-in and session start**

| Row | What is shown | Asked by |
|---|---|---|
| S-1 | `xenodm(1)`, started with service flags that name the configuration file of the project, presents the sign-in screen and starts the session of the profile | ADR-0011 §8.1; ADR-0009 §8.1 |
| S-2 | The nine default files under `/etc/X11/xenodm` have the checksums of the file sets after the configuration is installed and a session has run | ADR-0011, section 6, rule 2 |
| S-3 | The same on a Tier 1 reference machine | ADR-0011 §8.1 |
| S-4 | The fallback session for each documented key (F1, Ctrl+Return): one terminal, no desktop | ADR-0011 §8.2 |
| S-5 | After a session that ends at once, the sign-in screen returns | ADR-0011 §8.2 |
| S-6 | With the session program absent, the fail-safe client starts | ADR-0011 §8.2 |
| S-7 | The key combination of the access control action has no effect | ADR-0011 §8.3 |
| S-8 | A sign-in as root is refused | ADR-0011 §8.3 |
| S-9 | The sign-in screen contains no window other than the sign-in widget | ADR-0011 §8.3 |
| S-10 | The X server runs on the firmware frame buffer with the aperture setting of the release, which the record states | KOS-PMG-04 |

**Defaults**

| Row | What is shown | Asked by |
|---|---|---|
| D-1 | For each Xfce component of the profile: it reads a default from the directory of the profile, ahead of `/etc/xdg`. The components that need another mechanism are named | KOS-ARC-04 §3.3, item 4; KOS-ARC-08 §8 |
| D-2 | The same for the settings store of Xfce | KOS-ARC-08; KOS-PMG-04 |
| D-3 | A change by the user is stored in the home directory and takes precedence; no file under `/etc/xdg` of a package is changed | KOS-ARC-04 §3.3 |
| D-4 | Text size, the theme with increased contrast, and the animation setting reach a GTK 3 program of the session through the settings daemon | ADR-0024; KOS-ARC-04 §9 |

**Session services**

| Row | What is shown | Asked by |
|---|---|---|
| V-1 | The panel elements of FR-DSK-004 are present: application menu, window list, two workspaces, clock, and the indicators for network state, volume, and notifications | ADR-0009 §8.1 |
| V-2 | The battery indicator | FR-DSK-004 |
| V-3 | A notification sent through the notification interface of the session bus is shown, and the log lists it until it is dismissed | ADR-0009 §8.1; KOS-ARC-04 §5.3 |
| V-4 | The power manager runs, and what it presents in a guest without a battery | ADR-0009 §8.1; KOS-ARC-04 §5.1 |
| V-5 | Brightness control | KOS-PMG-04 |
| V-6 | The screen locker: lock on request, and the password is required to unlock | ADR-0009 §8.1 |
| V-7 | The session menu with its entries, and where the entries of variant A for Suspend and Hibernate are placed. The entries are shown to exist; their action belongs to VT-013 | KOS-ARC-04 §5.1 |
| V-8 | A start entry of the session runs a program at the start of the session | KOS-ARC-04 §9 |
| V-9 | A status item of a program appears in the status tray of the panel | KOS-ARC-04 §9 |

**Audio and capture**

| Row | What is shown | Asked by |
|---|---|---|
| A-1 | Playback from the browser through `sndio(7)`, with no sound server running | ADR-0016 §8.1; ADR-0030 §8.6 |
| A-2 | The same from each candidate of the player | ADR-0016 §8.1; ADR-0030 §8.6 |
| A-3 | Volume and mute from the panel change what is played | ADR-0016 §8.2 |
| A-4 | Whether the mixer presents the device control, and whether a selected USB audio device receives playback | ADR-0016 §8.2 |
| A-5 | The effect of the volume keys with a USB audio device selected | ADR-0016 §8.3 |
| A-6 | The effect of the volume keys with the internal device selected | ADR-0016 §8.3 |
| A-7 | Microphone capture in the browser after an administrator has turned recording on, with the confinement configuration of the browser package unchanged; and refused before | ADR-0016 §8.6 |
| A-8 | Camera capture in the browser, and no access of a second account to the camera during the session | ADR-0016 §8.6 |

**Resources and privilege**

| Row | What is shown | Asked by |
|---|---|---|
| R-1 | Memory in use after sign-in, in the standard variant of the virtual reference machine | ADR-0009 §8.2 |
| R-2 | Processor time of an idle session over a stated period | ADR-0009 §8.2 |
| R-3 | The processes and the system services that a default session starts | ADR-0009 §8.2 |
| R-4 | Which daemons of polkit, ConsoleKit2, and UPower run in the default session, and what starts each | KOS-ARC-04 §5.1; KOS-ARC-07 |
| R-5 | The set-user-ID and set-group-ID files that the package set of this guest adds to those of the file sets, each with its package | KOS-PMG-04 |
| R-6 | The authorization rules that the installed packages contain, each with its file and package, and for each whether it grants an action as root without authentication | ADR-0008 §8.10; KOS-SEC-03 |

Known before the work (RFC 003, section 5.4): S-3, V-2, V-5, A-6, and A-8 need what the rig does not have. Their result is "Not observable in the rig", with what is missing and what the guest does show (for A-8: the device nodes with their owner and mode). Do not answer them from sources.

### WP-5 Measurements

R-1 and R-2: at least five runs from the recorded disk state, with the range, and the moment of the reading stated (seconds after the session is ready, and how "ready" is recognized). R-2 over at least ten minutes of an idle session. Read with the tools of the base system in the guest.

The figures are those of a guest of the rig. They are no figure of a product and no budget (ADR-0009, section 7, item 8).

### WP-6 The record

`validation/vt-015/record.md`, in the form of RFC 001, section 5.1, with the coverage table of WP-4 in its section 2 or 6. The proposed consequences name, for each row that is "Shown not to hold" and for each finding of design rule 1, the statement of the document and the correction. A result that contradicts a fact of section 1 of ADR-0009 or ADR-0011 is marked as such: it is a reason to reopen the decision.

## 6. Required evidence

| Evidence | Content |
|---|---|
| For each row | The commands or the test program with their output; a capture only where the row rests on what the display shows |
| `profile/` | The prototype, as installed |
| The lists of R-3 to R-6 | As text files |
| The record | Coverage table, observations, differences, limits, proposed consequences |

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row of WP-4 has one result of RFC 003, section 5.2, and every row that is not "Shown" names what is missing or what was tried.
2. Every choice that the specification left open is stated in the record, and every place where it could not be carried out is a proposed consequence.
3. Row S-2 holds, or the record names the file that changed and why.
4. The measurements state runs, range, and method.
5. `sh validation/vt-032/90-check.sh` passes; the evidence of VT-032 and `sh validation/vt-044/98-evidence.sh` give the results that they gave before.
6. No capture shows anything but the display of the guest.

## 9. Prohibited shortcuts

1. Do not use the configuration of the release in place of the prototype, and do not edit a file under `/etc/X11/xenodm` or a file of a package under `/etc/xdg`.
2. Do not relax the confinement of the browser to make a row pass. A row that fails under it is a result.
3. Do not give the guest a network, a device of the host, or a file of the host that is not an input of section 5.5 of RFC 003. Pages, sound, and video are files that the task makes.
4. Do not start a sound server, polkit, or ConsoleKit2 by hand to make a row pass. What starts by itself is the observation.
5. Do not report a figure of one run as a typical value.
6. Do not answer a row of WP-4 from sources.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. A capture is looked at before it is committed.
2. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time.
3. Every wait has an end, stated in the procedure before the run. A run that passes it is stopped and recorded; it is repeated once at most, and only for a cause of the rig. A guest that stops answering is stopped at once and reported.
4. Figures of the host stay in the work area.
5. Accounts and passwords of the guest are test data and are stated in the record. The profile of the browser is made in the guest and holds nothing of a person.
6. The browser and the players are large programs from the network of packages. They run in the guest only.

## 11. Known risks

1. **The browser without a network** may wait for services at its start. State what it tried to reach (the log of the service of the rig, and the packet filter of the guest), and do not open a way for it.
2. **No sound input from a file.** The audio back end of QEMU that writes a file gives no input. If the guest has no input source without a device of the host, A-7 states what was shown (the permission, the refusal before it, a stream) and what was not (sound).
3. **The settings store of Xfce** may not read a directory ahead of `/etc/xdg`. That is what D-2 asks; a negative result is a result.
4. **The packages of the browser are large**, and its first start is slow in a guest. Plan the stages from recorded states.
5. **The specification is wide.** If WP-2 grows beyond what the rows need, stop and ask.

## 12. Questions and stop conditions

Stop and write a question when:

1. the specification cannot be carried out as written (design rule 1): report the place, and continue with rows that do not depend on it;
2. a result contradicts a fact of section 1 of ADR-0009 or ADR-0011: report it at once;
3. a row needs a change of a file of the rig, a package that the mirror does not hold, or anything of the host;
4. a guest stops answering;
5. an instruction of this Handoff contradicts RFC 003, RFC 001, or a document.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-003-02-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, with messages of the form `validation: VT-015 <what>`. The prototype of WP-2 is a commit of its own, before the first run that uses it.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. The review is answered in `.git-exclude/reviewed/H-003-02-review.md`.

## 14. Corrections after the review

Three instructions of this Handoff were wrong. The review of 2026-12-14 corrected them, and the text above is left as it was issued.

1. **Design rule 2** (section 5). The changes outside the assigned directories are the service settings of the default service set ([KOS-ARC-07](../../../docs/src/architecture/network-services.md), sections 2.2 and 2.3), each written through `rcctl(8)`: the flags of `xenodm`, `messagebus` on, `apmd` on. The rows that depend on these services were run again in a guest that has them.
2. **Row A-7** said that capture is "refused before" an administrator turns recording on. ADR-0016, section 1, fact 6, states silence and no error, and that was observed.
3. **Row V-1** named the indicator of the network state as an element of the panel. The Session Agent supplies it (KOS-ARC-04, section 5.8), and it does not exist yet.

The record of VT-015 holds the addition that followed, in its section 6.6.
