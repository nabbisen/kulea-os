# VT-017 GUI toolkit prototype

| Item | Value |
|---|---|
| Task | VT-017 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3.4) |
| RFC and Handoff | [RFC 003](../../rfcs/accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2, 5.3, 5.5, 5.7, and 7; [H-003-05](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-05-gui-toolkit-prototype.md) |
| Date | 2026-12-21 (Part 1). The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. |
| Carried out by | The developer role |
| State | In progress: Part 1 (WP-1, the crate list and the packages, before any build). The rows follow in Parts 2 to 5. |
| Result | Not yet stated |

## 1. Question

The entry of VT-017 in the backlog (KOS-PMG-04) reads as follows; it is copied.

> A GTK 4 program written with gtk4-rs, built offline with the baseline Rust toolchain, that runs under `pledge(2)` and `unveil(2)`, is read by the screen reader, accepts input from the input method, and whose memory use is recorded. The means by which its interface is tested without a display and through the accessibility interface (KOS-SEC-05).

H-003-05 turns it into the rows of its WP-3: B-1 to B-5 for the build, and R-1, A-1 to A-4, T-1, S-1 to S-5, I-1, I-2, V-1 to V-3, and M-1 for the program in the session.

## 2. Result

Not yet stated. This is Part 1 of five: WP-1, the inputs. Section 4 holds what Part 1 settled.

## 3. Environment

The host, QEMU, the firmware, and the display of the guests are those of VT-032 (its record, section 3). The two guests of this task are:

| Guest | Made from | Used for | State |
|---|---|---|---|
| `vt017-b` | An image whose base is `vt032-build` (VT-032, step 3): the installed system with the ports tree of the release | The build (rows B) | After the stage `packages`: `rust`, `cargo-generate-vendor`, `gtk+4`, and what they need, 76 packages in all |
| `vt017-g` | An image whose base is `vt015-d` (VT-015), the Xfce session with the default service set; its base is `vt032-g` | The program in the session (all other rows) | After the stage `packages`: 281 packages |

`10-guest.py --make NAME` makes a guest, and `10-guest.py NAME STAGE` runs a stage. The bases are never written to: the checksums of the images of the guest and of its bases are recorded (`guests/NAME.state`, in the work area) and compared before and after every stage; a stage that changes the guest saves the recorded state first and puts it back when it fails. The session guest is driven through the agent and the jobs of VT-015 (its `flows.py` and `job-lib.sh`, imported unchanged); the build host is driven through the console, as VT-032 did (`rig.py`, imported unchanged).

Accounts and passwords of the guests are test data of the rig: `root` with `rig-root-password`, and `tester` with `rig-user-password`.

**Disk of the build host.** The disk is 40 GiB, with the partitions of the installer (`evidence/guest-vt017-b-disk.txt`): `/usr` 4.0 GB (1.4 GB free, with the ports tree), `/usr/local` 4.9 GB (3.6 GB free after the packages), `/usr/obj` 9.2 GB, `/home` 9.3 GB. No second disk is needed so far. The build of Part 2 decides where its work directory lies.

## 4. Artifacts

### 4.1 The crates (B-1, WP-1 items 1 and 2)

**Choice of the lists** (`10-crates.py candidates`, `evidence/crates-candidates.txt`). The crates of `gtk4` are those that the distinfo file of the port `multimedia/pipewire/helvum` records: it is the shortest list of the eight ports that record `gtk4` (108 crates, `gtk4` 0.11.3), as the Handoff states, which I verified. `pledge` 0.4.2 and `unveil` 0.3.2 come from `security/pizauth`, one of the five ports that record them. The two lists name 43 crates in common. They agree on every one that the prototype can need: the crates `pledge` and `unveil` depend on `libc` 0.2 only, and both lists record `libc` 0.2.186. They differ in two crates that the prototype does not use: `nix` (0.30.1 and 0.31.2) and `nom` (8.0.0 and 7.1.3).

**The archives.** The host retrieved each archive from `https://ftp.openbsd.org/pub/OpenBSD/distfiles/cargo/` over HTTPS with the client identification of the rig (`curl/8 (research-client)`), and kept it only when its size and its SHA-256 agreed with the distinfo file. Nothing was retrieved from the registry of Rust. The host read the manifest `Cargo.toml` of an archive in memory (Python `tarfile` and `tomllib`) to follow the dependencies; it wrote and ran nothing of an archive. The archives are kept in the work area (`distfiles/cargo/`), 68 of them, 7,327,015 bytes, as the candidates.

**The lock file** (`20-lock.py`, `guest-lock.sh`, `evidence/guest-lock.txt`). The build host retrieved the 68 archives from the service of the rig, compared each with the checksum of its distinfo line, put them in a directory of crates as the module `devel/cargo` does (`cargo-generate-vendor -e`), and let `cargo generate-lockfile --offline` make `Cargo.lock` with the source `crates-io` replaced by that directory. Cargo locked 66 packages besides the prototype. The host read the lock file from the serial port and compared its SHA-256 with the one that the guest printed (`1ac021f1a4d034e6d1c72045dc01a84b169b9af69990ee719eb19d1f101c4cbb`, agreed); the file is `source/Cargo.lock`.

**The list of B-1** (`10-crates.py final`, `evidence/crates.txt`): the 66 crates of the lock file, 7,257,713 bytes, each with version, size, SHA-256 (in base64 as distinfo writes it, and in hex), and the distinfo file that records it. Two candidates, `anstyle` and `log`, are not in the lock file and not in the list. Every crate of the list is the version that a distinfo file records, and the host checked every archive against it again. Not every crate of the lock file is compiled on OpenBSD: `windows-link` and `windows-sys` stay in the lock file for the targets of other systems, and the module `devel/cargo` needs them as sources. The list of the crates that the build compiles is a result of row B-2.

### 4.2 The packages (WP-1, item 3)

`evidence/packages-added.txt` lists the 42 package files that the task added to the local copy: 287,992,211 bytes in all. Each was retrieved by `22-packages.sh missing` after a guest asked for it, and its checksum agrees with the signed list (`signify -C`, repeated by `30-packages.py`). The host did not unpack a package; `pkg_add(1)` verified each in the guest. The stage `packages` of each guest requests:

| Guest | Requested | Added package files (the largest) |
|---|---|---|
| `vt017-b` | `rust`, `cargo-generate-vendor`, `gtk+4` | `rust` 138,946,291 bytes (with `cargo` and `rustc` 1.98.1) and `cargo-generate-vendor` 2,264 bytes; `gtk+4` was in the local copy |
| `vt017-g` | `orca`, `speech-dispatcher`, `ibus`, `ibus-gtk4`, `ibus-anthy`, `fcitx`, `fcitx-gtk`, `fcitx-anthy` | 40 files; `webkitgtk60` 60,358,584 bytes (a dependency of `yelp`, which `orca` needs), `espeak` 13,581,746, `ibus` 13,088,390, `fcitx` 10,235,558, `anthy` 7,532,255, `orca` 6,021,844, `speech-dispatcher` 5,776,305 |

The package `fcitx` is fcitx5 (version 5.1.11p1); the ports tree names its port `inputmethods/fcitx`. `fcitx-gtk` holds the module for GTK 3 and GTK 4 (`libim-fcitx5.so` in `lib/gtk-4.0/4.0.0/immodules`), `ibus-gtk4` the module of IBus for GTK 4. Both engines are the engine `anthy` (`ibus-anthy`, `fcitx-anthy`).

**A Japanese font is not among the packages, and the guest has none** (`evidence/guest-vt017-g-disk.txt`, the families of `fc-list`). The windows of the engines would show the candidates of a conversion without glyphs. The package `noto-cjk` is in the signed list (69,978,085 bytes); I did not add it, because the Handoff names no font (question 1 of Part 1).

## 5. Procedure

| Step | Command | What it does |
|---|---|---|
| 1 | `python3 -I -B validation/vt-017/10-crates.py candidates` | Reads the two lists of the release tree, retrieves and checks the archives of the crates that `gtk4`, `pledge`, and `unveil` can reach, writes `evidence/crates-candidates.txt` |
| 2 | `python3 -I -B validation/vt-017/10-guest.py --make vt017-b`, and `--make vt017-g` | Makes the two guests |
| 3 | `python3 -I -B validation/vt-017/10-guest.py vt017-b disk`, and `vt017-g disk` | Prints the disk layout (and the fonts of the session guest); no change |
| 4 | `python3 -I -B validation/vt-017/10-guest.py vt017-b packages`, and `vt017-g packages` | Installs the packages in rounds; the host adds the package files that the guest asked for |
| 5 | `python3 -I -B validation/vt-017/30-packages.py` | Writes `evidence/packages-added.txt` |
| 6 | `python3 -I -B validation/vt-017/20-lock.py vt017-b` | Makes `source/Cargo.lock` in the build host |
| 7 | `python3 -I -B validation/vt-017/10-crates.py final validation/vt-017/source/Cargo.lock` | Writes `evidence/crates.txt` |

Every run of a guest goes through the heat guard (`python3 -I -B validation/vt-027/guard.py LABEL -- COMMAND`), at the lowest priority, one guest at a time. The files of the guest are `guest-*.sh` (console) and `job-*.sh` (agent).

## 6. Observations

Part 1 does not yet hold the observations of the rows.

## 7. Differences

1. **The stage `packages` of the build host was repeated once.** The first run (`vt017-b-packages-1`) failed at the sign-in: the heat guard paused the guest while the rig typed the password of `root`, and the guest answered "Login incorrect" (the hazard that the record of VT-032 names, design rule 1). The rig stopped, the recorded state was put back, and the stage was run again without a change; it ended with status 0. The cause is the rig's, and the run is a repeat for that cause.
2. **The first run of the lock stage failed for a cause of mine.** The configuration of cargo was in a directory that cargo does not read from there ("no matching package named `gtk4`"). I moved the file to `.cargo` of the directory above the sources, as the module does, deleted the run by name, and ran the stage again.
3. The Handoff asks that the crate list be taken from the list of one port. The list of B-1 is the lock file, which holds 66 of the 68 candidates, not all 108 crates of that port.

## 8. Limits

Part 1 states none for the rows. The crate list is the result of one resolution of cargo from the candidate crates; a change of a feature of `gtk4` or of a dependency of the prototype can change it.
