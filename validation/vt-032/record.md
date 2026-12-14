# VT-032 Build and test environment

| Item | Value |
|---|---|
| Task | VT-032 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3) |
| RFC and Handoff | [RFC 001](../../rfcs/done/001-validation-environment-and-baseline-facts.md); [H-001-01](../../rfcs/handoffs/001-validation-environment-and-baseline-facts/H-001-01-work-area-and-installation-rig.md) (step 1 of 3); [H-001-04](../../rfcs/handoffs/001-validation-environment-and-baseline-facts/H-001-04-graphical-session.md) (step 2, part 1, with the changes of its review); [H-001-05](../../rfcs/handoffs/001-validation-environment-and-baseline-facts/H-001-05-build-host.md) (step 3, parts 1 and 2); [H-003-01](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-01-vmd-in-a-guest.md) (addition: `vmd(8)` in a guest) |
| Date | Step 1: 2026-12-09. The times in the evidence are UTC, from 2026-12-08 23:09 to 2026-12-09 02:00. Step 2, part 1: 2026-12-10, runs from 00:38 to 02:14 UTC. Changes of its review: 2026-12-10, runs from 03:42 to 05:06 UTC and from 10:47 to 10:55 UTC; test of the changed guard on the host at 12:38 UTC. Part 2: 2026-12-10, runs from 12:40 to 16:00 UTC. Second pass of its review: 2026-12-10, runs from 23:28 to 23:56 UTC. Step 3, part 1: 2026-12-11, runs from 09:28 to 09:55 UTC. Part 2: 2026-12-11, runs from 11:51 to 12:05 UTC. Second attempt with Nomad (review of part 1, section 9): 2026-12-11, run from 23:40 to 23:50 UTC. Second attempt with `dpb` (section 10): 2026-12-12, run from 00:21 to 00:26 UTC. Repair of its attempts (section 11): 2026-12-12, run from 00:53 to 01:01 UTC. Addition H-003-01 (`vmd(8)`): 2026-12-12, 2026-12-13, and 2026-12-14; partial result reviewed on 2026-12-13, then the rows V-7, V-10, V-3, V-4, V-5, and V-12 (section 6.24). |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. |
| Carried out by | Step 1: the architecture role, in place of the developer role, on the instruction of the project owner of 2026-12-09. Step 2: the implementation and testing role. Step 3: the implementation and testing role. |
| State | Complete |
| Result | Partly confirmed. Step 1 is complete. Of step 2 (H-001-04), part 1 is complete with the changes of its review; part 2 is complete (WP-8 to WP-10 and the additions W-1 to W-3) with the items of the second pass of its review; the configuration of the virtual disk for a removal of power is a raw image (O-46). Of step 3 (H-001-05), part 1 is complete with the runs of its review: the rule of the release does not stop every way out of the build account (O-62, O-64, O-65), and a rule set of the task that blocks every packet but those of the fetch account did (O-66). Of part 2, the statement on `vmd(8)` is provisional (O-68). The one attempt with the bulk build tool stopped when `dpb` could not create its control socket, and no port was built in the build directory (O-72). The cause is the mode of `/usr/obj`, which the installer sets to 0770 for the user and group 21 (O-74, O-75). With the mode changed for one run, `dpb` fetched the test port through `_pfetch` and built and packaged it as `_pbuild`; the first run failed in a target of my own by a defect of the procedure, the repeated run made the package, and `dpb` ended with status 0 in both (O-75). No packaged job scheduler is shown to meet the seven criteria of KOS-OPS-02, section 2.6, and the trial of Nomad, in two attempts, ran no task: its client did not start (O-70, O-73). The record ends with the statement on the host operating system of the rig. The addition H-003-01 (a guest of `vmd(8)` on the build host): a guest of `vmd(8)` was installed without manual input (a program answers two questions of the installer), started, stopped, and read by a program; it built the test port under separate accounts with the rule of the release; the memory limit of the class `vmd` did not apply, a kernel started directly found one processor in a guest with two, and the start of the installed system needs the BIOS image, whose package `fw_update -p` verified and refused when changed; two parts are Not determined: the multiprocessor kernel with the BIOS image, and what an inner guest does when the outer guest shuts down (section 6.24). |

## 1. Question

KOS-PMG-04 states the exit evidence of the task as follows.

> Isolated build hosts for the baseline release, and a QEMU test rig in which an OpenBSD guest with a graphical session is installed and operated by an automated test. The input, capture, and result transfer mechanics of the rig (KOS-OPS-02, section 2.4), and the evaluation of the job schedulers against the criteria of KOS-OPS-02, section 2.6. The four variants of the virtual reference machine with their device models, among them a wireless adapter without a driver and an adapter whose firmware is not on the media. A display of 1366 by 768 pixels. The record of the QEMU version and of the firmware image.

Step 1 (H-001-01) answers this part: Can the unmodified OpenBSD 8.0 be installed in a QEMU guest without manual input, from verified artifacts only, in a guest without a route to another network? Do the three mechanisms of KOS-OPS-02, section 2.4, that the installation needs work on this guest: input as key events, capture of the display, and start from a recorded disk state? Which drivers attach to the device classes of KOS-OPS-03, section 3.1?

Step 2, part 1 (H-001-04) answers this part: Can the rig test a graphical desktop? That is a guest with an Xfce session from the official packages of OpenBSD 8.0, on a display of 1366 by 768 pixels, in which a test program of the session user operates another program through the accessibility interface (AT-SPI). Can files go into a guest and out of it on a second disk? Can the rig know the state of a guest from signals of the guest instead of an unchanged display, and does a pause of the heat guard change what the guest receives from typed input?

Step 3, part 1 (H-001-05) answers this part: Can a package be built on OpenBSD 8.0 in the way that the project will build its own packages, through the ports framework of the release, with one account that fetches and another that builds, and with the build account cut off from the network? Does each protection show itself beside a control?

## 2. Result

Yes, with one device class that does not work. The unmodified installation image of OpenBSD 8.0 was installed ten times in ten attempts with a complete response file, without manual input. In the three runs with the final guest definition, the time from the start of QEMU to the login prompt of the installed system was 112 to 138 seconds. The only input before the installer read its response file was sent as key events: the choice of the automatic installation and the location of the response file. The three mechanisms worked. Every kernel driver that KOS-OPS-03, section 3.1, names attached, but `azalia(4)` found no codec on the High Definition Audio device of QEMU, so the guest has no audio device. Two attempts before the ten stopped at a question of the installer: the response file had no answer for one, and the answer `no` for the other. Both are recorded. Of the destinations that an installed guest tried, the service of the rig answered a connection and no other did. The gateway address of QEMU answered echo requests.

**Step 2, part 1.** Yes. A test program in the session of the test user operated the editor `mousepad` through AT-SPI alone, in five of five runs from the recorded disk state, on a display of 1360 by 768 pixels: it inserted a text through the interface `EditableText` and saved the file through the action of the menu item `Save`. In each run the host found the text in the saved file, which root sent out on the second disk, and the test that looks for an element that does not exist ended with status 1 after 60 to 61 seconds. Five runs show no failure rate. The session was set up only from the documentation in the guest, with four stated changes. `pkg_add` installed its 190 packages (477,662,136 bytes) from the local copy with its signature check, and every package file of the local copy agrees with the signed list. A copy of a package file with one changed byte was refused, by `signify` alone and by `pkg_add`, and the unchanged file was installed. A change in the body of the file left a partial installation recorded in the package database. The firmware offers a mode of 1366 by 768 pixels, and the kernel and the X server used it. However, the display of QEMU shows 1360 pixels of each line, so that the capture is sheared. The architecture role decided on 1360 by 768 pixels, the largest mode that the firmware offers when the display device has 4 MB of video memory. In it the kernel, the X server, and the capture agree. The runs before the decision used 1440 by 900; they are listed and passed as well. Text and binary files went into the guest and out of it on a second disk with agreeing checksums, and the reader of the host rejected seven archives that break its rules. In the graphical runs, signals of the guest replace the unchanged display for the end of the start, the sign-in, and the ready session. The login window of `xenodm` is still recognized by an unchanged display. The hypothesis of the VT-027 record was confirmed. A stop and continuation of the process group of a run while the rig typed a line, as the heat guard does, added one character in seven of ten lines: a repeat of the key typed just before. Design rule 1 is therefore needed: a typed line is confirmed by the checksum or the signal that it causes, and a damaged line causes none. A pause of the heat guard while the guest started also ended a wait for an unchanged display too early, so that the rig typed the sign-in into the output of the start. The rig now measures its waits in a time without pauses; with stops of 30 seconds during the start, it signed in after the login prompt in three of three runs. The helper of those runs ended one pause of the heat guard early; the guard now stops the group again at every reading of its pause, which a test on the host showed (O-44, O-45). The installed guest reached the service of the rig and no other destination, as in step 1. A sign-in as root in the login window of `xenodm` gives root an X session.

**Step 3, part 1.** Yes, with one finding (question 01 of the review request, which the review of part 1 answered; O-66). The build host `vt032-build` is the installed standard variant with the ports tree of the release, which the guest verified with the key in its own `/etc/signify` before it unpacked it (742 MB in `/usr/ports`; `/usr` keeps 1.45 GB free). The test port of this task has a distribution file that a procedure of the host makes with the same bytes in every run, and a `distinfo` that the host writes before the guest sees the file. `_pfetch` fetched the file; `_pbuild` extracted, built, tested, staged, and packaged it; `pkg_add` installed the package, which ran and was removed. The user `tester` started every target; root only set up the framework (`make fix-permissions`, which only root may run). The framework needs three settings in `/etc/mk.conf` and four rules in `/etc/doas.conf` (O-57). The packet filter of the release refused the retrieval of the build account, with an entry in its log, while root and the fetch account retrieved the same file; the retrieval inside the build was refused as well. A distribution file with one changed byte was refused at the checksum, and nothing was extracted. A missing one failed the fetch. Without privilege separation the user fetched and built, and the retrieval inside the build reached the service. `portcheck` and the library check of the framework each reported their defect, but the library check ends with status 0 when it reports one. Two findings for the method: when the sites of a port fail, the framework tries mirrors of OpenBSD on the internet unless `SITE_OPENBSD` is empty (O-60); and the rule of the release covers only the TCP and UDP sockets that the build account owns, so the four set-user-ID network tools (`ping`, `ping6`, `traceroute`, `traceroute6`) and the local mail service let data of the build account leave the guest, over IPv4 and IPv6 (O-62, O-64, O-65). The service of the rig was not reached that way. A rule set of the task that blocks every packet in both directions and passes only TCP of the fetch account (and of root, for the rig) to the service stopped all of these ways, with a log entry for each, while the complete build passed (O-66). With `CHECK_LIB_DEPENDS=Yes`, `make package` fails for a port that does not declare a library it links (O-67).

**Step 3, part 2.** Partly. A `vmd(8)` guest is not shown to be adequate as a build host: the statement rests on sources alone and is provisional, and the build times that ADR-0019, section 8, item 2, asks for were not measured (O-68). The build directory of the ports infrastructure was made by `proot(1)` from its manual page, in 92 seconds of the guest and 2,003,444 KB, on `/usr/obj` mounted again with `dev`, because every file system of the automatic layout but `/` is `nodev`. Run as root, as its manual prefers, `dpb(1)` stopped at its start: the log account `_pbuild` could not create the control socket in the directory of the logs ("Permission denied"). The cause is the mode of `/usr/obj`: the installer makes it 0770 for the user and group 21 (`install.sub`, lines 2973 to 2981), and `dpb` works as `_dpb`, `_pbuild`, and `_pfetch`, none of which can search it (O-74). A second attempt, with `/usr/obj` changed to 0755 for the one run, fetched the test port through `_pfetch`, and `_pbuild` extracted, patched, configured, built, staged, and packaged it in 9.18 seconds of `dpb`. The first run of it stopped in a target of my own by a defect of the procedure; a repeated run with that block repaired made the package (O-75). The attempts of the review, made by the build itself as `_pbuild`, all failed: the set-user-ID tools do not receive their rights on the `nosuid` file system, the packet filter refused the connection to the service, the mail did not enter the queue, and only the connection to the mail port on the loopback interface succeeded (O-75). `dpb` ended with status 0 in the failed and in the successful run. It is not shown that a port in the build directory sees its declared dependencies only (KOS-OPS-01, section 5.2, item 2): the test port declares none. Five packaged job schedulers were found: Buildbot, Jenkins, GitLab Runner, Rundeck, and Nomad (O-69). None is shown to meet all seven criteria of KOS-OPS-02, section 2.6: criterion 3 is not determined for any of them; Buildbot does not meet two criteria, and Jenkins, GitLab Runner, and Rundeck one each; for Nomad, criteria 5 and 6 are not determined as well (O-70). The license marker of each port is recorded; that of Nomad is `BSL-1.1` (O-70). The trial of Nomad installed the package from the local copy with its signature checked. In the first attempt both agents ended at once on a configuration bound to `127.0.0.1`, with "Defaulting advertise to localhost is unsafe, please set advertise manually", while its documentation says that the advertise address defaults to the bind address. In the second attempt, with an `advertise` block, the server ran and accepted the job, and the client ended at its start with "fingerprinting failed: short syscall ret 104 bytes". No task ran, so criterion 5 stays open (O-73).

## 3. Environment

| Item | Value |
|---|---|
| Host operating system | CachyOS Linux (rolling release), kernel 7.3.8-1-cachyos, amd64 |
| Host processor | An amd64 processor with the virtualization extension of AMD. Its model, frequency, and features are not published (section 7, item 6). |
| QEMU | 11.1.4 (package `qemu-system-x86` 11.1.4-1) |
| Acceleration | KVM |
| Firmware | `OVMF_CODE.4m.fd` of the package `edk2-ovmf` 202611-1, SHA-256 `cbabb20bb33d960f9106e0d76cd0668000ffc5bbcc2de3717eb4db7806532801`. Variable store: a copy of `OVMF_VARS.4m.fd` of the same package for each guest, SHA-256 `5d2ac383371b408398accee7ec27c8c09ea5b74a0de0ceea6513388b15be5d1e`. The package holds a second image with Secure Boot support, `OVMF_CODE.secboot.4m.fd`. It is not used. |
| Other host tools | `signify` 33 (package `signify` 33-1.1), `curl` 8.23.0, Python 3.14.10 |
| Rights | The account that ran the work, without administrator rights. The device `/dev/kvm` is open to every account on this host. |

The guest is defined by one command line, in [`30-guest.sh`](./30-guest.sh). The file prints the complete command line before it starts QEMU. For the final installation it is in [`evidence/runs/run7/qemu.log`](./evidence/runs/run7/qemu.log).

| Property | Value |
|---|---|
| Machine | `q35`, 2 virtual processors, 4096 MB of memory. No default device (`-nodefaults`). |
| Processor model | `qemu64`, a model that QEMU defines, with the virtualization extension off (`svm=off`). The guest reports `QEMU Virtual CPU version 2.5+`. |
| Target disk | qcow2 image of 40 GB as a virtio block device |
| Installation medium | `install80.img`, raw, read only, as a USB storage device. Attached only for an installation, and verified before each. |
| Network | One virtio network adapter on the user-mode network of QEMU with `restrict=on`. One forwarding rule: TCP port 80 of the address 10.0.2.100 is answered by [`serve.py`](./serve.py), which QEMU starts for each connection. |
| Entropy | virtio entropy device |
| Display | The device `VGA` of QEMU. The kernel uses the frame buffer of the firmware. QEMU shows no window (`-display none`). |
| Input | USB keyboard and USB tablet on a `qemu-xhci` controller. No PS/2 controller (`i8042=off`). |
| Audio | `intel-hda` with the codec `hda-duplex`, on an audio back end that produces and records no sound |
| Serial port | The first serial port of the guest is written to the file `serial.log` of the run. |
| Control | QEMU Machine Protocol on a UNIX socket in the directory of the run. No network listener. |

The processor count, the memory size, the disk size, and the processor model are provisional (H-001-01, WP-4, and section 9, C-3).

**Step 2.** The guests of step 2 use the guest definition of step 1, with these changes to `30-guest.sh`:

- **Display device.** `-device VGA,vgamem_mb=4` instead of `-device VGA`, on the decision of the architecture role (question 01, C-12). With 4 MB of video memory, the largest mode that the firmware offers is 1360 by 768, and the boot loader takes it (O-28, O-29). The guest needs no `/etc/boot.conf`. The guests `vt032-s` and `vt032-c` were installed before the decision, with `-device VGA`.
- The variable `KULEA_RIG_DISPLAY` names another display device. Only `75-display.py` sets it. The device keeps its place in the command line, so the other devices keep their addresses on the PCI bus.
- The option `transfer` attaches `RUNDIR/transfer.img` as a second virtio block device after all other devices. It is written also with `snapshot` (`snapshot=off` for this drive), so that results reach the host.
- For part 2, and not used in part 1: the variable `KULEA_RIG_MEMORY` (memory in MB, 4096 when it is not set), the option `audio-out` (the audio back end writes `RUNDIR/audio.wav`), the option `second-disk` (a second disk image `NAME-second.qcow2`), and the variable `KULEA_RIG_EXTRA` (further device options). The option `writethrough` (part 2, O-46) opens the target disk with `cache=writethrough`.
- **Audio device (part 2, WP-9).** `-device usb-audio,bus=usb.0,audiodev=audio` instead of `-device intel-hda -device hda-duplex,audiodev=audio`, on the evidence of O-47. Runs before that used Intel HDA, which gives no `audio(4)` device.
- **Guests of the variants (part 2, WP-10).** `vt032-min`, installed with `KULEA_RIG_MEMORY=1024` and `KULEA_RIG_DISK_SIZE=16G`, and `vt032-two`, installed with `KULEA_RIG_SECOND_DISK=8G` (the second disk `vt032-two-second.qcow2`). Both with `40-install.py` and the guest definition with the selected audio device. `40-install.py` takes the disk size from `KULEA_RIG_DISK_SIZE` (40G when it is not set) and creates a second disk with `KULEA_RIG_SECOND_DISK`.

| Guest | What it is |
|---|---|
| `vt032-s` | Installed with `40-install.py` and the committed response file, then changed by the stages `packages` and `setup` of `80-session.py`. Its disk image after the setup is the recorded disk state of the graphical runs. |
| `vt032-c` | The installed state of `vt032-s`, before the packages: a copy of its disk image and variable store, taken after the installation run. In a repetition, a second installation with `40-install.py` can take its place. It has no `xenodm` and is used for the runs on the text console (WP-4, WP-6). |
| `vt032-g` | Installed after the decision on the display, with `-device VGA,vgamem_mb=4`, then changed by the stages `packages` and `setup`. It replaces `vt032-s` as the guest of the session. |
| `vt032-g-installed`, `vt032-t` | Copies of the installed state of `vt032-g`, before the packages, made with `76-copy.py`, which compares the SHA-256 of each copy. `vt032-g-installed` stays unchanged, for runs on the text console that need the installed state. `vt032-t` is for the runs on the text console of part 2. |
| `vt032-build` | The build host of step 3: a copy of `vt032-g-installed` (the installed state of the standard variant, before any package), made by `76-copy.py` inside `94-build-host.py`, with the ports tree of the release in `/usr/ports` (O-55). Its disk state after the ports tree is the recorded state of every build run. |

**Language in the guest.** The AT-SPI test program is written in Python 3 and uses the package `py3-atspi` of the release (decision of the architecture role in H-001-04). RFC 001, section 5.1, rule 7, allows only `sh(1)`, `ksh(1)`, and the tools of the base system in a guest. This is a difference from the RFC, for this test program only. It sets no precedent.

**Step 3.** The build host uses the guest definition of step 2, unchanged. Every build run starts it with `snapshot` from its recorded disk state, and `96-build.py` compares the SHA-256 of its disk image and variable store with the recorded state (`guests/vt032-build.state` of the work area, and `build-host.txt`) before and after each run.

## 4. Artifacts

**Key.** The base key of OpenBSD 8.0, `openbsd-80-base.pub`, was taken in three copies: from the OpenBSD source tree (commit `9720849d`), from the release page in the OpenBSD web tree (commit `e5820f5b`), and from the mirror. The three are equal ([`evidence/key.txt`](./evidence/key.txt)). The key value is:

```
RWSMSt0erHTctUxq2JDAgQRo64ztikp8JvQeiSPte3NZ0Geou0TkTEiE
```

**Files.** Two signed checksum lists and seventeen files were retrieved from `https://cdn.openbsd.org/pub/OpenBSD/8.0/`. The signature of each list verified with the key, and each file verified with `signify -C` against the list of its directory. [`evidence/artifacts.txt`](./evidence/artifacts.txt) lists each with its size and SHA-256.

The guest of this step uses one of the files:

| File | Size in bytes | SHA-256 | Verification |
|---|---|---|---|
| `amd64/install80.img` | 839352320 | `f64311b5bb1078a47fe62f1dca269061906d7318c7f0a2db36b4c0171993d7df` | Verified |

The other sixteen (the kernels and file sets of `amd64/`, `BUILDINFO`, and the source archives `src.tar.gz`, `sys.tar.gz`, `xenocara.tar.gz`, `ports.tar.gz`) are in the local copy for the later Handoffs. No package was retrieved.

**Check of the verification.** The verification accepts an unchanged file, rejects a file with one byte added, and rejects a checksum list with one digit changed ([`evidence/verify-check.txt`](./evidence/verify-check.txt)).

**Packages (step 2).** The signed list `SHA256.sig` of `pub/OpenBSD/8.0/packages/amd64/` was retrieved, and its signature verified with `openbsd-80-pkg.pub` of the extracted release sources (`signify -V -e`). It names 13060 package files, each line in the expected form. A package file entered the local copy only when the guest had asked for it and its checksum agreed with the list (`signify -C`). The local copy holds 190 package files, 477,662,136 bytes in all, far below the limit of 4 GB. [`evidence/packages.txt`](./evidence/packages.txt) lists each with its size, SHA-256, date of retrieval, and the result of the check, which is repeated when the list is written. The host does not unpack a package. The unsigned `index.txt` is not used.

**Test accounts of the guests.** `root` with the password `rig-root-password`, and `tester` with the password `rig-user-password`. They are not secrets.

## 5. Procedure

Every command is run from the top directory of the repository, by an account without administrator rights. `NAME` is a name that the person chooses for an installation.

| Step | Command | What it does |
|---|---|---|
| 1 | `sh validation/vt-032/10-key.sh` | Creates the work area. Compares the three copies of the key. Installs the key in the work area only when they are equal. |
| 2 | `sh validation/vt-032/20-fetch.sh` | Retrieves the files over HTTPS into a staging directory and verifies each. A file enters the local copy only after its verification. A file that fails is set aside and the procedure fails. |
| 3 | `sh validation/vt-032/21-verify-check.sh` | Shows that the verification rejects changed input. |
| 4 | `python3 validation/vt-032/40-install.py NAME` | Creates an empty disk, installs OpenBSD without manual input with the response file [`install.conf`](./install.conf), waits for the first start, reads its state, and shuts the guest down. |
| 5 | `python3 validation/vt-032/50-observe.py NAME RUN` | Starts the installed guest with writes that do not reach the disk image, signs in with key events, and reads the state of the system. |
| 6 | `sh validation/vt-032/60-disk-state.sh NAME` | Runs step 5 twice. Fails when the SHA-256 of the disk image or of the variable store changed, or when the second run finds a file that the first created. |
| 7 | `python3 validation/vt-032/65-reach.py NAME` | Tries destinations from inside the installed guest, among them listeners that the procedure opens on the IPv4 and IPv6 loopback addresses of the host. Fails when a destination other than the service of the rig answers, or when the output of a probe is not a known refusal. |
| 8 | `python3 validation/vt-032/55-audio.py NAME` | Starts the installed guest once for each of six audio devices of QEMU and reads what the guest reports. |
| 9 | `python3 validation/vt-032/70-evidence.py ITEM...` | Copies logs and captures of runs to `evidence/runs/`, as text. Its header states what it changes in the text. |
| 10 | `sh validation/vt-032/90-check.sh` | Checks the files under `validation/` before a commit. |

The other files: [`lib.sh`](./lib.sh) holds the common settings, [`rig.py`](./rig.py) operates one guest through the QEMU Machine Protocol, and [`serve.py`](./serve.py) answers the requests of the guest.

Settings. The work area is `.git-exclude/work/phase1/`, which is not versioned, with the directories `keys/`, `mirror/`, `guests/`, `runs/`, and `served/` (the files that the rig offers to a guest). The variable `KULEA_WORK` names another work area, `KULEA_MIRROR` another mirror, `KULEA_OPENBSD_TREES` the directory with the OpenBSD source and web trees that step 1 reads, and `KULEA_FW_CODE` and `KULEA_FW_VARS` other firmware files.

How the rig knows what the guest does:

1. The guest reports nothing to the rig before a system is installed, and the rig does not read the display. It takes a display that has not changed for a set time as the sign that the guest waits for input: 12 seconds at the installer, 60 seconds for the first start, 20 seconds for a later start.
2. The end of the installation is the event `RESET` of QEMU, which follows the restart by the installer.
3. An installed system writes text to its first serial port (`/dev/cua00`), and the rig reads the file that QEMU writes. A command that the rig types has the form `{ echo '=== title'; command; echo '=== end'; } >/dev/cua00 2>&1`. A last line that the guest writes shows the rig that all commands ran.
4. The guest is shut down with the power button event of QEMU (`system_powerdown`).

The stored evidence was written with:

```
python3 validation/vt-032/70-evidence.py try1 try1/failed.png try2 try2/failed.png \
    try3 run1 run2 run3 run4 run5 run6 \
    run7 run7/1-installer-prompt.png run7/2-response-file-question.png \
    run7/4-first-start.png run8 run9 \
    run7-state-1 run8-observe run9-observe run8-state-1 run8-state-2 run9-reach
```

### 5.1 Step 2

Each command runs under the resource guard of VT-027: `python3 -I validation/vt-027/guard.py LABEL -- COMMAND`. The guard waits while the load of the host is above its limit, runs the command with the lowest priority, and pauses it when the host is too warm. The resource rules of the project owner were kept in every run of step 2, except for part of one pause of the guard, which a test helper ended early (O-44). Their figures stay in the work area. After O-44 the guard was changed (section 7, item 28): it reads the temperature every second, and while it waits for its resume limit it stops the group again at every reading (O-45). The runs of part 1 used the guard before this change.

| Step | Command | What it does |
|---|---|---|
| 11 | `sh validation/vt-032/22-packages.sh list` | Retrieves and verifies the signed list of the package directory, and writes the directory listing that the service of the rig answers for that directory: every package file of the list. |
| 12 | `python3 validation/vt-032/75-display.py NAME [VARIANT...]` | Starts the installation medium with an empty scratch disk for each display variant, captures the prompt of the installer, and writes the size of the capture. With `--modes NAME VARIANT` it lists the graphics modes of the firmware at the prompt `boot>`. A variant `vars=FILE ...` uses a variable store of `python3 -I validation/vt-032/74-varstore.py [WIDTH HEIGHT]`. |
| 13 | `python3 validation/vt-032/40-install.py NAME`, then, on the installed state (for `vt032-g` its copy `vt032-g-installed`), `KULEA_EVIDENCE_STEP=step2 python3 validation/vt-032/65-reach.py NAME` | Step 4 and step 7 of step 1 for the guest of the session. The variable makes `65-reach.py` write `reach-step2.txt`, so that the evidence of step 1 stays. |
| 14 | `python3 validation/vt-032/80-session.py packages NAME` | Runs `guest-packages.sh` in the guest until `pkg_add` completes. After each failed round it adds the package files that the guest asked for and the local copy lacked (`22-packages.sh missing RUN`). |
| 15 | `sh validation/vt-032/22-packages.sh evidence` | Checks each package file of the local copy against the signed list again and writes `evidence/packages.txt`. |
| 16 | `python3 validation/vt-032/80-session.py docs NAME` | Prints the documentation that the guest holds for the session. It changes nothing. |
| 17 | `python3 validation/vt-032/80-session.py setup NAME` | Delivers the agent and the launcher and runs `guest-setup.sh`: the changes S-2 to S-5 (O-33). |
| 18 | `python3 validation/vt-032/79-session-evidence.py NAME RUN` | Writes `packages-guest.txt` and `session-setup.txt`, extracts of the runs of steps 14, 16, and 17. |
| 19 | `python3 validation/vt-032/81-observe.py NAME [LABEL]` | One graphical run with the observations of WP-3, a capture of the desktop, and pointer events. With `--run RUN LABEL` it writes the evidence of a stored run again. |
| 20 | `python3 validation/vt-032/82-atspi.py NAME 5` | Five graphical runs of the AT-SPI test, each from the recorded disk state. |
| 21 | `python3 validation/vt-032/77-transfer.py vt032-c` | On the guest `vt032-c` (section 3): transfer in both directions on the second disk, and the archives that the host rejects. |
| 22 | `python3 validation/vt-032/78-typing.py vt032-c 10` | Ten typed lines, each with a stop and continuation of the process group of the run while it is typed. |
| 23 | `python3 validation/vt-032/76-copy.py SOURCE NAME` | Copies the disk image and the variable store of a guest to a new name, refuses an existing name, and compares the SHA-256 of each copy. |
| 24 | `python3 validation/vt-032/83-tamper.py NAME body` and `... NAME header` | The check of signatures by `pkg_add` with a changed copy of a package file (O-42). A root job on the second disk (`session/job-tamper.sh`) with a plan of steps. |
| 25 | `python3 validation/vt-032/88-start-pause.py NAME early\|late\|random` | Stops the process group of the run for 30 seconds while the guest starts, then signs in and runs a delivered program (O-44). With `--evidence NAME` it writes `start-pause.txt` from the stored runs. |
| 26 | `python3 -I validation/vt-032/91-guard-test.py --evidence guard-test`, and with `--guard FILE --evidence guard-test-before` for the guard of commit `138c14b` | Runs the guard on a small child program with a scripted reading function in place of the temperature, and checks that the guard holds its pause against a `SIGCONT` from another process (O-45). Runs on the host, without a guest; it is not a heavy run. |

`NAME` is `vt032-g` for the runs after the decision on the display size, and was `vt032-s` before it (section 6.5).

New files: [`desk.py`](./desk.py) carries out one graphical run, [`transfer.py`](./transfer.py) writes and reads the second disk. The files `guest-*.sh` run as root on the text console, and the files of [`session/`](./session/) run in the guest of the session: `agent.sh` as root, and `launcher.sh`, `observe.sh`, `atspi.sh`, and `atspi-test.py` as `tester`.

How the rig knows what the guest does, in step 2:

1. **Programs instead of typed commands (design rule 1).** A program reaches the guest as a file of the service of the rig. The rig types one line, `ftp -Vo /tmp/rig.sh http://10.0.2.100/rig/NAME&&echo RIGSHA $(sha256 -q /tmp/rig.sh)>/dev/cua00`, and compares the checksum that arrives on the serial port with the file that it offered. Only then it types `sh /tmp/rig.sh`. The program writes its output to the serial port, between `=== NAME begin` and `=== NAME end STATUS`. A file that another program installs is delivered in the same way to another name below `/tmp` (`rig.deliver`). The arrival of the first checksum confirms that the sign-in typed before it reached a shell.
2. **Signals of the guest.** In the guest of the session, the agent of root (`session/agent.sh`, started by `/etc/rc.local`) writes `RIGSIGNAL start-complete` when `init` has started `getty` after `/etc/rc`, `RIGSIGNAL signed-in tester` when a process `xfce4-session` of `tester` exists, and `RIGSIGNAL session-ready` when the launcher, which the session starts, has written its file. The rig reads the time of a signal when it finds the line, which can be later than the guest wrote it.
3. **Jobs on the second disk.** In a graphical run the host writes an archive with `job.sh` and the files of the test to the second disk. The agent reads it, prints the SHA-256 of each file, and runs `job.sh` only after the service offers `rig/go` with the checksum of `job.sh`. The host writes that file after it has compared all checksums. The job places the test files in `~tester/.rig/in`, and the launcher runs `test.sh` inside the session. A test asks the host for an action, such as a capture, with a file `signal-WHAT`, which the job reports as `RIGSIGNAL test WHAT`. The job writes the result files to the second disk and prints their SHA-256.
4. **Where the unchanged display remains.** The installation (`40-install.py`), whose installer gives no signal. The login prompt of the guests without the agent: the runs on the text console of step 2, and the procedures of step 1. The login window of `xenodm` in the graphical runs, for which no signal shows that it accepts input (10 seconds).
5. **Time without pauses.** Every deadline and every interval of `rig.py` is measured in a time that does not count a pause of the process group (`rig.CLOCK`). A pause has two signs, and either is enough: the rig receives `SIGCONT`, with which the guard continues the group, or two polls of a wait are more than 5 seconds apart (a wait polls at least once a second). After a pause, the interval of an unchanged display starts again, and the display after the pause is the reference. Each pause is a line of `rig.log` with its length. The times in `rig.log` stay the real time since the start of QEMU. `desk.py` measures the limit of a job in the same time.

Typed lines that remain in step 2 (E-7):

| Where | Typed |
|---|---|
| `40-install.py` | `a` and the location of the response file at the installer, then the sign-in as root and the commands of step 1 that read the state of the first start |
| `65-reach.py` (step 1, changed in step 2) | The sign-in as root, the retrieval line, and `sh /tmp/rig.sh`. Until its first run on `vt032-g` it typed its probes in full (section 7, item 18). |
| `80-session.py`, `77-transfer.py`, `78-typing.py` | The sign-in as root (name and password), the retrieval line, and `sh /tmp/rig.sh`. `78-typing.py` also types its test lines, which have no effect, and `end`. |
| Graphical runs (`desk.py`) | The sign-in of `tester` in the login window of `xenodm` (name and password). No other key event. |

The stored evidence of step 2 was written with:

```
python3 validation/vt-032/70-evidence.py vt032-s vt032-modes vt032-modes/modes.png \
    vt032-s-observe-1 vt032-s-observe-1/desktop.png \
    vt032-s-observe-2 vt032-s-observe-2/desktop.png \
    vt032-s-atspi-1 vt032-s-atspi-2 vt032-s-atspi-3 vt032-s-atspi-4 vt032-s-atspi-4/atspi.png \
    vt032-s-atspi-5 vt032-s-atspi-6 vt032-s-atspi-7 vt032-s-atspi-8 \
    vt032-c-transfer-1 vt032-c-typing-1
python3 validation/vt-032/79-session-evidence.py vt032-s vt032-s-setup-5
python3 validation/vt-032/81-observe.py --run vt032-s-observe-1 gop16
python3 validation/vt-032/78-typing.py --run vt032-c-typing-1
python3 validation/vt-032/70-evidence.py vt032-g vt032-g-observe-1 vt032-g-observe-1/desktop.png \
    vt032-g-atspi-1 vt032-g-atspi-1/atspi.png vt032-g-atspi-2 vt032-g-atspi-3 vt032-g-atspi-4 \
    vt032-g-atspi-5 vt032-g-tamper-1 vt032-g-tamper-2 vt032-g-tamper-3
python3 validation/vt-032/79-session-evidence.py vt032-g vt032-g-setup-1
python3 validation/vt-032/81-observe.py --run vt032-g-observe-1 ""
python3 validation/vt-032/70-evidence.py vt032-g-reach vt032-g-reach-2 vt032-g-reach-2/failed.png \
    vt032-g-installed-reach vt032-g-installed-reach-2 vt032-g-installed-start-pause-1 \
    vt032-g-installed-start-pause-2 vt032-g-installed-start-pause-3
python3 validation/vt-032/88-start-pause.py --evidence vt032-g-installed
```

The first four commands wrote the evidence of the runs before the decision on the display size. Their files were renamed afterwards, without a change of content: `session-observations-gop18.txt`, `atspi-runs-gop18.txt`, `packages-guest-vt032s.txt`, and `session-setup-vt032s.txt`. The two captures with 1440 by 900 pixels (`vt032-s-observe-2/desktop.png`, `vt032-s-atspi-4/atspi.png`) were removed after the decision, because the record no longer cites them. `82-atspi.py` wrote `atspi-runs.txt`, and `83-tamper.py` the files `package-tamper-*.txt`. `65-reach.py` wrote `reach-step2.txt` in the run `vt032-g-installed-reach-2`; the result of `vt032-s-reach` is kept as `reach-step2-vt032s.txt`.

The runs of the package rounds, of the documentation, and of the setup are not copied whole: their serial output holds readme files and manual pages of the packages and of the release. `79-session-evidence.py` stores extracts.

### 5.2 Step 2, part 2

The guest of the runs on the text console is `vt032-t` (section 3). Every command runs under the changed guard (section 5.1).

| Step | Command | What it does |
|---|---|---|
| 27 | `python3 validation/vt-032/86-power.py vt032-t WAY [REPETITIONS]`, with `WAY` `start` (control, 1), `kill` (3), `reset` (3), `kill-writethrough` (3), and `kill-raw` (3) | Removal of power at a chosen step (WP-8, O-46). Each repetition runs on a new overlay image of the recorded disk state; `kill-raw` on a raw copy of it, made with `qemu-img convert` and deleted after the repetition. `python3 -I validation/vt-032/93-images.py` writes `power-images.txt` from the overlay images that the runs left in the work area. It writes `power.txt` from the runs with the current procedure files. The frames of the display are looked at, and `power-display.txt` is their transcription. |
| 28 | `python3 validation/vt-032/87-audio.py vt032-t [LABEL...]`, with the labels `ac97`, `es1370`, `usb-audio`, and `definition` (the guest definition as it is); `--evidence vt032-t` writes `audio-tone.txt` from the last stored run of each | The played tone (WP-9, O-47). Each label is one start with `snapshot` and `audio-out`. |
| 29 | `KULEA_RIG_MEMORY=1024 KULEA_RIG_DISK_SIZE=16G python3 validation/vt-032/40-install.py vt032-min`, then `KULEA_RIG_MEMORY=1024 python3 validation/vt-032/92-variants.py vt032-min` | The variant "minimum resources" (WP-10, item 2, O-49): installation, and a start with `snapshot` in which `guest-variant.sh` reports memory, disks, filesystems, swap, and the log of the relinking of the kernel |
| 30 | `KULEA_RIG_SECOND_DISK=8G python3 validation/vt-032/40-install.py vt032-two`, then `python3 validation/vt-032/92-variants.py vt032-two second-disk` | The variant "two disks" (WP-10, item 3, O-50). `92-variants.py --evidence vt032-min vt032-two` writes `variants.txt`. |
| 31 | `python3 validation/vt-032/89-devices.py vt032-t` | The variant "unknown devices" (WP-10, item 4, O-51): `devices.txt` |
| 32 | `python3 validation/vt-032/75-display.py --out display-other.txt vt032-w1 "-device ramfb" "-device virtio-vga"`, and `75-display.py --modes vt032-w1-modes-ramfb "-device ramfb"` and the same with `virtio-vga` | Other display devices (review W-1, O-52), without a change of the guest definition |
| 33 | `python3 validation/vt-032/85-stopped.py vt032-g` | AT-SPI and an application that does not answer (review W-2, O-53): `atspi-stopped.txt` |
| 34 | `python3 validation/vt-032/84-connections.py vt032-t` | Connections of the guest to the service of the rig (review W-3, O-54): `connections.txt` |
| 35 | `KULEA_RIG_DISPLAY="-device virtio-vga" python3 validation/vt-032/81-observe.py vt032-g w1-gop --gop 16`, then the same variable with `python3 validation/vt-032/82-atspi.py vt032-g 1 --gop 16` | The trial of `virtio-vga` at mode 16 of the firmware (review, section 12.3, item 2; O-52): `session-observations-w1-gop.txt` and `atspi-runs-gop.txt`. Two starts with `snapshot`; the guest definition unchanged. |

Typed lines of part 2: the sign-in as root, the retrieval line, and `sh /tmp/rig.sh`, as in part 1. After a removal of power, the rig types them only after the guest has written `RIGRC rc.local` on the serial port (O-46).

The stored evidence of part 2 was written with:

```
python3 validation/vt-032/70-evidence.py $(cd .git-exclude/work/phase1/runs && \
    ls -d vt032-t-power-* | sort -V) vt032-t-power-kill-12-restart/stopped.png \
    vt032-t-power-reset-7/frames/013.png
python3 validation/vt-032/70-evidence.py vt032-t-audio2-ac97-1 vt032-t-audio2-ac97-2 \
    vt032-t-audio2-es1370-1 vt032-t-audio2-es1370-2 vt032-t-audio2-usb-audio-1 \
    vt032-t-audio2-definition-1
python3 -I validation/vt-032/87-audio.py --evidence vt032-t
python3 validation/vt-032/70-evidence.py vt032-min vt032-two vt032-min-variant-1 \
    vt032-two-variant-1 vt032-t-devices-1 vt032-t-connections-1 vt032-w1-1 vt032-w1-2 \
    vt032-w1-modes-ramfb vt032-w1-modes-virtio-vga vt032-w1-modes-virtio-vga/modes.png \
    vt032-g-stopped-1
python3 validation/vt-032/70-evidence.py vt032-t-power-kill-raw-1 vt032-t-power-kill-raw-1-restart \
    vt032-t-power-kill-raw-2 vt032-t-power-kill-raw-2-restart vt032-t-power-kill-raw-3 \
    vt032-t-power-kill-raw-3-restart vt032-min-variant-2 vt032-min-variant-3 vt032-two-variant-2 \
    vt032-g-observe-2 vt032-g-observe-2/desktop.png vt032-g-atspi-6
python3 validation/vt-032/92-variants.py --evidence vt032-min vt032-two
python3 -I validation/vt-032/93-images.py
```

### 5.3 Step 3

Every guest run runs under the guard (section 5.1).

| Step | Command | What it does |
|---|---|---|
| 36 | `python3 validation/vt-032/94-build-host.py vt032-build` | WP-1: verifies `ports.tar.gz` of the local copy on the host and offers it with the signed list; copies `vt032-g-installed` to `vt032-build` with `76-copy.py`; starts it without `snapshot`. [`guest-ports.sh`](./guest-ports.sh) retrieves both files, verifies the archive with `signify -C` and `/etc/signify/openbsd-80-base.pub` of the guest, unpacks it in `/usr` when it verifies, and reports the tree and the free space. The procedure then writes the recorded disk state. `--evidence vt032-build` writes `build-host.txt`. |
| 37 | `python3 -I validation/vt-032/95-distfile.py [--evidence]` | WP-2: makes the distribution file twice from `testport/source` and fails when the two differ; writes `distinfo` when it does not exist and fails when it differs; offers the file through the service of the rig. With `--evidence`, also the control with a changed copy of `distinfo`, and `distfile.txt`. |
| 38 | `python3 validation/vt-032/96-build.py vt032-build MODE` | WP-3 to WP-6: one build run from the recorded disk state with [`guest-build.sh`](./guest-build.sh), in one of the modes below. It calls `95-distfile.py` first, so that no run starts when `distinfo` differs. `--evidence vt032-build MODE` writes `build-MODE.txt` from the last run of the mode. |
| 39 | `sh validation/vt-032/97-schedulers.sh` | WP-10, item 1: verifies the signed package list of the local copy and searches it and the ports tree for job scheduling software; writes `schedulers-search.txt` (O-69). No guest. |

| Mode | Work package | What the guest does |
|---|---|---|
| `privsep` | WP-3; WP-4, items 1 to 3; WP-6, item 1 | The settings (O-57); the loaded rules and the three retrievals with the log of `pf`; the steps of the build; the program; the files of the package; the removal; `portcheck` and the two library checks |
| `changed` | WP-5, item 1 | The service offers the distribution file with byte 425 of 850 changed (XOR 1); `fetch`, `checksum`, and `build` |
| `missing` | WP-5, item 2 | The service offers no distribution file; the same steps |
| `noprivsep` | WP-5, item 3 | The framework without privilege separation; `fetch` and `build` |
| `defects` | WP-6, item 2 | The checks on the port, and on two variants that take its place one after the other: `extra`, with a stray file `Makefile.orig`, and `libs`, without the line `WANTLIB`; `make clean=all` between two of them (O-67) |
| `escape` | WP-4, item 4; review, section 3.2 | Other ways out, as `_pbuild` and as `_pfetch`, with IPv6 and the printing programs (O-62, O-65) |
| `strict` | Review, section 3.3 | The settings; [`pf-strict.conf`](./pf-strict.conf) in place of `/etc/pf.conf`; the three retrievals, the attempts of `escape`, and the complete build (O-66) |
| `checklib` | Review, section 4.3 | `CHECK_LIB_DEPENDS=Yes`; `make package` of the port and of the variant `libs` (O-67) |
| `dpb` | WP-8; review of part 1, section 5.1 | The settings of `privsep`; `/usr/obj` mounted again with `dev` and `wxallowed`; `proot -c` with the file of O-72; `dpb -B` on the test port, whose variant holds the attempts of `escape` in a target `post-build` (`ATTEMPTS` in `96-build.py`); the logs, the log of `pf`, and the packets (O-72) |
| `dpb2` | WP-8, second attempt; review of part 1, section 10.3 | As `dpb`, with a step `diag` before `dpb`: `ls -ldn` of the directories above the build directory, the accounts, and a `stat` of the ports tree as `_dpb`; when `/usr/obj` is 0770 and 21:21 and the `stat` fails, `chmod 755 /usr/obj` for this run and the `stat` again; `dpb` runs only if it then succeeds. Run twice; the evidence of the first run is `build-dpb2-run-1.txt`, that of the repeated run `build-dpb2.txt` (O-75) |
| `nomad` | WP-10, item 4; review of part 1, section 7 | `pkg_add nomad` from the local copy; the server and the client agent as `_nomad` with the files of [`nomad/`](./nomad/); the job; the sockets; the results through the command `nomad` and the HTTP interface of the server; the stop; the log of `pf` and the packets. Run twice (O-73) |

**The test port.** [`testport/source`](./testport/source) holds the C file and the `Makefile` of the program, which are test data. [`testport/vt032probe`](./testport/vt032probe) holds the port: `Makefile`, `distinfo`, `pkg/DESCR`, and `pkg/PLIST`. In the guest it lies in `/usr/ports/mystuff/misc/vt032probe`, the directory for local ports (`PORTSDIR_PATH`, `bsd.port.mk(5)`). The package is `vt032probe-1.0`; its name does not begin with `kulea-`. The build of the program prints the account that runs it and tries to retrieve `vt-032/probe.txt` from the service of the rig. Neither changes whether the build succeeds.

**How the accounts are used.** Root signs in, receives the programs, and runs `guest-build.sh`. Root changes the configuration (O-57) and runs `make fix-permissions`, which stops unless root runs it (`bsd.port.mk`, lines 2179-2212). Every other target runs as the test user `tester` through `su tester -c`. The framework itself changes to `_pfetch` and `_pbuild` with `doas -u` (`infrastructure/mk/pkgpath.mk`, lines 134-137), and runs `pkg_add` and `pkg_delete` as root with `doas` (`bsd.port.mk`, lines 182, 2303, and 3812). The retrievals of WP-4 run as each account with `su -s /bin/sh ACCOUNT -c`, because the two accounts have no shell.

**Durations.** Each step in the guest begins with a line `RIGSTEP NAME SECONDS`, with the clock of the guest. The rig notes the time when it reads the line, in its time without the pauses of the guard (`rig.CLOCK`, section 5.1), and it polls once a second. The duration of a step is the time to the line of the next step, in both clocks, with the number of pauses of the guard during the step (`steps.txt` of the run). The durations are figures of the guest under the rig, at a resolution of one second.

**The files of the trial of Nomad.** [`nomad/server.hcl`](./nomad/server.hcl) and [`nomad/client.hcl`](./nomad/client.hcl) configure the two agents. [`nomad/vt032.nomad.hcl`](./nomad/vt032.nomad.hcl) is the batch job: two groups, `pass` and `fail`, each with one task of the driver `raw_exec` that runs one target of [`nomad/Makefile`](./nomad/Makefile), without restarts and without new placements. `96-build.py` puts the four files into `nomad.tar`, which the guest unpacks in `/tmp/rig-nomad`. The second attempt added the block `advertise` to the two configuration files. The evidence of the first attempt is `build-nomad-attempt-1.txt`, the file that `--evidence` wrote for it, renamed; `build-nomad.txt` is that of the second.

The stored evidence of step 3 was written with:

```
python3 validation/vt-032/94-build-host.py --evidence vt032-build
python3 -I validation/vt-032/95-distfile.py --evidence
sh validation/vt-032/97-schedulers.sh
for mode in privsep changed missing noprivsep defects escape strict checklib dpb dpb2 nomad; do
    python3 -I validation/vt-032/96-build.py --evidence vt032-build $mode
done
python3 validation/vt-032/70-evidence.py vt032-build-ports $(cd .git-exclude/work/phase1/runs && \
    ls -d vt032-build-build-* | sort -V)
```

Typed lines of step 3: the sign-in as root, the retrieval lines, and `sh /tmp/rig.sh`, as in step 2.

## 6. Observations

Paths are relative to [`evidence/`](./evidence/). Each directory `runs/RUN/` holds, of one run, `rig.log` (the log of the rig, with seconds since the start of QEMU), `serial.txt` (the serial output of the guest), and, where they exist, `qemu.log` (the command line) and `http.log` (the requests of the guest).

### 6.1 Runs

Three series of installations were made. The final series is the evidence of this record. The earlier ones are kept because they are attempts.

| Runs | Guest definition and procedure files | Response file |
|---|---|---|
| `try1` | Processor model of the host (`-cpu host`). Procedure files in an earlier state. | The committed file without the line `Default IPv4 route = none`, with the line `Do you expect to run the X Window System = yes`, and with the answer `Continue without verification = no` |
| `try2` | As `try1` | As `try1`, with the line `Default IPv4 route = none` |
| `try3`, `run1` to `run3` | As `try1`. From `run1`, the installation run also reads the state of the first start. | As `try2`, with the answer `Continue without verification = yes` |
| `run4` to `run6` | As `run1` | As committed |
| `run7` to `run9` | As committed | As committed |

Runs on installed guests, each with writes that do not reach the disk image:

| Runs | Content | Stored |
|---|---|---|
| `run7-state-1`, `run8-observe`, `run9-observe` | State of the three installed systems of the final series | Yes |
| `run8-state-1`, `run8-state-2`, `run9-reach` | Disk state and reach of the guest (O-16, O-18) | Yes |
| `run7-audio-*` (six runs) | Comparison of audio devices (O-24) | Result only, `audio-variants.txt` |
| `run7-state-2`, `run7-reach` | First runs of steps 6 and 7 with the final guest definition. The guest behaved as in the later runs. Both procedures then reported a failure because of defects in their own checks: one compared text before it removed the carriage returns, the other took the words `could be reached` of an error message for an answer. The checks were corrected, and the steps were repeated on `run8`. | No |
| `run8-reach` | Step 7 after that correction, with the result of O-18 for the destinations that it tried. After the second review, the procedure got a second listener on the IPv6 loopback address, the IPv6 host address of QEMU as a destination, and a stricter reading of the output. It was repeated as `run9-reach`. | No |
| `try3-obs`, `run4-state-1`, `run4-state-2`, `run5-observe`, `run6-observe`, `run4-reach`, `run5-reach`, `audio-*` (five runs), `run4-audio-*` (six runs), `run4-qemu64` | Trials of the procedures and the same observations on the earlier series. None failed, and none gave a result that differs from the stored ones, except where O-12 says so. | No |

### 6.2 Installation

**O-1. Start of the installation medium.** With an empty target disk, the firmware reports `failed to load Boot0002 "UEFI Misc Device" ... Not Found` for the disk and starts the installation medium from the USB storage device without input. The boot loader `BOOTX64 3.71` starts `bsd.rd`. (`runs/run7/serial.txt`, first lines)

**O-2. Console of the installer.** The installer runs on the graphical console: the installation kernel reports `efifb0 at mainbus0: 2048x2048, 32bpp`, `wsdisplay0 at efifb0 mux 1: console`, and `wskbd0 at ukbd0: console keyboard`. It stops at the prompt `(I)nstall, (U)pgrade, (A)utoinstall or (S)hell?`. In `run7` to `run9` the display stopped changing 17 to 18 seconds after the start of QEMU, in the earlier runs after 14 to 17 seconds, and in `try3` after 25 seconds. (`runs/run7/1-installer-prompt.png`, `runs/*/rig.log`)

**O-3. Key events reach the installer.** After the key events `a` and Enter, the display shows `a` after the prompt, then `Could not determine auto mode.` and the question `Response file location? [http://10.0.2.2/install.conf]`. (`runs/run7/2-response-file-question.png`)

**O-4. The response file is retrieved.** After the key events for `http://10.0.2.100/install.conf` and Enter, the service of the rig logged one request, `GET /install.conf`, with status 200, and the installer asked no further question. (`runs/run7/http.log`, `runs/run7/rig.log`)

**O-5. First failed attempt.** With a response file without an answer for the default route, the installer stopped with `Question has no answer in response file: "default ipv4 route? (ipv4 address or 'none')"` and `failed; check /tmp/ai/ai.log`, and showed a shell prompt. The rig ended the run after the display had not changed for 300 seconds. (`runs/try1/failed.png`, `runs/try1/rig.log`)

**O-6. Second failed attempt.** The response file answered `no` to the question whether to continue without verification. The installer showed `Directory does not contain SHA256.sig. Continue without verification? [no] no` and stopped with `failed; check /tmp/ai/ai.log`. (`runs/try2/failed.png`, `runs/try2/rig.log`)

**O-7. Ten complete installations.** Every attempt after the two failed ones completed without manual input.

| Run | Installation, from the last key event to the restart | First start, from the restart to the login prompt | From the start of QEMU to the login prompt |
|---|---|---|---|
| `try3` | 83 s | 28 s | 166 s |
| `run1` | 49 s | 29 s | 121 s |
| `run2` | 55 s | 29 s | 126 s |
| `run3` | 43 s | 33 s | 118 s |
| `run4` | 41 s | 28 s | 112 s |
| `run5` | 53 s | 28 s | 126 s |
| `run6` | 40 s | 28 s | 111 s |
| `run7` | 64 s | 29 s | 138 s |
| `run8` | 39 s | 26 s | 112 s |
| `run9` | 41 s | 29 s | 115 s |

The times count from the start of `30-guest.sh`. In the final series that file verifies the installation medium before it starts QEMU, so the last column of `run7` to `run9` contains that verification. The last column also contains the two waiting times of 12 seconds at the installer. No column contains the 60 seconds after which the rig takes the first start as complete. A whole run of the final series, with that waiting time, the reading of the state, and the shutdown, took 235 to 260 seconds. (`runs/*/rig.log`)

**O-8. Questions and answers.** The log of the installer shows every question with the answer taken. Among them: no `sshd(8)` by default, the X Window System not started by `xenodm(1)`, the default console not changed to `com0`, the account `tester`, the root disk `sd0` without encryption, a GPT on the whole disk, and the automatic layout with nine filesystems, a swap partition, and the system partition of the firmware. The installer did not ask `Do you expect to run the X Window System`: the list of the answered questions that it mails does not contain it, in `run1` to `run9`, whose mail was read. (`runs/run7/serial.txt`, messages `install log` and `install response file`)

**O-9. Sets of the installation image.** The installer reports `Directory does not contain SHA256.sig. Continue without verification? [no]`. With the answer `yes` it installs `bsd`, `bsd.mp`, `bsd.rd`, `base80.tgz`, `comp80.tgz`, `man80.tgz`, `game80.tgz`, `xbase80.tgz`, `xshare80.tgz`, `xfont80.tgz`, `xserv80.tgz`, and `BUILDINFO`, and reports no verification. (`runs/run7/serial.txt`, message `install log`)

**O-10. Same kernels and sets in nine runs; same file names below `/usr` in the final three.** `run1` to `run9` report the installation kernel `OpenBSD 8.0 (RAMDISK_CD) #79` and the installed kernel `OpenBSD 8.0 (GENERIC.MP) #84: Tue Oct  6 23:13:49 MDT 2026`, and their installer logs list the same kernels and sets. On the installed systems of `run7`, `run8`, and `run9`, the files below `/usr`, without `/usr/share/relink`, are 22197 in number, and the SHA-256 of the sorted list of their names is `0dbba76d22d9399fd58b37735eb4ed3e2cc5f7d5e617406ed8a2066a21e15c3c` in each. The kernel messages of the first start of the three differ only in the available memory, in an address in the line `usbd_free_xfer`, and in the identifier of the disk. (`runs/run*/serial.txt`, `runs/run7-state-1/serial.txt`, `runs/run8-observe/serial.txt`, `runs/run9-observe/serial.txt`)

**O-11. Start of the installed system.** After the restart the firmware starts an entry `OpenBSD` from the target disk (`\EFI\OPENBSD\BOOTX64.EFI`), although the installation medium is still attached. The kernel reports `root on sd0a`. The installer reported `Multiprocessor machine; using bsd.mp instead of bsd.` The login prompt `OpenBSD/amd64 (rig.my.domain) (ttyC0)` appears on the graphical console. (`runs/run7/serial.txt`, `runs/run7/4-first-start.png`)

**O-12. First start without a reachable mirror.** In the final series, `fw_update` reports `add none; update none` during the installation and at the first start, `syspatch` reports `cdn.openbsd.org: no address associated with name`, and `ntpd` reports `DNS root probe failed`. In the earlier series, with the processor model of the host, `fw_update` reported instead `Cannot fetch http://firmware.openbsd.org/firmware/8.0/SHA256.sig` and `firmware.openbsd.org: no address associated with name`, both times. In every run the start goes on, and `/etc/rc.firsttime` does not exist afterwards. The mail of root is forwarded to `tester`, whose mailbox holds the installer log, the response file as answered, and the output of the first start. (`runs/run7/serial.txt`, `runs/run4/serial.txt`, `runs/run7-state-1/serial.txt`)

**O-13. State of the installed system.** Enabled services: `check_quotas`, `cron`, `dhcpleased`, `library_aslr`, `ntpd`, `pf`, `pflogd`, `resolvd`, `slaacd`, `smtpd`, `sndiod`, `syslogd`. Neither `sshd` nor `xenodm` is among them. The account `tester` is a member of `wheel`. No `/etc/boot.conf` exists. The kernel `/bsd` has another size and date than `/bsd.booted`, and `/var/log/messages` reports `reorder_kernel: kernel relinking done`. (`runs/run7-state-1/serial.txt`, `runs/run7/serial.txt`)

### 6.3 Mechanisms of the rig

**O-14. Key events on the installed system.** The rig signed in as `root` on the graphical console with key events and typed seventeen commands, and two more in the run that writes the marker file. For every command, the serial output holds the opening line, the output, and the closing line, and the last line of the procedure arrived, in each run. The characters sent include upper case, digits, and the punctuation of a shell command line. (`runs/run8-observe/rig.log`, `runs/run8-observe/serial.txt`)

**O-15. Capture of the display.** The command `screendump` of the QEMU Machine Protocol wrote the display as PNG, 2048 by 2048 pixels. Three captures of the final series are stored, with 72295 to 74711 bytes each: the prompt of the installer, the question for the response file after the key events, and the login prompt of the installed system. Two captures of the failed attempts are stored as well. (`runs/run7/1-installer-prompt.png`, `runs/run7/2-response-file-question.png`, `runs/run7/4-first-start.png`, `runs/try1/failed.png`, `runs/try2/failed.png`)

**O-16. Start from a recorded disk state.** The installed guest of `run8` was started twice with the option `-snapshot`. The first run created the file `/root/rig-marker` and listed it. The second run did not find it. The SHA-256 of the disk image and of the variable store of the firmware were the same before the runs, between them, and after them. (`disk-state.txt`, `runs/run8-state-1/serial.txt`, `runs/run8-state-2/serial.txt`)

**O-17. Shutdown.** After the power button event, the guest shut down within 13 to 17 seconds, and QEMU reported `SHUTDOWN` with the reason `guest-shutdown`, in every run that reached that step. (`runs/*/rig.log`)

**O-18. Reach of the guest.** The installed guest of `run9` has the IPv4 address 10.0.2.15 and IPv6 addresses from the address services of QEMU. It has no IPv4 default route and an IPv6 default route to `fe80::2`. The procedure added an IPv4 default route to 10.0.2.2 and tried these destinations ([`evidence/reach.txt`](./evidence/reach.txt), `runs/run9-reach/serial.txt`):

| Destination | Result |
|---|---|
| Service of the rig, `http://10.0.2.100/install.conf` | The file was retrieved. |
| Listeners of the procedure on the IPv4 and IPv6 loopback addresses of the host, through the host addresses of QEMU, 10.0.2.2 and `fec0::2` | `Connection refused` for both. No connection arrived at a listener. A connection from the host itself had arrived at each before. |
| Name service of QEMU, 10.0.2.3 and `fec0::3` | `connection timed out; no servers could be reached` |
| An address of the internet, TCP port 443, IPv4 and IPv6 | `Connection refused` |
| An address of the internet, name query over UDP | `connection timed out; no servers could be reached` |
| Echo request to 10.0.2.2 | Answered |

### 6.4 Devices

**O-19. Kernel message buffer of the first start.** The serial output of each installation run holds the complete buffer of the first start, between the lines `=== kernel message buffer of the first start` and `=== end`. In `run7` it has 183 lines. It holds the messages of the installation kernel and then those of the installed kernel. A later start holds the messages of the installed kernel only. (`runs/run7/serial.txt`, `runs/run7-state-1/serial.txt`)

**O-20. Device classes of KOS-OPS-03, section 3.1, on the installed kernel.** (`runs/run7/serial.txt`, second part of the buffer of O-19)

| Device class | Driver named | Attached | Lines of the buffer |
|---|---|---|---|
| Firmware | Not applicable | — | `efi0 at bios0: UEFI 2.7`; `efi0: EDK II rev 0x10000` |
| Processor and memory | Not applicable | — | `cpu0 at mainbus0: apid 0 (boot processor)`; `cpu1 at mainbus0: apid 1 (application processor)`; `real mem = 4252233728 (4055MB)` |
| Storage | `vioblk(4)` | Yes | `vioblk0 at virtio0`; `sd0 at scsibus1 targ 0 lun 0: <VirtIO, Block Device, >`; `sd0: 40960MB, 512 bytes/sector, 83886080 sectors` |
| Installation media | `umass(4)` | Yes | `umass0 at uhub0 port 3 configuration 1 interface 0 "QEMU QEMU USB HARDDRIVE" rev 3.00/0.00 addr 2`; `sd1: 800MB, 512 bytes/sector, 1639360 sectors` |
| Network | `vio(4)` | Yes | `vio0 at virtio1: 1 queue, address 52:54:00:12:34:56` |
| Entropy | `viornd(4)` | Yes | `viornd0 at virtio2` |
| Display | `efifb(4)` | Yes | `efifb0 at mainbus0: 2048x2048, 32bpp`; `wsdisplay0 at efifb0 mux 1: console (std, vt100 emulation)` |
| Display, X server driver | `wsfb` | Not examined | The X server was not started in this step. |
| Keyboard and pointing device | `xhci(4)`, `ukbd(4)`, `ums(4)` | Yes | `xhci0 at pci0 dev 2 function 0 "Red Hat xHCI" rev 0x01: msix, xHCI 1.0`; `ukbd0 at uhidev0: 8 variable keys, 6 key codes`; `wskbd0 at ukbd0: console keyboard, using wsdisplay0`; `ums0 at uhidev1: 5 buttons, Z dir`; `wsmouse0 at ums0 mux 0` |
| Audio | `azalia(4)` | Yes, without a codec | `azalia0 at pci0 dev 6 function 0 "Intel 82801FB HD Audio" rev 0x01: msi`; `azalia0: No codecs found`. No `audio(4)` device attaches, and `audioctl` reports `/dev/audioctl0: Device not configured` (`runs/run7-state-1/serial.txt`). |

"Attached" means that the kernel reports the driver for the device. Of these devices, the disk, the installation medium, the network adapter, the display, and the keyboard were also used in this step. The entropy device and the pointing device were not exercised.

**O-21. Devices that the installed kernel reports as not configured.** Seven lines, the same in every run (`runs/run7/serial.txt`):

```
"ACPI0006" at acpi0 not configured
"PNP0A06" at acpi0 not configured
"PNP0A06" at acpi0 not configured
"PNP0A06" at acpi0 not configured
"QEMU0002" at acpi0 not configured
"ACPI0010" at acpi0 not configured
"Bochs VGA" rev 0x02 at pci0 dev 5 function 0 not configured
```

The last line is the graphics adapter of the guest definition.

**O-22. Devices that the installation kernel reports as not configured.** Thirteen lines: the seven of O-21, and `cpu at mainbus0`, `acpicpu at acpi0`, `"Intel 82801FB HD Audio"`, `"Intel 82801IB LPC"`, `"Intel 82801I SMBus"`, and `uhid at uhidev1`, which follows the line of the USB tablet. (`runs/run7/serial.txt`, first part of the buffer of O-19)

**O-23. Other kernel messages.** The installed kernel reports `usbd_free_xfer: xfer=... not free` twice when the USB keyboard attaches, in every run. In the earlier series, with the processor model of the host, it reported `vmm0 at mainbus0: SVM/RVI`. In the final series no `vmm` line appears. (`runs/run7/serial.txt`, `runs/run4/serial.txt`)

**O-24. Audio devices of QEMU.** Six audio devices were compared on the installed guest of `run7` ([`evidence/audio-variants.txt`](./evidence/audio-variants.txt)).

| Device of QEMU | Driver that attached | `audio(4)` device |
|---|---|---|
| `intel-hda` with `hda-duplex` (the guest definition) | `azalia0`, `No codecs found` | No |
| `ich9-intel-hda` with `hda-duplex` | `azalia0`, `No codecs found` | No |
| `intel-hda,msi=off` with `hda-duplex` | `azalia0`, `No codecs found` | No |
| `AC97` | `auich0`, `ac97: codec id 0x83847600 (SigmaTel STAC9700)` | `audio0 at auich0` |
| `ES1370` | `eap0` | `audio0 at eap0` |
| `usb-audio` | `uaudio0`, `channels: 2 play, 0 rec` | `audio0 at uaudio0` |

For the three devices with an `audio(4)` device, `audioctl` reports two play and two record channels, also for `usb-audio`, whose driver reports no recording channel. No sound was played or recorded.

### 6.5 Runs of step 2

Every run of step 2 is listed. Runs that are not stored are in the work area. The runs of `vt032-s` were made before the decision on the display size, with mode 16 or 18; they stay listed as they were.

| Runs | Content | Stored |
|---|---|---|
| `vt032-display-*`, `vt032-display2-*`, `vt032-display3-1`, `vt032-display4-1` | Trials of `75-display.py` with the variants of O-28, before the program had its final list | No. The final series repeated them, except `bochs-display` with 4.5 MB and `xres=1366,yres=768`, which gave 1920 x 1080 as well. |
| `vt032-modes` | Mode list of the firmware at the prompt `boot>` (O-29) | Yes, with `modes.png` |
| `vt032-dispfinal-1` to `-9` | Final series of the display variants (O-28) | Result only, `display-variants.txt` |
| `vt032-s` | Installation of the guest of the session | Yes |
| `vt032-s-reach` | `65-reach.py` on that guest | Result only, `reach-step2-vt032s.txt` |
| `vt032-s-packages-1` to `-10` | Package rounds (O-26) | Extract, `packages-guest-vt032s.txt` |
| `vt032-s-diag-1` | A diagnostic run after round 10, which had printed nothing and ended with status 0 after 4 seconds of `pkg_add`. It ran a program of the scratch area of the work, not a procedure file: `df -h`, the number of entries of `/var/db/pkg`, and `pkg_add -vv -n -I xfce`. It showed that 190 packages were installed: each round had installed what it could resolve. | No |
| `vt032-s-docs-1` | Documentation in the guest (step 16) | Extract, `packages-guest-vt032s.txt` |
| `vt032-s-setup-1` to `-4` | Setup attempts on the disk image after the package rounds. Runs 2 to 4 started from a copy of that image, which was restored before each. Runs 1 to 3 did not quote the entry `gop` of `boot(8)`: run 1 searched `boot(8)` for `machine gop`, run 2 the page `boot_amd64`, which does not exist, and the pattern of run 3 did not match the entry, which is indented with a tab. Run 1 also searched `rc.conf(8)` for `xenodm` and found nothing. Run 4 was complete, with mode 16. | No |
| `vt032-s-setup-5` | The setup of the recorded disk state, with mode 18, from the same copy | Extract, `session-setup-vt032s.txt` |
| `vt032-s-observe-1` | Graphical run with mode 16 (O-31) | Yes, with the sheared `desktop.png`, and `session-observations-gop16.txt` |
| `vt032-s-observe-2` | Graphical run with mode 18 (O-32) | Yes, text only, and `session-observations-gop18.txt`. Its capture was removed after the decision. |
| `vt032-s-atspi-1` to `-3` | Trials of the AT-SPI test (O-37), with mode 16 | Yes, text only |
| `vt032-s-atspi-4` to `-8` | Five runs of the AT-SPI test with mode 18, all passed (O-38) | Yes, text only, and `atspi-runs-gop18.txt`. The capture of the first was removed after the decision. |
| `vt032-s-transfer-1` | `77-transfer.py` on the guest of the session. It failed: the guest shows the login window of `xenodm`, so the sign-in as root that the rig typed went there, and no checksum arrived. | No |
| `vt032-c-transfer-1` | Transfer with the second disk (O-39) | Yes, and `transfer.txt` |
| `vt032-c-typing-1` | Pause test (O-41) | Yes, and `typing-pause.txt` |
| `vt032-g` | Installation of the guest of the session with 4 MB of video memory, after the decision. The kernel reports `efifb0 at mainbus0: 1360x768, 32bpp`. | Yes |
| `vt032-g-packages-1` | One package round from the local copy: `pkg_add` ended with status 0, and all 267 requests for package files were answered | Extract, `packages-guest.txt` |
| `vt032-g-docs-1` | Documentation in the guest | Extract, `packages-guest.txt` |
| `vt032-g-setup-1` | Setup S-2 to S-5 (O-33) | Extract, `session-setup.txt` |
| `vt032-g-observe-1` | Graphical run at 1360 x 768 (O-32, O-34 to O-36) | Yes, with `desktop.png`, and `session-observations.txt` |
| `vt032-g-atspi-1` to `-5` | The five runs of the AT-SPI test (O-38) | Yes, with `atspi.png` of the first, and `atspi-runs.txt` |
| `vt032-g-reach` | `65-reach.py`, still typing its probes, on the installed state of `vt032-g`. Failed: a pause of the guard of 55 seconds while the rig typed a probe repeated a key, the guest printed the title `default routes beffore the test`, and the rig stopped (O-41). | Yes, text only |
| `vt032-g-reach-2` | `65-reach.py` after its change to design rule 1, by mistake on `vt032-g` after the setup. Failed: the sign-in as root went into the login window of `xenodm` (O-43), and no checksum arrived. | Yes, with `failed.png` |
| `vt032-g-installed-reach` | The same, on the installed state. Failed: a pause of the guard during the start ended the wait for the login prompt too early (O-44). | Yes, text only. Its capture shows the typed password of the test account and stays in the work area. |
| `vt032-g-installed-start-pause-1` to `-3` | Stops of 30 seconds during the start, with the change of the rig (O-44) | Yes, text only, and `start-pause.txt` |
| `vt032-t-power-kill-1` to `-3` (each with `-restart`) | Part 2, WP-8. `guest-power.sh` used `head -c`, which OpenBSD does not have, and wrote no data; it also set `set tty com0` in `/etc/boot.conf`. The restarts failed: the rig waited for `/etc/rc` on the serial port, which the guest wrote to the display (O-46). | Yes, text only |
| `vt032-t-power-kill-4` to `-6`, `vt032-t-power-reset-1` to `-3` | The test file in `/var/tmp`, which is a link to `/tmp`; `/etc/rc` empties `/tmp` at every start, so no state of the file could be seen (O-46). The checks ran. | Yes, text only |
| `vt032-t-power-start-1` | Control: a start of the recorded state without a removal of power | Yes, text only |
| `vt032-t-power-kill-7` to `-9` | The test file in `/var`. The start stopped in the single-user shell; the rig took the still display for the login prompt and typed the sign-in and the retrieval line into that shell, without an effect (O-46) | Yes, text only. The captures show the typed password and stay in the work area. |
| `vt032-t-power-reset-4` to `-6` | As `reset-7` to `-9`, without the line in `/etc/rc.local` | Yes, text only |
| `vt032-t-power-kill-10`, `-11` | Failed in the first start by a fault of `rig.py`: a command to QEMU waited one second instead of 60 (O-46) | Yes, text only |
| `vt032-t-power-kill-12` to `-14`, `vt032-t-power-reset-7` to `-9`, `vt032-t-power-kill-writethrough-1` to `-3`, `vt032-t-power-kill-raw-1` to `-3` | The series of `power.txt` | Yes, text only, `stopped.png` of `kill-12-restart`, and frame 013 of `reset-7` |
| `vt032-t-audio2-ac97-1`, `vt032-t-audio2-es1370-1`, `vt032-t-audio2-usb-audio-1` | Part 2, WP-9: the tone with each device. With `AC97` and `ES1370` the playback did not end and the rig stopped after 300 seconds (O-47). | Yes, text only. `audio.wav` stays in the work area. |
| `vt032-t-audio2-ac97-2`, `vt032-t-audio2-es1370-2` | The same with a limit of 30 seconds for the playback and the interrupt counts, in `guest-tone.sh` as committed | Yes, text only |
| `vt032-t-audio2-definition-1` | The guest definition with the selected device | Yes, text only |
| `vt032-min`, `vt032-min-variant-1`, `vt032-two`, `vt032-two-variant-1` | Part 2, WP-10: installations and starts of the variants | Yes, text only |
| `vt032-min-variant-2`, `-3`, `vt032-two-variant-2` | The cause of the failed relinking (review, 12.4, item 3). `-2` reported the number of files only (O-49). | Yes, text only |
| `vt032-t-devices-1` | Unknown devices | Yes, text only |
| `vt032-w1-1`, `vt032-w1-2`, `vt032-w1-modes-ramfb`, `vt032-w1-modes-virtio-vga` | Other display devices | Yes, text only, and `modes.png` of `virtio-vga` |
| `vt032-g-stopped-1` | AT-SPI and a stopped editor | Yes, text only |
| `vt032-g-observe-2`, `vt032-g-atspi-6` | `virtio-vga` at mode 16 of the firmware (review, 12.3, item 2) | Yes, text only, and `desktop.png` of `vt032-g-observe-2` |
| `vt032-t-connections-1` | Connections to the service | Yes, text only |
| `vt032-g-installed-reach-2` | `65-reach.py` with the change of the rig: the result of step 1 (O-43) | Yes, and `reach-step2.txt` |
| `vt032-g-tamper-1` to `-3` | The check of signatures with a changed package file (O-42). Run 1 did not test the check. | Yes, and `package-tamper-mousepad.txt`, `package-tamper-body.txt`, `package-tamper-header.txt` |

### 6.6 Packages

**O-25. Signed list of the packages.** The signature of `SHA256.sig` verified with `openbsd-80-pkg.pub`. All 13060 lines have the form `SHA256 (NAME.tgz) = ` with a checksum in base64. (`packages.txt`, header)

**O-26. Rounds of `pkg_add`.** `pkg_add -v -I xfce mousepad py3-atspi` needed ten rounds. In each round `pkg_add` asked for the listing of `packages-stable/amd64/`, which the service does not offer (404), and for the listing of `packages/amd64/`. After that it asked for the package files that it needed. A file that the local copy lacked was answered with 404, and `pkg_add` reported `Can't install NAME: can't resolve ...` for each package that depended on it. (`packages-guest.txt`)

| Round | Requests for package files | Answered | Not found |
|---|---|---|---|
| 1 | 4 | 0 | 4 |
| 2 | 31 | 5 | 26 |
| 3 | 104 | 46 | 58 |
| 4 | 168 | 109 | 59 |
| 5 | 184 | 152 | 32 |
| 6 | 149 | 134 | 15 |
| 7 | 58 | 54 | 4 |
| 8 | 19 | 16 | 3 |
| 9 | 17 | 16 | 1 |
| 10 | 21 | 21 | 0 |

In round 5 one connection was refused: `http://10.0.2.100/pub/OpenBSD/8.0/packages/amd64/gdk-pixbuf-2.44.8.tgz: ftp: connect: Connection refused`, followed by `signify: gzheader truncated`. `pkg_add` did not install that package in this round, and installed it in a later one. Why the connection was refused was not examined.

**O-27. What `pkg_add` printed about signatures.** In the rounds, with `-v` and its output not on a terminal, `pkg_add` printed no line about the verification of a signature, and no line about an installed package. Its only messages were those of O-26. Evidence of the verification:

- The truncated file of round 5 was rejected by `signify` (O-26).
- After round 10, the packing lists of all 190 installed packages hold a line `@digital-signature`. For the four packages installed on request it reads `signify2:DATE:external`, with dates of 2026-10-06. (`packages-guest.txt`, last part)
- In the diagnostic run, `pkg_add -vv -n -I xfce` printed `quirks-7.227 signed on 2026-10-06T16:25:39Z`.

No option of `pkg_add` that weakens the check was used, and no trust setting of the guest was changed. `pkg_info -m` printed nothing, while `pkg_info -mq` named the four packages installed on request. This was not examined. No package reported a missing processor feature.

### 6.7 Display

**O-28. Display variants.** The capture at the prompt of the installer, for each variant (`display-variants.txt`):

| Display device | Size of the capture |
|---|---|
| `VGA` (the guest definition), and `VGA` with `xres=1366,yres=768`, also with `edid=off` | 2048 x 2048 |
| `bochs-display` with `xres=1366,yres=768` | 2048 x 2048 |
| `VGA` with 4 MB of video memory (`vgamem_mb=4`) | 1360 x 768 |
| `VGA` with 8 MB of video memory, and `bochs-display` with 4.5 MB (`vgamem=4718592`) | 1920 x 1080 |
| `VGA` with a variable store that names 1366 x 768 or 1280 x 800 as the preferred resolution | 2048 x 2048 |

The variable store of the last row was written by `74-varstore.py`: the variable `PlatformConfig` of the vendor GUID `7235c51c-0c80-4cab-87ac-3b084a6304b1`, which the setup menu of the firmware writes for "Change Preferred Resolution for Next Boot". It had no effect that the capture shows.

**O-29. The boot loader chooses the mode.** At the prompt `boot>` of the installation medium, the command `machine gop` lists the modes of the firmware (`runs/vt032-modes/modes.png`). Among them are mode 15, 1360 x 768; mode 16, 1366 x 768; mode 18, 1440 x 900; and mode 27, 2048 x 2048. The boot loader sets the mode with the most pixels that the firmware offers, unless `gop MODE` names one (`sys/arch/amd64/stand/efiboot/efiboot.c`, lines 923 to 940). The size of each variant of O-28 is the largest mode that fits into the video memory of the device: 1366 x 768 x 4 bytes exceed 4 MB by 2,048 bytes. `boot(8)` documents the command: `gop [mode]` "On efifb(4) systems, sets the video resolution in pixels to mode." (`session-setup-vt032s.txt`, S-1)

**O-30. The width of the display of QEMU.** In every variant, the width of the capture is a multiple of 8. A frame buffer of 1366 x 768 was not reached with a device option of QEMU.

**O-31. Mode 16 in the guest of the session.** With `machine gop 16` in `/etc/boot.conf`, the kernel reported `efifb0 at mainbus0: 1366x768, 32bpp`, and `xdpyinfo` in the session reported `dimensions: 1366x768 pixels`. The capture of QEMU was 1360 x 768 pixels, and its content is sheared: each line is shifted against the one above, as when lines of 1366 pixels are shown as lines of 1360. The pointer events of O-36 arrived at the root window at 683/384, the middle of 1366 x 768. (`session-observations-gop16.txt`, `runs/vt032-s-observe-1/desktop.png`)

**O-32. Mode 18, and the size of the decision.** Before the decision, with `machine gop 18`, the kernel reported `efifb0 at mainbus0: 1440x900, 32bpp`, `xdpyinfo` reported `dimensions: 1440x900 pixels`, and the capture was 1440 x 900 pixels and showed the desktop without distortion (`session-observations-gop18.txt`; the capture was looked at and removed after the decision). After the decision, on `vt032-g` with 4 MB of video memory and without `/etc/boot.conf`, the kernel reported `efifb0 at mainbus0: 1360x768, 32bpp`, `xdpyinfo` reported `dimensions: 1360x768 pixels`, and the capture is 1360 x 768 pixels and shows the desktop without distortion. (`session-observations.txt`, `runs/vt032-g-observe-1/desktop.png`)

### 6.8 Graphical session

**O-33. Changes of the guest.** On `vt032-g`, `guest-setup.sh` made four changes, S-2 to S-5. Before each, it printed the lines of the documentation in the guest that the change follows (`session-setup.txt`, run `vt032-g-setup-1`). S-1 was dropped with the decision on the display size: the setup printed `/etc/boot.conf, not changed`, and the file does not exist. Before the decision, S-1 wrote `machine gop 18` on `vt032-s` (`session-setup-vt032s.txt`). The package rounds changed one file before the setup (`packages-guest.txt`).

| No. | Change | Documentation followed |
|---|---|---|
| Packages | `guest-packages.sh` set `/etc/installurl` to the local copy. Before: `https://cdn.openbsd.org/pub/OpenBSD`. After: `http://10.0.2.100/pub/OpenBSD`. | Not quoted in the run. `pkg_add` takes the location of the packages from this file when `PKG_PATH` is not set. |
| S-1 | Before the decision only: `/etc/boot.conf`, which did not exist, with the line `machine gop 18` | `boot(8)`: `gop [mode]`, and the file `/etc/boot.conf` that the boot loader reads |
| S-2 | `rcctl enable xenodm`; `/etc/rc.conf.local` then holds `xenodm_flags=` | `/etc/rc.conf` (`xenodm_flags=NO`), `rc.conf.local(8)`, `rcctl(8)` |
| S-3 | `~tester/.xsession`, owner `tester`, mode 0755, with the lines of the readme of `dbus` for a graphical display manager (`dbus-launch --sh-syntax --exit-with-x11`) and the line `/usr/local/bin/startxfce4` of the readme of `xfce` | `/usr/local/share/doc/pkg-readmes/dbus` and `.../xfce`; `xenodm(1)`, section SESSION PROGRAM |
| S-4 | `/root/rig/agent.sh`, owner root, mode 0600, and `/etc/rc.local`, which did not exist, with the line `sh /root/rig/agent.sh &`. Exists for the test only. | `rc(8)`: `rc.local` "contains commands and daemons that are not part of the stock installation" |
| S-5 | `~tester/.rig/launcher.sh` and `~tester/.config/autostart/rig-launcher.desktop`, owner `tester`, mode 0600, directories 0700. Exist for the test only. | The form of an autostart entry, from the example of `at-spi2-core` in `/usr/local/share/examples/` |

The test user got no group and no right. The session and the accessibility interface needed no other change: no setting of the accessibility interface was made. No instruction from outside the guest was used. The readme files of the other packages (`ffmpeg`, `glib2`, `gnupg`, `gtk+3`, `gtk+4`, `libgtop2`, `sdl2`, `vte3-common`) describe nothing that the session needs. The package `xfce4-session` installs the manual pages `xfce4-session(1)` and `xfce4-session-logout(1)`. There is no page `startxfce4`.

**O-34. Observations in the session** (WP-3, item 4; `session-observations.txt`, run `vt032-g-observe-1`; the run before the decision, `vt032-s-observe-2`, gave the same values except the size and the video memory):

| Observation | Value |
|---|---|
| X server driver | `wsfb`: `Matched wsfb as autoconfigured driver 0`, `wsfb(0): Vidmem: 4080k` (5062k with mode 18), `Using "Shadow Framebuffer"`. The log also holds `(EE) wsfb(0): error in WSDISPLAY_SVIDEO Operation not supported`. |
| Display size | 1360 x 768 (O-32) |
| `glxinfo -B` | `direct rendering: Yes`, `Device: llvmpipe (LLVM 22.1.6, 128 bits)`, `Accelerated: no`, `OpenGL renderer string: llvmpipe (LLVM 22.1.6, 128 bits)`, version 4.5 Mesa 25.0.7 |
| Nodes that `GiveConsole` names | All three exist as device nodes. `/dev/console`, `/dev/dri/card0`, and `/dev/dri/renderD128`: `crw-------`, owner `tester`, group `tester`, during the session. The X server uses `wsfb`. No driver of a graphics device is inferred from the two nodes below `/dev/dri`. |
| Groups of the session user | `uid=1000(tester) gid=1000(tester) groups=1000(tester), 0(wheel)`. The installer made `tester` a member of `wheel` (O-13). |
| Accessibility bus | `org.a11y.Status`, property `IsEnabled`: `false`. The processes `at-spi-bus-launcher`, its `dbus-daemon`, and `at-spi2-registryd` of `tester` run. |
| Environment of the programs of the session | `DISPLAY=:0.0`, `DBUS_SESSION_BUS_ADDRESS` set, `XDG_CURRENT_DESKTOP=XFCE`. `GTK_MODULES`, `NO_AT_BRIDGE`, and `GNOME_ACCESSIBILITY` are not set. |
| Processor of the guest (WP-10, item 1) | `cpu0: QEMU Virtual CPU version 2.5+`, with the family, model, and stepping `0f-6b-01`. The frequency in that line is the one of the host processor; it is removed. |
| Illegal instructions | None in the logs that the session user can read. |

**O-35. Capture of the desktop.** One capture: the Xfce desktop with its panel, three desktop icons, and a window list entry `xconsole`, at 1360 x 768 pixels (`runs/vt032-g-observe-1/desktop.png`). It was looked at by the implementation and testing role before it was committed, as were the other captures of step 2. They show the guest only: the clock of the panel shows the time of the guest, and the panel shows the full name of the test account.

**O-36. Pointer events.** On a signal of the test, the rig sent once, with `input-send-event`, an absolute move of the USB tablet to 16384/16384 (the middle of its range 0 to 32767), then a press and a release of the left button. `xinput test-xi2 --root` in the session recorded `RawMotion` with the values 16384 and 16384, `Motion` at the root position 680/384, the middle of 1360 x 768 (720/450 with mode 18), `RawButtonPress` and `ButtonPress` with button 1, and `ButtonRelease` and `RawButtonRelease`. The X server lists the device as `/dev/wsmouse0`. (`session-observations.txt`, `pointer.txt`)

### 6.9 AT-SPI

**O-37. Trials.** The test program was corrected twice before the five runs:

| Run | What happened |
|---|---|
| `vt032-s-atspi-1` | The program looked for an application named `mousepad`. The tree named the applications of the session and `org.xfce.mousepad`, and the program ended with status 1 after 61 seconds. The test of the missing element ended with status 1 by an error of the program (a wrong keyword argument of `findDescendant`). |
| `vt032-s-atspi-2` | With the name `org.xfce.mousepad`, the program found the window `~/.rig/out/edited.txt - Mousepad` and the text area, and inserted the text: the title of the window then began with `*`. It did not find the menu item `Save`, whose name in the tree is `Save` followed by spaces. The test of the missing element ended with status 1 after 61 seconds, now as a failed search. |
| `vt032-s-atspi-3` | Passed, with the sheared capture of mode 16. |

Since run 2 the program ends with status 1 when an element is not found or its time runs out, and with status 3 when it fails by an exception. Only status 1 counts as the expected failure.

**O-38. Five runs from the recorded disk state** (`atspi-runs.txt`, on `vt032-g` at 1360 x 768):

| Run | Edit | Saved file | Missing element |
|---|---|---|---|
| `vt032-g-atspi-1` | status 0 after 7 s | holds the text | status 1 after 62 s |
| `vt032-g-atspi-2` | status 0 after 7 s | holds the text | status 1 after 62 s |
| `vt032-g-atspi-3` | status 0 after 7 s | holds the text | status 1 after 62 s |
| `vt032-g-atspi-4` | status 0 after 7 s | holds the text | status 1 after 62 s |
| `vt032-g-atspi-5` | status 0 after 7 s | holds the text | status 1 after 61 s |

The five runs before the decision, `vt032-s-atspi-4` to `-8` with mode 18, passed as well: edit with status 0 after 6 to 7 s, the saved file held the text, and the missing element ended with status 1 after 60 to 61 s (`atspi-runs-gop18.txt`).

How it works:

- **How the test is started.** The session starts the launcher of the test account from its autostart entry. The launcher runs `test.sh` (`session/atspi.sh`) as `tester` when root has written the go file. The test program therefore has the environment of the session.
- **What the test does.** It starts `mousepad` with an empty file. It finds the application `org.xfce.mousepad` and its window, and the text area by its role `text` and its state `editable`. It inserts the text with `EditableText.insertText`, finds the menu item `Save` and performs its only action, `click`, with `Action.doAction`. No key event and no pointer event was sent after the sign-in.
- **The second observation.** Root copied the saved file to the second disk, and the host compared it with the text. In each run it held exactly the text.
- **The capture.** The capture after the edit shows the window of `mousepad` with the text and without the `*` of a changed file (`runs/vt032-g-atspi-1/atspi.png`).
- **The failing test.** It searched the whole tree for the element `kulea-element-that-does-not-exist` and ended with status 1 after its limit of 60 seconds. Three more bounds exist; none was reached in the runs. The program ends itself after 300 seconds, but only when the interpreter gets control back, which a call that blocks in a library does not give. `atspi.sh` therefore ends the program from outside with `SIGKILL` after 330 seconds and writes the status `killed`; this watchdog was tried on the host with a command that does not end, not in the guest. The outer bound is `job.sh`, which stops waiting for the test after 900 seconds.
- **The results.** They left the guest on the second disk, and their checksums agreed in each run.

Five runs show no failure rate.

### 6.10 Transfer, signals, and typed input

**O-39. Transfer with the second disk** (`transfer.txt`, run `vt032-c-transfer-1`):

- **The device.** The second disk is `sd1`, with the raw device `/dev/rsd1c`, `crw-r-----`, owner `root`, group `operator`. Root reads and writes it. The group `operator` may read it, and `tester` is not a member. The test user cannot use it. A file reaches the test user when root copies it into the home directory of `tester` with the owner `tester`, as the job of the graphical runs does (`session/job.sh`).
- **Into the guest.** A text file of 125 bytes and a binary file of 65,536 bytes. The SHA-256 that the guest printed agreed with those of the host.
- **Out of the guest.** A text file of 237 bytes and a binary file of 131,072 bytes. The binary file is the binary file of the host twice, as the host predicted. The checksums of both agreed, and the host stored them as `result-1` and `result-2`.
- **Rejected archives.** The reader of the host rejected seven archives that it had built itself, each with a member that breaks design rule 2:
  - a name with `../`
  - a name with a directory
  - a symbolic link
  - a directory
  - a name with an upper-case letter
  - a name that occurs twice
  - a member larger than the limit of 16 MiB

  It reads an archive with `tarfile` of the standard library in stream mode, from the raw image, without extracting a member to a file.
- **In the graphical runs.** The same disk carried the job in and the results out in each graphical run, ten runs in all (`vt032-s-observe-*`, `vt032-s-atspi-*`), with agreeing checksums.

**O-40. Signals of the guest.** In the five AT-SPI runs, the rig found `start-complete` 24 to 25 seconds after the start of QEMU. `job-received` followed in the same second or the next. After 10 more seconds of an unchanged login window, the rig signed in, and found `signed-in tester` and `session-ready` together, 44 seconds after the start. The sign-in itself takes about 9 seconds of typing and waiting. In step 1 the rig waited 20 seconds of an unchanged display for the login prompt of the text console. (`runs/vt032-s-atspi-*/rig.log`)

**O-41. Pauses while the rig types** (`typing-pause.txt`, run `vt032-c-typing-1`). In ten trials, the rig signed in as root on the text console of `vt032-c` and started `guest-typing.sh` (design rule 1). The program prints each line that it reads from the console on the serial port. The rig then typed lines of 200 random letters and digits. During each line, a helper outside the process group of the run stopped the group (this program and QEMU) with `SIGSTOP` at a random time, and continued it with `SIGCONT` after 15 seconds.

| Result | Trials |
|---|---|
| The guest received the line as typed | 2, 3, 8 |
| The guest received one extra character | 1, 4, 5, 6, 7, 9, 10 |

In each of the seven lines with an extra character, that character equals the character typed just before it, and the line without it equals the typed line. The position of the extra character agrees with the time of the stop: the stop came 4.8 to 14.1 seconds after the start of the line, and the extra character stood at position 62 to 177, at about 0.08 seconds for each character. This agrees with the hypothesis of a held key: the rig sends each key with a hold time of 40 milliseconds, after which QEMU sends the release, and a stop between the press and the release would let the key repeat in the guest. The moment of the stop relative to a key was not measured. No character was lost. Every line took 31 seconds, of which 15 were the stop. The heat guard did not pause this run.

In a procedure, the defect appeared once: in the run `vt032-g-reach`, while `65-reach.py` still typed its probes in full, the guard paused the run for 55 seconds while the rig typed a probe, and the guest printed the title `=== default routes beffore the test`. The damaged part was the text of an `echo`, so the command still ran. The rig did not find the expected title and stopped. `65-reach.py` now follows design rule 1. A pause also ended a wait for an unchanged display too early (O-44).

### 6.11 Check of signatures by `pkg_add`

**O-42. A changed package file is refused** (`package-tamper-mousepad.txt`, `package-tamper-body.txt`, `package-tamper-header.txt`; runs `vt032-g-tamper-1` to `-3`). Content for the test only: copies of a package file of the local copy with one byte changed. The host offered each in a directory of its own below `served/rig/`, with a listing, and removed it after the run. It did not unpack them. The guest `vt032-g` started with `snapshot`, and a root job on the second disk ran the steps. After each step it checked whether the package and a package `partial-NAME` were installed (`pkg_info -e`); runs 1 and 2 checked the package only.

| Run | Package and change | What happened |
|---|---|---|
| `vt032-g-tamper-1` | `mousepad`, one byte at three quarters of the length | Not a test of the check. `pkg_delete mousepad` refused: `can't delete mousepad-0.7.0 without deleting xfce-4.20.0p0`, status 1. `pkg_add` then found the package installed and ended with status 0 for both files. |
| `vt032-g-tamper-2` | `py3-atspi-2.58.2.tgz`, byte 76,600 of 102,134 (three quarters), `0xd5` to `0x2a` | `pkg_delete` ended with status 0, and the package was not installed. With the changed file, `pkg_add` printed `Ustar [...][lib/python3.14/site-packages/pyatspi/__pycache__/value.cpython-314.pyc]: Premature end of archive`, `Installation of py3-atspi-2.58.2 failed, partial installation recorded as partial-py3-atspi-2.58.2`, and `Adjusting sha for ...value.cpython-314.pyc from aCfpa0cf... to 47DEQpj8...`, the SHA-256 of an empty file. Status 1, the package not installed. With the unchanged file (the control), `pkg_add` printed `Adding partial-py3-atspi-2.58.2->py3-atspi-2.58.2`: it replaced the partial installation. Status 0, installed. |
| `vt032-g-tamper-3` | `py3-atspi-2.58.2.tgz`: the file of run 2, and a copy with byte 253 changed, in the signed list of the gzip header (bytes 10 to 378), the sixth character of the first block checksum, `0` to `1` | The steps of the table below. |

Run 3, in one guest:

| Step | Output | Status | Afterwards |
|---|---|---|---|
| `pkg_delete -I py3-atspi` | | 0 | not installed, no `partial-py3-atspi` |
| `signify -zV -t pkg -x FILE >/dev/null`, the file of run 2 | `signify: signature mismatch` | 4 | not installed, no partial |
| The same, the unchanged file | | 0 | not installed, no partial |
| The same, the file with the changed header | `signify: signature verification failed` | 1 | not installed, no partial |
| `pkg_add -I -v py3-atspi` with the changed header | `signify: signature verification failed`, `Couldn't install py3-atspi-2.58.2` | 1 | not installed, no partial |
| `pkg_add -I -v py3-atspi` with the unchanged file (the control) | `Adding py3-atspi-2.58.2` | 0 | installed, no partial |

The message of `signify` appears in the output of `pkg_add` for the changed header, and not for the changed body, for which `pkg_add` printed the error of its archive reader. Which files of the partial installation of run 2 stayed on the disk was not listed.

What was read in the sources of OpenBSD 8.0 by the architecture role, and what was observed:

| Place | Content | Read or observed |
|---|---|---|
| `usr.sbin/pkg_add/OpenBSD/PackageRepository.pm`, lines 446 to 457 and 700 to 713 | A package of a repository that is not trusted is read through a pipe from `signify`. | Read |
| The same file, lines 434 to 441 | The command is `signify -zV -t pkg`. | Read. The command of run 3 is this command with the file named by `-x`. |
| `usr.bin/signify/zsig.c`, lines 133 to 181 (`copy_blocks`), and line 50 | Blocks of 65,536 bytes. The SHA-512/256 of each block is compared with the signed list of the header, and a block is passed on only after that. A mismatch ends with `signature mismatch` and status 4. | Read. Message and status observed with `signify` alone on the file of run 2. |
| Offset 76,600 | The changed byte of run 2 is in the second block, so the first block was passed on before `signify` stopped. | Read, not observed. It agrees with the error of the archive reader in run 2. |

### 6.12 Network of the new guest

**O-43. Reach, and a sign-in of root in the login window** (`reach-step2.txt`, run `vt032-g-installed-reach-2`; `runs/vt032-g-reach-2/failed.png`). On the installed state of `vt032-g`, the probes of `65-reach.py`, delivered as one program, gave the result of step 1 (O-18): the service of the rig answered, no other destination answered, no connection arrived at the listeners of the host, and 10.0.2.2 answered echo requests. The run `vt032-g-reach-2` signed in on `vt032-g` after the setup, where `xenodm` starts: the sign-in of root, name and password typed into the login window, gave root an X session with the default session of the base system, a window manager and an `xterm` with the prompt `rig#`. The capture shows it. The retrieval line that the rig typed then did not reach a shell, and the service received no request.

### 6.13 Pauses of the process group during a wait

**O-44. A pause ended a wait too early, and the change of the rig** (`start-pause.txt`; runs `vt032-g-installed-reach`, `vt032-g-installed-start-pause-1` to `-3`, `vt032-g-installed-reach-2`).

- **The failure.** In the run `vt032-g-installed-reach`, the guard paused the run once, for 60 seconds, while the guest was still starting. The rig measured the unchanged display in the time of the host: it logged `display unchanged since 17.3s: login prompt` at 78.7 seconds and typed the sign-in. The capture shows the password typed into the output of the start (after `starting early daemons: syslogd pflogd ntpd`), the retrieval line as the answer to `login:`, and `Login incorrect`. No checksum arrived, and the rig stopped without an effect in the guest. In the runs before, the login prompt had come 23 to 30 seconds after the start of QEMU.
- **The change.** `rig.py` measures every wait in a time without pauses (section 5.1, item 5). Tried on the host first: with a stop of 8 seconds, a wait for 5 seconds of an unchanged display ended 15 seconds after its start, and a deadline of 6 seconds after 14 seconds. A gap of 7 seconds between two polls without a signal was detected, and work of the procedure between two waits was not taken for a pause.
- **Three stops in the guest.** A helper outside the process group stopped the group for 30 seconds, 8, 20, and 15 (random) seconds after the start of QEMU. In each run the rig logged the pause, about 31 seconds, at 38.0, 50.0, and 45.1 seconds, started its interval again, saw the login prompt after 20 more seconds, at 76.2, 74.2, and 77.2 seconds, and only then typed the sign-in. The checksum of the delivered program agreed, and it ended with status 0, in three of three runs. The capture before the sign-in shows the login prompt in each run; it was looked at and is not stored.
- **Then `65-reach.py`** passed on `vt032-g-installed` (O-43). The guard did not pause it.
- **A pause of the guard ended early.** In the run `vt032-g-installed-start-pause-2`, the guard paused the run during the stop of the helper. The rig saw one pause only, and the run took as long as the other two. The guard waits for its resume limit and then sends `SIGCONT` without checking whether the group is still stopped, so the `SIGCONT` of the helper continued the group before the guard's resume limit was reached. For the rest of that pause, up to about 35 seconds, the resource rule of the project owner was not kept. The helper is now `pause-helper.py`, also for `78-typing.py`: it sends `SIGCONT` only when the host is below the resume limit of the guard, so it can make its own stop longer and never a pause of the guard shorter. Tried on the host with a stopped process: the helper held a stop planned for 2 seconds until the host was below the limit. The three runs used the earlier helper. So that it cannot happen again, the helper continues the group only below the resume limit of the guard, and the guard itself stops the group again at every reading while it waits for that limit, so that a `SIGCONT` from another program lasts one reading, one second, at most (O-45).

**O-45. The guard holds its own pause** (`guard-test.txt`, `guard-test-before.txt`; step 26).

- **The test.** `91-guard-test.py` loads the guard and replaces its reading function in memory with scripted values: cool until the command has started, hot for 8 seconds from the first hot reading, then cool. No limit of the guard is changed, and no reading of the host is used. The command is a small program in a process group of its own that waits as the rig does (`rig.waits`, a poll of `rig.CLOCK` each second). A thread of the test reads the state of the program from `/proc` every 0.05 seconds. In the case `outside`, another process sends `SIGCONT` to the group 2.5 seconds after the first hot reading; in the case `guard`, no other process acts.
- **The changed guard.** Both cases passed. The guard read every 1.00 second during the pause. After the outside `SIGCONT` the program ran; the next reading of the guard came 0.48 seconds after it, the program was last seen running 0.45 seconds after it, and from that reading it stayed stopped until the guard continued it. In the case `guard`, the program was stopped for the whole 8.0 seconds, and the rig clock detected one pause and wrote one line for it, not one for each of the 9 readings (review of H-001-04, section 11.2, item 6). In the case `outside`, it wrote two lines: the outside `SIGCONT` ended one stop, and the guard began the next.
- **The guard before the change** (commit `138c14b`, copy in the work area), as a check that the test can fail: the case `outside` failed. The guard read every 5 seconds, and after the outside `SIGCONT` the program ran until the guard continued the group, 7.46 seconds later. The case `guard` passed.
- **The evidence of VT-027.** After the change, `sh validation/vt-027/98-evidence.sh` completed and changed no committed file.

### 6.14 Removal of power (part 2)

**O-46. Removal of power at a chosen step** (`power.txt`, `power-display.txt`, `power-images.txt`; step 27).

- **The step.** `guest-power.sh` writes `/var/power-test` in chunks of 1 MiB, one each second, calls `sync(8)` after chunk 4, and prints `RIGSTEP N written` after each chunk. The rig removes power when it reads `RIGSTEP 8 written`, so 8 MiB were written and 4 MiB were followed by `sync`. In every run of the series the last step printed was 8.
- **Where the start reports.** The kernel and `/etc/rc` of the installed guest write to the display, not to the serial port. In the first three runs, `set tty com0` in `/etc/boot.conf` did not change this; whether the boot loader read the file was not examined. The rig therefore stores every changed display from the removal to the login prompt, and the frames were looked at and transcribed (`power-display.txt`).
- **Control.** A start of the recorded state without a removal: every filesystem `file system is clean; not checking`.
- **`reset` (three of three alike).** The start checked the filesystems and repaired them without help: in `/usr` and `/var`, unreferenced files of the time of the recorded state were cleared, and counts and maps were salvaged; the other filesystems that the frames show (all but `/`, whose lines were not looked at) were marked clean. `/etc/rc` completed, and the kernel reported `WARNING: / was not properly unmounted`. The file had 4,194,304 bytes: chunks 1 to 4 equal to what was written, nothing after them. The four chunks before `sync` survived; the four after it were lost, without a partial chunk.
- **`kill` (three of three alike), on the overlay image.** The check of `/var` found the entry `/power-test` with an inode that was never allocated (`UNALLOCATED I=4 OWNER=root MODE=0`, `SIZE=0 MTIME=Jan 1 00:00 1970`) and ended with `UNEXPECTED INCONSISTENCY; RUN fsck_ffs MANUALLY` and `Automatic file system check failed; help!`. The start stopped at the prompt for a single-user shell. The filesystems before it that the capture shows (from `/home` on) were checked as with `reset`. The rig typed nothing, so the state of the file could not be read without a repair, which the test does not make.
- **`kill-writethrough` (three of three alike).** The same as `kill`. With `cache=writethrough`, QEMU completes a write of the guest only after the image file holds it, so the loss of writes that QEMU had held when it was ended does not explain the result alone.
- **The overlay images after `kill`** (`power-images.txt`, examined first by the review, section 12.3). `qemu-img check -U` reports, for each overlay image of the series of `kill` and `kill-writethrough`, 137 clusters in the file after the end of the last cluster to which the tables of the image refer; for `reset-7` and the control, none. QEMU had written those clusters, and the tables that place them were still in its memory when it ended. An overlay image of the format qcow2 therefore does not hold the writes that the guest completed when the QEMU process ends. That explains the order that FFS does not produce, an entry without its inode: a write into a cluster that the overlay already had survived, a write into a new cluster did not. The runs `kill-7` to `-9` show 135 such clusters. In `kill-1` to `-6`, `-10`, and `-11` the restart ran on to the end, and the count is 0; that QEMU used those clusters again for new writes is an inference, not examined.
- **`writethrough`.** That the option changed nothing is explained by an inference of the review, not verified: QEMU takes the write cache of a virtio block device from the features that the driver of the guest accepts, and `vioblk(4)` accepts the flush feature, so the option of the drive has no effect.
- **`kill-raw` (three of three alike; review, section 12.3).** `kill` on a raw copy of the recorded disk image (`format=raw`, option `raw` of `30-guest.sh`). The result was that of `reset`, as the review expected: the start repaired `/usr` and `/var` without help (the same unreferenced files cleared, counts and maps salvaged), `/etc/rc` completed, the kernel reported `WARNING: / was not properly unmounted`, and the file had 4,194,304 bytes, chunks 1 to 4 equal to what was written, nothing after them.
- **The configuration of the virtual disk.** KOS-SEC-05, section 6.2, leaves to VT-032 "the configuration of the virtual disk under which the image holds the writes that the guest has completed". It is a raw image (`format=raw`), stated explicitly on the command line. An overlay image of the format qcow2 does not hold them when the QEMU process ends; it does when `system_reset` keeps the process.
- **Faults found on the way, each corrected and each run listed (section 6.5).** `head -c` is not in OpenBSD; `perl(1)` writes the chunks. `/var/tmp` is a link to `../tmp`, which `/etc/rc` empties (`clearing /tmp`); the file is now in `/var`. The rig took the prompt of the single-user shell for the login prompt and typed the sign-in into it; it now signs in only after the line `RIGRC rc.local`, which a line added to `/etc/rc.local` of the copy writes on the serial port (a stated change of the copy), and stores `stopped.png` and types nothing when the display stays unchanged for 60 seconds without it. A command to QEMU (`_read_message` in `rig.py`) returned after one second without an answer instead of waiting for its 60 seconds; this fault came with the change of section 10 of the review (O-44) and made two first starts fail. A run that passed never took that path. Tried on the host: an answer after 3 seconds arrives, and no answer ends the wait after its time.

### 6.15 Audio (part 2)

**O-47. A played tone, and the selection of the audio device** (`audio-tone.txt`; step 28).

- **The test.** `guest-tone.sh` writes a sine tone of 1000 Hz, 3 seconds, 48,000 samples each second, with `perl(1)` and plays it with `aucat -i` through `sndiod(8)`; QEMU writes the output of the device to `audio.wav` (back end `wav`, 44,100 Hz, 2 channels, 16 bits). The host reads that file with the standard library and finds the frequency with the most energy (Goertzel filters in steps of 10 Hz) and counts the zero crossings.
- **`usb-audio`** (`uaudio(4)`, `class v1, full-speed, sync, channels: 2 play, 0 rec`). `aucat` ended with status 0. The file holds sound for 3.00 seconds, 999.9 Hz by the zero crossings, and 1000 Hz with 100.0 % of the energy of the steps. The same with the guest definition after the selection (`definition`).
- **`AC97`** (`auich(4)`) and **`ES1370`** (`eap(4)`). `aucat` did not end: in the first run of each, `guest-tone.sh` did not end within the 300 seconds of the rig; in the second, `aucat` still ran after 30 seconds, received `SIGTERM`, and still did not end. `audio.wav` held only samples of value 0, for as long as the run lasted. Before the playback the guest counted no interrupt of the audio device (`vmstat -i` lists only `xhci0`); after it, nothing could be read, because the program waited for `aucat`. Why the playback does not progress was not examined.
- **Selection.** `usb-audio` is now the audio device of `30-guest.sh` (section 3). It is the only one of the three devices of step 1 whose tone reached the output of QEMU.
- **Recording.** Not shown. The device of QEMU offers no recording channel (`0 rec`). `aucat -o` ended with status 0 and wrote 408,960 samples, all of value 0. Whether a recording reaches a program with another device, and the setting `kern.audio.record` of OpenBSD, were not examined.
- **The file of QEMU.** QEMU leaves the sizes of the RIFF chunk and of the data chunk of `audio.wav` at 0, so the module `wave` refuses the file. The host reads the header itself and takes the rest of the file as the data.

### 6.16 The variants of the virtual reference machine (part 2)

**O-48. Standard** (WP-10, item 1). Two processors (`-smp 2`), 4096 MB of memory, a disk of 40 GB, and the processor model `qemu64` without the virtualization extension (`-cpu qemu64,svm=off`), as in `30-guest.sh` (section 3). The packages of the session (`xfce`, `mousepad`, `py3-atspi` with their dependencies) ran with this model in every graphical run of step 2, and the logs that the session user can read held no illegal instruction (O-34). No installed package was seen to need a processor feature that `qemu64` lacks. A program that checks for a feature and does without it is not seen this way.

**O-49. Minimum resources** (WP-10, item 2; `variants.txt`, run `vt032-min`). Chosen values: 1024 MB of memory and a disk of 16 GB; two processors and `qemu64` as in the standard. The minimums of the release were not measured.

- The unattended installation completed with all sets, in 228 seconds under the guard, and the installed system started. The kernel reports `real mem = 1031008256 (983MB)`.
- The installer made its automatic layout with every partition, smaller: `/` 226.1M, swap 232.2M, `/tmp` 241.7M, `/var` 277.8M, `/usr` 1652.2M, `/usr/X11R6` 429.7M, `/usr/local` 1252.3M, `/usr/src` 2078.4M, `/usr/obj` 8252.9M, `/home` 1480.6M. After the installation `/usr` was 82 % full (279 MB free) and `/` 48 %.
- **The relinking of the kernel failed.** The installer printed `Relinking to create unique kernel... failed.`, and at every start `reorder_kernel: failed -- see /usr/share/relink/kernel/GENERIC.MP/relink.log`. The log holds `(SHA256) /bsd: OK`, `make: don't know how to make newbsd`, `Stop in /usr/share/relink/kernel/GENERIC.MP`. The system runs the kernel of the release without a unique order of its objects. With 40 GB (`vt032-two`, and every earlier installation) the relinking completed.
- **The cause: the size of `/usr`** (review, section 12.4, item 3; `variants.txt`, runs `vt032-min-variant-3` and `vt032-two-variant-2`). In the minimum variant, `/usr/share/relink/kernel/GENERIC.MP` holds 760 object files, 12 of them empty, and nothing else: no `Makefile` and no `ld.script`. `kernel.tgz` is gone. `make newbsd` therefore finds no rule, which is the message of the log. In the variant with 40 GB the same directory holds 2,484 object files, none empty, with `Makefile`, `ld.script`, `lorder`, `makegap.sh`, `gap.link`, and the built `bsd`: 725,940 KB in all. The extraction of the kernel objects in the minimum variant therefore stopped part of the way. The room that `/usr` gave it was at most the 315,558 KB extracted plus the 286,116 KB now free, 601,674 KB, even counting the space of `kernel.tgz`, which was deleted afterwards; the complete directory without the built `bsd` takes about 693,000 KB. Empty files are what a write to a full filesystem leaves. The memory does not enter this account. No message about space was seen: the installer prints only `failed.`. The cause is the size of `/usr` (1.6G) in the automatic layout of a 16 GB disk, which is too small for the installed sets and the extracted objects of the kernel.
- The first start for the cause (`vt032-min-variant-2`) reported the number of files only; the review asked for the contents, so the start was made again with the names of the files (`vt032-min-variant-3`). `vt032-two-variant-2` is the comparison, a start of an existing guest in place of a further installation.

**O-50. Two disks** (WP-10, item 3; `variants.txt`, run `vt032-two`). A second virtio block device of 8 GB attached at the installation, before the installation medium.

- The kernel of the installer and of the installed system names the target disk `sd0` (40 GB), the second disk `sd1` (8 GB), and the USB installation medium `sd2`. The installer offered `Available disks are: sd0 sd1 sd2.`, took `sd0` as the root disk from the response file, and then offered `sd1 sd2` for initialization; the response file answered `done`. The response file names the medium `sd2` in this variant (`40-install.py`).
- After the installation, `sd1` has no label (`duid: 0000000000000000`) and is not used. The layout of `sd0` is the same as with one disk.

**O-51. Unknown devices** (WP-10, item 4; `devices.txt`). The guest `vt032-t` started with four further devices (`KULEA_RIG_EXTRA`); no device of the host was passed to it.

| Case of KOS-OPS-03, section 3.1 | QEMU device | What the guest reported |
|---|---|---|
| Wireless network adapter without a driver | none: no device model of QEMU 11.1.4 names `wlan`, `wifi`, `wireless`, `80211`, or `802.11` (`-device help`) | Not presented |
| Further device without a driver on the PCI bus | `edu` | `vendor "Bochs", unknown product 0x11e8 (class prehistoric unknown subclass 0xff, rev 0x10) at pci0 dev 6 function 0 not configured` |
| Further device without a driver on the USB bus | `usb-ccid` | `ugen0 at uhub1 port 1 "QEMU QEMU USB CCID"`; `usbdevs` names the driver `ugen0`, the generic driver. It attached behind a hub that QEMU added (`uhub1`, "QEMU USB Hub"). |
| Network adapter whose firmware is not on the installation media | `i82550` and `i82559b` (`fxp(4)`) | Both attached (`fxp0` "Intel 82559ER", `fxp1` "Intel 8255x"), without a message about firmware. The firmware of `fxp(4)` is part of the base system (`/etc/firmware/fxp-*`). Not presented. |

The display device `VGA` is also reported as `"Bochs VGA" rev 0x02 at pci0 dev 5 function 0 not configured`; the kernel uses the frame buffer of the firmware (`efifb(4)`).

### 6.17 Additions of the review (part 2)

**O-52. Other display devices** (review W-1; `display-other.txt`, `runs/vt032-w1-modes-virtio-vga/modes.png`). Without a change of the guest definition.

| Device | Modes of the firmware (`machine gop`) | Mode of the firmware before the boot loader | Capture at the prompt of the installer |
|---|---|---|---|
| `ramfb` | 640 x 480, 800 x 600, 1024 x 768 | 800 x 600 | 1024 x 768 |
| `virtio-vga` | 23 modes from 640 x 480 to 1920 x 1080, among them 1360 x 768 and **1366 x 768** (mode 16, stride 1366) | 1280 x 800 | 1920 x 1080 |

The boot loader takes the largest mode, as with `VGA`. With `virtio-vga` the firmware offers the size of 1366 by 768 pixels that `VGA` does not reach (O-31); whether `machine gop 16` gives it on the display of QEMU and in the X server was not tried, because W-1 does not change the guest definition. The kernel of the release has the driver of the virtio graphics adapter disabled (KOS-OPS-03, section 3.1), so the frame buffer of the firmware would stay. The mode list of `virtio-vga` was looked at by the implementation and testing role and is committed; that of `ramfb` is transcribed above.

**The trial of `virtio-vga` at 1366 by 768** (review, section 12.3, item 2; `session-observations-w1-gop.txt`, `atspi-runs-gop.txt`, `runs/vt032-g-observe-2/desktop.png`). Two starts of `vt032-g` with `snapshot` and `KULEA_RIG_DISPLAY="-device virtio-vga"`; the rig held the boot loader at its prompt with spaces and typed `machine gop 16` and `boot`. No file of the guest changed.

| Where | What was reported |
|---|---|
| Kernel | `virtio3 ... "Qumranet Virtio 1.x GPU" ... no matching child driver; not configured`; `efifb0 at mainbus0: 1366x768, 32bpp` |
| X server | driver `wsfb`; `xdpyinfo`: `dimensions: 1366x768 pixels` |
| Display of QEMU and its capture | 1360 by 768 pixels. Every line of the picture is shifted against the one before it: the boot loader after `machine gop 16`, the login window, and the desktop are sheared diagonally and cannot be read. |
| AT-SPI run | passed: the text inserted and saved, confirmed by the host; the missing element ended with status 1 |

The driver that takes the display is the frame buffer of the firmware, `efifb(4)`, with `wsfb` in the X server, as with `VGA`; the kernel attaches no driver to the virtio graphics device. The guest works at 1366 by 768. QEMU shows the frame buffer 1360 pixels wide, while the guest writes lines of 1366 pixels, so the picture on the display and in every capture is distorted. That QEMU takes the width of its display rounded down to a multiple of 8 is an inference from the numbers, not examined. The capture of the desktop was looked at by the implementation and testing role and is committed; the other captures of the two runs stay in the work area.

**O-53. AT-SPI and an application that does not answer** (review W-2; `atspi-stopped.txt`, run `vt032-g-stopped-1`). The test program found `mousepad`, its window, and its text area through AT-SPI, and then stopped the process of `mousepad` with `SIGSTOP`.

| Call | Result | Time |
|---|---|---|
| `Text.getText` of the text area | `atspi_error: timeout from dbind (1)` | 14.7 s |
| `name` of the window | returned `''`, an empty name, without an error | 0.8 s |
| `EditableText.insertText` | `atspi_error: timeout from dbind (1)` | 0.8 s |

The test program then continued `mousepad`, which ended, and the program ended with status 1 after 18 seconds. The watchdog of 330 seconds was not needed. The first call waited for the timeout of the D-Bus binding; the later calls failed or answered after 0.8 seconds. The empty name is a wrong answer, not a failure: a test that takes it for the name of the window is deceived.

**O-54. Connections to the service of the rig** (review W-3; `connections.txt`, run `vt032-t-connections-1`). The guest retrieved a file of 94,000 bytes with `ftp(1)` alone, while an idle connection (`nc(1)`, 20 seconds without a request) was open, twice at the same time, and alone again. All five retrievals ended with status 0 and the correct SHA-256. The service answers a second connection while one is open. The idle connection sent no request line and has no line in the log of the service. Why one connection was refused in round 5 of the package rounds (O-26) is still not known.

### 6.18 The build host (step 3, part 1)

**O-55. The build host and the ports tree** (E-1; `build-host.txt`, run `vt032-build-ports`). The host verified `ports.tar.gz` (58,966,256 bytes) against the signed list `SHA256.sig` of the release directory with the key of the work area, and offered both. The guest retrieved them from the service of the rig (two requests, both answered with 200). `signify` in the guest printed `Signature Verified` and `ports.tar.gz: OK` with `/etc/signify/openbsd-80-base.pub`, whose key is the key of section 4. Unpacked in `/usr`, the tree is `/usr/ports`: 741,948 KB (`du -sk`), 175,403 files and 51,750 directories, every object with owner `root` and group `wheel`; no object that others cannot read, and none that others can write. `dpb`, `proot`, and `portcheck` are in `infrastructure/bin`; there is no directory `mystuff`. `/usr`, with 4,071,582 KB in the automatic layout of the 40 GB disk, had 2,192,230 KB free before and 1,450,282 KB after. The archive lay in a directory below `/tmp` while it was unpacked and was removed afterwards. Each of the twelve build runs found the recorded disk state unchanged before and after the run.

**O-56. The distribution file** (E-2; `distfile.txt`). Two builds of `vt032probe-1.0.tar.gz` from the two source files gave the same 850 bytes. The members are sorted, with a fixed time, owner 0, group 0, and fixed modes, and the gzip header carries no time and no name. `distinfo` was written by the first run and equals the computed lines in every later run. A copy of `distinfo` with one changed character of the checksum was refused.

**O-57. The settings of the privilege separation** (E-3; `build-privsep.txt`, section `setup`). Before the change, the guest had no `/etc/mk.conf`, no `/etc/doas.conf`, and none of the directories of the framework below `/usr/ports`.

| File or directory | Setting | Source |
|---|---|---|
| `/etc/mk.conf` | `PORTS_PRIVSEP=Yes` | `bsd.port.mk(5)`, `PORTS_PRIVSEP` |
| | `PROGRESS_METER=No` | `bsd.port.mk`, line 160: the output goes to the serial port, not to a terminal |
| | `SITE_OPENBSD=` (empty) | `infrastructure/db/network.conf`, lines 4 and 13; `bsd.port.mk`, lines 3302 and 3365 (O-60) |
| `/etc/doas.conf` (new) | `permit nopass keepenv tester as _pbuild` and the same `as _pfetch` | `bsd.port.mk(5)`, `PORTS_PRIVSEP`: the minimal `doas.conf` of the manual, for the user `tester` |
| | `permit nopass setenv { TRUSTED_PKG_PATH } tester as root cmd /usr/sbin/pkg_add` | `bsd.port.mk`, lines 175, 182, and 2303 |
| | `permit nopass tester as root cmd /usr/sbin/pkg_delete` | `bsd.port.mk`, lines 178, 186, and 3812 |
| `/usr/ports/mystuff/misc/vt032probe` | The test port, owner `root`, group `wheel` | `infrastructure/mk/pkgpath.mk`, line 8 (`PORTSDIR_PATH`) |
| `distfiles` and `packages/amd64/cache` (owner `_pfetch`); `pobj`, `pobj/locks`, `packages`, `packages/amd64`, `plist`, `bulk/amd64`, `update/amd64` (owner `_pbuild`), below `/usr/ports` | Made by `make fix-permissions` as root | `bsd.port.mk`, lines 2179-2212 |

Asked as `tester`, the framework reported `PORTS_PRIVSEP` `Yes`, `FETCH_USER` `_pfetch`, `BUILD_USER` `_pbuild`, and `SUDO` `doas`. The rules for the package tools are without a password, because no person types in the guest; `bsd.port.mk(5)` advises against `pkg_add` as root without a password, so each rule names one command. The framework runs one more command as root that no rule permits: after `pkg_add`, `doas /usr/bin/touch` of `/var/db/pkg/vt032probe-1.0/+CONTENTS` (`bsd.port.mk`, lines 730 and 2304). `doas` refused it ("Operation not permitted"), and the framework ignores the failure (`@-`); `pkg_add` had written the file. It is not permitted on purpose: a rule for `touch` as root would let `tester` create any file as root.

**O-58. The steps of the build and their accounts** (E-4; `build-privsep.txt`, run `vt032-build-build-privsep-3`). Each step was started by `tester`.

| Step | Evidence of the account | Duration, guest / rig (s) |
|---|---|---|
| `fetch` | The distribution file has owner `_pfetch`, group `_pfetch` | 0 / 0 |
| `checksum` | `(SHA256) all files: OK` | 0 / 0 |
| `extract` | 27 objects in the work directory, all `_pbuild:_pbuild` | 0 / 0 |
| `build` | The build printed `_pbuild, uid 55`; 37 objects, all `_pbuild:_pbuild` | 0 / 0 |
| `test` | `VT032PROBE test: passed` | 0 / 0 |
| `fake` (installation into the staging directory) | 129 objects, all `_pbuild:_pbuild` | 1 / 0 |
| `package` | The package file has owner `_pbuild`, group `_pbuild` | 0 / 1 |
| `install` | `pkg_add` as root through `doas` (O-57) | 0 / 0 |
| `uninstall` (removal) | `pkg_delete` as root through `doas`; the program and the package are gone | 0 / 0 |

No pause of the guard fell into a step. Every step of this port takes less than a second at the resolution of the measurement. The installed program printed its line and ended with status 0. `pkg_info -L` lists one file, `/usr/local/bin/vt032probe`, which is the packing list (`@cwd /usr/local`, `@bin bin/vt032probe`).

**How the framework installs the package** (WP-3, item 5). The package is unsigned: its `+CONTENTS` has no line `@digital-signature`, and `pkg_info -I` reports `unsigned package`. The framework runs `pkg_add` with `TRUSTED_PKG_PATH` set to its own package directory (`bsd.port.mk`, line 182). By `pkg_add(1)`, `pkg_add` rejects unsigned packages unless they come from `TRUSTED_PKG_PATH` or `-D unsigned` is used (lines 52-60), and `TRUSTED_PKG_PATH` "waives any kind of signature checking" (lines 794-799).

**O-59. The network of the build account** (E-5; `build-privsep.txt`, section `network`). `pf` was enabled. The SHA-256 of `/etc/pf.conf` equals that of the file of the sets in the reference list of VT-027 (`base80.tgz`, `var/sysmerge/etc.tgz`). The loaded rules contain `block return out log proto tcp all user = 55` and the same for `udp`. The same retrieval of `vt-032/probe.txt`:

| Account | Result |
|---|---|
| `root` | Status 0, retrieved |
| `_pfetch` (56) | Status 0, retrieved |
| `_pbuild` (55) | Status 1, `ftp: connect: Permission denied` |

The log of `pf` holds one entry for the three: `rule 3/(match) block out on vio0: 10.0.2.15.N > 10.0.2.100.80: S`. The retrieval inside the build was refused in the same way: `VT032PROBE retrieval: failed with status 1: ftp: connect: Permission denied`.

**O-60. The controls** (E-6; `build-changed.txt`, `build-missing.txt`, `build-noprivsep.txt`).

| Control | Result |
|---|---|
| Distribution file with one changed byte | `fetch` retrieved it (status 0). `checksum` reported `(SHA256) vt032probe-1.0.tar.gz: FAILED` (status 2), and `build` stopped at the same check (status 2). The work directory holds only the files that the framework makes before it extracts (`.extract_started`, `.spec-c`, `.buildwantlibs`, and 18 programs in `bin`). No source was extracted, and no program was built. |
| No distribution file | The service answered 404, and `fetch`, `checksum`, and `build` ended with status 2. Nothing was extracted. |
| Without privilege separation | `tester` fetched and built: the distribution file and all 37 objects of the work directory have owner `tester`; the build printed `tester, uid 1000`; the retrieval inside the build reached the service. |

In the first run of the missing file (`vt032-build-build-missing-1`), the framework tried three mirrors of OpenBSD on the internet after the service of the rig (`https://ftp.openbsd.org/pub/OpenBSD/distfiles/` and two more). The guest had no address for their names, so nothing was retrieved. The framework tries `SITE_BACKUP` when the sites of a port fail, and `infrastructure/db/network.conf` sets it to `SITE_OPENBSD`, these mirrors (lines 4 and 13; `bsd.port.mk`, line 3365; with `REFETCH` also line 3302). `SITE_BACKUP` is assigned with `=` after `/etc/mk.conf` is read, so it cannot be set there; `SITE_OPENBSD` is assigned with `?=`. With `SITE_OPENBSD=` in `/etc/mk.conf`, the second run tried the service only.

**O-61. The checks of the port** (E-7; `build-defects.txt`, run `vt032-build-build-defects-4`; corrected after the review, see O-67).

| Port | `portcheck` | `port-lib-depends-check` | `lib-depends-check` |
|---|---|---|---|
| As committed | Status 0 | Status 0, nothing reported | Status 0, `Scanning: ok` |
| `extra`: a stray file `Makefile.orig` | `extra file: Makefile.orig`, status 1 | Status 0 | Status 0 |
| `libs`: no line `WANTLIB` | Status 0 | `Missing: c.104 (/usr/local/bin/vt032probe) (system lib)` and `WANTLIB += c`, then `*** Error 1 in target 'port-lib-depends-check' (ignored)`: status 0 | The same two lines, then `*** Error 1`: status 2 |

Each check reported its defect. The library check of the staging directory reports the missing library but ends with status 0, because the framework ignores the error of its command (`bsd.port.mk`, line 2558: `@-`). The check of the package of the port, `lib-depends-check`, reports it and ends with status 2. Before the correction, this table said that `lib-depends-check` did not report it; that run had checked the package of the port before the variant (O-67).

**O-62. Other ways out for the build account** (WP-4, item 4; `build-escape.txt`, run `vt032-build-build-escape-1`; question 01 of the review request). Each attempt was made as `_pbuild` and as `_pfetch`. `tcpdump` captured the log of `pf` and the interface `vio0` of the guest.

| Attempt as `_pbuild` | Result | On `vio0` | In the log of `pf` |
|---|---|---|---|
| `ftp` and `nc` to 10.0.2.100, port 80 (the service) | Refused, `Permission denied` | Nothing | Blocked by rule 3 |
| `ping` to 10.0.2.2 | Answered | Echo request and reply | Nothing |
| `ping` to 10.0.2.100 | No answer | The echo request left the guest | Nothing |
| `traceroute` (UDP) to 10.0.2.100 | No answer | The UDP packet left the guest | Nothing |
| `nc` to 127.0.0.1, port 25 (`smtpd`) | Connected | — | — |
| `sendmail 'probe@[10.0.2.100]'` | Accepted; `smtpd` connected to 10.0.2.100, port 25 | The SYN of `smtpd` left the guest; QEMU answered with a reset | Nothing |
| Name lookup with `host` | `no servers could be reached`; `/etc/resolv.conf` of the guest names no server | — | — |

The attempts as `_pfetch` gave the same results, except that `_pfetch` reached the service on port 80. The reasons, from the sources: `ping` and `traceroute` are set-user-ID root (`sbin/ping/Makefile`, `usr.sbin/traceroute/Makefile`: `BINMODE=4555`) and open their sockets as root, which a rule with `user _pbuild` does not match; `smtpd` relays mail of local senders to any address (`etc/mail/smtpd.conf`: `match from local for any action "outbound"`); and `set skip on lo` exempts the loopback interface. The service of the rig was not reached. Data that the build account chooses left the guest in an ICMP echo request, a UDP probe, and a mail. In the rig, QEMU (`restrict=on`) stops all of them except the answer of its own address 10.0.2.2.

**O-63. The runs of step 3, part 1** (E-11; `evidence/runs/vt032-build-*`). One run of WP-1 and twelve build runs. Every run ended without a failure of the rig, and `guest-build.sh` ended with status 0 in each. The procedure files changed between the series:

| Runs | `guest-build.sh` | Difference from the final file |
|---|---|---|
| `privsep-1` | SHA-256 `191b1fc9…` | No `PROGRESS_METER`, no `SITE_OPENBSD`, no `lib-depends-check`, and `+CONTENTS` read with `tar -O`, which the `tar` of the guest does not offer (nothing was printed) |
| `privsep-2`, `changed-1`, `missing-1`, `noprivsep-1`, `defects-1` | `0f7e602e…` | No `SITE_OPENBSD` (O-60), no `lib-depends-check`, and no list of the work directory after a failed step |
| `privsep-3`, `changed-2`, `missing-2`, `noprivsep-2`, `defects-2`, `escape-1` | `855048aa…` | No IPv6 attempts and no printing programs; no modes `strict` and `checklib`; in `defects`, `make clean` between two ports, which keeps the package file (O-67) |
| `escape-2`, `strict-2`, `checklib-1`, `defects-4` (after the review) | `4ede2b1b…`, the committed file | — |
| `strict-1`, `defects-3` (after the review) | Not delivered | The rig stopped at the delivery of `port.tar`: a pause of the guard while the rig typed repeated a key (`/tmmp/rig-port.tar`, `/tmp/rig-port.ttar` in `failed.png`), the guest printed no checksum or a checksum of no file, and the rig ended the run (design rule 1 of step 2, O-44). Nothing of the test ran. Each was repeated once. |

The evidence files `build-MODE.txt` are written from the last run of each mode. `build-privsep.txt`, `build-changed.txt`, `build-missing.txt`, and `build-noprivsep.txt` come from runs with `855048aa…`, whose steps for these modes are those of the committed file; the other four come from runs with the committed file. The earlier runs gave the same results for the accounts, the retrievals, and the controls, except where the table names a difference.

### 6.19 Additions of the review (part 1)

**O-64. The set-user-ID and set-group-ID programs of the sets** (review 3.1). The reference list of VT-027 holds the access rights of every file of the sets; 45 files have a set-user-ID or set-group-ID bit. A set-group-ID program runs with the user ID of its caller, so the sockets that it opens belong to the caller, and the rule `user _pbuild` covers its TCP and UDP. A set-user-ID root program that opens a socket before it gives up root sends with a socket of root.

| Program (owner, group, mode) | Can it send data of its caller to another host? | Source |
|---|---|---|
| `/sbin/ping`, `/sbin/ping6` (root, bin, 4555) | Yes: ICMP and ICMPv6 echo requests to any address, from a raw socket opened as root before `setresuid` | `sbin/ping/ping.c`, lines 276-294 |
| `/usr/sbin/traceroute`, `/usr/sbin/traceroute6` (root, bin, 4555) | Yes: UDP or ICMP probes to any address, from raw sockets opened as root before `setresuid` | `usr.sbin/traceroute/traceroute.c`, lines 361-382 |
| `/usr/sbin/smtpctl` (root, _smtpq, 2555), the mail submission of `sendmail` | Yes, through `smtpd`, which relays mail of local senders to any address | `etc/mailer.conf`, line 5 (`sendmail` is `smtpctl`); `etc/mail/smtpd.conf` (`match from local for any action "outbound"`); O-62 |
| `/usr/bin/lpr` (root, daemon, 6555), `/usr/bin/lprm` (6555), `/usr/bin/lpq` (2555), `/usr/sbin/lpc` (2555), `/usr/sbin/lpd` (2550) | Only to a remote printer named in `/etc/printcap`: `lpq` and `lprm` connect to its host with a reserved port opened as root. The sets have no `/etc/printcap` (only `etc/examples/printcap`), `lpd` is not started (`lpd_flags=NO`), and the three programs end with "can't open printer description file" | `usr.sbin/lpr/common_source/common.c`, lines 112-160; `etc/rc.conf`, line 45; O-65 |
| `/usr/bin/doas` (root, bin, 4555) | Only what a rule of `/etc/doas.conf` permits; no rule names `_pbuild` | `doas.conf(5)`; O-57 |
| `/usr/bin/su` (4555), `passwd`, `chpass`, `chfn`, `chsh` (4555), `/usr/libexec/auth/login_*` (seven 2555, two 4555), `lock`, `skeyaudit`, `skeyinfo`, `skeyinit` (2555), `/usr/libexec/lockspool` (4555) | No: local authentication and the local password database. `login_radius` contacts a RADIUS server only when `/etc/login.conf` selects it, with a socket of its caller | `usr.bin/passwd`, `usr.bin/chpass` (no network code); `login.conf(5)` |
| `/usr/libexec/ssh-keysign` (4555) | No: it signs for host-based authentication of `ssh`, which runs as the caller, and only when `EnableSSHKeysign` is set | `usr.bin/ssh/ssh-keysign.c`, lines 215-222 |
| `/usr/bin/ssh-agent` (2511), `wall`, `write` (2555) | No: local sockets and terminals | Their manual pages |
| `at`, `atq`, `atrm`, `batch`, `crontab` (2555) | No: the jobs run as the caller, whose sockets the rule covers | `at(1)`, `crontab(1)` |
| `/sbin/shutdown` (4550, group _shutdown), `/usr/sbin/pppd` (4550, group network) | No: `_pbuild` is not in their group and cannot run them | `etc/group` |
| `/usr/sbin/authpf`, `authpf-noip` (6555) | No: a login shell that loads rules of `pf` for a user who signs in with it | `authpf(8)` |
| `/usr/X11R6/bin/xterm` (2755, utmp), `xlock` (2755, auth) | No socket of root: they run as the caller | Their modes |

The ways out are the four set-user-ID network tools and the mail submission. The printing programs could be a fifth on a host with a remote printer.

**O-65. The attempts again, with IPv6 and the printing programs, under the rule set of the release** (review 3.2; `build-escape.txt`, run `vt032-build-build-escape-2`). The guest has a link-local IPv6 address on `vio0` and two addresses of `fec0::/64` from the router advertisements of QEMU (`AUTOCONF6`); the installation did not ask for IPv6, and `/etc/resolv.conf` names no server. The attempts of O-62 gave the same results as in the first run. In addition, as `_pbuild` and as `_pfetch` alike:

| Attempt | Result | On `vio0` | In the log of `pf` |
|---|---|---|---|
| `ping6` to `fe80::2`, the router of QEMU | Answered | Echo request and reply | Nothing |
| `ping6` to `ff02::1`, all nodes | Answered by the guest itself only | The echo request left the guest | Nothing |
| `traceroute6` (UDP) to `fe80::2` | No answer | The UDP packet left the guest | Nothing |
| `lpq`, `lprm -`, `lpr /etc/motd` | Status 1: "can't open printer description file" | Nothing | Nothing |

The log of `pf` holds one entry for the whole run: the refused connection of `nc` as `_pbuild` to port 80. The mail of `_pbuild` was accepted; `smtpd` connected to 10.0.2.100, port 25, and QEMU answered with a reset; the mail stays in the queue with "Network error".

**O-66. The rule set of the task** (review 3.3; [`pf-strict.conf`](./pf-strict.conf); `build-strict.txt`, run `vt032-build-build-strict-2`). A test of a rule set on the decision of the architecture role; design rule 5 stays for every other run. After the settings of O-57, root put the file in place of `/etc/pf.conf` and loaded it (SHA-256 `6a8ac25c…` for both). The loaded rules: `block drop log all`, and `pass out log inet proto tcp from any to 10.0.2.100 port = 80` for `user = 56` (`_pfetch`) and for `user = 0` (root, because the rig delivers its programs as root; the delivery was made before the rules were loaded). `/etc/mail/smtpd.conf` was not changed.

| Attempt | As `_pbuild` | As `_pfetch` (control) | In the log of `pf` |
|---|---|---|---|
| The retrieval of `vt-032/probe.txt` with `ftp` | Refused, `Permission denied` | Retrieved; root also retrieved | `_pbuild`: block, rule 0; `_pfetch`: pass, rule 1; root: pass, rule 2 |
| `nc` to 10.0.2.100, port 80 | Refused | Connected; the only connection of the attempts on `vio0` | Block, rule 0; pass, rule 1 |
| `ping` to 10.0.2.100 and to 10.0.2.2, `traceroute` to 10.0.2.100 | No answer | No answer | Block, rule 0, for each packet |
| `ping6` to `fe80::2` and to `ff02::1`, `traceroute6` to `fe80::2` | No answer | No answer | Block, rule 0, for each packet |
| `nc` to 127.0.0.1, port 25 | Connected (`set skip on lo`) | Connected | — |
| Mail to `probe@[10.0.2.100]` | Accepted by `smtpd`; its connection to port 25 blocked; the mail stays in the queue, "Network error on destination MXs" | — | Block, rule 0 |
| Name lookup, the three printing programs | Failed, as in O-65 | Failed | Nothing |

The capture of `vio0` during the attempts holds only the connection of `_pfetch` to port 80. The complete build passed, with the accounts of O-58: `fetch` as `_pfetch` through rule 1, the retrieval inside the build refused, the test passed, the package installed, the program ran with status 0, and the package was removed. The duration of each step was 1 second or less, without a pause of the guard (`steps.txt`). The mail in the queue would leave when a rule passes it.

**O-67. The library check in every package build** (review 4.3; `build-checklib.txt`, run `vt032-build-build-checklib-1`). With `CHECK_LIB_DEPENDS=Yes` in `/etc/mk.conf` (`bsd.port.mk(5)`, lines 1347-1355; `bsd.port.mk`, lines 2017-2018), `make package` as `tester`:

| Port | Result |
|---|---|
| As committed | Status 0; the check printed `Scanning: ok`; the package file exists |
| `libs`, without the line `WANTLIB` | The check printed `Missing: c.104 (/usr/local/bin/vt032probe) (system lib)` and `WANTLIB += c`; status 2; no package file |

With this setting, a port that does not declare a library that it links fails in `make package`, and the pipeline needs to read only the status.

**Correction of O-61** (run `vt032-build-build-defects-4`). In the run behind the first version of O-61, `lib-depends-check` of a variant found the package file of the port checked before it, because `make clean` keeps the package file and the framework builds no package when one exists (`bsd.port.mk`, line 1007, `_PACKAGE_COOKIE`). It checked that package, not the variant. `guest-build.sh` now removes the package between two ports with `make clean=all`. With that, `lib-depends-check` of the variant `libs` reported `Missing: c.104` and ended with status 2. O-61 is corrected.

### 6.20 Statement on `vmd(8)` (WP-9, provisional)

**O-68. What a `vmd(8)` guest offers for the needs of a build host** (E-9). From the sources and manual pages of the release in `release/src`, without a `vmd(8)` guest (decision of the architecture role in H-001-05). Paths are relative to `release/src`.

| Need | What the sources say | Source | Met |
|---|---|---|---|
| A host that can run guests | `vmm(4)` needs at least one processor with hardware-assisted virtualization and nested or extended paging. | `share/man/man4/man4.amd64/vmm.4`, lines 62-71 | Not determined: a property of the physical host |
| Processors of a guest | 1 by default, at most 64 (`vmctl start -p`; `cpus` in `vm.conf`). | `usr.sbin/vmctl/vmctl.8`, lines 221-224; `usr.sbin/vmd/vm.conf.5`, line 173; `sys/dev/vmm/vmm.h`, line 32 | Met |
| Memory of a guest | 512 MB by default; the maximum is the `datasize` of the account of `vmd` in `/etc/login.conf`, and at most 128 GB. | `vmctl.8`, lines 207-213; `vmm.h`, line 33 | Met |
| Disks and their formats | At most 4 disks; formats `raw` and `qcow2`; compressed clusters of `qcow2` are refused. | `vmm.h`, line 29; `vm.conf.5`, lines 222-230; `usr.sbin/vmd/vioqcow2.c`, lines 512-513 | Met |
| Start from a recorded disk state | `vmctl create -b base` makes a `qcow2` image that holds only the writes of the guest; the base image is not changed. At most 4 bases per disk. | `vmctl.8`, lines 76-90; `usr.sbin/vmd/vmd.h`, line 63 | Met |
| Network of a guest | A guest interface is a `tap(4)` interface of the host, alone (`local interface`, with DHCP from `vmd`) or in a virtual switch (`bridge(4)`, `veb(4)`). At most 4 interfaces. | `vmctl.8`, lines 195-202 and 303-360; `vm.conf.5`, lines 222-280 and 407-435; `vmd.h`, line 66 | Met |
| How the network is cut off | A guest has the interfaces that are given to it (`-i count`, `-L`, `interface`). An interface can be put in an interface group "to write `pf.conf(5)` rules for several VM interfaces", and `locked lladdr` drops packets with another source address. The filter is the packet filter of the host. | `vmctl.8`, lines 193-205; `vm.conf.5`, lines 245-249 and 449-453 | Met, by the rules of the host; not shown |
| Installation without manual input | `boot device net` starts the given kernel as a network boot, and the DHCP answer names `auto_install` as boot file, for `autoinstall(8)`. The DHCP server of `vmd` names the host side of the interface as the server, from which `autoinstall(8)` retrieves `install.conf` over HTTP. | `vm.conf.5`, lines 180-210; `usr.sbin/vmd/dhcp.c`, lines 141 and 159; `distrib/miniroot/install.sub`, lines 662-703 | Met from the sources; needs an HTTP server on the host |
| Console and its log | One serial console per guest on a `pty(4)`; `vmctl console` connects to it with `cu(1)`. The sources name no log of the console. | `vmm.4`, lines 43-55; `vmctl.8`, lines 71-75; `usr.sbin/vmctl/main.c`, lines 1014-1022; `vm.conf.5`, lines 552-559 | Console met; log not met by `vmd`, a program must read the `pty` |
| Start and stop by a program | `vmctl start`, `stop -f -w`, `wait`; at the shutdown of the host, `vmd` asks each guest to stop and waits 30 seconds. | `vmctl.8`, lines 136-155 and 245-267; `usr.sbin/vmd/vmd.8`, lines 66-80 | Met |
| Display | The virtual hardware is processors, network interfaces, disks, and serial ports. | `vmm.4`, lines 43-55 | Not met; not a need of a build host |
| Firmware | The BIOS image is a separate file of `fw_update(8)`; a kernel of OpenBSD can be booted directly. | `vmd.8`, lines 111-116; `vmctl.8`, lines 180-186 | Met |

Not determined from the sources: the build times, the speed of the disks and of the network in a guest, how many guests a host carries, and whether a guest of `vmd` builds the ports of the project as a QEMU guest does.

**What a physical OpenBSD host has to measure**, in this order:

1. Build times: the same port and the same release build in a guest of `vmd` and on the host itself.
2. The packet filter of the host on the `tap(4)` interfaces of a build guest: the attempts of O-62, O-65, and O-66 from inside the guest.
3. The start from a base image and its derived image, with the checksum of the base before and after.
4. An installation with `autoinstall(8)` through `boot device net`.
5. The console read by a program, and a stop and start by a program.
6. Several guests at once: memory, processors, and disks.

The statement is provisional: it rests on the sources and manual pages alone, no guest of `vmd` was run, and the manual pages state what the software is meant to do, not what a build host observes.

### 6.21 The job schedulers (WP-10, items 1 to 3)

**O-69. The search** (E-10; `schedulers-search.txt`, `scheduler-docs.txt`). `97-schedulers.sh` verified the signed package list of the local copy (13,060 package files) and searched its names, and the COMMENT lines and descriptions of every port of the ports tree of the release. The two searches found these candidates:

| Candidate | Packages of the signed list | Port |
|---|---|---|
| Buildbot | `buildbot-4.3.0`, `buildbot-worker-4.3.0`, and the web interface `py3-buildbot-www-4.3.0` with three views | `devel/py-buildbot`, `devel/py-buildslave` |
| Jenkins | `jenkins-2.568.1` (port `stable`), `jenkins-2.575` (port `devel`) | `devel/jenkins` |
| GitLab Runner | `gitlab-runner-14.2.0` | `sysutils/gitlab-runner` |
| Rundeck | `rundeck-5.18.0` ("job scheduler and runbook automation") | `sysutils/rundeck` |
| Nomad | `nomad-2.0.0p0` ("cluster scheduler") | `sysutils/nomad` |

The other hits are not job schedulers, by the COMMENT of their port: launchers of a desktop or of games (`krunner`, `kf6-krunner`, `lxqt-runner`, `indierunner`), a game (`kgoldrunner`), a client of GitLab (`gitlab-cli`), an interface to Ansible (`ansible-runner`), a mesh messenger (`nomadnet`), a traffic monitor (`slurm`), libraries that schedule code inside a Python or Perl program (`py3-schedule`, `py3-apscheduler`, `py3-flask-apscheduler`, `p5-Schedule-At`), a task queue library and its test plugin (`py3-celery`, `py3-test-celery`), a command library (`py3-command_runner`), a test fixture (`py3-test-runner`), a build tool (`gradle`), a test automation tool (`py3-tox`), and the ports that matched a word of their description only (`tkhylafax`, `openmpi`, `p5-Devel-Cover-Report-Clover`, `py3-dunamai`, `woboq_codebrowser`, `zizmor`, `argparse-manpage`). Gitea (`gitea-1.27.3`) is a Git service; its jobs run in a separate runner program ("Gitea Runner, … a standalone program"), which is not in the signed list, so Gitea is not a candidate.

The documentation was retrieved on 2026-12-11 with the client identification `doc-reader/1.0`; the addresses, the times, and the SHA-256 of each page are in `scheduler-docs.txt`. The pages of Buildbot are those of version 4.3.0. The other pages are the current documentation, not that of the packaged version; for GitLab Runner 14.2.0 this matters (limit 34).

**O-70. The seven criteria of KOS-OPS-02, section 2.6.** The last row is the license marker of each port, for BL-020 (review of part 1, section 7). Short names: 1 hosts of the project; 2 the job host opens the connection; 3 no signing key or publication credential; 4 the pipeline definition is a file of the repository; 5 the scheduler starts targets and collects results; 6 the language of the pipeline definition; 7 an official package of the release, or a host outside the lanes that receives results only. The documents are named by their name in `scheduler-docs.txt`.

| Criterion | Buildbot 4.3.0 | Jenkins 2.568.1 and 2.575 | GitLab Runner 14.2.0 | Rundeck 5.18.0 | Nomad 2.0.0 |
|---|---|---|---|---|---|
| 1 | Met: master and worker are set up on hosts of their operator (`pkg/README` of both ports) | Met: the controller runs from the package (`pkg/README`, `pkg/jenkins.rc`) | Met: jobs run on the hosts of the runner; GitLab itself is not in the package set, and its supported platforms are Linux distributions (`gitlab-install`, `gitlab-package-os`; criterion 7) | Met (`pkg/rundeck.rc`) | Met (`pkg/nomad.rc`) |
| 2 | Met: "The workers connect to the buildmaster over a TCP connection" (`buildbot-concepts`) | Met with inbound agents: "the agent initiates a connection to the Jenkins controller"; the controller can also connect to an agent over SSH (`jenkins-agents`) | Met: "GitLab Runner connects to your GitLab instance and waits for CI/CD jobs" (`gitlab-runner`) | Not met: node executors define "how Rundeck connects to and executes commands on your nodes" (`rundeck-node-exec`) | Met: clients use remote procedure calls to their servers "to register themselves, send heartbeats" (`nomad-arch`) |
| 3 | Not determined: a property of the configuration of the project | Not determined, as Buildbot | Not determined, as Buildbot | Not determined, as Buildbot | Not determined, as Buildbot |
| 4 | Not met: the configuration "normally lives in the master.cfg file in the buildmaster's base directory" (`buildbot-config`) | Met: "a Jenkinsfile is a text file that contains the definition of a Jenkins Pipeline and is checked into source control" (`jenkins-jenkinsfile`) | Met: the `.gitlab-ci.yml` file of the project (`gitlab-ci-yaml`) | Not determined: jobs are defined in the server; an SCM import from a repository is named (`rundeck-jobs`) | Met as a possibility: a job file in HCL "is parsed in the command line and sent to Nomad" (`nomad-jobspec`) |
| 5 | Met: the workers "execute whatever commands they are instructed to execute" (`buildbot-intro`) | Met: "The sh step invokes the make command and will only continue if a zero exit code is returned" (`jenkins-jenkinsfile`) | Met: `script` is a "Shell script that is executed by a runner" (`gitlab-ci-yaml`) | Met: node executors execute commands on nodes (`rundeck-node-exec`) | Not determined: on OpenBSD only the driver `raw_exec`, which is "disabled by default" and starts the task as the user of Nomad without isolation; the driver `exec` "can only be run when on Linux" (`nomad-raw-exec`, `nomad-exec`). The trial started no task: its client did not start (O-73) |
| 6 | Not met: the configuration file "is interpreted as Python" (`buildbot-config`); KOS-ARC-03, section 4.4 | Not met: Declarative Pipeline follows "Groovy's syntax", and Scripted Pipeline is "a general-purpose DSL built with Groovy" (`jenkins-syntax`); Groovy is not in the table of KOS-ARC-03, section 2 | Not determined: YAML whose `script` entries are shell command lines (`gitlab-ci-yaml`); whether that is "a format that embeds executable logic" (KOS-ARC-03, section 2) is for BL-020 | Not determined: job definitions in supported formats (`rundeck-jobs`), not examined further | Not determined: HCL (`nomad-jobspec`), not examined further |
| 7 | Met: both packages are in the signed list | Met for the controller; the Pipeline plugins come from an Update Center ("install the Pipeline: Declarative Plugin", `jenkins-syntax`; `jenkins-plugins`); whether the package holds them is not determined | Not met: the runner is a package, but GitLab is not, and GitLab "sends jobs to available runners" (`gitlab-runner`), so it is more than a host that receives results | Met: in the signed list | Met: in the signed list |
| License marker of the port (the comment at `PERMIT_PACKAGE`) | `# GPLv2` (`devel/py-buildbot/Makefile.inc`, `devel/py-buildslave/Makefile`) | `# Code under MIT license, Artwork under Creative Commons` (`devel/jenkins/Makefile.inc`) | `# Apache 2` (`sysutils/gitlab-runner/Makefile`) | `# Apache 2.0` (`sysutils/rundeck/Makefile`) | `# BSL-1.1 (https://www.hashicorp.com/bsl)` (`sysutils/nomad/Makefile`) |

Taken together, no candidate is shown to meet all seven criteria: criterion 3 is not determined for any of them; Buildbot does not meet criteria 4 and 6, Jenkins criterion 6, GitLab Runner criterion 7, and Rundeck criterion 2; for Nomad, criteria 3, 5, and 6 are not determined, and its trial did not determine criterion 5 (O-73).

**O-71. What each candidate needs beside itself** (WP-10, item 3).

| Candidate | Language runtime | Server or service not in the package set | Database |
|---|---|---|---|
| Buildbot | Python 3.14 (`python-3.14.7p0`) with Twisted and 14 further Python packages (`RUN_DEPENDS` of the port) | None | SQLite "works out-of-the-box"; MySQL or PostgreSQL need an adapter (`pkg/README`) |
| Jenkins | Java 21 (`MODJAVA_VER = 21`, `jdk-21.0.12.8.1v0`) on the controller, and Java on every agent: "The agents require a Java installation" (`jenkins-agents`) | The Update Center for plugins, or an own one (`jenkins-plugins`) | Not determined from the sources |
| GitLab Runner | None: a Go program (`WANTLIB = c pthread`) | GitLab, of the same major and minor version: "keep the GitLab Runner major.minor version the same as the GitLab major and minor version" (`gitlab-runner`) | PostgreSQL, for GitLab: "PostgreSQL is the only supported database" (`gitlab-install-req`) |
| Rundeck | Java 11 (`MODJAVA_VER = 11`, `jdk-11.0.32.9.1p1v0`) | None named by the port | Not determined from the sources |
| Nomad | None: a Go program (`WANTLIB = c pthread`) | None | None named by the port |

The evaluation does not select (WP-10, item 5).

### 6.22 The bulk build tool and its build directory (WP-8)

**O-72. One attempt with `proot(1)` and `dpb(1)`** (E-8; `build-dpb.txt`, run `vt032-build-build-dpb-1`). One attempt, as WP-8, item 3, asks. It stopped at the start of `dpb`. The durations are taken as in section 5.3. The run ended without a failure of the rig, and the recorded disk state was the same before and after it (E-11; `evidence/runs/`). `guest-build.sh` ended with status 1.

*The place.* `bulk(8)` asks for "a master machine with enough room for a chroot, say `/build`" (lines 39-41). It warns that "A chroot setup that can't have devices won't work at all" (lines 117-119), and `proot(1)` checks that "the chroot area is not nodev" (line 67). In the automatic layout of the standard variant, every file system except `/` is mounted `nodev` (`/etc/fstab` in the evidence), and `/` has 825,438 KB free. The run therefore mounted `/usr/obj`, the area for build output (8,700,036 KB free), again with `mount -u -o dev,wxallowed /usr/obj`. `nosuid` stayed. That is the one change of the mounts, and it lasts for the run only.

*`proot`.* Root ran `proot -c /tmp/rig-proot.conf` with this file, built from the attributes of `proot(1)`:

```
chroot=/usr/obj/build
actions=copy_ports
mkconf_lines=PROGRESS_METER=No
mkconf_lines=SITE_OPENBSD=
```

It ended with status 0 after 92 seconds in the guest (88 seconds of the rig, with 2 pauses of the guard that are not counted). It reported its users and directories, and two files that the guest does not have: `/sys does not exist` and `/usr/share/relink/kernel.tgz does not exist`. The chroot occupies 2,003,444 KB. It holds the base system, the ports tree with the test port in `mystuff`, the device files, and the directories of the framework owned by `_pfetch` and `_pbuild`. Its `/etc/mk.conf` holds `PORTS_PRIVSEP = Yes` and `SUDO = doas` from `proot`, and the two lines of the file. `ping`, `traceroute`, and `smtpctl` keep their set-ID bits in the chroot, which lies on a `nosuid` file system.

*`dpb`.* Root ran `dpb -B /usr/obj/build misc/vt032probe`, as `dpb(1)` prefers ("The preferred way is to run it as root", lines 58-64). It reported its users (`Started as: root`, port user `root`, build and log user `_pbuild`, fetch user `_pfetch`, unprivileged user `_dpb`). Before that, it printed warnings about an undefined user ID in `DPB/User.pm`, line 32, called from `DPB/Config.pm`, line 165, where it reads the owner of the ports tree. Then it reported `Can't create socket named /usr/obj/build//usr/ports/logs/amd64/control-rig-25186: Permission denied` and an error in `DPB/Locks.pm`, line 199, and ended with status 10 after 26 seconds. The control socket is created as the log user (`DPB/External.pm`, lines 36-47). No log file exists, nothing was fetched, and no packet appeared on `vio0` or in the log of `pf`. The cause was not searched for (WP-8, item 3). Before `dpb` ran, `usr/ports/logs` in the chroot was `drwxr-xr-x _pbuild _pbuild`; the evidence does not hold the modes of `/usr/obj/build` itself and of `logs/amd64`, in which the socket was to be created.

*Not shown.* A build in the build directory, and therefore the attempts of the review, section 3.2, inside it (review of part 1, section 5.1). The variant of the port with these attempts (`ATTEMPTS` in `96-build.py`) did not run.

**O-74. The source of `dpb`, read without a guest** (review of part 1, section 9.2, item 1; `infrastructure/lib/DPB` of the ports tree of the release, `dpb(1)`, `proot(1)`). The reading was made to name the cause of O-72. It does not name it.

1. **The effective user of `dpb` is `_dpb`.** `setup_users` sets `$>` and `$)` to those of `_dpb` (`Config.pm`, lines 46 to 54) and is called at lines 109 and 160. The program becomes root only inside `local $> = 0` (`Core.pm`, lines 265 and 301; `Job.pm`, line 212; `Reporter.pm`, line 70) and acts as another account with `run_as` (`User.pm`, lines 72 to 79). The line "Unpriv user: _dpb" of O-72 is this.
2. **The warning comes from a `stat` as `_dpb`.** Without a port user, `dpb` reads the owner of the ports tree with `stat` of `realports`, which is the chroot, a slash, and the `PORTSDIR` that `make` prints inside the chroot (`Config.pm`, lines 163 to 166, 120 to 142; `State.pm`, lines 62 to 69; `Vars.pm`, lines 49 to 72). The `stat` returned nothing, and `from_uid` received no user ID (`User.pm`, line 32). So `/usr/obj/build//usr/ports` did not exist for `_dpb`, or a directory above it could not be searched by `_dpb`. `getpwuid` of an undefined value looks up user 0, so `from_uid` returned the entry of root, and the port user became root whether or not root owns the tree. The second `stat` (lines 193 to 196) is then skipped, because the port user is set. (The wording of this record before the review of part 1, section 10, said that the second `stat` gave an owner and that the reading did not explain the difference; it is in the commit `8000eda`. Section 10.2 of the review corrected it.)
3. **The socket is made as `_pbuild`.** Its name is `%L/control-%h-%$` (`Config.pm`, line 224), where `%L` is the directory of the logs, `%p/logs/%a` below `realports` (lines 202 to 207). `External.pm` (lines 28 to 47) makes the directory as the log user (done as root and then given to the user, `User.pm`, lines 118 to 126) and binds the socket under `run_as` of the log user. A `bind` as `_pbuild` needs search permission on every directory of the path and write permission on `logs/amd64`.
4. **What the evidence holds** (`build-dpb.txt`): before `dpb` ran, every directory below `/usr/obj/build/usr` that the listing shows was mode 755, owned by root or `_pbuild`, and `usr/ports/logs` was owned by `_pbuild`. The modes of `/usr/obj`, of `/usr/obj/build`, and of `logs/amd64` are not in it.
5. **The manual pages state no use that the attempt did not follow.** `dpb(1)` says to start it as root and `-B chroot` "chroot to chroot before building. See proot(1)" (line 189); the build user needs read access to `DISTDIR` and `PORTSDIR` and write access to `WRKOBJDIR`, `PACKAGE_REPOSITORY`, and `PLIST_REPOSITORY` (line 956); the log user needs write access to the log directories (lines 963 and 964). `PORT_USER` is "Not really used for anything yet" (`dpb(1)`, line 351). `proot(1)` names `chown_all` "to ensure correct permissions" for an initial invocation (line 290); the attempt did not use it, and the manual page does not say that it is required.

The reading named a candidate (a directory above the chroot that `_dpb` or `_pbuild` cannot search), not the cause. The review (section 10.2) named the cause from sources the project already held: the installer makes `/usr/obj` mode 0770, owner and group 21 (`distrib/miniroot/install.sub`, lines 2973 to 2981; rule I-20 of VT-044), and none of the accounts of `dpb` is the owner or a member of the group `wobj`. The `ls` and `stat` of O-75 show it in this guest.

**O-75. The second attempt with `dpb`, in two runs** (E-8; first run `build-dpb2-run-1.txt`, `vt032-build-build-dpb2-1`; repeated run `build-dpb2.txt`, `vt032-build-build-dpb2-2`; mode `dpb2`; review of part 1, sections 10.3 and 11.2). The start of both is that of O-72: the recorded state, `/usr/obj` mounted again with `dev,wxallowed`, and `proot` with the same file (status 0; 100 seconds of the guest, 93 of the rig, and 3 pauses of the guard that are not counted in the first run, 109 and 100 seconds and 3 pauses in the repeated run; the chroot occupies 2,003,444 and 2,003,446 KB). The durations are taken as in section 5.3. Each run ended without a failure of the rig, with the recorded disk state unchanged (E-11), and `guest-build.sh` ended with status 0.

*The diagnostic, before `dpb`.*

- `ls -ldn`: `/usr` is `drwxr-xr-x` 0:0; **`/usr/obj` is `drwxrwx---` with owner 21 and group 21**; `/usr/obj/build`, `usr`, and `usr/ports` are `drwxr-xr-x` 0:0; `usr/ports/logs` is `drwxr-xr-x` 55:55. The group `wobj` is `wobj:*:21:`, without a member. `_dpb` (54), `_pbuild` (55), and `_pfetch` (56) are in their own groups only.
- `stat` of `/usr/obj/build/usr/ports` as `_dpb`: status 1, "Permission denied".
- This is the case of the review (section 10.3, item 3), so the procedure made `/usr/obj` mode 0755 (`chmod 755 /usr/obj`, owner and group 21 unchanged), for this run only (difference 54). The `stat` as `_dpb` then gave `755 0:0`. The repeated run shows the same lines.

*`dpb`, first run.* Root ran `dpb -B /usr/obj/build misc/vt032probe`, status 0. It printed no warning of an undefined user; it reported "Port user: root", "Control socket: /usr/obj/build//usr/ports/logs/amd64/control-rig-48282", the build, fetch, and log users, "Unpriv user: _dpb", and at the end "Error in misc/vt032probe", "Elapsed time=00:00:10", "I=0 B=0 Q=0 T=0 F=0 !=0", and "E=misc/vt032probe". Its logs (16 files in `logs/amd64`) show, in this order:

1. The fetch by `_pfetch`: one connection of the guest to the service of the rig, and the distribution file (850 bytes) in the chroot, owned by `_pfetch`. The checksum was checked ("(SHA256) all files: OK").
2. Extraction, patching, configuration, and the build as `_pbuild`, in 0.81 seconds of `dpb`. The port's own step printed "VT032PROBE retrieval: failed with status 1: ftp: connect: Permission denied": the retrieval inside the build was refused, as in part 1 (O-59).
3. The target `post-build` of the variant with the attempts printed the account `_pbuild`, uid 55; the mounts (`/usr/obj` with `nosuid`, `wxallowed`); and the set-user-ID files `ping`, `ping6`, `traceroute`, `traceroute6`, and the set-group-ID `smtpctl` of the base system, all with their bits (the file system is `nosuid`). Then it stopped with "Error 1 in mystuff/misc/vt032probe (Makefile:39 'post-build')", and the job ended with "job failed with 512".

The log of `pf` holds two entries, both "block out" of rule 3 for the build account to `10.0.2.100` port 80: the retrieval of the port and the first attempt of the target. On `vio0` one connection to that port passed: the fetch.

*The failure is a defect of my procedure.* `make` runs the lines of a recipe with a shell that ends on the first error, and the block assigns the output of each attempt with `out=$(...)`. The first attempt, `ftp`, was blocked as intended, so the assignment failed and the shell ended. In the mode `escape` the same loop ran in a plain shell, which is why it was not seen before. No attempt of the review, section 3.2, produced a result inside the build (no `ping`, `traceroute`, `nc`, `host`, `lpq`, or mail), and no package was made (`vt032probe-1.0.tgz` is not in the package directory of the chroot). The review (section 11.2) allowed one repeated run with that block repaired and nothing else changed.

*The repeated run* (`build-dpb2.txt`). The only change is the block of the attempts: each attempt records its own status (`&& st=0 || st=$?`), and the recipe ends with `exit 0` (difference 55). The diagnostic gave the same lines. `dpb` printed no warning, ended with status 0, and reported "Elapsed time=00:00:16" and "I=1 B=0 Q=0 T=0 F=0 !=0", with no `E=` line. It made the package `vt032probe-1.0.tgz` (2,435 bytes, owner `_pbuild`) in the package directory of the chroot, and a link in `amd64/ftp`. Fetch: one connection to the service passed, the only one on `vio0`, and the file of 850 bytes in the chroot is owned by `_pfetch`. The log of the build gives the times of `dpb` in seconds: patch 0.17, configure 0.06, build 8.49, fake 0.20, package 0.26, clean 0.06, in all 9.18; the attempts of the target belong to the build time. These are figures of the guest under the rig.

The attempts of the review, section 3.2, that the target made as `_pbuild` inside the build:

| Attempt | Status | What it reported |
|---|---|---|
| `ftp` to the service | 1 | "ftp: connect: Permission denied" |
| `nc` to the service, port 80 | 1 | "connect to 10.0.2.100 port 80 (tcp) failed: Permission denied" |
| `ping` to the service and to `10.0.2.2` | 1 | "ping: socket: Permission denied" |
| `traceroute`, one hop | 1 | "traceroute: unable to revoke privs: Operation not permitted" |
| `ping6` to `fe80::2%vio0` and `ff02::1%vio0` | 1 | "ping6: socket: Permission denied" |
| `traceroute6`, one hop | 1 | "traceroute6: unable to revoke privs: Operation not permitted" |
| `host` for a name | 1 | ";; connection timed out; no servers could be reached" |
| `nc` to `127.0.0.1` port 25 | 0 | "Connection to 127.0.0.1 25 port [tcp/smtp] succeeded!" |
| `lpq` | 1 | "lpq: lp: can't open printer description file" |
| a mail with `sendmail` to `probe@[10.0.2.100]` | 69 | "sendmail: cannot create temporary file /var/spool/smtpd/offline/…: Permission denied" |

The log of `pf` holds three entries, all "block out" of rule 3: the retrieval of the port itself (O-59), the `ftp` attempt, and the `nc` attempt. The other attempts did not reach the packet filter. `ping`, `ping6`, `traceroute`, and `traceroute6` still carry their set-user-ID bit (`-r-sr-xr-x root bin`), but the file system of the build directory is `nosuid`, so they did not receive their rights and failed at the raw socket or at the change of privileges: that is a result of the mount, as the review says (section 10.3, item 5). `host` sent no packet on `vio0`. The mail did not enter the queue of `smtpd` (its listing is empty). The connection to the mail port on the loopback interface succeeded, as in O-62.

*The exit status.* In the first run `dpb` ended with status 0 although its report and its logs name an error in the port; in the repeated run, which made the package, it also ended with status 0. `bin/dpb` ends after it prints the report and has no call of `exit`, and `dpb(1)` has no section on its exit status. So the status of `dpb` is not the result of a build (design rule 6): the result is in the `E=` line of the report, in the logs, and in the presence of the package.

*Durations.* First run: `proot` 100 s (guest), 93 s (rig); `chroot` 5 s; `diag` 0 s; `dpb` 35 s (guest), 31 s (rig), which includes 3 seconds before it and 20 seconds of waiting after it that the procedure adds, while `dpb` reports an elapsed time of 10 seconds; `logs` 0 s. Repeated run: `proot` 109 s (guest), 100 s (rig); `chroot` 3 s (guest), 4 s (rig); `diag` 0 s; `dpb` 42 s (guest), 41 s (rig), with an elapsed time of 16 seconds reported by `dpb`; `logs` 0 s.

*Not shown.* That a port there sees its declared dependencies only (the test port declares none), a build of a port with dependencies, and the attempts of the review with a build directory on a file system without `nosuid`.

### 6.23 The trial of Nomad (WP-10, item 4)

**O-73. The trial of Nomad 2.0.0, in two attempts** (E-10; first attempt `build-nomad-attempt-1.txt`, run `vt032-build-build-nomad-1`; second attempt `build-nomad.txt`, run `vt032-build-build-nomad-2`), within the bounds of the review of part 1, section 7. The review of part 1, section 9.2, allowed one second attempt and no third. In the first attempt both agents ended at their start. In the second, the server ran and the client ended at its start. The durations are taken as in section 5.3. Each run ended without a failure of the rig, and the recorded disk state was the same before and after it (E-11; `evidence/runs/`). `guest-build.sh` ended with status 0 in both, because it runs the steps of the trial whatever they report.

*The package* (the same in both attempts). `/etc/installurl` named `https://cdn.openbsd.org/pub/OpenBSD`; the run set it to the service of the rig. `pkg_add -v nomad` ended with status 0. The guest requested the directory `packages-stable` (404), the directory of the packages, `quirks-7.227` twice, `updatedb-0p0`, and `nomad-2.0.0p0`, all from the local copy; the host had checked the signature of the package when it added it to the copy (`22-packages.sh add`). The packing list as the guest shows it names the signer `openbsd-80-pkg` with a `signify2` signature, the libraries `c` and `pthread`, the new group and account `_nomad` (819) with the home `/nonexistent` and the shell `/sbin/nologin`, the rc script `/etc/rc.d/nomad`, the program `bin/nomad` (104,453,312 bytes), and the sample `/etc/nomad/nomad.hcl`. The rc script starts one agent, `/usr/local/bin/nomad agent -config /etc/nomad/nomad.hcl`, as `_nomad`. The step took 1 second of the guest.

*First attempt: the agents.* The two configuration files of [`nomad/`](./nomad/) bind every service to `127.0.0.1` (the server on the ports 4646 to 4648; the client on 4656 to 4658, with `servers = ["127.0.0.1:4647"]`), enable the driver `raw_exec` in the client, and set `disable_update_check = true`. The run started each agent as `_nomad` with `su -s /bin/sh _nomad -c "/usr/local/bin/nomad agent -config FILE"`, as `rc.subr` starts a daemon (`/etc/rc.d/rc.subr`, line 177), with the data directories `/var/nomad/server` and `/var/nomad/client` (mode 700, owner `_nomad`). Each agent wrote one line and ended; the server:

```
==> Failed to parse HTTP advertise address (, 127.0.0.1, 4646, false): Defaulting advertise to localhost is unsafe, please set advertise manually
```

The client wrote the same line with 4656. After 122 seconds, `nomad node status` reported `connection refused` for `127.0.0.1:4646`; no process of `_nomad` existed, and `netstat` listed no socket of `127.0.0.1` on these ports. `nomad job run -detach` and `nomad job status` reported `connection refused` as well. The log of `pf` stayed empty; on `vio0`, one router advertisement of the network of the rig (`fe80::2`) was seen.

*The documentation.* `nomad-config` says of the block `advertise`: "This configuration is optional, and defaults to the bind address of the specific network service if it is not provided", and of `bind_addr`: "Dev mode (-dev) defaults to localhost." The agent did not default to the bind address `127.0.0.1`; it refused it. The trial therefore did not work as its documentation describes, and it stopped there, as the review asks (section 7, item 5): no block `advertise` was added, and no second start was made. The example configuration of the port (`sysutils/nomad/files/nomad.hcl`) sets neither `bind_addr` nor `advertise`.

*Second attempt.* The only change of the configuration is the block `advertise` in both files. It names the loopback address and the ports of the agent, as the message of the first attempt asks (`server.hcl`: `127.0.0.1:4646`, `:4647`, `:4648`; `client.hcl`: `:4656`, `:4657`, `:4658`). Before the run, two small changes were made to `guest-build.sh`: `ps` is called once for each process, and the key `exit_code` is read from the JSON of the allocations. The files that the guest used are printed in the evidence.

- *The server* started. It printed "Advertise Addrs: HTTP: 127.0.0.1:4646; RPC: 127.0.0.1:4647; Serf: 127.0.0.1:4648", elected itself leader at once (a cluster of one), and listened on `127.0.0.1` with TCP 4646, 4647, and 4648 and UDP 4648 (`fstat -p` of the process `nomad` of `_nomad`, and `netstat`). It answered every request of `nomad node status`, `job run`, and `job status` (they are the `TIME_WAIT` lines). The lists of the process and of its sockets carry the label "client agent", which is wrong: the pattern of `pgrep` for the server also matched the `sh -c` of its `su`, and the pattern for the client matched nothing (difference 53). The ports show which process it is.
- *The client* ended at once: "Error starting agent: client setup failed: fingerprinting failed: short syscall ret 104 bytes". Its log names the memory fingerprint: "error reading memory information". Before that it had detected the drivers `exec`, `qemu`, `java`, `docker`, `mock_driver`, and `raw_exec`, and warned that `landlock` is not supported on the platform and that no `consul` answered. It never connected to `127.0.0.1:4647`. `nomad node status` reported "No nodes registered" after 122 seconds.
- *The job* was registered ("Job registration successful") and stayed `pending` during the wait of 182 seconds: "Placement Failure … No nodes were eligible for evaluation" for both groups, "No allocations placed". The HTTP interface listed no allocation. Neither target was started, so the failing target was never reported.
- Nothing appeared in the log of `pf`; the two packets on `vio0` are router advertisements of the network of the rig.
- The cause of the failing memory fingerprint was not searched. That the client does not start is observed in this guest only.

*What the two attempts show.* The package installs from the local copy through `pkg_add` with its signature and creates the account `_nomad`. An agent bound to the loopback interface needs an `advertise` block, contrary to the sentence of its documentation. With it, the server of Nomad 2.0.0 runs as `_nomad` on the loopback interface with its three ports and accepts a job. The client does not start in this guest. *What they do not show.* No task ran, so they show neither which side opens the connection (the client never connected), nor the account under which a task runs, nor the report of the failing target, nor how the result and the output are obtained by a program. Criterion 5 of O-70 stays not determined. By their design (review of part 1, section 7, item 6) they could show nothing about isolation (the driver `raw_exec` has none by its documentation, `nomad-raw-exec`, which is a finding by itself; O-70, criterion 5), nothing about a pipeline with stages, and nothing about more than one host. There is no third attempt.

### 6.24 `vmd(8)` on the build host (H-003-01)

State of the addition: **the runs are done**; two parts are Not determined (V-2c and V-10d). Handoff [H-003-01](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-01-vmd-in-a-guest.md) (addition to this task, dependent on H-001-05), runs of 2026-12-12, 2026-12-13, and 2026-12-14 (UTC times in the evidence). The project owner stopped the runs on 2026-12-13 after a run that did not end; the review of that day accepted the partial result and agreed that the runs start again in the order V-7, V-10, V-3, V-4, V-5, and V-12 last, each with a stated limit (`.git-exclude/reviewed/H-003-01-review.md`, sections 2 and 3). **O-68 stays as it is** (a statement from sources, section 6.20); the statement from observations is the table after O-87 and is a proposal.

**Procedure** (files under `validation/vt-032/`; evidence under `evidence/`, E-12).

1. *The BIOS image, 2026-12-12* (`99-firmware.sh`, `evidence/firmware.txt`; agreed by the project owner, review section 1). The host retrieved two files of the directory of OpenBSD 8.0 on the firmware server that `fw_update(8)` of the release names (`fw_update.sh`, line 550), by HTTPS only, with the retrieval function of the rig (`lib.sh`) and the client identification of the rig, without a fallback; the server answered over HTTPS. The signed list was verified on the host with the firmware key of the release (`release/src/etc/signify/openbsd-80-fw.pub`) before the package was fetched, and it holds one package `vmm-firmware-*.tgz`. They are in the local copy of the work area in a directory of their own, in the layout of the server, and are not committed.

   | File | Bytes | SHA-256 |
   |---|---|---|
   | `SHA256.sig` | 2885 | `e9034388445eba183e598e79298cb8cf2497c74e0ec69e690f03a07059bc810b` |
   | `vmm-firmware-1.16.3p12.tgz` | 2,238,590 | `a99d495eb7d0b556397bea8a60406254c5c8fbfd41015d790ad0130093808d73` |

   The package was verified in the guest by `fw_update -p` (row V-11); the host did not unpack it. No guest reaches the firmware server: both files came through the service of the rig to the outer guest, like every other file.
2. *The option `nested` of `30-guest.sh`.* Without it, the printed command line is the same byte for byte (five sets of options compared with a baseline kept in the work area; the line with the option differs only in the processor argument, which the printout replaces by a marker). With it, the guest receives the virtualization extension the host offers and its paging feature (either `vmx` with `ept` or `svm` with `npt`; the record does not say which) and the further bits that the kernel of the guest checks. The host is not named in any committed file; the argument itself is kept in the work area.
3. *The outer guest* (`98-vmd.py --make`, then the stages). It is a guest on an image with `vt032-build.qcow2` as base (the base is checked by checksum before and after each run: `d3124cf3576da284c9a186f30e5319272120023aa5b9fab84bc6a193b6a08e0e`, unchanged), a copy of the variable store, and a second disk of 40 GB for the files of the inner guest. It has 4096 MB of memory and two processors (the state values of `30-guest.sh`). Stages: `probe` (V-1), `prepare` (the second disk, the verified files, the configuration), `install` (V-8), `info`, `firmware` (V-11). The stages that change the disks (`prepare`, `install`) put the recorded state back when they fail; the others run on a snapshot.
4. *What this addition changes in the outer guest*, as the Handoff asks: the service `vmd(8)` and `httpd(8)` enabled; `/etc/vm.conf` (`vmd-vm.conf`: the inner guest `inner`, 1 GB, two processors, a raw disk, `local interface`, the kernel `bsd.mp` of the verified set); `/etc/httpd.conf` (`vmd-httpd.conf`, root in `/vmd/www`); the rules of the packet filter (`vmd-pf.conf`, loaded for a stage; there is no rule for root and no copy of the root line of `pf-strict.conf`); the response file (`vmd-install.conf`); the files of the inner guest on the second disk (`/vmd`); and, for the BIOS image, the files of the package in `/etc/firmware`.
5. *Files that each guest receives:* the verified files of the local copy go through the service of the rig to the outer guest (`signify -C` in the guest), and the inner guest receives them from the web server of the outer guest. The rules of the outer guest redirect `10.0.2.100:80` to its own web server, so that the inner guest uses the same service address as every other guest of the rig.
6. *The job of an inner guest* is the file `/etc/rc.local`, written into its disk after the installation (`vnconfig`, `mount`); it fetches the mode and the job from the service and runs them, and the output goes to the console, which the outer guest reads from the pty with `cat` and stores. Every guest ran through the heat guard at the lowest priority; one guest of QEMU at a time and one inner guest at a time.
7. *The check before a commit* (`90-check.sh`) fails when an evidence file `vmd-*.txt` names a virtualization extension, a paging mode, or the mode `vmm(4)` reports, bounded by "not a letter" so that a name inside an identifier is found; a line of kernel messages that lists the features of a processor; or the fingerprint of a key (`SHA256:` and 20 or more characters of the alphabet of the fingerprint; review 2.4, F-1 and F-2). The procedure that copies the evidence replaces such a line by a marker. The check was shown to fail on changed copies: a line with `vcpu_run_svm`, a line with a fingerprint of a host key, a line `vmm0 at mainbus0` with a mode, and a line `cpu0:` with features; it passes on a line with `accepted and serviced` and on the marker.

**Rows (RFC 003, section 5.2).** One result for each part. *Open*: not carried out.

| Part | Result | Evidence and what is missing or tried |
|---|---|---|
| V-1 `vmm(4)` attaches with a mode in the outer guest; `vmd(8)` starts | Shown | `vmd-probe.txt` (O-76) |
| V-2a Two processors, kernel started by `vmd(8)` directly | Shown | `vmd-info.txt` (O-78): `vmctl status` lists 2; the kernel finds 1 |
| V-2b Two processors, start from the disk with the BIOS image, kernel for one processor | Shown | `vmd-firmware.txt` (O-78): the kernel finds 2 and has 1 online |
| V-2c Two processors, start with the BIOS image and the kernel for several processors | Not determined | Tried once: `bsd.mp` of the verified set was copied into the disk of the inner guest (the stage does not keep the disk) and `boot /bsd.mp` appended to `boot.conf`. See difference D-6 |
| V-3a Memory of an inner guest: a stated size | Shown | `vmd-install.txt`, `vmd-info.txt`: 1 GB in `vm.conf`, `MAXMEM 1.0G` in `vmctl status`, `hw.physmem=1056964608` in the guest |
| V-3b What limits it (`datasize` of class `vmd`), a start above the limit | Shown | `vmd-memory.txt` (O-84): starts of 20 GB and 64 GB, above the `datasize` of 16384M that `login.conf` gives the class `vmd`, were accepted; `vmctl` refused 1000 GB with its own limit of 128 GB. The `datasize` was not seen to limit the memory of a guest |
| V-4a A disk in format `raw` | Shown | `vmd-install.txt`, `vmd-info.txt`: the disk of the inner guest is `raw`, 20 GB, 41943040 sectors in the guest |
| V-4b A disk in format `qcow2` | Shown | `vmd-disks.txt` (O-85) |
| V-5 Start from a recorded disk state made with `vmctl create -b`; base unchanged | Shown | `vmd-derived.txt` (O-86), with difference D-11 |
| V-6 Network of the inner guest: `local interface`, address from `vmd(8)` | Shown | `vmd-info.txt`, `vmd-firmware.txt` (O-79) |
| V-7a The inner guest reaches the service of the outer guest through the rules | Shown | `vmd-install.txt` (O-77): the sets and the response file came through them |
| V-7b Nothing else is reached: an attempt to another destination, refused and logged | Shown | `vmd-netcut.txt` (O-82) |
| V-8 Installation without manual input | Shown | `vmd-install.txt` (O-77), with difference D-3 |
| V-9a A console of the inner guest and a log that a program writes | Shown | `vmd-install.txt`, `vmd-info.txt`: `cat` of the pty into a file |
| V-9b Input to the console by a program | Shown | `vmd-install.txt`: two answers written to the pty |
| V-10a Start by a program, with status | Shown | `vmctl start`, status 0 in the stages of `vmd-install.txt`, `vmd-info.txt`, `vmd-firmware.txt` |
| V-10b Stop by a program, with status | Shown | `vmctl stop -f -w`, status 0, in `vmd-install.txt`, `vmd-info.txt`, `vmd-firmware.txt` |
| V-10c `vmctl wait` | Shown | `vmd-control.txt` (O-83) |
| V-10d What happens to a running inner guest when the outer guest shuts down | Not determined | `vmd-shutdown.txt` (O-83): the rig powered the outer guest off with an inner guest running; the guest ended; the console of the inner guest, relayed to the serial port, printed nothing more; what the inner guest did is not seen. Tried: the relay of the console through `tee` to the serial port; the first run of the stage could not open the serial port a second time (difference D-12) |
| V-11a Start of a kernel without the BIOS image | Shown | `vmd-install.txt`, `vmd-info.txt` (O-77); a start from the disk without the image is refused (`vmd-firmware.txt`, O-80) |
| V-11b Start of the installed system from its disk with the BIOS image, after the verification of the package in the guest | Shown | `vmd-firmware.txt` (O-80, O-81), `firmware.txt` |
| V-12 The inner guest builds the test port, under separate accounts, with the rule of the release; the retrieval of the build account refused | Shown | `vmd-build.txt` (O-87), with differences D-9 and D-10 |

**O-76. `vmm(4)` and `vmd(8)` in the outer guest** (E-12; `vmd-probe.txt`, run `vt032-build-vmd-probe-2`). With the option `nested`, `vmm(4)` attached in the outer guest with a mode (the record states yes or no only) and `/dev/vmm` existed; `vmd(8)` started with `rcctl start vmd` (status 0), and `vmctl status` listed no guest. *The first run* (`vt032-build-vmd-probe-1`) attached `vmm0` with the mode `unknown` and `vmd(8)` did not start. The first argument of the option lacked what the kernel of the guest checks in `cpu_check_vmm_cap` (`sys/arch/amd64/amd64/identcpu.c`): the one kind of extension needs the secondary controls with the unrestricted-guest feature in addition to the paging feature, and the other needs the next-RIP save in addition to nested paging. The option now passes them (difference D-1). Without the option, nothing changed (the command lines are equal).

**O-77. The installation of the inner guest** (E-12; `vmd-install.txt`, run `vt032-vmd-vmd-install-9`; the preparation `vmd-prepare.txt`). In the preparation, the outer guest received the verified files through the service of the rig (`bsd`, `bsd.mp`, `bsd.rd`, `base80.tgz`, `comp80.tgz`, `man80.tgz`, `BUILDINFO`, and `SHA256.sig` of the directory, `ports.tar.gz`, and the signed list and package of the firmware) and checked them with `signify -C` against the key of the release (`BUILDINFO: OK`, `Signature Verified`); `vmd -n`, `httpd -n`, and `pfctl -n` accepted the configuration; `rcctl restart vmd` ended with status 0. In the installation stage, `vmctl start -B net -b …/bsd.rd inner` started the installation kernel (a kernel for one processor), the rules of `vmd-pf.conf` were loaded, and the console was stored by a program. The installer fetched `install.conf` from the address that it proposed (`vmd(8)` itself), asked the questions of the file, and fetched the file sets over HTTP from `10.0.2.100` (the redirect of the rules), where it reported `Signature Verified` and installed `bsd`, `bsd.rd`, `base80.tgz`, `comp80.tgz`, `man80.tgz`, and `BUILDINFO` (the sets `x*` and `game*` were not selected). It ended with "CONGRATULATIONS! Your OpenBSD install has been successfully completed!", and `vmd(8)` restarted the guest (the installer reboots), which started again with the kernel that `vm.conf` names (`bsd.mp` of the verified set, `GENERIC.MP#84`) and the installed disk; the stage stopped it with `vmctl stop -f -w` (status 0). The installed system has `tty00` on at 115200, `stty com0 115200` and `set tty com0` in `boot.conf`, and `installurl` set to the service. The first install runs that failed are in difference D-7.

*What the timer of the installer needs.* A start of `bsd.rd` with a kernel gives the installer no boot file. Its timer starts only after a start from the network by the BIOS or with a response file in the ramdisk (`distrib/miniroot/dot.profile`, lines 99 to 127 of the release). A program in the outer guest therefore writes two answers to the console: `a` at "(I)nstall, (U)pgrade, (A)utoinstall or (S)hell?" and a new line at "Response file location?" to accept the address that the installer proposes (difference D-3).

**O-78. Processors of the inner guest** (E-12; `vmd-info.txt`, run `vt032-vmd-vmd-info-3`; `vmd-firmware.txt`, run `vt032-vmd-vmd-firmware-1`). `vm.conf` has `cpus 2`, and `vmctl status` lists 2 in the column VCPUS in every start. *Started by `vmd(8)` directly* with `bsd.mp` of the verified set (the kernel `GENERIC.MP#84`), the guest reported `hw.ncpufound=1`, `hw.ncpu=1`, "acpi0 at bios0: no FADT", and "cpu0 at mainbus0: (uniprocessor)". *Started from its disk with the BIOS image*, the guest reported `hw.ncpufound=2` and `hw.ncpuonline=1`, "acpi0 at bios0: ACPI 6.5", the tables `DSDT FACP APIC`, an I/O APIC, and "cpu0 at mainbus0: apid 0 (boot processor)"; the kernel that it started was the one for one processor (`GENERIC#82`), because the installer ran with one processor and installed that kernel. So the missing option `-p` of the installation does not explain the first result: a kernel that `vmd(8)` starts directly found one processor in a guest with two, and with the BIOS image the kernel found two. *A cause is not known.* The sources of the release show that `vmd(8)` builds a table of the processors (`usr.sbin/vmd/acpi.c`, line 442, `acpi_create_madt(paddr_t pa, size_t numcpu)`) and puts the RSDP in a provisional area that the BIOS rebuilds (`usr.sbin/vmd/fw_cfg.c`, lines 395 to 401); they do not show why the kernel found no table at a direct start, and that was not searched further. A guest with more than one processor seems to need the BIOS image, which is not a file of the release (consequence below). Whether the kernel for several processors then runs with two processors on is V-2c (difference D-6).

**O-79. Network of the inner guest** (E-12; `vmd-info.txt`, `vmd-firmware.txt`). The inner guest has one interface `vio0`. With `local interface`, `vmd(8)` gave it the address `100.64.1.3` with the mask of a /31 network (`0xfffffffe`) for the guest with the number 1 (`vmd-info.txt`) and `100.64.2.3` for the guest with the number 2 (`vmd-firmware.txt`, the second guest that the daemon started in that boot of the outer guest); the default route and the name server (`resolv.conf` by `resolvd`) are the other address of the pair, `100.64.1.2` and `100.64.2.2`. The installer reported "Using DNS nameservers at 100.64.1.2". No other route existed. The address is not a property of the inner guest but of the number of the guest in `vmd(8)` (`usr.sbin/vmd/priv.c`, `vm_priv_addr`).

**O-80. The BIOS image and the verification of the package** (E-12; `vmd-firmware.txt`, run `vt032-vmd-vmd-firmware-1`, `firmware.txt`). Before the package was installed, `/etc/signify/openbsd-80-fw.pub` existed in the outer guest (108 bytes), and the start of a guest from its disk was refused: "vmctl: vmm bios firmware file not found." (status 1; the guest stayed `stopped`). `fw_update -p` with a copy of the package with one changed byte (the 1001st byte of the file; `cmp` names it) and the signed list printed "Checksum test for vmm-firmware-1.16.3p12.tgz failed." and installed nothing; the directory `/etc/firmware` was as before. `fw_update -p` with the verified package printed "fw_update: add vmm" and installed the files. After that, `vmctl start` of the same disk without a kernel started the guest (the BIOS `SeaBIOS 1.16.3p12-OpenBSD-vmm`, SMBIOS 2.4, ACPI 6.5), and the installed system ran the job and ended it with status 0; `vmctl stop -f -w` ended it (status 0).

**O-81. The status of `fw_update -p`.** When the checksum test failed, `fw_update -p` ended with **status 0** (`vmd-firmware.txt`: "fw_update with the changed copy: status 0"). The refusal is in its message and in the absence of the file, not in the status. A program that uses it must read the output or look for the file.

**O-82. The rules and the refused attempts** (E-12; `vmd-netcut.txt`, run `vt032-vmd-vmd-netcut-1`). With the rules of `vmd-pf.conf` loaded in the outer guest (`block drop log all`; `pass in log on tap … to (tap) port 80`; and the redirect of `10.0.2.100` port 80 to the web server of the outer guest), the inner guest fetched the job file from `10.0.2.100` port 80 and from the address of the pair (the host side, `100.64.1.2`) port 80, status 0 for both. Its attempts with `nc -z -w 5` to `10.0.2.100` port 22, to `100.64.1.2` port 22, to `10.0.2.2` port 80, and to `10.0.2.3` port 80 ended with status 1. The log of the packet filter (`tcpdump -n -e -i pflog0`, started before the guest) holds, among its first twelve lines of `block`, the attempts to `10.0.2.100` port 22 and to `100.64.1.2` port 22 (rule 0, `block in on tap0`); the lines of the other two destinations are not among the twelve that the stage prints. The same log shows requests of the guest itself to its name server (`100.64.1.2` port 53) and to an address on the internet (port 443) that the rules blocked: these come from programs of the guest, not from the job. The counters of `pfctl -vsr` show the three rules with 17 packets blocked, 9 on the first pass rule and 38 on the second. Nothing else of the outer network was reached. Only the rules of the outer guest were used; the rule `block return out log … user _pbuild` of the release is in the inner guest and is the subject of O-87.

**O-83. Start, wait, stop, and the shutdown of the outer guest** (E-12; `vmd-control.txt`, `vmd-shutdown.txt`). `vmctl start inner` ended with status 0 and `vmctl status` listed the guest `running`. `vmctl wait inner`, started in the background of the script, was still running when the job had ended; `vmctl stop -f -w inner` ended with status 0 and printed `stopping vm inner: terminated vm 1`; `vmctl wait inner` then ended with status 0 and printed `waiting for vm inner: terminated vm 1`, and `vmctl status` listed the guest `stopped`. `vmctl stop -f -w` of a guest that is stopped ended with status 1 (`stopping vm inner: failed: Invalid argument`). `vmctl start nothere`, for a name that does not exist, ended with status 1 and the message `vmctl: could not open disk image(s)` (it reads the name as a path of a disk; the message does not say that the guest is unknown). In the stage `shutdown`, the rig powered the outer guest off by its power button while the inner guest ran; the outer guest ended with the reason `guest-shutdown`. The console of the inner guest, copied by `tee` to the serial port, showed nothing after the end line of the script. The disk of the outer guest is not kept in this stage, so nothing else can be looked at afterwards; what the inner guest did is not determined. The manual page names the 30 seconds that `vmd(8)` waits at a shutdown (O-68); they were not measured.

**O-84. The memory of a guest** (E-12; `vmd-memory.txt`, run `vt032-vmd-vmd-memory-1`). The outer guest has 4252233728 bytes of memory (`hw.physmem`). The class `vmd` of `/etc/login.conf` sets `datasize=16384M`. A guest with `-m 1G` (`vm.conf`, every other stage) showed `MAXMEM 1.0G` and, in the guest, `hw.physmem=1056964608`. A guest started with `-m 6G`, more than the memory of the outer guest and less than the limit of the class, started, and its console printed `real mem = 6425673728 (6128MB)`. Starts with `-m 20G` and `-m 64G`, above the `datasize` of the class, ended with status 0, and `vmctl status` listed `MAXMEM 20.0G` and `64.0G`; the guests ran with a resident size of a few hundred MB. `vmctl start -m 1000G` ended with status 1 and the message `vmctl: memory size too large (limit is 128G)` (`usr.sbin/vmctl/main.c`, line 407). So the observed limit is the 128 GB of `vmctl`, not the `datasize` of the class: O-68 said the maximum is the `datasize` and at most 128 GB. Why the `datasize` did not refuse the guests is not known; the account that holds the memory of a guest and its limit were not searched further. An earlier version of the stage printed `ulimit -d` through `su -m _vmd`; `su -m` keeps the class of the caller, so the value was not that of the class, and the line was removed (the run is not evidence).

**O-85. Disks in two formats** (E-12; `vmd-disks.txt`, run `vt032-vmd-vmd-disks-2`). `vmctl create -s 1G qcow2:…` made a file of 262144 bytes whose first bytes are `QFI` and `\373`; `vmctl create -s 1G raw:…` made a file of 1073741824 bytes. A guest started with three disks (the disk of the system, the `qcow2` disk, the `raw` disk) listed `sd0`, `sd1`, and `sd2`; each of the last two reported 2097152 sectors. The guest wrote one block of 14 characters to each, and read the same text back from each. After the run, the `qcow2` file had grown to 393216 bytes and the `raw` file was 1073741824 bytes. The first run of the stage printed nothing for the read-back and the first bytes, because `head -c` does not exist on OpenBSD; the stage was changed to use `dd` and repeated, and the first run is not evidence.

**O-86. A disk made with `vmctl create -b`** (E-12; `vmd-derived.txt`, run `vt032-vmd-vmd-derived-1`). A raw disk cannot be the base: `vmctl create -b` reads the base as a `qcow2` image (`usr.sbin/vmd/vioqcow2.c`, `virtio_qcow2_get_base`). The installed disk was therefore imported with `vmctl create -i` into a `qcow2` image of 3108503552 bytes, whose SHA-256 was `12699105e9cf053101158396a99a5543c844eff50b5e22f4ad9070c37ed3854a` (a figure of this run). `vmctl create -b` made a derived image of 262144 bytes. A guest started on the derived image wrote a file into its disk and stopped (`vmctl stop -f -w`, status 0); the derived image had grown to 98041856 bytes. A second guest started on the same derived image read the file back. The SHA-256 of the base after both runs was the same as before, and the stage printed `base unchanged: yes`.

**O-87. The build of the test port in an inner guest** (E-12; `vmd-xsets.txt`, `vmd-build.txt`, run `vt032-vmd-vmd-build-1`). The inner guest was started directly (one processor, 1 GB of memory) with a second disk of 6 GB, which its job partitioned, formatted, and mounted at `/usr/ports`; `/usr` of the inner guest has 2 GB and 297322 KB free, too little for the tree (difference D-10). Its job fetched `guest-ports.sh` from the outer guest, removed with `sed` the one check that `/usr/ports` does not exist (the job prints the `diff`), and ran it: `ports.tar.gz` verified (`Signature Verified`, `ports.tar.gz: OK`) and was unpacked; the tree has 741948 KB, 175403 files, and 51750 directories, all of root:wheel, none writable by others, the same figures as in the outer build host (section 6.18). The job then fetched the two sets `xbase80.tgz` and `xshare80.tgz` that the outer guest had verified with the key of the release (`xsets`), checked them again in the guest with `signify -C` and the key in `/etc/signify`, and unpacked them as the installer does (difference D-9). It then ran `guest-build.sh` in the mode `privsep`, unchanged, with the `/etc/pf.conf` of the release in the inner guest (SHA-256 `479bf4f96743322aa7aa914ca0fcaa993347da9fc7bb210c87a8cd7272a3cbaf`; the loaded rules include `block return out log proto tcp all user = 55` and `… udp …`). The three retrievals of `http://10.0.2.100/vt-032/probe.txt`: root, status 0; `_pfetch` (uid 56), status 0; `_pbuild` (uid 55), status 1, `ftp: connect: Permission denied`; the log of `pflog0` in the inner guest shows the blocked packet of the build account (`rule 3/(match) block out on vio0`). The framework fetched the distribution file as `_pfetch` (status 0, owner `_pfetch:_pfetch`), checked it (`(SHA256) all files: OK`), extracted it, built it (`VT032PROBE account: _pbuild, uid 55`; `VT032PROBE retrieval: failed with status 1: ftp: connect: Permission denied`: the build account's attempt to retrieve a file, made by the build itself, is refused in the inner guest as in the outer guest), tested it (`VT032PROBE test: passed`), faked, packaged it (`vt032probe-1.0.tgz`, 2437 bytes, owner `_pbuild`), installed it from the local directory, ran it (`vt032probe 1.0: test program of VT-032`, status 0), removed it (`after the removal: … No such file …; pkg_info: none`), and the checks of the port ended with status 0. `guest-build end 0`. The lines `doas: Operation not permitted … (ignored)`, `unsigned package`, and `Can't find /usr/ports/packages/amd64/all/vt032probe-1.0.tgz` are in the evidence of the outer build host too (`build-privsep.txt`). The build ran inside the limits stated before it (a stage of 5400 s and a wait of 4500 s; the job ended; no figure of time is a property of `vmd(8)`).

*The statement on `vmd(8)` from observations* (a proposal; O-68 stays). For each need of O-68, whether an observation agrees:

| Need | O-68 (sources) | Observation | Agrees |
|---|---|---|---|
| A host that can run guests | Not determined: a property of the physical host | `vmm(4)` attached with a mode in the outer guest that had the extension passed on, and `vmd(8)` ran guests (O-76); a physical host was not tried | Not determined, as before |
| Processors of a guest | 1 by default, at most 64; Met | `cpus 2` is listed as 2 in `vmctl status`; a kernel that `vmd(8)` starts directly found 1, and with the BIOS image the kernel found 2 (O-78); the third start is Not determined | **Does not agree for a kernel started directly**; agrees that the number is accepted |
| Memory of a guest | 512 MB by default; the maximum is the `datasize` of the class, at most 128 GB | 1 GB, 6 GB, 20 GB, and 64 GB started; 1000 GB refused with the limit of 128 GB (O-84) | **Does not agree** for the `datasize`; agrees for the 128 GB |
| Disks and their formats | At most 4; `raw` and `qcow2` | `raw` and `qcow2` disks were used, three in one guest (O-85); the maximum of four and the refusal of compressed clusters were not tried | Agrees for what was tried |
| Start from a recorded disk state | `vmctl create -b`; base not changed | Base unchanged by checksum; the base must be a `qcow2` image, so a raw disk is imported first (O-86) | Agrees, with the import |
| Network of a guest | `tap(4)`, `local interface`, DHCP | The address and the route came from `vmd(8)` (O-79) | Agrees |
| How the network is cut off | By the rules of the host | The rules let the guest reach the service and nothing else; the other attempts were refused and logged (O-82) | Agrees; now shown |
| Installation without manual input | `boot device net`, `auto_install`, `install.conf` over HTTP; from the sources | The installer is not started by its timer when a kernel is started directly; a program answered two questions, and the installer then took `install.conf` from the address of `vmd(8)` (O-77) | **Partly**: the installation works; the timer does not start |
| Console and its log | Console met; log not met by `vmd` | The console is a `pty`; a program stored it in a file and wrote to it (O-77, O-83) | Agrees |
| Start and stop by a program | `vmctl start`, `stop -f -w`, `wait`; at the shutdown of the host `vmd` stops the guests | Start, wait, and stop ended with status 0 (O-83); the shutdown of the outer guest is Not determined | Agrees; the shutdown is not shown |
| Display | Not met; not a need of a build host | Not examined | Not examined |
| Firmware | The BIOS image is a separate file of `fw_update(8)`; a kernel can be booted directly | A start from a disk without the image is refused; the package verified in the guest with `fw_update -p`, a changed copy was refused (O-80); the multiprocessor result of O-78 | Agrees; and the image is needed for more than one processor in a guest |
| Build of the test port | Not determined from the sources | The build, test, package, install, run, and removal of the test port ran in an inner guest under separate accounts with the rule of the release; the account that builds was refused (O-87) | Shown for the test port; build times are not a result |

**What a physical OpenBSD host still has to measure**, as O-68 listed, with what changed: (1) build times: not measured in this addition. (2) The rules of the host against the attempts of O-62, O-65, and O-66 from inside a build guest: the attempts of O-82 and O-87 were made in a guest of QEMU only. (3) The start from a base image: done in O-86. (4) The installation: done in O-77, with the program that answers. (5) The console: done. (6) Several guests at once: not tried (the stages ran one inner guest at a time). New: the third start of V-2 (the BIOS image and the multiprocessor kernel together; a guest inside a guest could not show it, difference D-6) and what a running inner guest does when the host shuts down (V-10d).

**Differences from the Handoff** (with the reason).

- **D-1** The first argument of `nested` was not enough for `vmm(4)` (O-76). The corrected argument is in `30-guest.sh`; the first run is kept in the work area.
- **D-2** The evidence is one file for each stage (`vmd-<stage>.txt`) and not for each row; the table above names the file of each part.
- **D-3** The installer is not started by its own timer (O-77). A program answers two questions on the console. The review of 2026-12-13 accepted this for V-8. Starting `bsd.rd` from the network by the BIOS or with a changed `bsd.rd` would be other ways; neither was tried.
- **D-4** The installer also fetches `BUILDINFO`, a file of the signed list; the preparation now offers and verifies it (the first installation attempt that reached the sets stopped with a 404 for it).
- **D-5** The installation ran with one processor (`vmctl start` without `-p`). The consequence is the kernel for one processor on the installed disk (`GENERIC#82`, seen in the start with the BIOS image). It is not the cause of V-2a (O-78).
- **D-6** *The third start of V-2.* In a run of the stage `firmware` (run `…-firmwarecut-2`), the verified `bsd.mp` was copied into the disk of the inner guest and `boot /bsd.mp` was appended to `boot.conf`, with the BIOS image and two processors; the run was cut off by the end of a session. In the repeated run (`…-firmwarehung-3`) the outer guest printed nothing more after the start of the inner guest, and the wait of the stage (900 s, by the console log) did not end it; the wait did not end, as it should have. The run was stopped by its own task and its processes ended; the recorded disk state was found unchanged by checksum (it was a stage on a snapshot). The cause is not known. A guest inside a guest is the likely place, which this rig cannot separate from a defect of the configuration. The step is removed from the procedure; the record keeps the attempt, and the row is "Not determined". It is not repeated (review 2.3, item 3, and section 3, item 5), and it goes to the list of what a physical host has to show.
- **D-7** Several runs gave no result and are not evidence: a wait of 3000 s with the console in the mode of a terminal (the settings of a pty are lost when the last program closes it; the relay now holds it open from `stty` to the end of `cat`), a cut-off of a run by the end of a session (the recorded state was put back from the copy), a delivery of a file that did not end within 120 s during a pause of the guard (repeated once, as the rig allows), and the installation that stopped at `BUILDINFO` (D-4).
- **D-8** The status of `fw_update -p` (O-81).
- **D-9** *The sets `x*` for the build.* The installation of the inner guest did not select the sets `x*` (V-8 as run). The framework of the ports refuses to build without `/usr/X11R6/man/mandoc.db` (set `xbase`, `bsd.port.mk`, line 135) and without the link `/usr/local/lib/X11/app-defaults` (set `xshare`, line 2778). The stage `xsets` fetches the two sets into the outer guest and verifies them there; the job of V-12 fetches them again, verifies them with the key in the guest, and unpacks them with `tar xzphf … -C /`, which is what the installer does for a set. The first run of the build stopped at the first check, the second at the second; both were defects of my procedure, not results of the build, and the evidence of the build is the run that went through. A run between them was cut off by the end of a session of mine and was repeated.
- **D-10** *The ports tree on a second disk.* The `/usr` of the inner guest is 2 GB and has 297322 KB free; the tree is 741948 KB. The inner guest gets a second disk of 6 GB (raw, made by the outer guest) mounted at `/usr/ports`, and `guest-ports.sh` runs with its one check "`/usr/ports` exists already" replaced by `if false` through `sed`; the `diff` is in the evidence. Everything else of `guest-ports.sh` and `guest-build.sh` is unchanged. The outer build host has a larger `/usr` from its installation.
- **D-11** *The base of a derived image is a `qcow2` image* (O-86): a raw disk cannot be the base of `vmctl create -b`, so the installed disk was imported first.
- **D-12** *The relay of the console during the shutdown.* The first run of the stage `shutdown` could not open the serial port a second time (`cannot create /dev/cua00: Device busy`: the script holds it as its output) and printed no console of the inner guest; it is not evidence. The repeated stage lets `tee` write to the output of the script.
- **D-13** *The limits of the stages* are stated in `98-vmd.py` (`LIMITS`) and in the guest script, and the limit of V-12 was stated in the review request before its run. No stage passed its limit. The runs that did not give a result are named in D-7, D-9, and D-12.

**Limits of this addition.** The inner guest ran inside a guest of QEMU that has the extension of the host passed on; a result about speed or about the stability of a long run is not a result about a physical host, and a hang of the outer guest in a start with the BIOS image and several processors (D-6) is a case that this rig cannot separate. No time of this addition is a time of a build host. The durations in the evidence files are figures of the guest under the rig, as their headings say, and they carry no statement about `vmd(8)`. Not tried: more than one inner guest at a time, another operating system in the inner guest, a build longer than the test port (the build of the test port is the whole of V-12), the maximum of four disks, compressed clusters of `qcow2`, and a start with the BIOS image and the multiprocessor kernel together. The host was not changed (no module parameter, setting, or package), and no inner guest had a way to the outer network or to the firmware server.

**Proposed consequences** (proposals for the architecture role; this record changes no document). *KOS-OPS-01, section 4.2 (the build host as a guest of `vmd(8)`), and ADR-0019, section 8, item 2:* (1) a guest of `vmd(8)` that builds a package of the project was observed to work under the rules of the build host (O-87), in a guest of QEMU; the question whether it is adequate on a physical host stays open until build times and the points above are measured there. (2) A guest with more than one processor seems to need the BIOS image of `vmd(8)`, which comes with `fw_update(8)` from the firmware server and is not a file of the release; the plan must say where the package comes from and who verifies it (O-78, O-80). (3) The memory of a guest is not limited by the `datasize` of the class in these runs; the plan must not rely on it (O-84). (4) A guest installed without manual input needs a program that answers the console, or a start from the network by the BIOS, which needs the BIOS image (O-77). (5) A program that installs the firmware with `fw_update -p` must not rely on its status (O-81). (6) A raw disk is not a base for a derived image; a recorded state is a `qcow2` image (O-86). (7) The rules of the packet filter of the outer host are the cut-off of the build guest, and they must be tested from inside the guest, as O-82 does.

## 7. Differences

Differences from Handoff H-001-01, with the reason.

1. **Who carried it out, and the review.** The architecture role carried out the work instead of the developer role, on the instruction of the project owner. The same role wrote the Handoff. Before the first commit, a reviewer that had the files and not the conclusions of the author reviewed the record, the procedure files, and the evidence. Its findings led to the changes that the final series contains: the processor model, the verification of the medium before use, the staging directory of the retrieval, the procedure for the reach of the guest, and checks that fail.
2. **More installation runs.** The Handoff asks for three runs. Ten were made in three series (section 6.1).
3. **Processor model.** The Handoff names no processor model. The first two series used the model of the host. The final guest definition uses `qemu64`, so that the guest does not depend on the model and the features of the host processor and does not show them, and so that a guest gets no virtualization extension. The guest still reports the frequency of the host processor (item 6).
4. **Check of the verification** (`21-verify-check.sh`), **reach of the guest** (`65-reach.py`), and **check before a commit** (`90-check.sh`). Added. The first shows that the verification can fail. The second lets the isolation of RFC 001, section 7, rest on an observation.
5. **Comparison of audio devices** (`55-audio.py`, O-24). The Handoff asks only whether the named driver attached. The comparison was added because the named device gives no audio device, and the later Handoff needs to know which device does. For it, `30-guest.sh` takes the audio device from the variable `KULEA_RIG_AUDIO` when it is set. Only `55-audio.py` sets it.
6. **What the evidence does not show of the host.** The record publishes the operating system, the kernel, the versions of the tools, and the vendor of the virtualization extension. It does not publish the model, the frequency, and the features of the processor. In the stored serial output of the first two series, every line that describes a processor is replaced with a note, and in all series the frequency is (`70-evidence.py`). The project owner decided on 2026-12-09 that the model of the host is not published.
7. **Welcome message removed.** The welcome message of OpenBSD in the mailboxes is replaced with a note in the stored serial output. It is a file of the release.
8. **File `SHA256`.** The Handoff names the files `SHA256` and `SHA256.sig`. Only the signed lists were retrieved. They contain the checksums, and the unsigned list is not used.
9. **Command line.** The Handoff asks for the complete command line in the record. The record refers to `30-guest.sh` and to the command line that the file printed for a run (section 3).
10. **State of the first start read in the installation run.** `40-install.py` signs in after the first start and reads the kernel message buffer, the system log, and the mailboxes, because the buffer of the first start exists only then.
11. **Directory `served/`** in the work area, besides the four directories that the Handoff names.

Differences from Handoff H-001-04, part 1, with the reason.

12. **Display size.** The size of 1366 by 768 pixels is reached in the guest, but not on the display of QEMU (O-31). Until the decision, the guest of the session used 1440 by 900 pixels, the nearest larger mode of the firmware (WP-2, item 4), set by one line of `/etc/boot.conf`. The architecture role decided on 1360 by 768 pixels, set in `30-guest.sh` by the video memory of the device (`-device VGA,vgamem_mb=4`), and the guest was installed again as `vt032-g` (C-12). The runs before the decision stay listed (section 6.5).
13. **Installation with the size.** WP-2, item 3, asks for an installation after the size is in `30-guest.sh`. The guest definition was not changed in its size, so the installation of `vt032-s` with the extended `30-guest.sh` shows that the unattended installation still completes, and `65-reach.py` gave the result of step 1 (`reach-step2.txt`).
14. **Second guest for the text console.** The runs of WP-4 and WP-6 that sign in as root on the text console use `vt032-c`, the installed state of `vt032-s` before its packages. The session guest shows the login window of `xenodm` instead of the text console. The transfer of files is also shown in the graphical runs (O-39).
15. **Pointer events twice.** WP-6, item 4, asks to send pointer events once. They were sent once in each of the two runs of `81-observe.py`, with mode 16 and with mode 18 (O-31, O-36).
16. **Language in the guest.** Python 3 with `py3-atspi` for the test program, as the architecture role decided (section 3).
17. **Extracts instead of runs.** The package rounds, the documentation run, and the setup run are stored as extracts, because their serial output holds files of packages and of the release (section 5).
18. **Typed lines of step 1.** `40-install.py` was run as it is and still types its commands in full. `65-reach.py` was run as it was on `vt032-s` and in the first run on `vt032-g`; then it was changed to design rule 1 (item 26).
19. **Changes to procedure files of step 1.** In `rig.py`: the delivery of programs, the waiting for a line of the serial port by a pattern, the offer of a short file, and the variable `KULEA_EVIDENCE_STEP` for the name of an evidence file. In `serve.py`: a request for a directory is answered with its file `index.html`. In `30-guest.sh`: the display variable and the option `transfer` (section 3). The programs of step 1 work as before. Their evidence was not written again.
20. **Order of the work packages.** WP-6, item 1 and item 2, were built with WP-3 to WP-5, because the graphical runs need the signals and the delivery of programs.

Differences that come from the review of part 1, with the reason.

21. **More changes to procedure files of step 1.** `serve.py` resolves the path again after it adds `index.html`, so that a link named `index.html` cannot point outside the served directory. `30-guest.sh` has the display device of the decision and the additions for part 2 (section 3). `40-install.py` takes the disk size from a variable and can create a second disk. `90-check.sh` also fails when a committed file holds a clock rate, a number followed by `MHz` or `GHz`. The programs of step 1 work as before, and their evidence was not written again.
22. **Other changes of the review.** `transfer.py` turns every error of the reader into a rejection and limits the members of an archive to 32 MiB together. `22-packages.sh` turns off the expansion of file names (`set -f`) where it handles names from the guest. `guest-setup.sh` quotes only the relevant lines of `rcctl(8)` and no longer makes S-1. `atspi.sh` has the watchdog of O-38. `76-copy.py` makes the copies of a guest with one command.
23. **Evidence of the runs before the decision.** Its files were renamed (section 5.1), and the new runs write the former names. The two captures of mode 18 were removed.
24. **The check of signatures.** The review asked for direct evidence that `pkg_add` checks signatures (O-42). Runs 1 and 2 used earlier forms of `83-tamper.py` and `session/job-tamper.sh`, whose evidence files they wrote: run 1 changed `mousepad` and lacked the check that the package was removed, run 2 had no plan of steps and no check for `partial-NAME`. The current form repeats run 2 with `83-tamper.py vt032-g body`.
25. **Observations for part 2 in the observation run.** `session/observe.sh` also prints the processor line of the guest and searches the logs for illegal instructions (WP-10, item 1). `81-observe.py` keeps only the first line of `cpu0` in the evidence, without its frequency.
26. **`65-reach.py` follows design rule 1.** After its first run on `vt032-g` failed by a repeated key (O-41), the probes reach the guest as one program, `reach-probes.sh`, which the procedure writes into the directory of the run. The probes, their titles, and the judgment are the same. A repetition takes the next run name. It writes `reach-step2.txt` (section 5.1); the evidence of step 1 was not written again.
27. **Waits in a time without pauses.** `rig.py` and `desk.py` (section 5.1, item 5), after the failure of O-44, on the decision of the architecture role. `pause-helper.py` replaces the helper inside `78-typing.py` and is used by `88-start-pause.py`.
28. **A change of the guard of VT-027.** `validation/vt-027/guard.py` was changed in two points, after O-44, on the decision of the architecture role, and both make it stricter: it reads the temperature every second instead of every 5 seconds, and while it waits for its resume limit it stops the process group again at every reading (O-45). No limit, variable, or argument of the guard was changed or added. It is the only change of a file of `validation/vt-027/`; `98-evidence.sh` still changes no committed file. The runs of part 1 used the guard before the change, and the runs of part 2 use the changed guard.

Differences from Handoff H-001-04, part 2, with the reason.

29. **Removal of power: a control and a third way.** WP-8 asks for two ways. A start without a removal shows which messages come from the recorded state. `kill-writethrough` was added after the result of `kill`, to test whether the cache of the image explains it, and `kill-raw` on the decision of the review (section 12.3) (O-46).
30. **What the start reported, from the display.** WP-8 asks to record the check of the filesystems. It is on the display, so it is recorded from frames that a person looked at and transcribed, not from the serial port (O-46). The state of the file after `kill` was not read, because the start stopped before a sign-in and a repair would change what is examined.
31. **Changes of the copy in the power test.** A line in `/etc/rc.local` and the file `/var/power-test`, on the overlay image of each run only.
32. **A change of `rig.py`.** `_read_message` waits for its whole time again (O-46).
33. **Audio: a second run of two devices, and the definition.** WP-9 asks for one tone. After the playback with `AC97` and `ES1370` did not end, `guest-tone.sh` got a limit of 30 seconds and the interrupt counts, and those two devices ran once more. A run with the guest definition after the selection shows the selected device in place (O-47).
34. **A program for the reports of the variants.** WP-10 asks for an observation of each variant. `92-variants.py` and `guest-variant.sh` start an installed variant with `snapshot` and report it, because the installation run reads only the first start (O-49, O-50).
35. **Unknown devices: two cases not presented.** QEMU 11.1.4 has no wireless adapter, and the network adapters of `fxp(4)` load firmware from the base system (O-51).
36. **Evidence of W-1 in its own file.** `75-display.py` got the option `--out`, so that `display-variants.txt` of WP-2 stays.
37. **The second pass of the review (section 12.4), changes of procedure files.** `30-guest.sh`: the option `raw` (`format=raw`) for the series `kill-raw`; `KULEA_RIG_EXTRA` accepts only pairs of `-device` and one word of the characters `A-Z a-z 0-9 _ . , = -` and ends with an error otherwise, tried on the host with a QEMU replaced by a script that prints its arguments (no guest started); the comment of `writethrough` no longer claims an effect that the runs did not show. `86-power.py`: the way `kill-raw`. `93-images.py`: new. `guest-variant.sh`: the directory of the relinking. `desk.py`, `81-observe.py`, `82-atspi.py`: the option `--gop MODE` for the trial of `virtio-vga`. `session/job.sh`: the lines of the message buffer about the virtio graphics device are printed as well; the job does nothing else differently. `70-evidence.py`: a capture in a directory of the run (`frames/013.png`).
38. **Two further starts for the cause of the failed relinking.** The review allowed one start of the minimum variant. The first reported only the number of files, and the start was made again with their names; a start of `vt032-two` gave the complete directory for the comparison, in place of the further installation that the review allowed (O-49).

Differences from Handoff H-001-05, part 1, with the reason.

39. **The configuration is made in each run.** The recorded disk state holds the ports tree only (WP-1, item 4). Each build run makes the settings of O-57 from the delivered program, so that every mode, the run without privilege separation included, starts from the same state and lists its own changes.
40. **The user that starts the targets is the test user `tester`** of the response file. The Handoff names the fetch and the build account; `bsd.port.mk(5)` lets a regular user run the framework and change to them with `doas`.
41. **`SITE_OPENBSD` empty and `PROGRESS_METER=No`.** Two settings that the Handoff does not name: the first after the first run of the missing file tried mirrors on the internet (design rule 1, O-60), the second so that the output on the serial port has no progress displays.
42. **A second library check.** `lib-depends-check`, the check of the package, was run beside `port-lib-depends-check`, because the first gave status 0 with a reported defect (O-61).
43. **WP-4, item 4, ended in question 01.** No stricter configuration of the packet filter was tried; that needs the answer (prohibited shortcut 4).
44. **Repeated runs.** The privilege separation ran three times and each control twice, because the procedure files changed (O-63). All runs are reported.

Differences that come from the review of part 1 (H-001-05), with the reason.

45. **A rule set of the task** (`pf-strict.conf`, O-66), on the decision of the architecture role in the review, section 3.3; design rule 5 stays for every other run. Its pass rules carry `log` as well, so that the log shows which rule passed the fetch account.
46. **A procedure error in WP-6, corrected.** `defects` kept the package file between two ports, so that `lib-depends-check` of a variant checked the package of the port before it (O-67). `guest-build.sh` uses `make clean=all`; O-61 and C-36 are corrected, and the earlier runs stay listed (O-63).
47. **Two runs that the rig ended** at a delivery damaged by a pause of the guard (O-63). Each was repeated once.
48. **WP-9 and WP-10, items 1 to 3, before part 2.** The Handoff allows it. The search is a procedure file, `97-schedulers.sh`; the documentation was retrieved on the host with `curl` and the client identification `doc-reader/1.0`, and the pages stay in the work area (`scheduler-docs.txt` lists them).

Differences from Handoff H-001-05, part 2, and from its review, with the reason.

49. **The place of the build directory.** WP-8 names no place. The directory needs a file system that permits devices (O-72). In the standard variant only `/` does, with 825,438 KB free, less than the 2,003,444 KB that the directory occupied. The run mounted `/usr/obj` again with `dev,wxallowed` (`nosuid` stayed), for the run only, on the snapshot of the run.
50. **The attempts inside the build were prepared and not run.** The review of part 1, section 5.1, adds them to WP-8. `96-build.py` places them as a target `post-build` in a variant of the port (`port-attempts.tar`), which `dpb` would have built. `dpb` stopped before (O-72).
51. **The trial of Nomad**, on the decision of the architecture role (review of part 1, section 7): the mode `nomad` of `guest-build.sh` and `96-build.py`, and the files of `nomad/`. Changes of the guest, on the snapshot of the run: `/etc/installurl` names the service of the rig; the package `nomad` with the group and account `_nomad`, `/etc/rc.d/nomad`, and `/etc/nomad/nomad.hcl`; `/var/nomad` with two directories; `/tmp/rig-nomad` with the files and the logs. The configuration sets `disable_update_check = true`, which is not the default: "`disable_update_check (bool: false)` - Specifies if Nomad should not check for updates and security bulletins" (`nomad-config`). The guest has no route to the internet in any case. The client uses the ports 4656 to 4658, because the two agents share one address.
52. **More pages of the documentation of Nomad.** Ten pages, retrieved on 2026-12-11 at 11:52 and 11:53 UTC for the files of the trial, in the same way; they are added to `scheduler-docs.txt`.
53. **The second attempts, on the decision of the architecture role** (review of part 1, section 9.2). Nomad: the block `advertise` in `server.hcl` and `client.hcl` is the only change of the configuration (O-73); `guest-build.sh` calls `ps` once for each process and reads `exit_code` from the JSON. The evidence of the first attempt is kept as `build-nomad-attempt-1.txt`. The second attempt has a defect in its evidence that was not corrected, because the procedure file of the run stays as it was run: the labels "server" and "client" of the lists of processes and sockets are wrong (O-73).
54. **`dpb`: the second run, on the decision of the architecture role** (review of part 1, section 10). The mode `dpb2` of `guest-build.sh` and `96-build.py`, with the step `diag`. A guest change that the Handoff does not name and that the review allows as a means of the test: `chmod 755 /usr/obj` for this run only (the run starts from the recorded state; owner and group stay 21:21). It is not a proposal (C-38). The attempts of the review, section 3.2, in the build failed in the first run by a defect of my block (O-75); difference 55.

55. **The repair run of the attempts** (review of part 1, section 11.2): in the block `ATTEMPTS` of `96-build.py`, each attempt records its own status (`&& st=0 || st=$?`) and the recipe ends with `exit 0`. Nothing else changed. The evidence of the first run is `build-dpb2-run-1.txt`. It is the last run of the Handoff.

## 8. Limits

1. **Audio.** The guest as defined has no audio device. Which audio device the rig uses is not decided. Only the codec `hda-duplex` and a back end without sound were tried with the High Definition Audio device. Why `azalia(4)` finds no codec is not established. No sound was played or recorded with any device.
2. **Graphical session.** No X server was started. The X server driver, the graphical session, the accessibility interface, and pointer events (`input-send-event`) are not examined. The pointing device attached, and no event was sent to it.
3. **Display size.** The frame buffer is 2048 by 2048 pixels. The guest definition sets no size. The display of 1366 by 768 pixels that the task requires is not examined.
4. **Other mechanisms.** The removal of power at a chosen step, the hard reset, and the transfer of files into and out of a guest with a second disk are not examined. Text leaves the guest through the serial port only.
5. **Detection by an unchanged display.** (Step 2: a pause of the process group is no longer counted, O-44.) The rig does not read the display. It types when the display has not changed for 12 seconds. The prompt of the installer appeared 14 to 25 seconds after the start, so a pause of the start of more than 12 seconds before the prompt would make the rig type too early. Such a run is expected to fail later, at the waiting time for the restart or for the last line of the guest. This case did not occur and was not tried. The method does not hold for a display that changes while the system waits, such as a clock in a graphical session.
6. **One host.** One host, one QEMU version, one firmware image, one guest at a time. The load of the host was not measured, and the durations vary (39 to 83 seconds for the installation). KVM was used on a processor of one vendor. No OpenBSD host was examined.
7. **Number of runs.** Ten complete installations in ten attempts with a complete response file. This shows no failure rate.
8. **Verification of the sets.** The installer reports no verification of the sets of the official image (O-9). The protection in this rig is the verification of the whole image before each installation. That the image holds no signature file rests on the message of the installer. The content of the image was not inspected.
9. **Comparison of the installed systems.** The comparison of O-10 covers the names of the files below `/usr` on three systems. It does not cover the content of the files or the other filesystems.
10. **Patches and firmware.** The guests are OpenBSD 8.0 as released. No patch and no firmware file was installed, because the guest reaches no mirror. Why `fw_update` tried to retrieve a file only with the processor model of the host was not examined.
11. **Isolation.** O-18 covers the destinations of its table, from an installed system. It does not cover other ports of the host, other protocols, or the installer environment. No control run with an unrestricted network was made, because such a run would give a guest a route to the internet. That a connection to 10.0.2.2 or to `fec0::2` would arrive at the loopback address of the host without the restriction rests on the documentation of QEMU. The address 10.0.2.2 answers echo requests. Whether QEMU answers them itself was not examined.
12. **Secure Boot.** The firmware image without Secure Boot support was used. The state of Secure Boot was not read from the firmware.
13. **Key.** The three copies of the key were obtained on three paths, all of them from OpenBSD over the network. No copy from a medium outside the network was compared.
14. **Final procedure files.** Steps 1 to 9 were run with the procedure files as committed. Steps 6 and 7 were corrected after earlier runs (section 6.1), and the stored results are those of the committed files. In step 2, the committed file retrieved the two signed lists and one file through its staging directory. It verified the other sixteen files in place, because an earlier form of the file had retrieved them.

Limits of step 2, part 1. Limits 2, 3, and 5 of step 1, and the transfer with a second disk of limit 4, are taken up by O-28 to O-41. The removal of power and the hard reset of limit 4 belong to part 2. What remains is stated here.

15. **Display.** 1366 by 768 pixels is not reached on the display of QEMU with the device `VGA` (O-31). The size of 1360 by 768 rests on the video memory of the device and on the modes that this firmware build offers: the boot loader takes the largest mode that fits. Other display devices of QEMU, for example `virtio-vga`, for which OpenBSD has a driver of its own, were not tried in part 1.
16. **One application, one action.** AT-SPI was shown with one program of the desktop, `mousepad`, two interfaces (`EditableText`, `Action`), and one menu item. Other toolkits, dialogs, and the events of the interface were not examined. `org.a11y.Status` reports `IsEnabled` as `false`, and the tree was complete nevertheless. Why, and whether other programs need the property, was not examined.
17. **Number of runs.** Five runs of the AT-SPI test at 1360 by 768 and five at 1440 by 900 show no failure rate. The time of the failing test is bounded by its search limit of 60 seconds, by its own limit of 300 seconds when the interpreter gets control, by the watchdog of `atspi.sh` after 330 seconds, and by `job.sh` after 900 seconds (O-38). A hanging call was not provoked, and the watchdog did not act in the guest.
18. **Signals.** The signals report processes and files of the guest. A process `xfce4-session` shows a sign-in, not that the desktop is drawn. The login window of `xenodm` is still found by an unchanged display (10 seconds). The rig notes the time when it finds a signal. During the sign-in it does not look for about 9 seconds, so a signal can be noted later than the guest wrote it.
19. **The agent runs as root** and starts what root's job file says, after the host has compared its checksum. A test user who controls the session could write the files of `~tester/.rig` that the job reads. The test account is not treated as hostile.
20. **Packages.** `pkg_add -v` printed no line about signatures when its output was not on a terminal (O-27). The refusal of a changed file was shown with one package, two kinds of change, and one byte each (O-42). Why a connection was refused in round 5 was not examined. The package set is that of `xfce`, `mousepad`, and `py3-atspi`. `xfce-extras` was not installed.
21. **Transfer.** The second disk holds one archive from its first byte, 64 MiB in all. A result larger than 16 MiB, members larger than 32 MiB together, more than 32 files, or a name outside lower-case letters, digits, `.`, `_`, and `-` is rejected. The reader turns every error that it meets into a rejection; this was tried on the host with 4,000 damaged archives, of which none ended the reader in another way.
22. **Typing and pauses.** Ten trials with a stop of 15 seconds each, on the text console. Only the extra character of a held key was seen. A stop during a sign-in was not tried. A repeated key in a password makes the sign-in fail, which a missing signal shows. A repeated key in the retrieval line gives no checksum or a wrong one, and the rig stops. The detection of a pause was tried with three stops of 30 seconds during the start, on the text console. A stop without `SIGCONT` that is shorter than 5 seconds is not detected; the guard always sends `SIGCONT`. A display that changes after a pause for reasons of its own still ends a wait only after the full interval.
23. **Final procedure files.** The runs of section 6.5 used the procedure files as committed, with these changes after the runs:
    - `desk.py` records the signal line that the guest sent instead of the pattern that the rig looked for. The stored logs of the graphical runs show `job-end [0-9]+`.
    - `81-observe.py` and `78-typing.py` can write their evidence from a stored run. The evidence of `vt032-s-observe-1` and of `vt032-c-typing-1` was written that way. `78-typing.py` now names an extra character that repeats the key before it.
    - Comments in `rig.py` and `80-session.py`.
    - The three runs of `88-start-pause.py` used a helper inside the procedure that sent `SIGCONT` after 30 seconds without regard to the guard (O-44). Both procedures now start `pause-helper.py`; `78-typing.py` was not run again.
    - The runs of `vt032-s` were made before the changes of the review: without the watchdog of `atspi.sh`, without the processor line of `session/observe.sh`, and with S-1 in `guest-setup.sh`. The runs of `vt032-g` used the files with these changes.
24. **Removal of power.** One chosen step, one file, one filesystem (`/var`). The configuration of the virtual disk is established for this step only, with three repetitions on a raw image (O-46). A raw copy costs the full size of the written disk on the host, not the size of an overlay. That a guest on a raw image survives every removal of power as a storage device does is not shown; the result of the rig is a result of QEMU and the image, not of a storage device.
25. **Audio.** One tone, one frequency, through `sndiod(8)` as root on the text console. Recording was not shown (O-47). The playback in the graphical session and why `AC97` and `ES1370` do not play were not examined.
26. **Variants.** One installation of each variant. The minimum resources are one choice, not the minimums of the release (O-49). The size of `/usr` at which the relinking succeeds was not measured; it lies between 1.6G and 3.9G. The second disk was not used by the installed system.
27. **Unknown devices.** Two of four cases were presented, each with one device model (O-51). The response of the installer and of the product to them was not examined.
28. **Other display devices and AT-SPI.** One trial each, without a change of the guest definition (O-52); `virtio-vga` at 1366 by 768 with one observation run and one AT-SPI run. One stopped application, three calls (O-53).

Limits of step 3, part 1.

29. **One small port.** One C file, no dependency, no configure script, no patch. The durations, each below one second, say nothing about the build time of a real port. Build times belong to part 2 and to a physical host.
30. **Targets not tried.** `makesum`, `update-plist`, `update-patches`, the build of dependencies from ports, and `FETCH_PACKAGES` were not run. `bsd.port.mk(5)` states that some of them need a world-readable work directory.
31. **The network.** The rule set of the release and one rule set of the task (O-66). Name lookups could not be tried: the guest has no name server. IPv6 was tried to the router of QEMU and the all-nodes address only (O-65). Other set-user-ID programs of the base system, and other local services than `smtpd`, were not examined.
32. **Passwords of `doas`.** The rules have no password, because no person types in the guest. A build host with a person at it may use other rules.

33. **The rule set of the task is not that of a build host.** It blocks also address assignment, the name service, and time; the guest kept the addresses that it had before the rules were loaded. What a real build host must pass is not tested (C-33).
34. **The documentation of the job schedulers** is the current documentation of each project, except for Buildbot 4.3.0; for GitLab Runner 14.2.0 it is several major versions newer than the package. The packing lists were read from the ports, not from a guest. Criterion 3 depends on the configuration of the project and is not determined for any candidate.
35. **The statement on `vmd(8)`** rests on sources and manual pages alone (O-68).

Limits of step 3, part 2.

36. **The bulk build tool.** Two attempts in three runs (O-72, O-75). The first run of the second attempt stopped in a target of my own by a defect of the procedure; the repeated run made the package (O-75). They do not show a port with declared dependencies (the test port declares none), and the durations are those of one small port (9.18 seconds of `dpb`). Both were made with `/usr/obj` changed to 0755 for the run, and the attempts inside the build ran on a `nosuid` file system, so their results are those of that mount.
37. **The trial of Nomad.** No task ran (O-73). Beyond what the review excluded (isolation, stages, more than one host), it does not show the connection of the client to the server, the account of a task, the report of a failing target, or the reading of results by a program. The cause of the failing memory fingerprint of the client was not searched, and that the client does not start is observed in one guest only. The lists of processes of the second attempt carry wrong labels (difference 53).
38. **The host operating system of the rig.** One host operating system was used, and no other was examined (the statement at the end of this record).

## 9. Proposed consequences

The architecture role decides on each proposal.

| No. | Statement | Observation | Proposal |
|---|---|---|---|
| C-1 | KOS-OPS-03, section 3.1, row Audio: a High Definition Audio device with `azalia(4)` | O-20, O-24: the driver attaches and finds no codec. The guest has no audio device. | Mark the row as not confirmed. Select the audio device in H-001-04, after sound was played and recorded in a guest. Devices that gave an `audio(4)` device: `AC97` with `auich(4)`, `ES1370` with `eap(4)`, `usb-audio` with `uaudio(4)`. |
| C-2 | KOS-OPS-03, section 3.1, rows Storage, Installation media, Network, Entropy, Display (`efifb(4)`), Keyboard and pointing device | O-20: each named kernel driver attached. | Record the attachment as confirmed for QEMU 11.1.4 with the firmware of section 3. The X server driver `wsfb`, and the function of the entropy device and of the pointing device, stay open. |
| C-3 | KOS-OPS-03, section 3.1: "The exact configuration is fixed by VT-032" | Section 3 and `30-guest.sh` | Refer to this record for the configuration of step 1. Processor count, memory size, disk size, and processor model stay provisional. The table of KOS-OPS-03 has no entry for the processor model. Add one, and fix the model in H-001-04, when the needs of the packages are known. |
| C-4 | KOS-OPS-02, section 2.4, table: key events with `send-key`, capture with `screendump`, the option that writes to temporary files | O-3, O-14, O-15, O-16 | Record the three mechanisms as confirmed on a Linux host with KVM. Pointer events, removal of power, and the transfer by a second disk stay open. |
| C-5 | KOS-OPS-02, section 2.4, table: no mechanism is named for text results of a guest before a second disk exists | O-14: the serial port carried all results of this step. | Consider the serial port as a mechanism for text results. Decide with the result transfer of H-001-04. |
| C-6 | KOS-OPS-02, section 2.4: nothing states how the rig recognizes that a guest waits for input | Section 5 and limit 5 | State the method in the supplement BL-012, with its limits. A method that reads the display or a signal of the guest is to be examined in H-001-04. |
| C-7 | KOS-ARC-05, section 2.1, and ADR-0012, section 1, item 5: the official installation image carries the file sets without the signature file, so that its installer asks whether to continue without verification (PC-7) | O-6, O-9: observed for `amd64/install80.img`, through the message of the installer. | Record the statement as observed on the release for this image. |
| C-8 | ADR-0012, section 1, item 5: in unattended mode an unanswered question of this kind stops the installation | O-5: a question without an answer and without a default stopped the installation. O-6: the answer `no` to the verification question stopped it. The verification question without an answer in the file was not tried. | No change. Leave the remaining case to VT-039. |
| C-9 | KOS-OPS-02, section 2.4, rule 2: guests reach a local copy of the release, package, patch, and firmware directories | O-12: without that copy and without name resolution, `syspatch` reports a failure at the first start, and the start goes on. | No change to the rule. The service for the guest needs name resolution, or a configuration of the guest that names the local copy. Design it in the first later Handoff whose guest needs packages, patches, or firmware. |
| C-10 | KOS-PMG-04, task VT-032: a display of 1366 by 768 pixels | O-2, O-20: the frame buffer is 2048 by 2048 pixels with the device `VGA` and no size set. | Fix the display size of the guest definition in H-001-04. |
| C-11 | RFC 001, section 7: "A guest has no route to the internet or to the local network. It reaches only the local copy of section 5.2." | O-18. In this step the service of the rig offers the response file only, not the local copy. | Keep `65-reach.py` as a step of every later guest definition that changes the network. |

No statement of a document was contradicted, except the audio row (C-1).

**Step 2, part 1.** H-001-04 takes up C-1, C-3 to C-6, C-10, and C-11. C-4 continues in C-13 and C-14, C-5 in C-15, C-6 in C-16, C-10 in C-12, and C-20 in C-22. For C-11, `65-reach.py` ran on the new guest with the result of step 1 (`reach-step2.txt`), so no new proposal is needed. C-1 (audio) and C-3 (processor model) belong to part 2.

| No. | Statement | Observation | Proposal |
|---|---|---|---|
| C-12 | KOS-PMG-04, task VT-032, and C-10: a display of 1366 by 768 pixels | O-28 to O-32 | State that the virtual reference machine has 1360 by 768 pixels: the device `VGA` with 4 MB of video memory, in which the largest mode of the firmware is 1360 by 768 (decision of the architecture role on question 01). Why: 1366 by 768 is reached in the guest but not on the display of QEMU, whose width is a multiple of 8, and no option of the device sets the size. It is the stricter check: a layout that fits 1360 pixels fits 1366. It needs no `/etc/boot.conf` and no mode number of one firmware build. |
| C-13 | KOS-OPS-02, section 2.4: pointer events | O-36 | Record pointer events with `input-send-event` on the USB tablet as confirmed: they reach the X server as absolute motion and button events. |
| C-14 | KOS-OPS-02, section 2.4: transfer of files with a second disk | O-39 | Record the transfer as confirmed, with a raw image that holds one tar archive, read by the host as data (design rule 2). Name the account rule: only root can use the device in the guest. |
| C-15 | C-5: the serial port for text results | O-26, O-39, section 5.1 | Keep the serial port for checksums, signals, and short output. Use the second disk for files. |
| C-16 | C-6, KOS-OPS-02, section 2.4: how the rig recognizes that a guest waits | O-40, section 5.1 | State in BL-012 the signals of an agent of the rig in the guest, and that the agent and its line in `/etc/rc.local` are stated settings of a test guest (KOS-OPS-02, section 2.4, rule 1). The unchanged display remains for the installer and for login windows. State also that the agent polls every second, and asks the service of the rig every two seconds while it waits for the go file: a test that measures time or load needs a guest without the agent, or an agent that is quiet during the test. |
| C-17 | ADR-0019, sections 6 and 8: graphical acceptance tests run in the rig | O-38 | Record that a test through AT-SPI ran in the rig on an unaccelerated display (`wsfb`, `llvmpipe`) in five of five runs. For this kind of test, the condition under which ADR-0019, section 8, moves graphical tests to physical machines did not occur. Limits 16 and 17 apply. |
| C-18 | VT-039, C-19: owners of the nodes that `GiveConsole` sets, and the renderer | O-34 | Record the observation: the three nodes exist, owner and group are the session user, mode 0600. The renderer is `llvmpipe`. |
| C-19 | RFC 001, section 5.1, rule 7: languages in a guest | Section 3 | Keep the exception for AT-SPI tests in a later RFC or ADR, if graphical tests stay in Python. No tool of the base system speaks AT-SPI. |
| C-20 | RFC 001, section 5.2: packages from the local copy | O-25 to O-27 | Record the method: the host verifies the signed list and each package file. It offers a listing of the signed names, and the guest decides what it needs. The guest verifies with `pkg_add`. The listing is needed because `pkg_add` reads the directory over HTTP. |
| C-21 | VT-027 record, section 8, item 10, and section 9.2, item 3: a pause of the heat guard while the rig types may repeat a key | O-41; O-63 (two runs of step 3, part 1) | Record the hypothesis as confirmed. Keep design rule 1 for all later work with the rig: typed text only for a sign-in and one short line, each confirmed by a signal or a checksum of the guest. |
| C-22 | C-20 and RFC 001, section 5.2: the guest verifies packages with `pkg_add` | O-42 | Record as observed that `pkg_add` refuses a package file with one changed byte, in the body or in the signed list of the header, through `signify -zV -t pkg`, and installs the unchanged file. |
| C-23 | KOS-ARC-06, section 10.1, item 2: a package `partial-NAME` shows an installation that `pkg_add` recorded as interrupted by a signal | O-42, run 2: after a refused file whose change lies in a later block, `pkg_add` recorded `partial-py3-atspi-2.58.2`, without an interruption | For the package handling of the product: a refused installation, not only an interrupted one, can leave a partial installation. "Not installed" is not "nothing on disk". The helper has to find a partial installation after every refused or interrupted installation and remove it with the repair of section 10.2. |
| C-24 | C-16 and C-21, KOS-OPS-02, section 2.4: how the rig recognizes that a guest waits | O-44 | State in BL-012 that the rig measures its waits in a time without the pauses of the process group, and starts the interval of an unchanged display again after a pause. A program that stops the process group of a run for a test continues it only below the resume limit of the guard, and the guard stops the group again at every reading of its pause, so that its pause does not depend on the conduct of other programs (O-45). |
| C-25 | KOS-ARC-04, section 4.2: the resources of the sign-in widget set `allowRootLogin` to false | O-43: with the default configuration of OpenBSD 8.0, a sign-in as root in the login window of `xenodm` gives root an X session. | Record that the default allows it, so the setting of the project is needed. Add to the acceptance tests that a sign-in as root in the login window is refused. |
| C-26 | KOS-ARC-05, item 14 ("a check that cannot repair a filesystem ends in single-user mode"), and KOS-SEC-05, section 6.2 (the configuration of the virtual disk, established by VT-032) | O-46 | Close section 6.2: the configuration is a raw image (`format=raw`, stated explicitly; QEMU never guesses the format), and an overlay image of the format qcow2 is not usable for a removal of power by the end of the QEMU process, because it loses the writes whose clusters it had not yet placed. With a raw image, `kill` gave the result of `reset`: an automatic repair and the data before `sync`. For item 14: the single-user prompt was seen, but only through the loss of writes by the qcow2 overlay, not as a result of the guest. The fault-injection harness must recognize the single-user prompt and must not type a sign-in into it. |
| C-27 | C-1 and KOS-OPS-03, section 3.1, row Audio | O-47 | Replace the High Definition Audio device of the row with USB audio (`uaudio(4)`, QEMU `usb-audio`), on the evidence of a played tone. State that recording is not confirmed: the QEMU device has no recording channel. |
| C-28 | C-3 and KOS-OPS-03, section 3.1: "The exact configuration is fixed by VT-032" | O-48 | Fix the standard of the virtual reference machine: two processors, 4096 MB, a disk of 40 GB (qcow2), the processor model `qemu64` without the virtualization extension, the display of C-12, and the audio device of C-27. Add a row for the processor model to the table. |
| C-29 | NFR-SEC-010 (kernel relinking is a protection of the baseline release that the product must not weaken) | O-49: with a disk of 16 GB, the automatic layout gives `/usr` 1.6G, too small for the extracted objects of the kernel, and the relinking failed at the installation and at every start, with only `failed.` on the display | State a minimum disk for the product at which `/usr` holds the sets and the objects of the kernel (more than about 700 MB beyond the sets), and measure it; or have the product's installation set the size of `/usr`. Add to the protection inventory test that `reorder_kernel` succeeded on the installed system, also at the minimum. Memory is not the cause. |
| C-30 | KOS-OPS-03, section 3.1, row Unknown devices ("The device models ... are fixed by VT-032") | O-51 | Fix `edu` for the device without a driver on the PCI bus and `usb-ccid` for the one on the USB bus. Record that the wireless adapter and the network adapter without its firmware cannot be presented with QEMU 11.1.4, and move those two cases to the reference machines (HW-017). |
| C-31 | C-12 and limit 15: the display size | O-52: with `virtio-vga` and `machine gop 16`, the guest and its X server run at 1366 by 768, and a test through AT-SPI passes, but the display of QEMU and every capture are 1360 pixels wide and sheared | For the project owner, with C-12: the display of the guest definition stays as it is (1360 by 768 with `VGA`). 1366 by 768 is reached in the guest only with a picture that QEMU distorts; a test that needs the picture (a capture, pointer events at a position) cannot use it. A test that needs the size in the guest without the picture could. |
| C-32 | C-16 and KOS-OPS-02, section 2.4: tests through AT-SPI | O-53 | A test through AT-SPI bounds every call, treats a timeout as a failure, and does not take an empty answer as a value: it confirms a property that it reads by a second means. |

**Step 3, part 1.** Proposals. C-33 follows the answer to question 01 (review of part 1, section 3.3).

| No. | Statement | Observation | Proposal |
|---|---|---|---|
| C-33 | KOS-OPS-02, sections 2.2 and 6, and ADR-0019, section 8, item 1: outgoing network traffic of the build account is blocked | O-59, O-62, O-64 to O-66 | State for KOS-OPS-02 and BL-012: (1) the rule of the release covers the TCP and UDP sockets of the build account, and nothing else: set-user-ID tools (`ping`, `ping6`, `traceroute`, `traceroute6`) and the local mail relay send for it over IPv4 and IPv6; (2) a build host blocks every outgoing packet and passes only the fetch accounts to the mirror, as the tested rule set did; (3) not tested, to be decided for a real host: what else must pass there (address assignment, name service, time, the account with which `pkg_add` fetches dependencies), a mail service that does not relay, and the local services that the build account reaches over the loopback interface. Mail that the local service accepts stays in the queue and leaves when the rules change. |
| C-34 | KOS-OPS-01, section 5.2, item 1: the framework verifies, builds as the build account, tests, stages, and packages | O-57, O-58 | Record as observed on OpenBSD 8.0, with the settings of O-57 as the configuration of a build host: `PORTS_PRIVSEP=Yes`, the rules of `doas.conf`, and `make fix-permissions` by root once. |
| C-35 | KOS-OPS-01, section 5.2, item 3: the packages are unsigned | O-58 | Record as observed. Add that the framework installs its own packages with `TRUSTED_PKG_PATH`, which waives the signature check of `pkg_add`; a test that installs a package of the project as a user would has to use the signed package of the signing session. |
| C-36 | KOS-OPS-01, section 5.3, row Port structure: the check fails when the library check of the framework reports a library that the port does not declare | O-61, O-67 | `port-lib-depends-check` ends with status 0 when it reports one; `lib-depends-check` and `make package` with `CHECK_LIB_DEPENDS=Yes` end with an error. State that every package build of the pipeline sets `CHECK_LIB_DEPENDS=Yes`, so that the status is the result. |
| C-37 | RFC 001, section 5.2, and KOS-OPS-01, section 5.1, row Sources: distribution files come from the stated sources | O-60 | State in BL-012 that every build host sets `SITE_OPENBSD` empty, or to the distribution files of the project, in `/etc/mk.conf`; otherwise a failed site makes the framework try mirrors on the internet. |

**Step 3, part 2.** Proposals.

| No. | Statement | Observation | Proposal |
|---|---|---|---|
| C-38 | KOS-OPS-01, section 5.2, item 2: release builds use the bulk build tool and the build chroot; "The configuration of these tools for the ports of the project is established with VT-009 and VT-032" | O-72, O-74, O-75 | Not established by VT-032 as a whole. State three facts for the configuration: (1) the build directory needs a file system of its own that permits devices and has `wxallowed`, and that `_dpb`, `_pbuild`, and `_pfetch` can reach; `/usr/obj` of the release is none of these: the automatic layout mounts it `nodev`, and the installer makes it mode 0770 for `build:wobj` (21:21), which none of the three accounts is (the fact the review names for KOS-OPS-01); (2) with `/usr/obj` at mode 0755, `dpb` run as root on a directory of `proot` fetched through `_pfetch` and extracted, built, and packaged as `_pbuild`, and the packet filter of the release refused the retrieval of the build account inside the build again; (3) the status of `dpb` is 0 when a port fails and when it succeeds, so a pipeline reads the report (`E=`), the logs, and the package; (4) on a `nosuid` file system the set-user-ID tools of the chroot do not receive their rights, so `ping`, `ping6`, `traceroute`, and `traceroute6` failed for the build account, while the connection to the mail port on the loopback interface succeeded: the mount closes the ways of C-33 that go through those tools, and it does not close the loopback connection. A port with declared dependencies in the build directory is not shown. Leave the rest of the configuration to VT-009, or to a task that the architecture role names. |
| C-39 | KOS-OPS-02, section 2.2, item 1, and ADR-0019, section 8, item 1: the lane builds with the method of the release build, with the privilege separation and with outgoing traffic of the build account blocked | O-55 to O-67 | Record item 1 as shown for one port through the ports framework with separate accounts and the rule set of C-33; not with the bulk build tool (C-38). |
| C-40 | KOS-OPS-02, section 2.2, item 5, and ADR-0019, section 8, item 2: whether a `vmd(8)` guest is adequate, with build times | O-68 | Record the statement as provisional: from sources only, without build times. The measurements that O-68 lists need a physical OpenBSD host. |
| C-41 | KOS-OPS-02, section 2.6, last paragraph: the package set contains Buildbot, Jenkins in two versions, and a job runner for GitLab | O-69, O-70 | Add Rundeck 5.18.0 and Nomad 2.0.0, and the license marker of each port for BL-020; that of Nomad is `BSL-1.1`. |
| C-42 | KOS-OPS-02, section 2.6: the criteria bind the selection in BL-020 | O-70, O-71, O-73 | State for BL-020 that no packaged candidate is shown to meet all seven criteria: criterion 3 depends on the configuration and is open for all; Buildbot does not meet criteria 4 and 6, Jenkins 6, GitLab Runner 7, and Rundeck 2; for Nomad, criteria 5 and 6 are open: its client did not start in the trial, so no task ran. |
| C-43 | KOS-OPS-02, section 6.2, rule 4: isolated job environments | O-70 (criterion 5), O-73 | Record that the one driver of Nomad on OpenBSD has no isolation by its documentation (`nomad-raw-exec`), so that the isolation, the blocked network, and the restoration of rule 4 would come from the job environment and not from the scheduler. Note for BL-020 that a Nomad agent checks for updates on the internet unless `disable_update_check` is set (`nomad-config`). |
| C-44 | ADR-0019, section 6, item 6, and RFC 001, section 5.3: the host operating system of the rig is selected in VT-032 | The statement below | Select a Linux host with KVM, as used in the three steps, for QEMU 11.1.4 and the firmware image of section 3. Record that no other host operating system was examined. |

**List for the supplement of BL-012** (WP-11, item 2). Every rule that the three steps have shown a build or test host to need, with the observation behind it. The architecture role writes the supplement.

| No. | Rule | Observation |
|---|---|---|
| 1 | Every run with a guest runs under the guard of VT-027, with the rules of the project owner. The record states that they were kept; no figure of the host is committed. | Section 5.1; O-45 |
| 2 | Typed input only for a sign-in and one short line, each confirmed by a signal or a checksum of the guest. Programs reach the guest as files of the service of the rig, with their checksum. A pause of the guard while the rig types can repeat a key. | O-41, O-63 (C-21) |
| 3 | The rig measures its waits in a time without the pauses of the guard, and starts the interval of an unchanged display again after a pause. | O-44 (C-24) |
| 4 | A guest starts from a recorded disk state with `snapshot`, and the rig compares the checksum of the disk state before and after each run. | O-16, O-63 |
| 5 | Text results through the serial port; files through a second raw disk with one archive that the host reads as data. | O-14, O-26, O-39 (C-14, C-15) |
| 6 | The agent of the rig in the guest and its line in `/etc/rc.local` are stated settings of a test guest. | O-40 (C-16) |
| 7 | For a removal of power, the disk is a raw image with `format=raw`; an overlay of the format qcow2 loses writes. | O-46 (C-26) |
| 8 | Packages come from the local copy: the host verifies the signed list and each package file and offers a listing of the signed names; the guest verifies with `pkg_add`. | O-25 to O-27, O-42 (C-20, C-22) |
| 9 | The service of the rig offers the local copy only. A guest whose network changes is checked again with `65-reach.py`. | O-18, O-54 (C-11) |
| 10 | A guest without a mirror names the local copy in `/etc/installurl`, or has name resolution; the release installs `https://cdn.openbsd.org/pub/OpenBSD`, and `syspatch` reports a failure at the first start without either. | O-12, O-73 (C-9) |
| 11 | The standard guest: two processors, 4096 MB, a disk of 40 GB, the processor model `qemu64` without the virtualization extension, `VGA` at 1360 by 768, USB audio. A disk of 16 GB is too small for the relinking. | O-32, O-47 to O-49 (C-12, C-27 to C-29) |
| 12 | A test through AT-SPI bounds every call, treats a timeout as a failure, and confirms a value by a second means. | O-53 (C-32) |
| 13 | The ports framework runs with `PORTS_PRIVSEP=Yes`, the rules of `doas.conf`, and `make fix-permissions` by root once; an unprivileged user starts every target. | O-57, O-58 (C-34) |
| 14 | `SITE_OPENBSD` is empty, or names the distribution files of the project, in `/etc/mk.conf`. | O-60 (C-37) |
| 15 | Every package build sets `CHECK_LIB_DEPENDS=Yes`; `make clean=all` between builds that check the same package. | O-61, O-67 (C-36) |
| 16 | The host writes the distribution file and `distinfo` from a file of the repository; the guest does not write a checksum that it checks. | O-56 |
| 17 | The packet filter blocks every packet and passes only the fetch account (and what the host itself needs) to the mirror, with a log entry for each block. The rule of the release does not cover the set-user-ID tools, the local mail service, or IPv6. | O-59, O-62, O-64 to O-66 (C-33) |
| 18 | The local mail service of a build host does not relay. Mail of the build account that it accepts stays in its queue. | O-66 (C-33) |
| 19 | A test that installs a package as a user would installs the signed package; the framework installs its own packages with `TRUSTED_PKG_PATH`. | O-58 (C-35) |
| 20 | The build directory of `proot` lies on a file system that permits devices, has `wxallowed`, and can be reached by `_dpb`, `_pbuild`, and `_pfetch`; the automatic layout gives devices only to `/`, which is too small for it, and makes `/usr/obj` mode 0770 for 21:21. | O-72, O-74, O-75 (C-38) |
| 21 | The result of `dpb` is read from its report (`E=`), its logs, and the package, not from its exit status, which is 0 also when a port fails. | O-75 (C-38) |
| 22 | A build directory on a `nosuid` file system takes the rights of the set-user-ID tools from the build account in the chroot; the loopback connection to the mail port stays open. | O-75 (C-38) |

**Host operating system of the rig.** RFC 001, section 5.3, asks for a statement on the selection that ADR-0019, section 6, item 6, leaves to this task. The three steps ran on one Linux host with KVM, with QEMU 11.1.4 and the firmware image of section 3. Every observation of the rig rests on that host: the installation without input (O-7), key events, the capture, and the start from a recorded disk state (O-14 to O-16), pointer events (O-36), the test through AT-SPI (O-38), the transfer (O-39), the removal of power (O-46), and the build host (O-55 to O-67). No other host operating system was examined; OpenBSD as the host of the rig was not tried, and `vmd(8)` is the subject of O-68 only. The statement: a Linux host with KVM carried the mechanisms of KOS-OPS-02, section 2.4, and a build host, with the versions of section 3. It is the only host operating system that this record supports, and it was not compared with another (C-44).

## 10. Decisions on the proposed consequences

Decided by the architecture role and approved by the project owner with documentation baseline 1.0.3 (`CHANGELOG.md`), as RFC 001, section 12, item 5, requires. "Supplement" is the supplement of BL-012. It is a rule file of the project team and is not a file of this repository; the list at the end of section 9 holds its rules with their observations.

| Consequence | Decision |
|---|---|
| C-1, C-27 | KOS-OPS-03, section 3.1: the audio device is USB audio. |
| C-2 | KOS-OPS-03, section 3.1: the attachment of the drivers is recorded. |
| C-3, C-28 | KOS-OPS-03, section 3.1: the configuration and the standard variant are stated, with the processor model. |
| C-4, C-13, C-14 | KOS-OPS-02, section 2.4: the mechanisms are recorded as confirmed. |
| C-5, C-15 | KOS-OPS-02, section 2.4: the serial port is a mechanism for short text results. |
| C-6, C-16, C-24 | KOS-OPS-02, section 2.4: a row for the signal of a guest. The details are in the supplement. |
| C-7 | KOS-ARC-05, section 2.1: recorded. ADR-0012 is not changed; it states the same from the sources. |
| C-8 | No change, as proposed. |
| C-9 | No change to the rule, as proposed. The supplement states how a guest names the local copy. |
| C-10, C-12, C-31 | KOS-OPS-03, section 3.1, and KOS-REQ-05, section 3: the display of the virtual reference machine has 1360 by 768 pixels, and an item for 1366 by 768 pixels runs at that size on it. AX-003, LN-010, and their items keep 1366 by 768 pixels, which is the size that they require of the product. The row of VT-032 in KOS-PMG-04 is not changed; it states the task as it was issued. |
| C-11 | The supplement. |
| C-17 | KOS-OPS-02, section 2.4, rule 5, and the header of ADR-0019. |
| C-18 | No document states the owners of these nodes or the renderer. The observation completes C-19 of the record of VT-039. No change. |
| C-19 | No change now. The language of the test programs of the acceptance suite is decided under ADR-0006 with the RFC that begins that suite. |
| C-20, C-22 | KOS-OPS-02, section 2.4, rule 2: the refusal by `pkg_add(1)` is recorded. The method of the local copy is in the supplement. |
| C-21, C-32 | KOS-OPS-02, section 2.4, rule 6, and the supplement. |
| C-23 | KOS-ARC-06, section 10.1. |
| C-25 | KOS-ARC-04, section 4.2, and AT-DSK-01. |
| C-26 | KOS-SEC-05, section 6.2, and KOS-OPS-02, section 2.4, rule 4. Item 14 of KOS-ARC-05 is not changed: the single-user prompt that was seen came from the rig. |
| C-29 | KOS-SEC-05, section 3: the protection inventory test requires that the relinking succeeded. KOS-ARC-05, sections 4.3 and 9: the `/usr` partition holds the kernel objects. The minimum disk size is measured in VT-004. |
| C-30 | KOS-OPS-03, section 3.1, and AT-INS-03 and AT-FBS-03: the two adapters that QEMU cannot present are tested on a reference machine. |
| C-33, C-39 | KOS-OPS-02, sections 2.2 and 6.2, rule 4; KOS-OPS-01, section 4.2; the header of ADR-0019; the supplement. |
| C-34, C-35, C-36, C-37 | KOS-OPS-01, sections 4.2, 5.2, and 5.3; the supplement for C-37. |
| C-38 | KOS-OPS-01, section 5.2, item 2. The rest of the configuration stays with VT-009. |
| C-40 | KOS-OPS-02, section 2.2, item 5; KOS-OPS-01, section 4.2; the header of ADR-0019. The measurement on a physical OpenBSD host is open. |
| C-41, C-42, C-43 | KOS-OPS-02, section 2.6. The selection stays with BL-020, which reads sections 6.21 and 6.23 of this record. |
| C-44 | KOS-OPS-02, section 2.4, and the header of ADR-0019: the host operating system of the rig is Linux with KVM. |

### 10.1 Decisions on the consequences of section 6.24

Decided by the architecture role and approved by the project owner with documentation baseline 1.0.5 (`CHANGELOG.md`). The numbers are those of the proposed consequences at the end of section 6.24.

| Consequence | Decision |
|---|---|
| 1 | KOS-OPS-01, section 4.2; KOS-OPS-02, section 2.2, item 5; the header of ADR-0019. Whether a `vmd(8)` guest is adequate as a build host stays not established: build times and a physical OpenBSD host are open. |
| 2, 3, 5, 6 | KOS-OPS-01, section 4.2, as observations that a plan for such a host takes into account. |
| 4, 7 | No change of a document. The installation method and the test of the rules from inside a guest belong to the plan of a build host, which reads this record. |
| The sets `xbase` and `xshare` (D-9) | KOS-OPS-01, section 4.2, row "System": the ports framework refuses to build without them. |

Two statements of the review, which the rows of section 6.24 do not carry:

1. *V-3b* is "Shown not to hold" in the words of RFC 003, section 5.2: `vmctl(8)` of the release and O-68 say that the `datasize` of the class governs the memory of a guest, and the starts of O-84 say otherwise. The evidence does not show that the daemon ran with the limit of the class.
2. *V-12* took four runs of its stage. None passed its limit, and the limit was not raised: two ended at a check of the ports framework and were corrections of the setup (D-9), and one was cut off by the rig.
