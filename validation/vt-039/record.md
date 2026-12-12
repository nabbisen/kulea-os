# VT-039 Re-verification of source-derived facts

| Item | Value |
|---|---|
| Task | VT-039 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3) |
| RFC and Handoff | [RFC 001](../../rfcs/accepted/001-validation-environment-and-baseline-facts.md), section 5.4; [H-001-02](../../rfcs/handoffs/001-validation-environment-and-baseline-facts/H-001-02-release-facts.md) |
| Date | 2026-12-09 |
| Baseline release | OpenBSD 8.0: the source archives as released, and the 35 source patches of its errata that the mirror offered on 2026-12-09 |
| Carried out by | The architecture role, in place of the developer role, on the instruction of the project owner of 2026-12-09 |
| State | Complete |
| Addition | 2026-12-12: the absences that the documents take from the two entries on whole trees ([H-001-06](../../rfcs/handoffs/001-validation-environment-and-baseline-facts/H-001-06-absences-in-the-trees.md), section 10). Carried out by the developer role. |
| Result | Partly confirmed. Of 254 entries, 233 hold for the release, 19 have a claim that does not hold, and 2 rest on a program that an erratum added after the release. |

## 1. Question

KOS-PMG-04 states the exit evidence of the task as follows.

> Each fact in this documentation set that was taken from the development source tree, checked against the OpenBSD 8.0 release branch, and each fact about Xenocara checked against its sources. In particular: every fact about the installation script, whose examined revision postdates the release; the console scripts of `xenodm`, which were changed after the release; the ownership and mode of the video device nodes; the group that a console session receives; the port files of the default browser; the requests of the installation script to the mirror list host; the default `ntpd.conf`; the names by which `glxinfo` reports software rendering; and the options of the X tools that the qualification uses.

The documentation was written from the development trees of OpenBSD as they were seven weeks after the 8.0 release. The question is which entries of the source register ([KOS-REF-02](../../docs/src/reference/sources.md), sections 5, 6, and 7) also hold for the release.

## 2. Result

| Result | Manual pages (5) | Source tree (6) | Ports tree (7) | Entries |
|---|---|---|---|---|
| Identical: every cited file is the same in the release | 86 | 42 | 8 | 136 |
| Differs, claim holds | 18 | 44 | 21 | 83 |
| Differs, claim does not hold | 3 | 4 | 10 | 17 |
| Absent from the release | 1 | 1 | 0 | 2 |
| Not compared, claim holds | 10 | 3 | 1 | 14 |
| Not compared, claim does not hold | 0 | 1 | 1 | 2 |
| Total | 118 | 95 | 41 | 254 |

1. **233 entries hold** for the release: 136 by identical files, 97 by judgement of the claims on the release text.
2. **19 entries have a claim that does not hold.** The 24 claims are listed in [`evidence/claims-not-holding.txt`](./evidence/claims-not-holding.txt) and in section 6.2.
   - Six claims of five entries describe something that only the development state has, and are marked so in the register: the group `wscons` with what uses it, and a later version of LXQt. No document presents them as facts of the release.
   - Most of the others are versions and counts of the ports tree that were read from the development tree.
   - Section 9 lists the statements of the documents that rest on a claim that does not hold. The weightiest: the GENERIC kernels of amd64 and i386 of OpenBSD 8.0 are built with the option NTFS, which the documents deny.
3. **2 entries are absent from the release archive**, both on `dbupdate(8)`. Erratum 005 adds the program to OpenBSD 8.0, and their claims hold on the text of that patch. The documents already say so.
4. **The named facts** of the task are answered in section 6.4. For the release, the video device nodes belong to root with mode 600, a console session receives no additional group, and the device nodes of a console session are assigned to the user by `/etc/fbtab`.
5. **Three facts were observed on an installed system** and agree with the release sources (section 6.5).

"Not compared" is a result that RFC 001 does not name. It is used where no development copy exists to compare with (section 7, item 2).

## 3. Environment

| Item | Value |
|---|---|
| Host, tools | As in the record of VT-032, section 3. Python 3.14.10, standard library only. |
| Source register | KOS-REF-02, version 1.0.0. Version 1.0.1 contains the corrections that this record proposes. |
| Development trees that were read | `src` at commit `9720849d`, `ports` at commit `0d297332`, as KOS-REF-02, section 3, states. Unchanged during the work. |
| Guest for section 6.5 | The installed guest `run9` of VT-032, with the configuration of that record |

## 4. Artifacts

| Artifact | Verification | Evidence |
|---|---|---|
| `src.tar.gz`, `sys.tar.gz`, `xenocara.tar.gz`, `ports.tar.gz` of OpenBSD 8.0, from the local copy of VT-032 | `signify -C` against the signed checksum list, immediately before the extraction | [`evidence/sources.txt`](./evidence/sources.txt) |
| 35 source patches of the errata of OpenBSD 8.0, `patches/8.0/common/*.patch.sig` of the mirror | `signify -V -e` with the base key, each before it enters the local copy | [`evidence/errata.txt`](./evidence/errata.txt) |

The archives contain 330078 files. All carry the tag `OPENBSD_8_0`. Nothing of them is in the repository, and nothing of them was built or run.

The index of the patch directory is not signed, so a missing patch could not be detected. The source register counts 31 errata up to 2026-12-03. The mirror offered 35. The headers of patches 032 to 035 carry the date December 10, 2026, one day after the retrieval. This was not examined further.

## 5. Procedure

Each step is one command, run from the top directory of the repository. The work area is that of VT-032.

| Step | Command | What it does |
|---|---|---|
| 1 | `sh validation/vt-039/10-sources.sh` | Verifies the four archives and extracts them as data: regular files and directories only, no owner or mode of the archive, no path outside the target. |
| 2 | `sh validation/vt-039/15-errata.sh` | Retrieves and verifies the errata patches. |
| 3 | `python3 -I validation/vt-039/20-inventory.py` | Derives from the register the files and directories that each entry cites. Stops when an entry has no location. |
| 4 | `python3 -I validation/vt-039/16-errata-files.py` | Lists the files that each verified patch changes and the entries that cite such a file. |
| 5 | `python3 -I validation/vt-039/30-compare.py` | Compares every cited file in the development tree and in the release, byte by byte. Stores the differences in the work area. |
| 6 | `python3 -I validation/vt-039/40-results.py` | Checks every judgement and writes the result of each entry. |
| 7 | `python3 validation/vt-039/50-installed.py run9 RUN` | Reads three facts on the installed guest of VT-032 with its rig. |
| 8 | `sh validation/vt-032/90-check.sh` | Searches the files under `validation/` for private information of the host. |

**Inventory.** A location is derived from the words of the cell "Source and location": an exact path of one tree, a name below a directory that the entry named before, or a pattern. A path that only the cell "Claims supported" names is added. 40 locations of 15 entries are assigned by hand in [`locations-by-hand.txt`](./locations-by-hand.txt), each with its reason, and 3 entries are marked there as having no location to compare. Words that look like a location and were not resolved are listed in [`evidence/inventory-unresolved.txt`](./evidence/inventory-unresolved.txt). A file name without a directory that only the claims name is listed there when it has the ending of a source file. Names with other endings, such as those of configuration files, are not (section 8, item 1). The 45 words are names of functions, variables, pages, and revisions, two header files of the system, and two files inside a cited directory.

**Judgement.** An entry whose cited files are all identical needs no judgement. Every other entry has a block in [`judgements.txt`](./judgements.txt): the result, the difference, the reason, and the lines of the release on which it rests. Step 6 checks each basis against the release: a quoted text has to stand in the named lines of the named file, and a search has to match the stated count of lines. The 118 judgements rest on 703 quotations and 100 searches, and all check. The check shows that a basis exists. It does not show that the reason follows from it (section 8, item 3).

**What a judgement decides.** Whether the claims of the cell "Claims supported" hold on the text of the release.

1. Where a difference does not touch what a claim rests on, the claim holds. Where a claim states a value, the value is read in the release.
2. A claim on something that only the development state has ("in this tree", "on `master`", "after the 8.0 release", "in the development tree") is not a fact of the release. Its result is "does not hold", also where the register marks it as later than the release. A claim that names the development tree and whose files are the same in the release holds.
3. "Absent from the release" is the result when no cited file exists in the release. Where one of several cited files is missing, the entry is judged. This is the case of S-SRC-LOGIN-WSCONS, whose file `login_wscons.c` is not in the release.
4. The cell "Version or date" is not a claim. A revision in the claims that says which text was read locates the text and is not a claim either (S-SRC-INSTALL-SUB). A claim whose content is a revision is a value (S-XENOCARA-XENODM, claim 11).

## 6. Observations

### 6.1 Inventory and comparison

**O-1.** Sections 5, 6, and 7 of the register have 118, 95, and 41 entries, 254 together, as RFC 001 states. They cite 1015 locations ([`evidence/inventory.txt`](./evidence/inventory.txt)). Three entries name no location that can be compared: the two entries on searches over a whole tree and the entry on other application ports.

**O-2.** 72053 files were compared. 2980 are not identical ([`evidence/comparison-files.txt`](./evidence/comparison-files.txt)):

| Tree | Differ | Only in the development tree | Only in the release |
|---|---|---|---|
| `src` | 215 | 138 | 1 |
| `ports` | 2124 | 301 | 201 |

One cited directory exists in the release only: the port `x11/gnome/libgda`, cited through the pattern `x11/gnome/*`.

**O-3.** For 136 entries, every cited file is identical. 102 entries cite a file that differs, 13 cite Xenocara files only or beside identical files, and 3 have no location ([`evidence/comparison-entries.txt`](./evidence/comparison-entries.txt)).

**O-4.** The 35 patches make 91 changes to 87 files. Eleven changes are at cited locations of seven entries ([`evidence/errata-cited.txt`](./evidence/errata-cited.txt)). For five of the seven, the patch does not touch a claim. For the two entries on `dbupdate(8)`, the patch is the source of the program.

### 6.2 Claims that do not hold

The reasons and the release lines are in [`judgements.txt`](./judgements.txt).

| Entry | What the release has instead |
|---|---|
| S-MAN-MOUNT-NTFS, S-SRC-KERNCONF | `option NTFS` in line 21 of the GENERIC configuration of amd64 and of i386. The development tree removed it after the release. The NTFS code is read-only, as claimed. |
| S-MAN-IFCONFIG | Three key management values: `psk`, `sha256-psk`, `802.1x`. The value `sha256-802.1x` is in the development tree only. |
| S-SRC-ETC | Identifiers 0 to 121 and 32767 for the accounts of the base system. The account `_ypbind` with the identifier 122 is in the development tree only. The other claims of the entry hold. |
| S-PORTS-A11Y | Orca 50.2, without a component that is built with the Rust toolchain, and at-spi2-core 2.60.6 |
| S-PORTS-BACKUP | restic 0.19.1, BorgBackup 2.0.0b24, rsync 3.5.1 |
| S-PORTS-BROWSERS | Firefox 157.0, Firefox ESR 153.4.0esr, language pack port 153.4.0 |
| S-PORTS-CI | Jenkins 2.568.1 (stable) and 2.575 (devel) |
| S-PORTS-DISPLAY-MANAGERS | No port `x11/opensddm`. Defect of the entry: neither tree has a port of LightDM, which the claim names. |
| S-PORTS-GTK | GTK 4 in version 4.22.5 |
| S-PORTS-PIPEWIRE | A PulseAudio port that installs the daemon and a module for `sndio(7)`. The PipeWire port of the release installs its PulseAudio compatibility service and has no configuration that starts it. |
| S-PORTS-TREE | Go 1.27.1. 125 port Makefiles and one module file select the module `devel/cargo`. |
| S-PORTS-USER-LIST | 370 active entries and 36 that are commented out |
| S-PORTS-WAYLAND | Defect of the entry, in both trees: the description of the port `wayland/regreet` says that this greeter shows a list of X11 and Wayland sessions. The claim says that no such documentation exists. |

Claims on the development state (section 5, rule 2):

| Entry | What the release has |
|---|---|
| S-MAN-AUDIO-VIDEO | Video device nodes with mode 600 and no group argument. `MAKEDEV.common` of the release does not name the group `wscons`. |
| S-SRC-LOGIN-CAP, S-SRC-LOGIN-WSCONS | No flag `LOGIN_SETWSCONSGROUP`, no group `wscons`, no file `login_wscons.c` |
| S-XENOCARA-XENODM, claims 3 and 11 | No use of that flag in `xenodm`. `GiveConsole.in` 1.3, `TakeConsole.in` 1.3, `Xsession.in` 1.2. The other ten claims of the entry hold. |
| S-PORTS-LXQT | LXQt 2.4.0. Version 2.5.0, which the claim names for the development tree, is not in the release. The other claims of the entry hold. |

### 6.3 Claims that hold, where the release differs in a point nearby

No claim rests on these points. A later use of the entry has to respect them.

| Entry | Point |
|---|---|
| S-MAN-SECURELEVEL | In the release, level 2 also forbids changes of the `pf(4)` rules. |
| S-MAN-SYSMERGE, S-SRC-SYSMERGE, S-SRC-SYSMERGE-RUN | In the release, `/etc/ssl/cert.pem` is not among the files that `sysmerge(8)` never compares. |
| S-MAN-SYSUPGRADE, S-SRC-SYSUPGRADE | In the release, `sysupgrade -f` is an error without `-s`, so the check of free space cannot be overridden for an upgrade to a release. The options `-4` and `-6` are in the development tree only. |
| S-SRC-ETC-DIST, S-SRC-ETC-MAKEFILE | The release installs `/etc/fbtab`. The development tree removed it. |
| S-SRC-GENERIC-AMD64 | The cited line of `xhci` and the start of the cited range of the USB devices are one higher in the release. The release has the device `safte` and the option NTFS. |
| S-SRC-IFCONFIG, S-SRC-IFCONFIG-WLAN | A scan result of the release shows `802.1x` for both key management values of 802.1X. |
| S-SRC-KERN-SYSCTL | The cited lines on the serial number and the UUID are 915 to 924 in the release, with the same text. |
| S-SRC-PF | The length check of IPv6 extension headers is not in the release archive. Erratum 035 adds it. |
| S-SRC-INSTALL-SUB | The release has revision 1.1292. Its pattern that inserts `wxallowed` has no space before the mount point. |
| S-PORTS-CI | The worker of Buildbot is not a part of `devel/py-buildbot`. It is the port `devel/py-buildslave`, which the entry does not cite: version 4.3.0, identical in both trees. |
| S-PORTS-DISPLAY-MANAGERS, S-PORTS-WAYLAND | The patch of `wayland/greetd` calls `login_fbtab` in the release. The development tree sets the flag for the group `wscons` instead. |
| S-PORTS-QEMU, S-PORTS-QT | The release ports tree has QEMU 11.1.1 and Qt 6.11.2. The claims state no version; the cell "Version or date" does. |
| S-PORTS-SESSION | The polkit port of the release has two patches, for the authentication helper and the session monitor. The patch for `pkexec` is in the development tree only. |

19 judgements state a limit, in most cases that a claim on behavior at run time was judged on the source text and not observed.

### 6.4 The named facts

| Fact | Answer for OpenBSD 8.0 | Basis |
|---|---|---|
| Facts about the installation script | The release has revision 1.1292 of `install.sub`, not 1.1294. Two lines differ: the quoting of a mail subject and the pattern for `wxallowed`. Every claim holds, and every cited line range has the same numbers. Both differing lines are inside cited ranges and change no stated fact. | S-SRC-INSTALL-SUB, S-SRC-INSTALL-SUB-HN, S-SRC-VGA-APERTURE |
| Console scripts of `xenodm` | `GiveConsole` assigns `/dev/console`, `/dev/dri/card0`, and `/dev/dri/renderD128` to the user and the primary group of the account. `TakeConsole` returns them to `root:wheel` and sets `/dev/console` to mode 622. Neither names a video device. | S-XENOCARA-XENODM |
| Ownership and mode of the video device nodes | Owner root, group wheel, mode 600, also while a user is signed in on the console | S-MAN-AUDIO-VIDEO, S-SRC-MAKEDEV-NODES; observed, O-6 |
| Group that a console session receives | The groups of the account and no other. The release has no group `wscons` and no flag for it. | S-SRC-LOGIN-CAP, S-SRC-LOGIN-WSCONS; observed, O-7 |
| Port files of the default browser | The architectures, the entries of the `unveil.main` files, the README, and the dependencies are as claimed. The versions are those of section 6.2. | S-PORTS-BROWSERS, S-PORTS-MOZILLA-MODULE |
| Requests of the installation script to the mirror list host | Two requests to `ftplist1.openbsd.org`, over HTTPS when the installation system has the file `/etc/ssl/cert.pem` and over HTTP otherwise (lines 3663 to 3669): `ftplist.cgi` when a network interface is configured (line 2668), and `ftpinstall.cgi` at the end, when the first request was answered and there is an installation source, method, or time zone to report (line 3347) | S-SRC-INSTALL-SUB |
| Default `ntpd.conf` | Revision 1.16, identical in both trees and on the installed system | S-SRC-NTPD-CONF (identical); observed, O-8 |
| Names by which `glxinfo` reports software rendering | The page names no renderer. The graphics library of the release builds two software rasterizers, whose renderer strings are `softpipe` and `llvmpipe (LLVM <version>, <n> bits)`. Which one a system selects was not observed. | S-MAN-GLXINFO |
| Options of the X tools of the qualification | `xrandr` without option and `-q`, `xbacklight -get`, `video -q`, `glxinfo -B`, and the options of `xidle` are in the release pages as claimed. | S-MAN-XRANDR, S-MAN-XBACKLIGHT, S-MAN-VIDEO1, S-MAN-GLXINFO, S-MAN-XIDLE |

### 6.5 Observations on the installed system

Evidence: [`evidence/installed.txt`](./evidence/installed.txt), run `vt039-installed-2` on the guest `run9`.

**O-5.** `/etc/fbtab` of the installed system has one rule. For a sign-in on `ttyC0` it assigns the console, the first keyboard and pointer nodes, `/dev/ttyCcfg`, `/dev/ttyC4`, and the first graphics nodes to the user with mode 600.

**O-6. Device nodes.** `/dev/video0` to `/dev/video3` are `crw-------` with owner root and group wheel, while root is signed in, while the account `tester` is signed in on the console, and after that session. During the session of `tester`, `/dev/console`, `/dev/wskbd`, `/dev/wskbd0`, `/dev/wsmouse`, `/dev/wsmouse0`, `/dev/dri/card0`, and `/dev/dri/renderD128` belong to `tester` with mode 600, and afterwards to root again. The audio nodes belong to root and the group `_sndiop` with mode 660 throughout.

**O-7. Groups of a console session.** `id` in the session of `tester` on `/dev/ttyC0` shows the groups `tester` and `wheel`. `/etc/group` has 91 lines, none of a group `wscons`.

**O-8. `ntpd.conf`.** `/etc/ntpd.conf` of the installed system has revision 1.16 and the SHA-256 `f65bb54f…9330`, equal to `etc/ntpd.conf` of the release sources.

The session of this observation is a sign-in with `login(1)` on the text console. A session through `xenodm(1)` was not observed (section 8, item 6).

## 7. Differences from the Handoff and from RFC 001

1. **Errata.** The Handoff compares with the source archives. KOS-PMG-04 asks for the release branch, which contains the errata. The signed errata patches were therefore retrieved, verified, and read for the files that entries cite. They were not applied.
2. **Two more results.** "Not compared, claim holds" and "not compared, claim does not hold" for the 16 entries without a development copy to compare: Xenocara, pages that were read from the release manual of the website, and entries without a location. For these, every claim was checked on the release file itself.
3. **Paths named in the claims.** The inventory also takes paths that only the cell of the claims names. Without this, the entry S-MAN-MOUNT-NTFS had the result "identical", although its second claim rests on the kernel configuration files, which it cites in words only.
4. **How the judgements were made.** The first drafts of 113 judgements were written by six parallel sessions of the same model under one set of rules. Five of them stopped at a usage limit after their blocks were written. The architecture role then corrected the bases that did not check, read every judgement that does not hold in full and the others in summary, and added the errata and the entry of item 3.
5. **Statements of the documents.** For a claim that does not hold, the Handoff asks for the statements that rest on it. They were searched by the values and names of the claims in `docs/src`, not by reading every citation of the entry (section 8, item 4).
6. **Step 7 was run twice.** The first run stored the whole of `/etc/group`, `/etc/fbtab`, and `/etc/ntpd.conf` of the guest. The step now stores only the lines that section 6.5 needs. The evidence is that of the second run.
7. **Review.** A reader that did not do the work, a separate session of the same model that was given the files and not the conclusions, reviewed the record, the procedure files, and the results before publication, as the Handoff requires. It examined every judgement with a failing result, 70 of the others against the stored differences, and about 55 of the identical entries against the release.
   - Before the review the results were 137 identical, 101 that hold by judgement, 14 with a claim that does not hold, and 2 absent.
   - On its findings, the architecture role changed five results to "does not hold": S-PORTS-WAYLAND, S-SRC-ETC, S-SRC-LOGIN-CAP, S-SRC-LOGIN-WSCONS, and S-PORTS-LXQT. The last three follow from rule 2 of section 5, which was applied unevenly before.
   - It found a second identical entry whose claim names a file that was not compared, S-MAN-BOOT8. The file differs, and the claim holds.
   - It found five statements of the documents that section 9 did not list (C-3 in part, C-7 in part, C-8 with two documents, C-9) and one defect that exists in both trees (C-10).
   - Bases or wording of ten other judgements were corrected, and step 4 was separated from step 2, which had used the inventory of an earlier run.
   - The reviewer then read the corrected files a second time. That pass found the statements of ADR-0010 in C-8 and the case of S-PORTS-LXQT. Its last corrections were not reviewed again.
   - After publication, on the same day, the architecture role found that one statement on S-PORTS-PIPEWIRE was inexact, which both passes of the review had not noticed: the PipeWire port of the release was said to have no PulseAudio service. It installs the service and does not start it. The judgement, section 6.2, and C-5 were corrected. The result of the entry is unchanged. A third pass of the reviewer, on the corrections of the documents, found that "every cited line" of the installation script having the same text was said too broadly: two cited lines differ without effect on a claim. Section 6.4 and C-11 were corrected.

## 8. Limits

1. **Identical means the cited files.** A claim can rest on a file that the entry does not name, or names without its directory. Two such cases were found (section 7, items 3 and 7). Others can exist among the 136 identical entries, of which the review probed about 55.
2. **Claims were not examined again for the development tree.** A judgement decides whether the difference between the trees touches a claim. A claim that was wrong for both trees is found only where the lines were read. Three such defects were found: LightDM and the greeter description (section 6.2), and the file modes of the authentication programs (C-10).
3. **The check of step 6 proves that a basis exists, not that the reason follows.** A judgement can pass although it does not consider one of the differing files of its entry. The large port directories were judged by kind of difference, not file by file: GNOME with 160 differing files, Qt with 129, LXQt with 76, KDE with 57, and the 251 files of the regression tests.
4. **The search for affected statements can miss one** that words a fact without the value or name that was searched. The review found five that the first search had missed.
5. **Behavior was not observed**, except in section 6.5. Claims on what a program does at run time were judged on its source text.
6. **No graphical session.** The console scripts of `xenodm` and the groups of its session were read in the source and not observed. They belong to H-001-04.
7. **Absences that the documents take from the two entries on whole trees.** The documents cite S-SRC-TREE and S-PORTS-TREE for absences that the claims of these entries do not list. Nine were searched in the release and are absent. The others were not searched, because the entries record no search terms: among them a driver for NVIDIA graphics devices, a Bluetooth stack, support for UEFI Secure Boot, a driver for fingerprint readers, and a graphical installer framework. The two judgements list them. The case of NTFS shows that such a statement can fail. Section 10 searches them.
8. **Package indexes are outside this task.** Whether a package of the 8.0 package set has the version of the release ports tree was not checked here. Several claims that state a version from the index agree with the release ports tree.
9. **Errata.** The list of patches comes from an index that is not signed. Errata issued after 2026-12-09 are not covered. Binary patches of `syspatch(8)` were not examined.
10. **Xenocara of the development state was not available**, so the differences of those files between the state that was read and the release are known only where a claim showed them.
11. **One model.** The judgements, their review by the architecture role, and the independent review were all made by sessions of the same model. No person has read the 118 judgements.

## 9. Proposed consequences

The architecture role decides each after this record. No document is changed by this record.

### 9.1 Statements of the documents

| No. | Document and statement | Proposed correction | Basis |
|---|---|---|---|
| C-1 | ADR-0031, fact 8 on the filesystems of the base system and the row "NTFS" of its table ("Not available in the GENERIC kernels"); KOS-REQ-03, row "NTFS and exFAT in the kernel" ("Not part of the kernel of the baseline release") | The GENERIC kernels of amd64 and i386 of the baseline release contain read-only NTFS support. The arm64 kernel does not. The design of removable media has to say what the system does with it. | S-MAN-MOUNT-NTFS, S-SRC-KERNCONF |
| C-2 | KOS-ARC-07, the key management values that `ifconfig(8)` accepts | Three values, without `sha256-802.1x` | S-MAN-IFCONFIG |
| C-3 | KOS-ARC-04, "The Orca port builds one component with the Rust toolchain"; ADR-0024, fact 4, the same statement and its conclusion that the package exists only on the architectures of that toolchain | Not for Orca 50.2 of the baseline release. Remove the statements or bind them to the later version. | S-PORTS-A11Y |
| C-4 | ADR-0007, "GTK 4 (4.24.2)" | 4.22.5 in the release ports tree. Check against the package index. | S-PORTS-GTK |
| C-5 | ADR-0016, fact 10, "The PulseAudio package contains the client libraries only" | In the baseline release the port installs the daemon, and the PipeWire port installs its PulseAudio compatibility service without starting it. Option B of the ADR rests on this fact and is to be examined again. | S-PORTS-PIPEWIRE |
| C-6 | ADR-0006, "Go 1.27.3" and, in two places, "more than 130" ports that use the cargo module; ADR-0021, fact 4, "134 port Makefiles" | Go 1.27.1 in the release ports tree; 125 port Makefiles | S-PORTS-TREE |
| C-7 | ADR-0021, fact 5, "367 entries" of the account registry and "the identifiers 0 to 122 and 32767" of the base system | 370 entries; identifiers 0 to 121 and 32767 | S-PORTS-USER-LIST, S-SRC-ETC |
| C-8 | ADR-0011, fact 14, "The ports tree contains no documentation of a configuration that offers an X11 session and a Wayland session on one sign-in screen"; ADR-0010, fact 4, the same statement, and its consequence 1, "No documented login path starts both an X11 session and a Wayland session" | The description of the port `wayland/regreet` says that this greeter lists X11 and Wayland sessions. No README of a port documents such a configuration. Word the facts accordingly, and examine whether option D of ADR-0011 and consequence 1 of ADR-0010 are affected. | S-PORTS-WAYLAND |
| C-9 | ADR-0008, fact 8, polkit "carries local patches for its authentication helper, its session monitor, and `pkexec`" | In the release the port has patches for the first two only. The entry holds; the statement is narrower than its claim. | S-PORTS-SESSION |
| C-10 | ADR-0008, fact 2, "The authentication programs are set-user-ID root" | In both trees only `login_passwd` and `login_lchpass` are installed with mode 4555. The other styles are set-group-ID or have no elevated mode. Name the password style. | S-SRC-LIBEXEC-LOGIN (identical; a defect of the claim) |
| C-11 | ADR-0012, KOS-ARC-05, and KOS-ARC-02, which name revision 1.1294 of the installation script | The release has revision 1.1292. The question texts are the same. Two cited lines differ without effect on a stated fact. | S-SRC-INSTALL-SUB |
| C-12 | ADR-0016, decision on video devices, "For OpenBSD 8.0, VT-039 establishes the ownership of the device nodes" | Record the answer of section 6.4: root, wheel, mode 600, and no group of the console session. The second case of the decision applies. | Section 6.4 |

### 9.2 Claims that do not hold and on which no statement rests

| Claims | What the documents say | Searched in `docs/src` |
|---|---|---|
| S-MAN-AUDIO-VIDEO, S-SRC-LOGIN-CAP, S-SRC-LOGIN-WSCONS, S-XENOCARA-XENODM claim 3 | They describe the group `wscons` and its interface as part of the development tree and later than the release. | `wscons`, `LOGIN_SETWSCONSGROUP` |
| S-XENOCARA-XENODM claim 11 | No document names a revision of the console scripts. | The file names with a revision |
| S-PORTS-BACKUP, three claims | The versions in the documents are those of the package indexes. For the release they agree with the release ports tree. | `0.20.0`, `2.0.0b25`, `beta25`, `3.5.2` |
| S-PORTS-BROWSERS, two claims | As above: 157.0 and 153.4.0 for the release, the later versions for the updated packages. The list of the `pledge` and `unveil` files in KOS-SEC-02 agrees with the release. | `161.0.1`, `153.8.0` |
| S-PORTS-CI | No document names a version of Jenkins. | `2.580.3`, `2.593` |
| S-PORTS-LXQT | KOS-ARC-04 states 2.5.0 as the version of the ports tree of 2026-12-05 and `lxqt-2.4.0p0` as the package of the release. | `2.5.0`, `LXQt` |
| S-PORTS-DISPLAY-MANAGERS | No document names LightDM. ADR-0011 says that OpenSDDM has a port in the development tree only. | `LightDM`, `OpenSDDM` |

### 9.3 Entries of the register

| No. | Proposal |
|---|---|
| C-13 | Correct the 24 claims of [`evidence/claims-not-holding.txt`](./evidence/claims-not-holding.txt) in KOS-REF-02 to the values of the release, or mark them as facts of the development tree. Correct the defects of the claims on LightDM, on the greeter documentation, and on the modes of the authentication programs. |
| C-14 | Record in the cell "Version or date" of the 254 entries that they were checked against OpenBSD 8.0, with the revision or version of the release where it differs (RFC 001, section 14). |
| C-15 | Name in S-MAN-MOUNT-NTFS the kernel configuration files, in S-MAN-BOOT8 the path of `softraid.c`, and in S-PORTS-CI the port `devel/py-buildslave`, on which their claims rest. |
| C-16 | Record in S-SRC-TREE and S-PORTS-TREE the search terms and every absence for which a document cites them, and search these in the release (section 8, item 7). |
| C-17 | Update S-OB-80-ERRATA: 35 errata on 2026-12-09. |
| C-18 | State in KOS-REF-02, section 3, that limits 1 and 2 are closed by this record, and that the errata of the baseline release are part of the state that is checked at each adoption. |

### 9.4 Later validation work

| No. | Proposal |
|---|---|
| C-19 | H-001-04 observes, in a graphical session, the owners of the device nodes that `GiveConsole` sets and the renderer string of `glxinfo`. |
| C-20 | The comparison of this record is repeated at each baseline adoption with the same procedure files (KOS-REF-02, section 2, rule 3). |

## 10. Absences taken from the entries on whole trees (H-001-06)

This section answers section 8, item 7, and C-16. It was carried out on 2026-12-12. The architecture role reviewed it with a sample of its own and asked for terms as wide as the statements and for the drivers of Xenocara; this text includes that addition.

### 10.1 Result

The documents state 26 absences with S-SRC-TREE or S-PORTS-TREE. **24 hold** for the release and **two do not**: fingerprint readers (A09), and, in part, the union filesystem (A13: none in the kernel, but `amd(8)` of the base system has a type "union"). None is "not determined". Two hold with a point that a statement has to respect (NVIDIA, the wireless status monitors).

| Count | Value |
|---|---|
| Citations of the two entries in `docs/src`, without the register | 68, by the procedure and by `grep` (93 occurrences, of which 25 are link definitions) |
| of these: an absence / an absence and a presence / a presence / a list of sources | 34 / 10 / 5 / 19 |
| Absences | 26: 15 on the sources (A01 to A15), 11 on the ports tree (P01 to P11). Nine of them VT-039 had searched, and one is the claim of S-SRC-TREE itself |
| Terms and controls | 175 and 47; every control found |
| Files searched | 87,021 of `src`, 29,210 of Xenocara, 71,903 of the ports tree; 13,060 package names |

### 10.2 Procedure

Each step is one command, run from the top directory of the repository.

| Step | Command | What it does |
|---|---|---|
| 1 | `python3 -I -B validation/vt-039/60-absences.py check` | Reads the terms and the documents, and no source |
| 2 | `python3 -I -B validation/vt-039/60-absences.py list` | Writes [`evidence/absences.txt`](./evidence/absences.txt) |
| 3 | `python3 -I -B validation/vt-027/guard.py LABEL -- python3 -I -B validation/vt-039/60-absences.py search` | Verifies the four archives and the package list, compares `release/src`, `release/xenocara`, and `release/ports` with their archives, searches, and writes [`evidence/absences-results.txt`](./evidence/absences-results.txt) and [`evidence/absences-words.txt`](./evidence/absences-words.txt) |

The terms are in [`absences-terms.txt`](./absences-terms.txt), committed before the first search; later terms are marked "added" there and were committed before their run. The last run works in parts of 3 seconds with rests of 9 seconds between them, beside the guard. Each place has a control, a term that is known to exist there; the procedure fails when a control is not found. A hit was judged by reading its line, and for large sets by the distinct words that contain the text (`absences-words.txt`); all hits are in the work area. Lines of port files were read in `release/ports`.

**Differences from the Handoff.**

1. Xenocara was searched as a third place where "the base system" or a graphics driver is in question, because the base system of OpenBSD contains the X sets.
2. The first run stopped at a control whose own pattern was wrong (the keyword `file-system`, where the kernel configurations write `option`). No result was written. The control was corrected and committed before the second run.
3. Three terms were added after the second run, marked "added" in the file and committed before the third: Bluetooth in the ports tree. The fingerprint result had shown that "the baseline release" (KOS-REQ-03, section 5) includes packages. No term was changed or dropped.
4. `evidence/absences.txt` was written after the commit of the terms. Its classification of the citations is part of that commit.
5. The term `fprint` also matches `fprintf`: 31,812 lines. It was not dropped. It was judged by its 191 distinct words.
6. The judgements were made by one session. The architecture role examined a sample of them.
7. After the review, 33 terms and 5 controls were added and committed before a fourth run: for Mesa in Xenocara, for the type "union" of `amd(8)`, and for every absence whose statement speaks of the source tree or the base system while its terms read less. A01 speaks of the kernel only and has no wider term.

The runs kept the resource rules of the team.

### 10.3 Results

"Lines" counts hits of the terms that are not zero. Every term and hit is in `absences-results.txt`.

**Sources**

| ID and statement | Result | Hits, and why they are or are not the thing |
|---|---|---|
| A01: no binary compatibility layer, no kernel option for one | Holds | No hit |
| A02: no Capsicum | Holds | 15 lines: LLVM's sanitizer interceptors, switched on for FreeBSD only (`SI_FREEBSD`, or set to 0), and the word "capsicum" in the word lists of `share/dict` |
| A03: no jails or comparable containers | Holds | `games/monop/jail.c`: the jail of a board game. 56 lines with "cgroup" in the graphics drivers taken from Linux; the functions of `cgroup_dmem.h` are empty |
| A04: no mandatory access control framework | Holds | No hit, also not for the words over all of `src` |
| A05: no PAM in the base system | Holds | No PAM library, header, or file of a file set, in `src` or Xenocara. Xenocara has code for PAM in `xlockmore` and in the X server (`xserver/os/utils.c:2016`), both behind `USE_PAM`, which needs a header that the release does not have |
| A06: no driver for NVIDIA graphics devices | Holds for the kernel and `src` | In the kernel, 6 comments that name `nouveau` and 6 configuration lines for NVIDIA's I2C and Ethernet devices (`nviic`, `nfe`), which are no graphics devices. In the rest of `src`, "nouveau" is the French word in the message translations of GCC and binutils, a fortune, and a directory of the X11 file list. **In Xenocara:** the X driver `xf86-video-nv`, built for amd64, i386, and macppc and in their X server sets; the sources of the `nouveau` drivers of Mesa (Gallium, Vulkan) and of libdrm, which no build file selects (below); the file sets install headers of libdrm for `nouveau` and no module of it. See C-22 |
| A07: no driver for the graphics processor of Apple Silicon computers | Holds | "asahi": author names that contain it (Masahiko, Masahide), the makers Asahi Kasei and Asahi Optical, comments and notes on the Asahi Linux installer and boot, the copyright of the display driver `dev/pci/drm/apple`, which drives the display and not the graphics processor, and a newspaper and a company in data files. "agx": binary files, an NVIDIA product named in clang, certificate and test data. No driver in the kernel. Mesa in Xenocara holds the sources of the `asahi` drivers, which no build file names and no file set installs |
| A08: no driver for their internal camera | Holds | No hit, also not over all of `src` |
| A09: no driver for fingerprint readers | **Does not hold** for the release; holds for the source tree | In `sys`: USB device names of `usbdevs` (no driver uses the identifiers), and the operating system "fingerprints" of `pf`. Of the 191 words that contain `fprint` in `src`, none names a fingerprint library: they are names in print code and compiler options, the words `hoofprint` and `offprint`, and the identifiers `USB_PRODUCT_SYNAPTICS_FPRINT` and `_2` of `usbdevs`. **In the release:** the packages `libfprint-0.8.2` ("library for fingerprint reader devices"), `fprintd-0.8.1p3` (its daemon on D-Bus), and `login_fingerprint-1.2p7` ("provide fingerprint authentication" through libfprint, a method of BSD Authentication in `libexec/auth`). Nothing was built or run |
| A10: no Bluetooth stack and no Bluetooth drivers | Holds | Constants (`AF_BLUETOOTH` without a protocol domain, interface and keyboard types), coexistence settings of wireless drivers, device names of `usbdevs` and `pcidevs`, the radio switch of ThinkPad computers, two entries of USB keyboard and camera drivers for Apple's Bluetooth devices, and two includes of NetBSD's `netbt` headers in LLVM. In Xenocara: a key symbol `XF86Bluetooth`, key codes, and change logs. In the ports tree: the KDE library `bluez-qt` (packages `bluez-qt`, `kf6-bluez-qt`), a client of a stack that no port provides, patches of browsers, and descriptions; that of `qtconnectivity` says "OpenBSD lacks support for Bluetooth" |
| A11: no support for UEFI Secure Boot, no signed boot loader | Holds | A comment in `libcrypto` on the signature format that Secure Boot also uses (`pk7_smime.c:285`), and registers of network devices on the secure boot of their own firmware (`bnxt`, `ice`, `iwm`). No tool that signs a boot loader |
| A12: no screen reader, speech, or braille software in the base system | Holds | "braille": Unicode character data (Perl, libc++, the locale source), the names of USB HID usages, word lists and fortunes. In Xenocara: the keyboard layout `brai` of `xkeyboard-config`, installed, which types braille patterns, the translations of its name, and key symbols, compose sequences, and fonts; none of this drives a braille display or speaks. "speech synthesizer": the option `--speech-friendly` of `info(1)`, which its manual limits to MS-DOS and MS-Windows. "screen reader": two HID usage names. "speakup": a web address. In the file sets, the lines are LLVM header names that contain "orca" |
| A13: no union or overlay filesystem | **Does not hold in part:** holds for the kernel | The kernel has none, and `option TMPFS` is commented out in `sys/conf/GENERIC`, as the statement says. **The base system has a type "union" of the automounter `amd(8)`** (`usr.sbin/amd/include/fstype.h:142` defines `HAS_UNION_FS`; `amd/am_ops.c` lists `union_ops`; `doc/amdref.texinfo`, "Union Filesystem"): "the contents of several directories" are "merged and made visible in a single directory". By that text, the entries point into the underlying directories, a new file is created in the last one, the list is computed when `amd` starts and is not kept up to date, and a removed entry is lost. It is served by the daemon and is no layer that keeps the writes to a read-only filesystem. Not run. Other hits: the in-memory "overlayfs" of clang's dependency scan, the old text of a `diff` test, window overlays of curses, the video overlay of an Intel display driver, and set-union headers. See C-27 |
| A14: no build target for a medium that starts a desktop | Holds | No "livecd", "liveusb", or "live cd" in all of `src`. Every directory of `distrib` that builds a medium puts a RAM disk kernel on it (`bsd.rd`, or `bsd.gz`, its compressed form; macppc boots `bsd.rd` through `bsd.tbxi`). The lines on `xenodm` are the question and the notes of the installer on the installed system. "live": one service name in `etc/services` |
| A15: no Rust compiler and no Python interpreter | Holds | Directories of LLVM with Python bindings and plug-ins, a `file(1)` pattern, and the Python support code of LLDB and of the configuration scripts of `unbound`; in Xenocara, a directory of Rust sources of Mesa, Python test scripts, and the word `rustc` in documents, continuous integration files, and `meson` or `cargo` build files of Mesa and fontconfig that the build of OpenBSD does not use. No file set lists `python`, `rustc`, or `cargo` |

**Ports tree**

| ID and statement | Result | Hits, and why they are or are not the thing |
|---|---|---|
| P01: no Cinnamon port; ten components of Cinnamon absent | Holds | A theme patch `x11/yaru/.../patch-cinnamon-shell...`, and the package `cjson`, which the pattern `cjs` also matches. None of twelve components that I took from my knowledge of the desktop is a port or a package. The statement names no component, so the number ten cannot be checked (C-24) |
| P02: no COSMIC port | Holds | No hit |
| P03: no volume manager for the file manager, no udisks2; GVFS without storage, camera, and media transfer back ends | Holds | `sysutils/toad` and `sysutils/hotplug-diskmount`, tools for `hotplugd(8)` that ADR-0031 names; the GVFS port configures `-Dudisks2=false`, `-Dgphoto2=false`, `-Dmtp=false`, and `-Dafc=false` |
| P04: no NetworkManager, ConnMan, iwd, wicd, and no graphical network configuration tool or applet | Holds | Names that contain the letters (`cmst` in two patches, patches on wifi code), `wifind` (a command line tool that the documents name), `tpwireless` (a BIOS setting), books and tools whose descriptions name wireless networks. `sysutils/wmwlmon` and the GkrellM plug-in `wireless` show the state of a wireless interface and configure nothing (C-23) |
| P05: no Mozc port | Holds | `mozconfig` patches of browsers |
| P06: no crate of iced, egui, or a Rust binding for Qt | Holds | No hit; the controls show 145 lines that list `libc` |
| P07: no on-screen keyboard for Wayland | Holds | `x11/xvkbd` (for X11), and Qt Virtual Keyboard (`qtvirtualkeyboard` of Qt 5 and Qt 6), "libraries to be used by apps": an input framework inside Qt programs, not a keyboard of a Wayland session |
| P08: no other synthesizer with Japanese support beside eSpeak NG | Holds | `audio/espeak` is eSpeak NG (with `ja_dict`). `audio/flite` installs voices for US English and language libraries for Indic and grapheme input, none for Japanese. `speech-dispatcher`, `kmouth`, `qtspeech`, and others are front ends; `py-gTTS` sends text to a service of Google and is no synthesizer |
| P09: no graphical installer framework | Holds | Installers of single programs and languages (icon themes, Python wheels, Tcl, Ruby, components of Chromium and others); none installs an operating system |
| P10: no port of the Wayland compositor of Xfce | Holds | No hit |
| P11: no other display manager beside GDM and greetd | Holds | GDM, greetd, and descriptions of `lxqt/wayland-session` and `consolekit` that mention display or login managers |

**Which Mesa drivers the build of Xenocara selects** (`xenocara/lib/mesa/mk/config.mk`; the sources are added by those switches in `mk/libgallium_dri/Makefile`):

| Drivers | Line | amd64 | arm64 |
|---|---|---|---|
| softpipe | 207 | yes | yes |
| llvmpipe (`WITH_LLVM`, all but powerpc) | 209 to 222 | yes | yes |
| r300, r600 | 227 to 233 | yes | yes |
| radeonsi, AMD Vulkan | 236 to 240 | yes | yes |
| i915, crocus, iris, Intel Vulkan | 243 to 248 | yes | no |

No switch names `nouveau` or `asahi`, and the only line of a build file that names `nouveau` removes its function from the list of exported symbols (`generated/Makefile:651`). libdrm's build makes no `nouveau` library (`lib/libdrm/mk/Makefile:5-9`) and installs its header (`mk/include/Makefile:17`). The file lists of the sets in the source tree (`xenocara/distrib/sets/lists/*/md.amd64` and `md.arm64`) agree: no `nouveau` and no `asahi` module on either; `nv_drv.so` on amd64 and not on arm64. The built sets of arm64 are not in the work area and were not read.

**What was found by judging, not by a term.** `login_fingerprint` was found as a user of `libfprint` in the ports tree.

### 10.4 Limits

1. A text search shows that the terms do not occur. A driver, a framework, or a program under another name, code that is present and disabled, and a function inside a larger port are not found. The terms name what I know; no list of them is complete.
2. The errata patches of the release were not searched. Of Mesa, the build files of OpenBSD (`mk/`, `Makefile`) were read by the terms, not the upstream `meson` files.
3. Nothing was built or run. Whether `libfprint` drives a reader on OpenBSD, and whether the `nv` driver drives a device on a UEFI computer, is not known.
4. Where a statement mixes an absence with a judgement, the search decides the absence only. "No non-visual access path" (A12) is such a judgement: a serial console was not examined. "No documented path" and "no candidate brings" were not searched as statements.
5. The absences on the ports tree are those of the release ports tree and of the amd64 package list. The lists of other architectures were not read.
6. Terms for the ports tree on other functions of KOS-REQ-03, section 5, than Bluetooth and fingerprint readers were not added: Secure Boot and the wireless functions of that table rest on other entries or on kernel and boot code.

### 10.5 Proposed consequences

| No. | Document and statement | Proposed correction | Basis |
|---|---|---|---|
| C-21 | KOS-REQ-03, section 5, row "Fingerprint readers": "The source tree contains no driver", under "not provided by the baseline release on any platform" | State that the base system has no driver, and that packages of the release (`libfprint`, `fprintd`, `login_fingerprint`) drive some readers from user space; neither observed nor qualified. Or state that kulea OS does not provide the function, with the packages named | A09 |
| C-22 | KOS-REQ-03, the NVIDIA row, and ADR-0003, fact 5: no driver; "The display operates on the firmware frame buffer without acceleration and without kernel mode setting" | The absence in the kernel holds, so there is no kernel mode setting. The X sets of amd64 contain the `nv` X driver; what the X server then uses on such a computer is not observed. Mesa's `nouveau` sources are in the tree and are not built | A06 |
| C-23 | ADR-0014, fact 8, "no network applet" | "no applet that selects or configures a network"; status monitors exist as packages | P04 |
| C-24 | KOS-ARC-04, "Ten components of the desktop are absent from the ports tree" | Name the components, or drop the number | P01 |
| C-25 | S-SRC-TREE, the claim | "In the sources of OpenBSD 8.0: no binary compatibility layer, Capsicum, jails, or mandatory access control framework; no PAM library or header in the base system; no kernel driver for NVIDIA graphics devices, for the graphics processor or camera of Apple Silicon computers, or for fingerprint readers; no Bluetooth stack or driver; no UEFI Secure Boot support; no screen reader, speech, or braille software; no union or overlay filesystem in the kernel (`amd(8)` has a type "union"); no build target for a medium with a desktop; no Rust compiler and no Python interpreter. Searched terms and places: `validation/vt-039/absences-terms.txt` (A01 to A15); results: record of VT-039, section 10" | 10.3 |
| C-26 | S-PORTS-TREE, the claim, beside what it has | "No Cinnamon or COSMIC port, volume manager for the file manager, udisks2, NetworkManager, ConnMan, iwd, wicd, or network configuration applet, Mozc, crate of iced, egui, or a Rust binding for Qt, on-screen keyboard for Wayland, second synthesizer with Japanese support, graphical installer framework, Wayland compositor of Xfce, or display manager beside GDM and greetd in the ports tree of OpenBSD 8.0. Terms: `absences-terms.txt` (P01 to P11)" | 10.3 |
| C-27 | ADR-0023, fact 3, "The source tree contains no union or overlay filesystem" (the statements of ADR-0012, KOS-ARC-05 speak of the standard kernel and hold) | "The standard kernel has no union or overlay filesystem. The automounter `amd(8)` of the base system has a type union that shows several directories in one by links; it is no writable layer over a read-only filesystem." The conclusion of the fact, that such a layer cannot be placed over a read-only root, is not affected | A13 |

### 10.6 Decisions

Decided by the architecture role and approved by the project owner with documentation baseline 1.0.4 (`CHANGELOG.md`). They close C-16 of section 9.3.

| Consequence | Decision |
|---|---|
| C-21 | KOS-REQ-03, section 5: the row states that the base system has no driver, that the package set has the library and the sign-in method, that their operation is not observed, and that kulea OS does not provide sign-in with a fingerprint. |
| C-22 | KOS-REQ-03, section 4: the row states the missing kernel mode setting and the X driver `nv`. ADR-0003 is Accepted, so its header has the result. |
| C-23 | ADR-0014, fact 8, as proposed. |
| C-24 | KOS-ARC-04, section 2: the number is dropped, and the statement names what was searched. |
| C-25, C-26 | KOS-REF-02: the two entries state the absences, the terms, and what was found beside them. |
| C-27 | ADR-0023 is Accepted, so its header has the result. KOS-ARC-05 and ADR-0012 speak of the standard kernel and are not changed. |
