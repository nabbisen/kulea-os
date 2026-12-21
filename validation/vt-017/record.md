# VT-017 GUI toolkit prototype

| Item | Value |
|---|---|
| Task | VT-017 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3.4) |
| RFC and Handoff | [RFC 003](../../rfcs/accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2, 5.3, 5.5, 5.7, and 7; [H-003-05](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-05-gui-toolkit-prototype.md) |
| Date | 2026-12-21 (Parts 1 and 2). The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. |
| Carried out by | The developer role |
| State | In progress: Part 2 (WP-2 and the rows B, on the source and the port of the commits named in section 4.3). The rows of the session follow in Parts 3 to 5. |
| Result | Not yet stated |

## 1. Question

The entry of VT-017 in the backlog (KOS-PMG-04) reads as follows; it is copied.

> A GTK 4 program written with gtk4-rs, built offline with the baseline Rust toolchain, that runs under `pledge(2)` and `unveil(2)`, is read by the screen reader, accepts input from the input method, and whose memory use is recorded. The means by which its interface is tested without a display and through the accessibility interface (KOS-SEC-05).

H-003-05 turns it into the rows of its WP-3: B-1 to B-5 for the build, and R-1, A-1 to A-4, T-1, S-1 to S-5, I-1, I-2, V-1 to V-3, and M-1 for the program in the session.

## 2. Result

Not yet stated. This is Part 2 of five: the inputs (Part 1), the program and its port, and the rows B-1 to B-5. Section 4 holds what the two parts settled. The rows of the session (R, A, T, S, I, V, M) are run in Parts 3 to 5 with the package of the final source; the rows B are run again for that package (section 7, item 6).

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

**The list of B-1** (`10-crates.py final`, `evidence/crates.txt`): the 66 crates of the lock file, 7,257,713 bytes, each with version, size, SHA-256 (in base64 as distinfo writes it, and in hex), and the distinfo file that records it. Two candidates, `anstyle` and `log`, are not in the lock file and not in the list. Every crate of the list is the version that a distinfo file records, and the host checked every archive against it again. Not every crate of the lock file is compiled on OpenBSD: `windows-link` and `windows-sys` stay in the lock file for the targets of other systems, and the module `devel/cargo` needs them as sources. The build compiles 61 of the 66 (section 4.5, row B-2).

### 4.2 The packages (WP-1, item 3)

`evidence/packages-added.txt` lists the 42 package files that the task added to the local copy: 287,992,211 bytes in all. Each was retrieved by `22-packages.sh missing` after a guest asked for it, and its checksum agrees with the signed list (`signify -C`, repeated by `30-packages.py`). The host did not unpack a package; `pkg_add(1)` verified each in the guest. The stage `packages` of each guest requests:

| Guest | Requested | Added package files (the largest) |
|---|---|---|
| `vt017-b` | `rust`, `cargo-generate-vendor`, `gtk+4` | `rust` 138,946,291 bytes (with `cargo` and `rustc` 1.98.1) and `cargo-generate-vendor` 2,264 bytes; `gtk+4` was in the local copy |
| `vt017-g` | `orca`, `speech-dispatcher`, `ibus`, `ibus-gtk4`, `ibus-anthy`, `fcitx`, `fcitx-gtk`, `fcitx-anthy` | 40 files; `webkitgtk60` 60,358,584 bytes (a dependency of `yelp`, which `orca` needs), `espeak` 13,581,746, `ibus` 13,088,390, `fcitx` 10,235,558, `anthy` 7,532,255, `orca` 6,021,844, `speech-dispatcher` 5,776,305 |

The package `fcitx` is fcitx5 (version 5.1.11p1); the ports tree names its port `inputmethods/fcitx`. `fcitx-gtk` holds the module for GTK 3 and GTK 4 (`libim-fcitx5.so` in `lib/gtk-4.0/4.0.0/immodules`), `ibus-gtk4` the module of IBus for GTK 4. Both engines are the engine `anthy` (`ibus-anthy`, `fcitx-anthy`).

**A Japanese font is not among the packages, and the guest has none** (`evidence/guest-vt017-g-disk.txt`, the families of `fc-list`). The windows of the engines would show the candidates of a conversion without glyphs. The package `noto-cjk` is in the signed list (69,978,085 bytes); I did not add it, because the Handoff names no font (question 1 of Part 1).

### 4.3 The program and its port (WP-2)

The source is `source/` (`Cargo.toml`, `Cargo.lock`, `src/`); the port is `port/vt017-proto/` (`Makefile`, `crates.inc`, `distinfo`, `pkg/`). They are the commits `f09b0dd` (first), `8e745fb` (WANTLIB of the port, after the first build, section 7), and `1196772` (the level 2 means and the status line, and the distinfo file that follows). Every build of a row ran after the commit that holds the source and the port it built.

**Design** (as the Handoff fixes it). The program `vt017-proto` has the modules `core` (the state and every decision of the program: the data directory, what a save writes, the messages, the parsing of a probe, the places and the sets of the confinement; no type of the toolkit) and `ui` (the window). `confine` holds the two calls and the four probes. All three forbid `unsafe` (`#![forbid(unsafe_code)]` in `main.rs`). The window has one single-line text field (accessible name "Text"), the drop-down "File" with three entries (the notes 1 to 3), the check box "Append to the file", the buttons "Save" and "Clear", and the status line; there is no menu, no file chooser, no settings, and no second window except the dialog of "Clear". "Save" writes the text as UTF-8 to the file that the drop-down names in the data directory (`$XDG_DATA_HOME/vt017-proto`, else `$HOME/.local/share/vt017-proto`; KOS-SEC-05, section 2.4, rule 1) and the status line reports the result. **The two ways of the status message** (rows A-3 and A-4): "Save" changes the text of the label whose role is `Status`; "Clear" asks in the dialog of the toolkit (`GtkAlertDialog`), clears the field, and gives the message "The text was cleared" with the announce call of the accessibility interface (`AccessibleExt::announce`, GTK 4.14 and later, medium priority) and does not change the label. The status line wraps at 40 characters, so that a longer text makes it higher and not wider (section 4.6, the variants of the text). After initialization the program calls `unveil` and then `pledge` (the crates `unveil` 0.3.2 and `pledge` 0.4.2) at a place that `core` names; the sets are in `core.rs` and are those of the final package. The probes `read`, `write`, `exec`, and `network` run after the same two calls and report each operation (row S-5). The sets in the source now are the first guess, not the result of S-1 to S-4; the trials of Part 3 replace them, and the rows B run again (section 7, item 6).

**Features that no package has.** `trial` (the place and the sets are given at the start, for the trials of S-1 to S-4) and `inspect` (the means of B-5, section 4.6) are Cargo features; the port builds without them (`cargo build --release` with the default features), and the dist file holds their files, which the package does not compile.

**The port.** The Makefile uses `MODULES = devel/cargo` and `CONFIGURE_STYLE = cargo` as the ports of the release tree do, `SEPARATE_BUILD = Yes`, `LIB_DEPENDS = x11/gtk+4`, and installs the program with `do-install`, because the module installs with `cargo install`. `WANTLIB` holds `${MODCARGO_WANTLIB}` and the four libraries that the program links directly (`gio-2.0`, `glib-2.0`, `gobject-2.0`, `gtk-4`): the first guess held four more (`cairo`, `gdk_pixbuf-2.0`, `graphene-1.0`, `pango-1.0`), and `lib-depends-check` reported them as "Extra" at the first build. `crates.inc` is the 66 lines of the lock file in the form of the module (name, version, license comment) and `distinfo` holds the SHA-256 and the size of each crate (copied from the distinfo files of the release tree and compared by `40-port.py`) and of the dist file of the program. The dist file `vt017-proto-0.1.0.tar.gz` is made by `40-port.py` in a fixed order with fixed times (it is made twice and compared); the service of the rig offers it and the 66 crates (`/vt-017/crates-io/NAME/VERSION/download`, the form of `https://crates.io/api/v1/crates`) and nothing else.

### 4.4 Development builds

`25-dev.py` (with `guest-dev.sh`) builds the source with cargo in the scratch guest `vt017-d`, an image on `vt017-b` made by `10-guest.py --make vt017-d` whose disk keeps what a run writes. No row runs on it; the runs find the errors of the source: `check` (`evidence/dev-check.txt`, no warning), `test` (`dev-test.txt`, 12 tests of `core`), `trial` (`dev-trial.txt`, five warnings of unused code that the feature leaves, as expected), `inspect` (`dev-inspect.txt`, section 4.6), and `x` (`dev-x.txt`, the X programs of the build host).

### 4.5 The rows B (WP-3, build)

The build is `50-build.py vt017-b build` (and `unsafe`), `guest-port.sh`, run in `vt017-b` started with `snapshot`, so that the disk state recorded after the stage `packages` stays unchanged (the checksums of the image, the variable store, and the base are compared before and after, and agree). The configuration is that of the run `privsep` of VT-032, step 3 (O-57 to O-59): `PORTS_PRIVSEP=Yes`, the `doas.conf` rules of `bsd.port.mk(5)` (and one rule each for `pkg_add` and `pkg_delete`), and `SITE_OPENBSD=` empty, so that no file comes from a mirror on the internet; root runs `make fix-permissions` once; every target is run by the account `tester` with `su`, and the framework changes to `_pfetch` for the fetch and to `_pbuild` for the rest. The rules of `pf` are those of the release (`/etc/pf.conf`, SHA-256 `479bf4f9…`; pf enabled): `block return out log proto tcp all user = 55` and the same for UDP; `_pbuild` is uid 55. The crate sites are given on the command line, `make SITES.cargo=http://10.0.2.100/vt-017/crates-io/`, because the module sets `SITES.cargo` after `/etc/mk.conf` is read.

| Row | Result | What the run shows (`evidence/port-build.txt`, `evidence/port-unsafe.txt`) |
|---|---|---|
| B-1 | Shown | The list is `evidence/crates.txt`: 66 crates. On the host, `10-crates.py` compared each archive with the size and the SHA-256 of its distinfo file in the release tree. In the guest, the targets `fetch` and `checksum` of the framework retrieved the dist file and the 66 crates from the service of the rig as `_pfetch` (67 requests, all with status 200) and printed `(SHA256) all files: OK` (the second time as the target `extract` ran again). 61 of the 66 crates are compiled; `serde_core`, `serde_derive`, `toml_writer`, `windows-link`, and `windows-sys` stay in the lock file and are not compiled on this system, and the module needs them as sources (question 2 of Part 1) |
| B-2 | Shown | The package `vt017-proto-0.1.0.tgz` was built through the module, under `_pfetch` and `_pbuild`, with the network blocked for `_pbuild`. **Versions:** `rustc` and `cargo` 1.98.1 (built from a source tarball), `gtk+4` 4.22.5, `glib2` 2.88.3p1, the binding `gtk4` 0.11.3 with `gdk4` 0.11.2, `glib` 0.22.7, `gio` 0.22.6, `pango` 0.22.6, `cairo-rs` 0.22.0; `pledge` 0.4.2 and `unveil` 0.3.2. **Time** (rig clock): `fetch` 4 s, `extract` 1 s, `build` 159 s (the compilation of 61 crates and the program), `test` 1 s, `package` 5 s, the checks 21 s; about 190 s all together, which is 3 % of the two hours of the limit. **The network:** the rules of `pf` at the end count 0 packets for the two rules that block TCP and UDP of uid 55 (the rules were evaluated 75 and 77 times, and no packet matched), and the log of `pflog` has no entry of a blocked packet; the service of the rig answered 67 requests of `_pfetch` and 3 of root (the files of the rig). **The files:** the owner of the work directory, the program, and the package file is `_pbuild`; the package is 246,539 bytes (SHA-256 `32fadaf9…`), the program 554,248 bytes in the package (the `install -s` of the framework strips it). `portcheck` ends with status 0 and `lib-depends-check` with `Scanning: ok` and no `Extra` and no `Missing` line. The package depends on `x11/gtk+4` and holds the program only. **The disk:** the work directory is `/usr/ports/pobj` on `/usr` (4.0 GB, 1.4 GB free before the build and 1.0 GB after it, the target directory of cargo included); the build did not need `WRKOBJDIR` on `/usr/obj` |
| B-3 | Shown | The extracted source was given one line of unsafe code (`fn trial_unsafe() { unsafe { std::hint::unreachable_unchecked() } }` at the end of `src/ui.rs`) by `_pbuild`, and `make build` ended with status 2: "error: usage of an `unsafe` block" at `src/ui.rs:129:21`, "the lint level is defined here" at `#![forbid(unsafe_code)]` of `src/main.rs:3` (`evidence/port-unsafe.txt`). The refusal does not depend on the module in which the line stands, because the attribute lies on the crate. It is a lint of the compiler and not of the ports framework; a `#[allow(unsafe_code)]` does not lift `forbid` |
| B-4 | Shown | The target `test` of the framework (`cargo test --release` of the module) ran the 12 tests of `core` as `_pbuild` in 1 second: "test result: ok. 12 passed; 0 failed". No X server ran in the build host (it has the console only), and the tests do not initialize the toolkit: `core` names no type of the toolkit. The same tests ran in the scratch guest (`dev-test.txt`) |
| B-5 | Shown | See section 4.6: the means and, for each property, whether it can be read |

### 4.6 Level 2: the widget tree without a real screen (B-5)

**The means.** `Xvfb`, the X server without a screen that is in the base system (`/usr/X11R6/bin/Xvfb`, `evidence/dev-x.txt`; `Xephyr` and `Xnest` are there too), and the program itself with the feature `inspect`: `vt017-proto inspect PERCENT WIDTH LONGER` builds the window of the program, lets GTK lay it out on the display `:7` of Xvfb (1366 x 768, `GTK_A11Y=none`, the renderer Cairo), waits 1.5 seconds, and reads the tree with the interfaces of GTK: the widgets, their bounds in the coordinates of the window, the Pango layouts of the labels, and the render nodes of each widget (`WidgetPaintable`, serialized and read as text). `PERCENT` sets the resolution of the text (`gtk-xft-dpi`, the setting that the desktop writes for the size of the text), `WIDTH` the width that the window is asked for, `LONGER` the length of the status message in percent of the English text. `vt017-proto control` reads a window that breaks each property on purpose (a label cut off by an ellipsis, a button of 10 by 10 pixels, two overlapping buttons, a control beyond the window, a light grey text), so that the report shows that the means finds a break (`evidence/dev-inspect.txt`, last section). The means runs in the scratch guest, which is a copy of the build host, as user `tester` in the class `pbuild`; the rows A and T of Part 3 read the same tree through AT-SPI in the session.

| Property of level 2 | Can the means read it? | How, and what it shows |
|---|---|---|
| Role of a control | Yes, for every widget | `accessible_role()`: the entry `TextBox`, the drop-down `ComboBox` (with a `ToggleButton` inside), the check box `Checkbox`, the buttons `Button`, the status line `Status`; the text widget inside the entry has no role of its own |
| Name of a control | **Partly.** The label of a `Button`, a `CheckButton`, and a `Label` yes; the name that the program gives with the property label (the entry "Text" and the drop-down "File") **no**: GTK 4 has no function that returns the name that was set, and the name computed from the content is not offered either | The tree of the toolkit shows the text of the three kinds of control that have a label; for the entry and the drop-down the name is read at A-1 through AT-SPI, not at level 2. This is a limit of the means, and not a defect of the program |
| Text that is cut off | Yes | The layout of each label and of the text of the entry: `is_ellipsized()`, the width of the layout against the width of the widget, the height against the height. The control window gives 1 (the ellipsis); the window of the program gives 0 |
| Overlap | Yes | The rectangles of the controls and of the texts in the coordinates of the window, without the pairs of a widget and its ancestor. The control window gives 4 pairs; the window of the program 0 |
| Controls and texts beyond the window, and the window against the display of 1366 by 768 | Yes | The control window gives 2 controls beyond the window; the window of the program 0, and it fits the display in each variant |
| Size of a target | Yes | The size of the widgets that take the focus (the text of the entry, the toggle of the drop-down, the check box, the buttons), against 24 by 24 (AX-012). The control window gives 1 target of 12 by 12; the smallest target of the program is 24 high (the check box, 396 wide) |
| Contrast | **Partly** | The colors are read from the render nodes of each widget: the text of a label (the node `text`), the fill (`color` and `linear-gradient`), and the border (`border`) of a component, against the color node of the window. The text of every label is 11.61 to 1; the pale text of the control window 1.92 to 1 is found. What is not read: the text of an empty entry has no node; the transparency of a color is not composed; the colors that an icon (the arrow of the drop-down) brings through a mask are read as the fill of the toggle (11.61 to 1, a wrong value); and a component against its neighbors other than the window is not compared |

**The variants** (`evidence/dev-inspect.txt`, five runs of the program): the text at 100 % and at 200 % of the resolution (AX-003), with the status message of the English length and 40 % longer (LN-010, the text 40 % longer), at the width 420 and at 1366. In each variant the report has no text cut off, no overlap, no control beyond the window, and no target below 24 by 24; the window grows from 420 by 190 pixels at 100 % to 420 by 269 at 200 % (the status line wraps to three lines when it is 40 % longer) and it is 1366 by 238 at the width 1366. **The result that is not clean:** the border of a button is 1.54 to 1 against the color of the window and the border of the check box 1.80 to 1, below the 3 to 1 that AX-004 asks of a component, in the default theme of GTK 4 (the fill is 1.05 to 1); the means reports it as a value below its limit for each of the four components. The theme of high contrast is row V-2 of Part 5.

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
| 8 | `python3 -I -B validation/vt-017/10-guest.py --make vt017-d` | Makes the scratch guest for the development builds |
| 9 | `python3 -I -B validation/vt-017/25-dev.py check`, `test`, `trial`, `x`, `inspect` | Development builds and level 2 in the scratch guest (`evidence/dev-*.txt`) |
| 10 | `python3 -I -B validation/vt-017/40-port.py` | Makes the dist file and offers it and the crates to the service of the rig; writes `crates.inc` and `distinfo` once (it refuses to overwrite a different file: a change of the source needs `rm` of `distinfo` by name and a new run) |
| 11 | `python3 -I -B validation/vt-017/50-build.py vt017-b build`, and `unsafe` | The rows B-1 to B-4 (`50-build.py --evidence vt017-b MODE` writes `evidence/port-MODE.txt`) |

Every run of a guest goes through the heat guard (`python3 -I -B validation/vt-027/guard.py LABEL -- COMMAND`), at the lowest priority, one guest at a time. The files of the guest are `guest-*.sh` (console) and `job-*.sh` (agent).

## 6. Observations

1. **The crate `gtk4` does not compile in the class of the developer.** The first `cargo check` of the source as `tester` (login class `staff`, `datasize-cur` 1536M) ended in the crate `gtk4` with "memory allocation of … bytes failed" and "rustc-LLVM ERROR: out of memory". It was not the memory of the guest (a run with 8192 MB failed in the same way; the default of 4096 MB is in use). The same compilation passes in the class `pbuild` of the ports framework (`datasize-cur` 16G), which is the class of every build of the ports; a developer who builds with `cargo` by hand in the session needs a larger limit of the data size. `ulimit -d unlimited` in the class `staff` is refused ("exceeds allowable limit"), so the hard limit of the class is the cause.
2. **The framework needs the sites of the crates on the command line.** `SITES.cargo` is set by the module after `/etc/mk.conf`; a line in `mk.conf` does not reach it. The port of the task does not name a site of crates; a build host without network has the site of the crates as a variable of the command line.
3. **A `pkg_info -I 'name-*'` asks the mirror.** The first script called it for a version line and the service of the rig saw two requests to `/pub/OpenBSD/`; I replaced it with `pkg_info | grep`, so that the runs of the rows ask the service for the files of the task only (the run `vt017-b-port-build-3` has 67 requests of `_pfetch`, all for the dist file and the crates, and 3 of root for the files of the rig).
4. **The time of the build is short.** 190 seconds in all in the build host (the compilation 159 s), against the two hours of the limit; risk 11 of the Handoff (a build that cannot end within two hours) did not occur.
5. **Two properties of the toolkit that level 2 cannot read** (section 4.6): the name of a control that the program sets with the accessibility property, and the contrast of a control against neighbors other than the window. Level 2 of KOS-SEC-05, section 2.3, is therefore established for the properties that the table names as "Yes", and the others are checked through AT-SPI (Part 3).

## 7. Differences

1. **The stage `packages` of the build host was repeated once.** The first run (`vt017-b-packages-1`) failed at the sign-in: the heat guard paused the guest while the rig typed the password of `root`, and the guest answered "Login incorrect" (the hazard that the record of VT-032 names, design rule 1). The rig stopped, the recorded state was put back, and the stage was run again without a change; it ended with status 0. The cause is the rig's, and the run is a repeat for that cause.
2. **The first run of the lock stage failed for a cause of mine.** The configuration of cargo was in a directory that cargo does not read from there ("no matching package named `gtk4`"). I moved the file to `.cargo` of the directory above the sources, as the module does, deleted the run by name, and ran the stage again.
3. The Handoff asks that the crate list be taken from the list of one port. The list of B-1 is the lock file, which holds 66 of the 68 candidates, not all 108 crates of that port.
4. **The port changed after the first build.** `lib-depends-check` reported four libraries of the first `WANTLIB` as "Extra" (`cairo`, `gdk_pixbuf-2.0`, `graphene-1.0`, `pango-1.0`). I removed them, committed the port again (`8e745fb`), and ran the build again; the rows of this record are those of the later runs. The first build ran after the first commit (`f09b0dd`), as the Handoff asks.
5. **The source changed after the first commit** for the level 2 means (the feature `inspect`, `src/inspect.rs`) and the wrapping of the status line (`ui.rs`). The distinfo file was made again (the dist file is now 16,783 bytes) and the source and the port were committed (`1196772`) before the builds of the rows that this record states. The first builds of the unchanged package and the runs of the unsafe trial before that commit are not used.
6. **The rows B run again** after the sets of the confinement are fixed by the trials of S-1 to S-4 (Part 3 and Part 4), because the package of the session rows is the one that these sets make, and the Handoff asks that the rows of the session run with the final package. The rows B of this record are for the source of the commit `1196772`.
7. **Repeats of runs, and the cause.** (a) The unsafe trial: the first run (`vt017-b-port-unsafe-1`) failed in the target `extract` with "ftp: connect: Connection refused" from the service of the rig, in the retrieval of `gio` (the 20th file; the line of unsafe code was not added, because the step stopped before it); I ran it once more, and the run ended as the trial should. The cause is the rig's. (b) Three runs of the Part 2 were damaged by the heat guard, which paused the guest while the rig typed the delivery of a file: `vt017-d-dev-check` once, `vt017-d-dev-trial` once, and `vt017-b-port-unsafe-3` once. The rig stops safely (no line `RIGSHA`), and each was run once more without a change. (c) The development runs before the correction of the times of the files (the tar archive gives every file the time 0, and cargo then did not see a change) were run again; the evidence files are those of the later runs.
8. **The record names the commits.** The review of the procedure files of this task is by the commit; the files `50-build.py`, `guest-port.sh`, and `25-dev.py` changed after their first run only in the ways that the items above name (the line of the version output, the guard column in the evidence, and the mode `inspect`).

## 8. Limits

The crate list is the result of one resolution of cargo from the candidate crates; a change of a feature of `gtk4` or of a dependency of the prototype can change it. One window with a few controls is not a component of the product: the build, the package, and level 2 show that the means exist and work for this window; they do not show that a window with many screens, with a list or a text view, or with a language that is longer than English by 40 % has none of the breaks that the means looks for. The variants of the text size, the width, and the length of the message are those of section 4.6 (two sizes, two widths, two lengths); the matrix of KOS-SEC-05, section 2.3, rule 2, that asks every combination, is not run. The means of level 2 runs on `Xvfb` with the renderer Cairo and without the accessibility bus; the rows of the session (Part 3) read the same window on the display of the Xfce session.

## 9. Coverage of the rows (state after Part 2)

| Row | Result word | State |
|---|---|---|
| B-1 | Shown | Part 2 |
| B-2 | Shown | Part 2 |
| B-3 | Shown | Part 2 |
| B-4 | Shown | Part 2 |
| B-5 | Shown | Part 2: for the properties of the table in section 4.6; the name of the entry and of the drop-down, and the contrast against neighbors other than the window, are not read by the means |
| R-1, A-1 to A-4, T-1, S-1 to S-5, I-1, I-2, V-1 to V-3, M-1 | Not yet run | Parts 3 to 5 |
