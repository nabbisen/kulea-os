# ADR-0012: Installation architecture

| Field | Value |
|---|---|
| Decision ID | ADR-0012 |
| Title | Installation architecture |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G2 |
| Result of VT-010 | 2026-12-28, by computation from the package index of OpenBSD 8.0 and in a guest of the test rig, with a working set of packages (record of VT-010). Section 7, item 3: the working set is 1,370.6 MiB of package files, between 1,059.9 and 2,069.2 MiB with other candidates of the open functions of ADR-0030, and the file sets of the release are 793.4 MiB. Between 4,137 and 5,147 MiB of the 7,000 MiB of NFR-PRF-003 remain for the installation environment and the rest of the image, which this task did not measure. Section 7, item 8: the automatic layout of the baseline release, which the standard installer path uses, gave `/usr/local` 4.67 GiB on a disk of 40 GB, less than the working set needs with room for an update (header of ADR-0013). What follows for that path is not decided. |
| Result of VT-001 | 2027-01-01, on OpenBSD 8.0 in guests of the test rig, with a prototype of the installation back end (record of VT-001). Section 8, item 1: shown. Item 2: **shown not to hold with the file tree of item 1.** With that tree unchanged the script cannot complete in a changed root: the kernel refuses `mknod(2)` for a device node to a process whose root directory was changed, and the script ends when it makes the device nodes of the root disk, before it writes to the target. By a decision of the project owner of 2026-12-30 one replacement was tried: the name `sbin/mknod` of the tree is a program of the prototype that has the node made outside the changed root. With it the script completes, and the results of the other items are observed with it. With the replacement item 2 is shown, and for the encrypted system it is shown when the volume stays assembled after a completed installation; released with a detach, as KOS-ARC-05, section 3.3, had it, the encrypted system did not start by itself, and that section is corrected. The durations of the steps are recorded. Items 3 to 7: shown; for item 6 the prototype refused a changed or absent signed list itself, before the script was started, so that what the script does with such a list was not observed. Item 8: shown; started all the same, with the volume on another disk, the script installs without encryption and reports success (header of ADR-0013). Not among the items: at the securelevel of the environment guest `installboot(8)`, as the script calls it, writes no boot entry to the firmware (KOS-ARC-05, section 6.1). The limits: one release, one virtual machine, and an environment whose root filesystem is written to; an environment on a medium that is not written to is the subject of VT-002. Whether the decision takes the replacement over is not decided: it is not one of the three cases of rule 12, and it is matter 15 of KOS-PMG-02, section 7. The text below is as it was proposed. |
| Result of VT-033 | 2027-01-02, in the test rig, with a test image that a prototype assembled (record of VT-033, rows M-2, S-2, and S-4). Section 7, item 4, its last sentence: the test image started through legacy BIOS firmware with the boot programs of the base file set and reached the first question of the installer of the baseline release, and the start wrote nothing to the image. No physical computer was tried, and nothing was installed in that way. |

## 1. Context

Use case UC-01 requires that a person installs kulea OS through a graphical workflow, without a command-line session ([KOS-FND-03](../foundation/users.md)). ADR-0001 requires that the base system is installed from the official file sets by the mechanisms of OpenBSD. This decision selects the way in which a graphical workflow and the OpenBSD installer are combined. It depends on ADR-0001, ADR-0013, and ADR-0020.

The following verified facts bear on the choice. They describe the installation script of the 8.0-current source tree, revision 1.1294. VT-039 verified them against the release, whose revision 1.1292 has the same question texts. Two cited lines differ without effect on a stated fact: the quoting of a mail subject and the pattern that inserts `wxallowed`.

1. **Installer environment.** The OpenBSD installer runs from the RAM disk kernel `bsd.rd` ([S-OB-FAQ-INSTALL]). On amd64 the RAM disk holds 7360 blocks of 512 bytes, and the kernel attaches its display through the `vga` and `efifb` console devices and contains no kernel mode setting graphics driver ([S-SRC-RAMDISK-AMD64]). The RAM disk contains the installation script, its machine-dependent part, and the programs that the script runs, which are links to one combined program file. It contains no X server and no GUI library, so a graphical toolkit program cannot run in the stock installer environment. This is platform constraint PC-6.
2. **Unattended mode.** The script accepts a response file of lines of the form `question = answer` ([S-MAN-AUTOINSTALL]). Started with the options `-af` and a file, it copies the file to `/tmp/ai/ai.conf`, performs the installation, creates the marker `/tmp/ai/ai.done` on completion, and exits to its caller. The automatic restart of an unattended installation is performed by a separate outer process of the script, not by this form ([S-SRC-INSTALL-SUB]).
3. **Answer matching.** An answer is used for a question when its key equals a part of the question text that is delimited by blanks, compared without regard to case. A used line is removed, so that a question asked twice consumes two lines in order. A question without an answer receives its default, and without a default the script stops. A yes-or-no question has the default "no" unless the script names another one, as it does for the start of `sshd(8)`, whose default is "yes". Leading and trailing blanks of an answer are dropped by the parser, and the format has no escape mechanism ([S-SRC-INSTALL-SUB]).
4. **Secrets.** A password answer is accepted as plain text, as a bcrypt hash, or as 13 asterisks, which disable password login for the account. The script passes a plain-text password to `encrypt(1)` as a command argument and uses a hash unchanged ([S-MAN-AUTOINSTALL], [S-SRC-INSTALL-SUB]). The disk passphrase is given in the response file as plain text and is passed to `bioctl(8)` on standard input (PC-8). The script records questions and answers in a log that is mailed to root on the installed system, and it does not record passwords and passphrases there ([S-SRC-INSTALL-SUB]).
5. **Verification of sets.** The script fetches `SHA256.sig` from the set directory, verifies it with the base key of the release, and compares the checksum of every selected set with the verified list before extraction. When the signature file is absent, when its verification fails, or when a checksum differs, it asks whether to continue. In unattended mode an unanswered question of this kind stops the installation ([S-SRC-INSTALL-SUB]). The official installation images carry the sets without `SHA256.sig` ([S-SRC-IMG-AMD64], [S-SRC-ETC-MAKEFILE]). This is PC-7.
6. **Site set.** A set named `siteNN.tgz` in the set directory is offered, is not preselected, and is extracted after all other sets. It is not part of the checksum list signed by OpenBSD, so the script asks for it "Checksum test for siteNN.tgz failed. Continue anyway?" and afterward "Unverified sets: siteNN.tgz. Continue without verification?". An executable `/install.site` in the installed system is run at the end of the installation with its root changed to the installed system. When it ends with a non-zero status, the script stops with an error and does not create its completion marker ([S-SRC-INSTALL-SUB], [S-MAN-INSTALL-SITE]).
7. **Assumptions of the script about its environment.** The script starts by forcibly unmounting all filesystems except the root filesystem. It uses the fixed paths `/mnt`, `/mnt2`, `/tmp/i`, and `/tmp/ai`, creates device nodes in `/dev`, sets the host name and the console keyboard encoding of the running system, configures the loopback interface, takes the swap partition of the target disk into use, and starts background jobs. It takes hardware information from the messages of the running kernel. One notice that it evaluates is printed by RAM disk kernels only: the notice that a graphics device needs the aperture driver, which leads to the question about the X Window System and, for the answer "yes", to the setting `machdep.allowaperture=2` on the installed system ([S-SRC-INSTALL-SUB], [S-MAN-UMOUNT], [S-SRC-VGA-APERTURE], [S-MAN-XF86]).
8. **Encryption step.** The script creates the `softraid(4)` CRYPTO volume itself when the response file selects it, and it skips this step without an error when a `softraid(4)` volume is already assembled ([S-SRC-INSTALL-SUB]).
9. **Standard system on removable media.** The start script of the base system remounts the root filesystem for writing and writes to it at every start: a link to the started kernel, the message of the day, the cache of the run-time link editor, and the relinked libraries and kernel ([S-SRC-RC], [S-SRC-REORDER-KERNEL]). The standard kernel has the memory filesystem and has no union or overlay filesystem ([S-SRC-KERNCONF], [S-SRC-TREE]).
10. **RAM disk extraction.** `rdsetroot(8)` extracts the filesystem image of the RAM disk from a kernel file ([S-MAN-RDSETROOT]).
11. **Firmware.** The script installs firmware archives that lie at the top level of the set medium with `fw_update(8)`, giving the files as arguments, and `fw_update(8)` does not verify files named as arguments. With the option `-p` and a directory, `fw_update(8)` verifies the signed checksum list of the directory and every archive against it ([S-SRC-INSTALL-SUB], [S-SRC-FW-UPDATE], [S-MAN-FW-UPDATE]). Firmware on the media does not enable a device during installation ([S-OB-FAQ-INSTALL]). This is PC-9.
12. **Other tools.** The ports tree of the baseline contains no graphical installer framework ([S-PORTS-TREE]). `sysupgrade(8)` prepares the unattended upgrade of an installed system. It has no installation function and creates no account ([S-MAN-SYSUPGRADE], [S-SRC-SYSUPGRADE]).
13. **Original drafts.** The first draft proposes a graphical or semi-graphical installer modeled on the graphical installers of other operating systems and, as a fallback, scripting around the upgrade tool to create one user. The second draft proposes a graphical front end to the response file interface, started from a general-purpose live desktop session, with a passphrase or a USB key disk.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| UC-01, O-1 | Installation through a graphical workflow on Tier 1 hardware. |
| FR-INS-001 to FR-INS-010 | Start of the Installer, language and keyboard, hardware summary, disk selection, confirmation, encryption, passphrase guidance, account and identity. |
| FR-INS-011 to FR-INS-014 | Installation without network access, unmodified verified base system, verified packages, firmware from the media. |
| FR-INS-015 to FR-INS-018 | Progress, failure reporting, repeatable installation, handling of secrets. |
| FR-INS-019 to FR-INS-022 | Remote login disabled, standard installer path on the media, default layout, minimum resource check. |
| FR-BKP-008 | The media provide recovery with the installer environment of the baseline release. |
| NFR-SEC-004, NFR-SEC-007 | Everything installed is verified with `signify(1)`. Secrets are not written to logs, arguments, environment, temporary files, or other persistent storage. |
| NFR-REL-001, NFR-REL-006 | Interruption has a defined outcome. Success is reported only after read-back. |
| NFR-CMP-001 | The installed base system equals the official file sets. |
| NFR-PRF-001, NFR-PRF-003 | The installation environment runs within the minimum memory size. The image does not exceed 7,000 MiB and installs without network access. |
| AX-014, AX-015 | The Installer is operable by keyboard, with enlarged text and high contrast, and should offer speech output. |
| HW-001 | Tier 1 machines start the media through UEFI firmware. |
| DP-1, DP-2, DP-6, DP-8, DP-13 | Use of the upstream installer, reuse, least privilege, defined failure outcomes, adoption cost. |

## 3. Alternatives considered

**A. Standard installer path.** The media start the text installer of OpenBSD. The user answers its questions with documented answers. A site set applies the kulea OS configuration and installs the packages, and the graphical workflows begin with the Setup Assistant after the first sign-in. This path is on the media under every alternative (FR-INS-020), and it is the only path on arm64 (ADR-0003).

**B. Two-stage installation with a modified RAM disk.** A graphical front end runs in a live environment and collects the choices. It writes a response file into the RAM disk of the `bsd.rd` on the media, which is the documented location for a response file, and restarts the computer into that kernel. The unmodified script then installs unattended and restarts into the installed system.

**C1. Single-stage installation from a live installation environment.** The media start a single-purpose installation environment on the standard kernel. The graphical Installer (KC-01) runs without privilege and passes a validated installation plan to the installation back end (KC-02), which runs as root. The back end extracts the unmodified installer file tree from `bsd.rd` into a memory filesystem, writes the response file there, and runs the unmodified script in a changed root with the options of fact 2. The second original draft proposes this mechanism inside a general-purpose live desktop. The scope of the live environment is decided separately in ADR-0023.

**D. Installation back end authored by the project.** A program of the project partitions the disk, creates the volume and the filesystems, extracts the sets, installs the boot loader, and writes the configuration, without the OpenBSD installation script.

**E. Graphical installer of another operating system.** The project ports a graphical installer framework that was written for another operating system and adapts it to OpenBSD. This is the first proposal of the first original draft.

**F. Scripting around the upgrade tool.** The project scripts `sysupgrade(8)` to produce an installation with one user. This is the fallback proposal of the first original draft.

## 4. Technical and security evaluation

### 4.1 Alternatives E and F

Alternative F has no basis in the tool. `sysupgrade(8)` operates on an installed system and has no installation function (fact 12). The function that the draft intends, an installation that creates a user without interaction, is the response file interface of the installer, which alternatives A, B, and C1 use.

Alternative E supplies a front end and requires an installation back end for OpenBSD disks, volumes, and file sets, because the baseline offers none for such a framework (fact 12). It is therefore alternative D with an additional ported dependency, and it is evaluated with D.

### 4.2 Comparison

| Criterion | A. Standard path | B. Two stages | C1. Live environment | D. Own back end |
|---|---|---|---|---|
| Installation script | Unmodified, in its own environment. | Unmodified, in its own environment. | Unmodified, in a changed root under the standard kernel, outside the environment it was written for (fact 7). | Not used. The project reimplements its function. |
| Graphical workflow (FR-INS-001 to FR-INS-010) | None. Text questions in English. | Graphical for the choices. Text output during the installation itself. | Graphical throughout, including progress and failure reporting. | Graphical throughout. |
| Disk passphrase (FR-INS-018, NFR-SEC-007) | Typed at the prompt of `bioctl(8)`. Never in a file. | Written in plain text into the kernel file on the media and kept there across the restart (fact 4). | Held in a response file on a memory filesystem for the duration of the run. | Passed to `bioctl(8)` by the back end. |
| Identification of the target disk | Chosen by the user in the installer. | Chosen under one kernel and used under another after a restart. Each kernel assigns device names at its own start, and an empty disk has no disklabel identifier by which the script could be told the disk. | Chosen and used under the same running kernel. | As C1. |
| Media modified by a session | No. | Yes. The kernel file on the media is rewritten for each installation. | No. The environment keeps session data in memory. | No. |
| Verification of sets (FR-INS-012) | By the script, with the signature file that the kulea media carry. | As A. | As A, with the answers for the site set as the only exceptions (fact 6). | Reimplemented by the project. |
| Result equals a standard installation (NFR-CMP-001) | By construction. | By construction. | Expected, because the same script runs. Shown by the base conformance comparison. | Must be shown for every release, for every difference in behavior of the reimplementation. |
| Progress and failure reporting (FR-INS-015, FR-INS-016) | Text output of the script. | Text output in the second stage. No graphical report of a failure. | The back end reads the output of the script and its completion marker. | Direct. |
| Accessibility (AX-014, AX-015) | Text console without enlargement, contrast selection, or speech. | As A during the second stage. | Toolkit accessibility in the installation environment. | As C1. |
| Privileged project code | The site script. | The front end, which rewrites the kernel file, and the site script. | The back end, which validates a plan, generates two files, and supervises one program, and the site script. | A complete installer running as root. |
| New work per OpenBSD release | Review of the documented answers. | Review of the questions and of the RAM disk handling. | Review of the questions, of the extracted file tree, and of the assumptions of fact 7. Start configuration of the installation environment. | Tracking of every change of the installation script and of the tools it calls. |
| Unknowns before commitment | Package installation from the site script under the RAM disk kernel. | Disk identification across the restart. | Behavior of the script in a changed root. Construction of a live environment that leaves the media unchanged. Image size, start time, and memory use. | None of feasibility. The cost is known to be the highest. |

### 4.3 Security evaluation

1. **Trust boundary.** In C1, the boundary between the installation environment and the target disk (TB-6) is crossed by one message, the installation plan, from an unprivileged graphical program to the back end. The back end treats the plan as untrusted input. Because the response file format has no escape mechanism (fact 3), a value that contains a line break could add an answer of its own. The back end therefore accepts only values from a specified character set and of specified length for every field, and the response file generator is a pure function verified at assurance level AL4 (KC-02).
2. **Secrets.** In C1, the account password leaves the Installer only as a bcrypt hash, so that the script uses it unchanged and no plain-text password reaches a file or an argument list (fact 4). The root answer is the value of 13 asterisks. The disk passphrase has to be present in the response file as plain text (PC-8). It is confined to a memory filesystem inside the changed root, and the file is overwritten and removed when the script ends. The environment has no swap device of its own. The script takes the swap partition of the target into use near its end, and the swap encryption of the kernel stays enabled, so that no page reaches a disk in clear text ([S-MAN-SYSCTL2]). Alternative B cannot meet FR-INS-018, because the same file has to survive a restart on persistent storage. Alternative A never stores the passphrase.
3. **Verification.** In A, B, and C1 the official sets are verified by the script against the checksum list signed by OpenBSD, which the kulea media carry in addition to the sets. The site set is outside that list. In C1 the back end verifies the site set against a checksum list signed with the kulea media key before it starts the script, and the response file contains the two answers of fact 6 with the name of the site set in their keys, so that they match no question about an official set. In A the user gives these two answers, and the integrity of the site set rests on the verification of the whole image before it is written (PC-7).
4. **Silent omission of encryption.** Because of fact 8, an installation with encryption selected can complete without an encrypted volume. The back end checks the precondition before the run and the resulting volume afterward (ADR-0013, section 6, rule 11).
5. **Firmware.** The script's own handling of firmware on the set medium is without verification (fact 11). The kulea media keep firmware in a separate directory with the checksum list signed by OpenBSD, and the site script installs it with `fw_update -p`, which verifies it.
6. **Limits.** None of the alternatives authenticates the installation environment at start. A person who can alter the media after their verification controls the installation. The verification of the image before writing is the control, and its limits are stated in [KOS-SEC-06](../security/supply-chain.md).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | A, B, and C1 run the installation script unmodified. C1 runs it outside its own environment, which is a use that OpenBSD does not document. The dependency is recorded as entries UI-01 to UI-04 of the upstream interface inventory and is the subject of VT-001. D replaces the script. |
| DP-2 Reuse before authoring | C1 authors a front end, a supervising back end, and the start configuration of the installation environment. D authors an installer. E adds a ported framework to D. |
| DP-4 One clear workflow for each task | C1 gives one graphical workflow from the first screen to the restart. B changes its interface in the middle. A is a text dialog. |
| DP-5 Safe defaults, explicit changes | In C1 nothing is written to a disk before the distinct confirmation, and the default answers of the workflow lead to an encrypted system. |
| DP-6 Least privilege | In C1 the graphical program runs without privilege, and the privileged back end has one input. |
| DP-8 Fail safe, stay recoverable | In C1 the back end knows whether the script completed and which step failed, and can start again on the same disk. A is the recovery path for every other alternative. |
| DP-11 Accessibility and localization from the start | Only C1 and D provide an accessible, localized installation. |
| DP-13 Sustainable pace with upstream | A has the lowest adoption cost. C1 adds the review of the script's assumptions and the installation environment for every baseline. D has the highest cost. |

## 5. Maintenance implications

Under C1 the project maintains three things in addition to the standard installer path: the Installer, the installation back end, and the start configuration of the installation environment. For every baseline release, the baseline adoption procedure ([KOS-ARC-02](../architecture/openbsd-integration.md), section 5) repeats the conformance tests of UI-01 to UI-04: the question texts, the invocation and completion contract, the content of the RAM disk, and the handling of the site set. A changed question text is found by a mechanical comparison before the release and is corrected in the response file generator.

The installation environment is not an installed kulea OS system and is not subject to NFR-CMP-001. It is assembled from official file sets and packages, but it needs a start configuration of the project, because the stock start script writes to the root filesystem (fact 9). This start configuration is reviewed against the start script of every new baseline. Its extent is an output of VT-002.

The standard installer path costs little to keep: the site set and its script serve both paths, and the documented answers are reviewed against the question list that UI-01 already maintains. Alternative D would require the project to follow every change of a script of several thousand lines and of the tools it calls, and to demonstrate for each release that the result still equals a standard installation.

## 6. Selected approach

**Recommendation:** A graphical front end that drives the unmodified OpenBSD installation script with a generated response file, with the standard text installer always available on the media.

The approach is alternative C1 with alternative A as a permanent second path. Its rules are:

1. **Installation environment.** The amd64 media start a single-purpose installation environment on the standard kernel of the baseline release. Its root filesystem is used read-only, and all data of a session is held in memory filesystems. It has no swap device of its own, keeps the swap encryption of the kernel enabled, and configures no network interface (ADR-0023).
2. **Separation.** The Installer (KC-01) runs as an unprivileged account of the installation environment. The installation back end (KC-02) runs as root. The Installer sends one installation plan. The back end validates every field of the plan against the specification of [KOS-ARC-05](../architecture/install-boot-storage.md), section 3, and rejects the plan as a whole on any violation.
3. **Unmodified installer.** The back end verifies the `bsd.rd` of the media against the checksum list signed by OpenBSD, extracts its RAM disk image with `rdsetroot(8)`, and copies the file tree into a memory filesystem. No file of the tree is changed. The back end adds only the two working directories that the profile of the RAM disk creates, the response file, and the `disklabel(8)` template.
4. **Run.** The back end runs the script in a changed root with the unattended options and the response file, captures its output, and waits for it. Completion is the presence of the completion marker together with the read-back of ADR-0013, section 6, rule 11.
5. **Response file.** The response file is generated from the plan by a pure function. It answers every question that the script asks on the supported configurations, explicitly, including questions whose default would be acceptable. It gives the account password as a bcrypt hash and the root password as the value that disables password login. It configures no network interface and answers that `sshd(8)` is not started (FR-INS-019). Where the question about the X Window System is asked, both installation paths answer "no", so that the aperture setting keeps its default in every installation (KOS-ARC-05, section 3.4).
6. **Sets and site set.** The sets are read from the media. The response file contains no answer that lets an unverified official set pass. The site set is verified by the back end before the run and admitted by the two answers that name it.
7. **Packages, firmware, and configuration.** The site set contains the kulea trust anchors and the script `install.site`. The script installs the default package set from the media with `pkg_add(1)`, which verifies the package signatures, installs firmware from the media with `fw_update -p`, and applies the default configuration (KC-12). Both installation paths use the same site set.
8. **Secrets.** The disk passphrase and the response file exist only in memory and on the memory filesystem of the changed root. The back end overwrites and removes the response file and unmounts the memory filesystem when the script ends, whatever the outcome. Neither the Installer nor the back end writes a secret to a log, an argument list, or an environment.
9. **Failure.** When the script ends without the completion marker, the back end reports the failed step, derived from the output of the script, and whether the target disk was written. It then releases the target disk by unmounting its filesystems and detaching the volume, so that a new installation starts without manual cleanup (FR-INS-016, FR-INS-017). The back end does not end a running script on its own. A script that produces no output for longer than the limit of its current step is ended only on the decision of the user, and the outcome is a failure.
10. **Standard installer path.** The stock `bsd.rd` is on the same media and is started by a documented selection at the boot loader. The documented procedure and its limits are specified in KOS-ARC-05, section 10. This path is the installation path on arm64 and the recovery environment of FR-BKP-008.
11. **Condition of acceptance.** This decision is accepted when validation tasks VT-001, VT-002, and VT-003 have produced the evidence of section 8 on the baseline release. Development of the Installer and of the media does not start before that (gate G2).
12. **Outcome when the condition is not met.** When VT-001 or VT-002 shows that a criterion of section 8 cannot be met without changing the installation script, building a kernel, or storing a secret on persistent storage, alternative A becomes the installation path of the first general release. The Installer and the installation back end are then removed from the scope of that release, the owner decides on the priority of the requirements that only the graphical Installer satisfies (FR-INS-001 to FR-INS-006, FR-INS-009, FR-INS-010, FR-INS-015, FR-INS-016, FR-INS-021, FR-INS-022, AX-014), and alternative B is evaluated again for a later release, together with the change to FR-INS-018 that it requires. When VT-003 fails, no installation path meets FR-INS-011 and FR-INS-020, and the site set design is revised before gate G2.

## 7. Consequences

1. The project authors and maintains two programs that exist only on the media, and an installation environment with its own start configuration.
2. The installed system does not depend on the installation path. Both paths end in the same site script, and the base conformance test applies to both.
3. The installation environment contains the standard kernel, an X server, the GUI toolkit, and the accessibility stack, in addition to the sets and packages to be installed. The image size is bounded by NFR-PRF-003 and measured by VT-002 and VT-010.
4. Graphical installation is available on amd64 computers that start through UEFI firmware (HW-001). All arm64 computers use the standard installer path. amd64 computers that start only through legacy BIOS firmware are not served by the graphical path and are not qualified in any tier (ADR-0003). Whether the image starts the standard installer path on them is recorded by VT-033.
5. The plain-text passphrase in the response file remains a property of the upstream interface (PC-8). The design confines it. It does not remove it.
6. The graphical Installer configures no network. Network access, firmware that needs a download, and the initial update belong to the Setup Assistant after the first sign-in (FR-FBS-002 to FR-FBS-004).
7. The decision records a use of the installation script that OpenBSD does not document. A later change of the script can make C1 infeasible for a baseline. The standard installer path is then the installation path for that baseline until the back end is adapted.
8. The storage layout of the standard installer path is the automatic layout of the baseline release, because the template interface exists only in unattended mode (ADR-0013, section 1, fact 2). The two paths therefore differ in the layout, and this difference is documented.

## 8. Verification requirements

Validation task VT-001 MUST show, on the baseline release on amd64 with UEFI firmware:

1. The file tree used for the run is the one extracted from the `bsd.rd` of the release, whose checksum equals the entry of the signed checksum list. The files that the back end adds are listed.
2. An installation without disk encryption and an installation with disk encryption, each started in a changed root under the standard kernel with a response file on a memory filesystem, reach the completion marker and return to the caller. Both installed systems start, and the encrypted one starts only with the passphrase. The duration of each step of the script is recorded as the basis for the limits of rule 9 of section 6.
3. The base conformance comparison (VT-027) of each result with a system installed by the standard installer with the same answers shows no difference outside the classes of [KOS-ARC-02](../architecture/openbsd-integration.md), section 3.2, and the generated configuration files are equal except for identifiers, keys, and time stamps.
4. Every point at which the script assumes the RAM disk environment is listed with its observed effect on the surrounding environment. No filesystem outside the changed root is unmounted or written, and a second disk attached during the run is bit-identical afterward.
5. With marker values as passphrase and password, no marker is found on the media, on the target disk, in the answer log of the script, in the captured output, or in the argument list or environment of any process recorded during the run.
6. With one byte of an official set changed, the run stops before that set is extracted. With the signature file changed or absent, the run stops before any set is extracted.
7. For a failure injected in each phase (partitioning, volume creation, extraction, site script, boot loader installation), the run ends without the completion marker, and a second run on the same disk completes after the release of the disk by the prototype alone.
8. With a `softraid(4)` volume assembled before the run and encryption selected, the prototype detects that the encryption step would be skipped and does not start the script.

Validation task VT-002 MUST show:

9. A bootable image is assembled from official file sets, official packages, and project content, without building a kernel or any other program of OpenBSD. Every file of the installation environment that differs from the official sets and packages is listed with its reason.
10. From this image, a UEFI virtual machine and two physical machines with different graphics hardware reach a screen of a GUI toolkit program with no input other than the firmware boot selection, also when no graphics firmware is present on the image.
11. After a session that includes an installation, and after a session ended by removal of power, every partition of the media is bit-identical to the image.
12. The image size with the default package set, the time from the boot loader to the first screen, and the memory in use are measured. The image does not exceed 7,000 MiB, and the environment runs within the minimum memory size proposed by VT-004.
13. The stock `bsd.rd` on the same image is started by the documented boot selection, and its checksum equals the entry of the signed checksum list.

Validation task VT-003 MUST show:

14. An installation with the stock text installer from the same image, performed with the documented answers and without network access, without and with disk encryption, results in a system that passes every check of the default configuration after its first start.
15. The list of questions that the user answers is recorded with the documented answer to each, including the answers that admit the site set.
16. The site script installs the default package set from the media with signature verification under the RAM disk kernel. A package changed by one byte is reported and the installation does not report success. When package installation cannot complete under the RAM disk kernel, the task records the reason and demonstrates installation at the first start from the attached media instead.
17. Firmware is installed from the directory of the media with verification, and an archive changed by one byte is not installed.

In addition, for the implementation:

18. The workflow of installation MUST be specified as a state machine (WF-01) and model-checked for these properties before implementation: no state before confirmation has a transition that writes to a target disk, completion is reported only from the state that follows the read-back, and every failure state leads to a state from which a new installation can start ([KOS-SEC-04](../security/formal-methods.md)).
19. The response file generator MUST be verified, by property-based tests and bounded verification, to produce exactly one line per answer and to reject every plan value that contains a control character, a line break, or a leading or trailing blank.
20. The installation acceptance tests MUST run for both installation paths for every release, and the conformance tests of UI-01 to UI-04 for every baseline.

## 9. Supporting references

- [S-OB-FAQ-INSTALL], [S-SRC-RAMDISK-AMD64], [S-MAN-AUTOINSTALL], [S-SRC-INSTALL-SUB], [S-SRC-INSTALL-MD-AMD64], [S-SRC-IMG-AMD64], [S-SRC-ETC-MAKEFILE], [S-MAN-INSTALL-SITE], [S-MAN-UMOUNT], [S-SRC-RC], [S-SRC-REORDER-KERNEL], [S-SRC-KERNCONF], [S-SRC-TREE], [S-MAN-RDSETROOT], [S-SRC-FW-UPDATE], [S-MAN-FW-UPDATE], [S-PORTS-TREE], [S-MAN-SYSUPGRADE], [S-SRC-SYSUPGRADE], [S-SRC-VGA-APERTURE], [S-MAN-XF86], [S-MAN-SYSCTL2]
- [KOS-PMG-02](../project/decisions.md), sections 5.3 and 5.4 (register entry and dependencies)
- [KOS-ARC-05](../architecture/install-boot-storage.md), sections 2, 3, 8, and 10
- [KOS-ARC-02](../architecture/openbsd-integration.md), section 7 (UI-01 to UI-04, UI-15)
- [KOS-ARC-01](../architecture/system.md), section 5.1 (KC-01, KC-02)
- [KOS-PMG-04](../project/backlog.md), section 3 (VT-001, VT-002, VT-003, VT-006, VT-010, VT-027)
- ADR-0001, ADR-0003, ADR-0013, ADR-0020, ADR-0023

<!-- source-links -->
[S-MAN-AUTOINSTALL]: ../reference/sources.md#s-man-autoinstall
[S-MAN-FW-UPDATE]: ../reference/sources.md#s-man-fw-update
[S-MAN-INSTALL-SITE]: ../reference/sources.md#s-man-install-site
[S-MAN-RDSETROOT]: ../reference/sources.md#s-man-rdsetroot
[S-MAN-SYSCTL2]: ../reference/sources.md#s-man-sysctl2
[S-MAN-SYSUPGRADE]: ../reference/sources.md#s-man-sysupgrade
[S-MAN-UMOUNT]: ../reference/sources.md#s-man-umount
[S-MAN-XF86]: ../reference/sources.md#s-man-xf86
[S-OB-FAQ-INSTALL]: ../reference/sources.md#s-ob-faq-install
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-SRC-ETC-MAKEFILE]: ../reference/sources.md#s-src-etc-makefile
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-IMG-AMD64]: ../reference/sources.md#s-src-img-amd64
[S-SRC-INSTALL-MD-AMD64]: ../reference/sources.md#s-src-install-md-amd64
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-KERNCONF]: ../reference/sources.md#s-src-kernconf
[S-SRC-RAMDISK-AMD64]: ../reference/sources.md#s-src-ramdisk-amd64
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-REORDER-KERNEL]: ../reference/sources.md#s-src-reorder-kernel
[S-SRC-SYSUPGRADE]: ../reference/sources.md#s-src-sysupgrade
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
[S-SRC-VGA-APERTURE]: ../reference/sources.md#s-src-vga-aperture
