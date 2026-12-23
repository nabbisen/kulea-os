# VT-017 GUI toolkit prototype

| Item | Value |
|---|---|
| Task | VT-017 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3.4) |
| RFC and Handoff | [RFC 003](../../rfcs/accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2, 5.3, 5.5, 5.7, and 7; [H-003-05](../../rfcs/handoffs/003-desktop-session-toolkit-and-privilege/H-003-05-gui-toolkit-prototype.md) |
| Date | 2026-12-21 to 2026-12-23. The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. |
| Carried out by | The developer role |
| State | Complete (Parts 1 to 7): every row has a result (section 9). Reviewed and accepted on 2026-12-23; the decisions are in section 10. How the content of row A-6 is obtained is withheld for now (section 4.15). |
| Result | The means exist and work for this window, with the exceptions of section 2. The most serious one: the content of a hidden password field of GTK 4 is exposed through the accessibility interface (A-6; how, is withheld for now, section 4.15). R-1, A-4, A-6, and T-1 are Shown not to hold; every other row is Shown |

## 1. Question

The entry of VT-017 in the backlog (KOS-PMG-04) reads as follows; it is copied.

> A GTK 4 program written with gtk4-rs, built offline with the baseline Rust toolchain, that runs under `pledge(2)` and `unveil(2)`, is read by the screen reader, accepts input from the input method, and whose memory use is recorded. The means by which its interface is tested without a display and through the accessibility interface (KOS-SEC-05).

H-003-05 turns it into the rows of its WP-3: B-1 to B-5 for the build, and R-1, A-1 to A-4, T-1, S-1 to S-5, I-1, I-2, V-1 to V-3, and M-1 for the program in the session.

## 2. Result

**The means exist and work for this window, with these exceptions.** The program is built as a package from pinned crates with the network blocked, refuses `unsafe` code, is tested without a screen, appears in the accessibility tree with its names, is read by Orca, takes Japanese text through IBus and fcitx5, and runs confined by `unveil(2)` and `pledge(2)` (sections 4.11, 4.12, 4.14). What does not hold or is restricted:

1. The status message of the label with the role of status is not spoken (A-4); the announce call is, and the final package uses both.
2. The check box cannot be operated through AT-SPI (T-1).
3. With the renderer that GTK chooses on this display, the window shows nothing; the package sets the Cairo renderer (R-1).
4. With the theme of the session, keyboard focus on "Save" is not visible, and the check box is below the contrast and target limits (V-2).
5. A change of the resolution to 200 % while the program runs leaves the lower part of the window below the display (V-1).
6. A restart of IBus ends the confined program; a restart of fcitx5 does not (S-7).
7. **The content of a hidden password field is not protected from a client of the accessibility interface.** The events and the screen reader give bullets. How the content is obtained is withheld for now (section 4.15) (A-6). A `GtkEntry` whose visibility is off exposes the same (section 4.16).
8. **A program under `pledge(2)` ends at the first character that is typed into a password field of GTK 4** (`mlock(2)`, which no promise allows), so the row A-6 ran without `pledge` (A-6). Two ways let the program live: the promise `error`, or a `GtkEntry` whose visibility is off in the place of the control; with either, the password is held in memory that is not locked (section 4.16).

All rows of Parts 1 to 6 and the two variants of Part 7 have been run; the coverage is in section 9, the facts that the documents need are in section 6.

## 3. Environment

The host, QEMU, the firmware, and the display of the guests are those of VT-032 (its record, section 3). The two guests of this task are:

| Guest | Made from | Used for | State |
|---|---|---|---|
| `vt017-b` | An image whose base is `vt032-build` (VT-032, step 3): the installed system with the ports tree of the release | The build (rows B) | After the stage `packages`: `rust`, `cargo-generate-vendor`, `gtk+4`, and what they need, 76 packages in all |
| `vt017-g` | An image whose base is `vt015-d` (VT-015), the Xfce session with the default service set; its base is `vt032-g` | The program in the session (all other rows) | After the stage `prototype` (Part 3): the package of the final source on top of the 281 packages of the stage `packages`, 282 packages in all; the recorded state is the one of section 4.14 |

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

The source is `source/` (`Cargo.toml`, `Cargo.lock`, `src/`); the port is `port/vt017-proto/` (`Makefile`, `crates.inc`, `distinfo`, `pkg/`). They are the commits `f09b0dd` (first), `8e745fb` (WANTLIB of the port, after the first build, section 7), `1196772` (the level 2 means and the status line, and the distinfo file that follows), and `7959d74` (Part 3: the place Start, the sets of S-1, the renderer; the distinfo file that follows). Every build of a row ran after the commit that holds the source and the port it built; the rows of this record are those of the source of `7959d74`.

**Design** (as the Handoff fixes it). The program `vt017-proto` has the modules `core` (the state and every decision of the program: the data directory, what a save writes, the messages, the parsing of a probe, the places and the sets of the confinement; no type of the toolkit) and `ui` (the window). `confine` holds the two calls and the four probes. All three forbid `unsafe` (`#![forbid(unsafe_code)]` in `main.rs`). The window has one single-line text field (accessible name "Text"), the drop-down "File" with three entries (the notes 1 to 3), the check box "Append to the file", the buttons "Save" and "Clear", and the status line; there is no menu, no file chooser, no settings, and no second window except the dialog of "Clear". "Save" writes the text as UTF-8 to the file that the drop-down names in the data directory (`$XDG_DATA_HOME/vt017-proto`, else `$HOME/.local/share/vt017-proto`; KOS-SEC-05, section 2.4, rule 1) and the status line reports the result. **The two ways of the status message** (rows A-3 and A-4): "Save" changes the text of the label whose role is `Status`; "Clear" asks in the dialog of the toolkit (`GtkAlertDialog`), clears the field, and gives the message "The text was cleared" with the announce call of the accessibility interface (`AccessibleExt::announce`, GTK 4.14 and later, medium priority) and does not change the label. The status line wraps at 40 characters, so that a longer text makes it higher and not wider (section 4.6, the variants of the text). After initialization the program calls `unveil` and then `pledge` (the crates `unveil` 0.3.2 and `pledge` 0.4.2) at a place that `core` names; the sets are in `core.rs` and are those of the final package. The probes `read`, `write`, `exec`, and `network` run after the same two calls and report each operation (row S-5). The sets in the source now are the first guess, not the result of S-1 to S-4; the trials of Part 3 replace them, and the rows B run again (section 7, item 6).

**What Part 3 changed in the source** (commit `7959d74`, made before the build of the rows B that this record states). (1) The place of the two calls: the new place `Start` is before `gtk::init`, so that the toolkit starts under the sets (S-1 asks for the earliest place that works; the trials of section 4.9 show that it works). (2) The renderer: the package forces the Cairo renderer (`GSK_RENDERER=cairo`, set in `main` before the toolkit starts), because the renderer that GTK chooses on this display calls `shmget(2)`, which no promise of `pledge(2)` allows (section 4.9). (3) The sets: the promises `stdio rpath wpath cpath unix prot_exec flock` and the eight paths of section 4.9; `core` computes the three paths of the session (the X socket of `DISPLAY`, the `Xauthority` file, the directory `at-spi` of `XDG_RUNTIME_DIR`) from the environment, and the data directory is added with `rwc`. (4) The feature `trial` gained the place `start` and the variable `VT017_ONLY` (`unveil`, `pledge`, `none`) for the probes of S-5 and the trials of S-1. The unit tests of `core` are 14 (two new ones for the paths of the session).

**Features that no package has.** `trial` (the place and the sets are given at the start, for the trials of S-1 to S-4) and `inspect` (the means of B-5, section 4.6) are Cargo features; the port builds without them (`cargo build --release` with the default features), and the dist file holds their files, which the package does not compile.

**The port.** The Makefile uses `MODULES = devel/cargo` and `CONFIGURE_STYLE = cargo` as the ports of the release tree do, `SEPARATE_BUILD = Yes`, `LIB_DEPENDS = x11/gtk+4`, and installs the program with `do-install`, because the module installs with `cargo install`. `WANTLIB` holds `${MODCARGO_WANTLIB}` and the four libraries that the program links directly (`gio-2.0`, `glib-2.0`, `gobject-2.0`, `gtk-4`): the first guess held four more (`cairo`, `gdk_pixbuf-2.0`, `graphene-1.0`, `pango-1.0`), and `lib-depends-check` reported them as "Extra" at the first build. `crates.inc` is the 66 lines of the lock file in the form of the module (name, version, license comment) and `distinfo` holds the SHA-256 and the size of each crate (copied from the distinfo files of the release tree and compared by `40-port.py`) and of the dist file of the program. The dist file `vt017-proto-0.1.0.tar.gz` is made by `40-port.py` in a fixed order with fixed times (it is made twice and compared); the service of the rig offers it and the 66 crates (`/vt-017/crates-io/NAME/VERSION/download`, the form of `https://crates.io/api/v1/crates`) and nothing else.

### 4.4 Development builds

`25-dev.py` (with `guest-dev.sh`) builds the source with cargo in the scratch guest `vt017-d`, an image on `vt017-b` made by `10-guest.py --make vt017-d` whose disk keeps what a run writes. No row runs on it; the runs find the errors of the source: `check` (`evidence/dev-check.txt`, no warning), `test` (`dev-test.txt`, 14 tests of `core`), `trial` (`dev-trial.txt`, five warnings of unused code that the feature leaves, as expected), `inspect` (`dev-inspect.txt`, section 4.6), and `x` (`dev-x.txt`, the X programs of the build host).

### 4.5 The rows B (WP-3, build)

**The rows of this section are those of the rerun for the final source** (Part 3; section 7, item 6): the runs `vt017-b-port-build-4` and `vt017-b-port-unsafe-5`, and for B-5 the run `vt017-b-b5-1`. The build is `50-build.py vt017-b build` (and `unsafe`), `guest-port.sh`, run in `vt017-b` started with `snapshot`, so that the disk state recorded after the stage `packages` stays unchanged (the checksums of the image, the variable store, and the base are compared before and after, and agree). The configuration is that of the run `privsep` of VT-032, step 3 (O-57 to O-59): `PORTS_PRIVSEP=Yes`, the `doas.conf` rules of `bsd.port.mk(5)` (and one rule each for `pkg_add` and `pkg_delete`), and `SITE_OPENBSD=` empty, so that no file comes from a mirror on the internet; root runs `make fix-permissions` once; every target is run by the account `tester` with `su`, and the framework changes to `_pfetch` for the fetch and to `_pbuild` for the rest. The rules of `pf` are those of the release (`/etc/pf.conf`, SHA-256 `479bf4f9…`; pf enabled): `block return out log proto tcp all user = 55` and the same for UDP; `_pbuild` is uid 55. The crate sites are given on the command line, `make SITES.cargo=http://10.0.2.100/vt-017/crates-io/`, because the module sets `SITES.cargo` after `/etc/mk.conf` is read.

| Row | Result | What the run shows (`evidence/port-build.txt`, `evidence/port-unsafe.txt`) |
|---|---|---|
| B-1 | Shown | The list is `evidence/crates.txt`: 66 crates, the lock file of Part 2 (unchanged by Part 3). On the host, `10-crates.py` compared each archive with the size and the SHA-256 of its distinfo file in the release tree. In the guest (run `vt017-b-port-build-4`), the targets `fetch` and `checksum` of the framework retrieved the dist file (17,974 bytes) and the 66 crates from the service of the rig as `_pfetch` (67 requests, all with status 200) and printed `(SHA256) all files: OK` (the second time as the target `extract` ran again). 61 of the 66 crates are compiled; `serde_core`, `serde_derive`, `toml_writer`, `windows-link`, and `windows-sys` stay in the lock file and are not compiled on this system, and the module needs them as sources (question 2 of Part 1) |
| B-2 | Shown | The package `vt017-proto-0.1.0.tgz` was built through the module, under `_pfetch` and `_pbuild`, with the network blocked for `_pbuild` (run `vt017-b-port-build-4`, `evidence/port-build.txt`). **Versions:** as in Part 2 (`rustc` and `cargo` 1.98.1, `gtk+4` 4.22.5, `glib2` 2.88.3p1, the binding `gtk4` 0.11.3 with `gdk4` 0.11.2, `glib` 0.22.7, `gio` 0.22.6, `pango` 0.22.6, `cairo-rs` 0.22.0, `pledge` 0.4.2, `unveil` 0.3.2). **Time** (rig clock, without the pauses of the guard): `fetch` 3 s, `extract` 1 s, `build` 131 s, `test` 1 s, `package` 5 s, the checks 19 s: 160 s in all, which is 2 % of the two hours of the limit. **The network:** the two rules that block TCP and UDP of uid 55 count 0 packets (evaluated 74 and 75 times), and the log of `pflog` has no entry of a blocked packet. **The files:** the owner of the 4,406 files of the work directory, of the program, and of the package file is `_pbuild`; the package is **249,837 bytes, SHA-256 `0ab0956a…`** (the package of Part 2, 246,539 bytes, is not used by any row of the session). `portcheck` ends with status 0 and `lib-depends-check` with `Scanning: ok` and no `Extra` and no `Missing` line. The package depends on `x11/gtk+4` and holds the program only |
| B-3 | Shown | The extracted source was given one line of unsafe code (`fn trial_unsafe() { unsafe { std::hint::unreachable_unchecked() } }` at the end of `src/ui.rs`) by `_pbuild` (run `vt017-b-port-unsafe-5`), and `make build` ended with status 2: "error: usage of an `unsafe` block" at `src/ui.rs:132:21`, "the lint level is defined here" at the attribute `#![forbid(unsafe_code)]` (`evidence/port-unsafe.txt`). The refusal does not depend on the module in which the line stands, because the attribute lies on the crate. It is a lint of the compiler and not of the ports framework; a `#[allow(unsafe_code)]` does not lift `forbid` |
| B-4 | Shown | The target `test` of the framework (`cargo test --release` of the module) ran the 14 tests of `core` as `_pbuild` in 1 second: "test result: ok. 14 passed; 0 failed". No X server ran in the build host (it has the console only), and the tests do not initialize the toolkit: `core` names no type of the toolkit. The same tests ran in the scratch guest (`dev-test.txt`) |
| B-5 | Shown | See section 4.6: the means and, for each property, whether it can be read. **The rerun for the final source** (`evidence/row-b5.txt`, run `vt017-b-b5-1`) ran in the build host `vt017-b` started with `snapshot` from its recorded state (qcow2 `f64682f9…`, variable store `7722fa3c…`, base `vt032-build` `d3124cf3…`), which the run checked before and after: unchanged. The crates were offered by the service of the rig (66 retrieved, checked, none failed); cargo built the feature `inspect` in 1 min 45 s and the five runs of the means ended as those of Part 2 (no text cut off, no overlap, no control beyond the window, no target below 24 by 24) |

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

### 4.7 The package in the session guest (stage `prototype`)

`10-guest.py vt017-g prototype` (run `vt017-g-prototype-1`, `job-prototype-g.sh`, `evidence/guest-vt017-g-prototype.txt`) delivers the package of B-2 (249,837 bytes, SHA-256 `0ab0956a…`, as the build host made it) to the session guest and installs it with `pkg_add -D unsigned` (the package is not signed; the rig has no signing key, and this is the only package of the guest that is installed so). The guest then has 282 packages. The program is `/usr/local/bin/vt017-proto`, 560,800 bytes, SHA-256 `b81dc0f8…`; every row of the session that says "package" runs this file. The stage is persistent and has its own recorded state, which the rows after it name:

| State | Value |
|---|---|
| `vt017-g.qcow2` | `0d747120…` (`0d7471200d90bc2a3c53fe4e2940d32ded8c0c9897ca61a1e728642206701bf8`) |
| `vt017-g.vars.fd` | `a8a349fc…` |
| base `vt015-d.qcow2` | `1b852318…` (unchanged) |
| base `vt032-g.qcow2` | `157d56f0…` (unchanged) |

The rows R-1 (package), A-1, T-1, S-5, and B-6 ran with the guest started from this state with `snapshot` (the checksums were compared before and after each run: unchanged). The font stage `noto-cjk` follows in Part 4 (answer 1 of the review of Parts 1 and 2); it makes a new recorded state, and the rows of Part 4 name it. Until then the session guest has no font for Japanese glyphs; Part 4 states what the guest had before the stage.

### 4.8 R-1: start and rest

The test `t-vt017.py rest` (`60-rows.py vt017-g rest-cairo-p`, `evidence/row-r1.txt`) starts the program three times to measure the time from the start of the process to the moment that the window is in the AT-SPI tree (resolution 0.5 s, the poll of the test), starts it a fourth time, lets it settle for 30 s, and reads `ps -o cputime,rss,vsz` every minute for ten minutes without any input. The display of the guest is the one of the Xfce session: Xorg with the driver `wsfb` (the framebuffer of the console) and the software renderer `swrast` for GLX, no acceleration (`AIGLX: Screen 0 is not DRI2 capable`).

| | Package (the final one: Cairo renderer, confined), run `vt017-g-rest-cairo-p-2` | The trial program, no confinement, the renderer that GTK chooses, run `vt017-g-rest-default-2` |
|---|---|---|
| Renderer (the message of GTK with `GSK_DEBUG=renderer`) | `GskCairoRenderer` | `GskGLRenderer`, on Mesa `llvmpipe` ("Not using GL: renderer is llvmpipe"; Vulkan: "not supported by the driver") |
| Time to the window | 1.10, 1.04, 1.04 s; median 1.04 s | 1.61, 1.04, 1.04 s; median 1.04 s |
| Processor time in ten minutes at rest | 0.01 s | 0.35 s |
| Resident and virtual size at the end of the rest | 73,808 and 54,560 kB | 141,196 and 133,896 kB |
| Messages | the theme parser errors of Greybird; "Locale not supported"; "Unable to acquire session bus" (confinement: the socket of the session bus is not unveiled) | the same, and "MESA: error: Failed to attach to x11 shm", repeated (13 times in the first 25 lines of the first start) |

Both ended with the program still running and answering through AT-SPI after the ten minutes. **What this shows:** the time to the window is the same at the resolution of the poll; the renderer that GTK chooses here is the GL renderer on a software GL, which uses more memory (about 2 times the resident size) and more processor time at rest than the Cairo renderer. **The difference to the first runs:** the first runs of both columns (`vt017-g-rest-cairo-p-1`, `vt017-g-rest-default-1`) were cut by a limit of 300 s that I had set in the test for the whole run; they ended with "Alarm clock" and are not used (section 7, item 11). The resident size is the size of the process (`ps`), not the memory use that M-1 states.

### 4.9 S-1: the sets of `unveil(2)` and `pledge(2)`

**The method.** `t-sets.py` (`60-rows.py vt017-g sets-…`, the runs of `evidence/row-s1.txt`) starts the trial program (the feature `trial`) with the sets that it is given, under `ktrace`, and runs the test of A-1 against it. It reads from the trace what the kernel refused: for `pledge`, the lines `PLDG` (the call, the promise, `errno 1`); for `unveil`, the calls that returned `ENOENT` (or `EACCES` when a covering path has less permission). The search adds what the program needed (real accesses first, a probe such as `access` or `stat` only when nothing else was refused), tries again, and stops when the run passes. The second phase takes each promise and each path away once, and keeps it only when the run fails without it. A run passes when: the window is in the tree, every control is in the tree, the status line reads "Ready", **no message** "Fontconfig error", "CRITICAL", "Unable to connect to the accessibility bus", or "cannot open display" appears, and the picture of the window (`xwd` of the root window, cropped) differs from the picture of an unconfined run in less than 2 % of its pixels. The picture and the messages are in the criterion because the first searches passed with **no font at all** (the tree was right, the window was 14 pixels taller or shorter, and the text was not drawn); the tree alone is not enough.

**The place.** The earliest place, `Start` (before `gtk::init`), works with the final sets (the package at this place passes A-1 and T-1). Earlier is not possible: the toolkit is not initialized before it.

**The renderer.** With the renderer that GTK chooses (`GskGLRenderer`) the search for `pledge` stops at `shmget(0, 0x54000, IPC_CREAT…)`: ktrace shows `PLDG shmget, "", errno 1`: **no promise of `pledge(2)` allows `shmget`** (the promise field is empty), so a program with this renderer cannot be pledged on this display (run `vt017-g-pledge-default-1`; it needed `flock` first). The search for `unveil` with that renderer, seeded with the eight paths of the Cairo search, passes, and all eight are kept (`vt017-g-unveil-default-seeded-1`); from scratch it did not end in a set (`vt017-g-unveil-default-1`: stopped at a fontconfig message in the first tries; section 7, item 10). The package therefore forces `GSK_RENDERER=cairo` (section 4.3), which also is the renderer of R-1 with the smaller memory.

**The final promises** (`vt017-g-pledge-cairo-2`, 9 tries; the search started from `stdio rpath wpath cpath inet unix prot_exec`):

| Promise | Needed (the call that failed without it) | Row |
|---|---|---|
| `stdio` | every call of the program | all |
| `rpath` | `open` for reading (fonts, themes, libraries) | R-1, A-1, T-1 |
| `wpath` | `open` for writing | R-1, A-1 (the start), T-1 (Save) |
| `cpath` | `mkdir` with 0700 | R-1, A-1 (the start), T-1 (Save creates the data directory) |
| `unix` | `socket(AF_UNIX, …)` to the X server and to the accessibility bus (the kernel reports the refusal as the promise `inet`: the first refusal of this call names `"inet"`) | all |
| `prot_exec` | `mprotect(…, PROT_READ|PROT_EXEC)` | all |
| `flock` | `flock(fd, LOCK_EX)` (added in the first try: the seed did not have it) | all |
| `inet` | **dropped**: the run passes without it | |

The trial does not name which library calls `mprotect` or `flock`; it names the call.

**The final paths** (`vt017-g-unveil-cairo-13`, 64 tries): the first phase added the paths that the refusals named (the log has them, one line each), the second dropped all but these, which `core.rs` fixes:

| Path | Permission | Needed for |
|---|---|---|
| `/tmp/.X11-unix/X<n>` (from `DISPLAY`) | `rw` | the connection to the X server |
| `$XAUTHORITY`, else `$HOME/.Xauthority` | `r` | the X authority file |
| `$XDG_RUNTIME_DIR/at-spi` | `rw` | the socket of the accessibility bus (the search found `…/at-spi/bus_0`; the directory is in the set, because the file name depends on the display number) |
| `/etc/fonts/fonts.conf`, `/etc/fonts/conf.d`, `/etc/fonts/conf.avail` | `r` | fontconfig; without them no font is found |
| `/usr/X11R6/lib` | `r` | the libraries of X that the toolkit opens after the start |
| `/usr/local/share/themes/Greybird` | `r` | the theme of the session (V-2 states the theme and may need `HighContrast`: a recorded addition) |
| `$XDG_DATA_HOME/vt017-proto` (the data directory) | `rwc` | what "Save" writes |

**Not needed** (added in the first phase and dropped in the second): the socket of the session bus (the message "Unable to acquire session bus" stays; the program runs without it, because the address of the accessibility bus comes from the X server), the cache of gdk-pixbuf, the directory of the input methods of GTK, `libibus` and `libFcitx5GClient` (**the input method rows I-1 and I-2 will need them or other paths; Part 4 records each addition**), the fontconfig caches in `/var/cache/fontconfig`, `/usr/local/share/fonts`, `/dev/dri`, `/dev/urandom`, `/etc/machine-id`, the icon themes, and the locale files. The messages that survive the confinement and that the search accepted: the refused creation of a directory by the input module of IBus, the shader cache of Mesa, the session bus, and the modules of GIO.

### 4.10 A-1, T-1, S-5, and B-6 with the package

**A-1** (run `vt017-g-tree-p-1`, `evidence/row-a1.txt`: the package, confined, started from the recorded state of section 4.7; `t-vt017.py tree`). The window is in the tree after 1.1 s. The application is `vt017-proto`; the frame is `VT-017 prototype`. Under it, in the order of the window:

| Control | Role in the tree | Name the program gives | Name in the tree | Actions |
|---|---|---|---|---|
| Text field | `text` (EditableText) | "Text" | "Text" | `activate` |
| Drop-down | `combo box`, with a `toggle button` inside; when open, a `list box` (action `default.activate`) with a `list` of three `list item`s | "File" | **"Note 1": the selected item, not the name that was given** | the toggle button: `click` |
| Check box | `check box` | "Append to the file" | the same | **the interface Action is there, `nActions` is 0** |
| Buttons | `button` | "Save", "Clear" | the same | `click` |
| Status line | `status bar` | "Ready" | "Ready" | none |
| Dialog of Clear | `dialog`, states `active modal showing`; the frame loses `active` while it is open | none was given | **"" (empty)** | `window.close`, `default.activate`; labels "Clear the text?" and "The text in the field is removed. The saved files stay."; buttons Cancel and Clear (`click`) |

The messages of this run: the theme parser (the file `gtk.css` of Greybird), "Locale not supported by C library. Using the fallback 'C' locale", and "Unable to acquire session bus" (section 4.9).

**T-1** (five runs, `vt017-g-operate-p-run1-1` to `run5-1`, `evidence/row-t1.txt`; each run starts the guest from the recorded state of section 4.7 and ends with no state kept; `t-vt017.py operate`). The test operates the program through AT-SPI only, with no key and no pointer: it sets the text of the field with `EditableText`, opens the drop-down with the `click` of its toggle button, selects the second entry with `Selection.selectChild(1)` of the list and `default.activate` of the list box, and presses Save with the `click` of its button; it reads the status line (assert: "Saved 35 bytes to note-2.txt") and the file (assert: the text exactly, 35 bytes, and no other file in the data directory); it opens the dialog of Clear, cancels it (assert: the text is still there), opens it again and confirms it (assert: the field is empty, the status line is unchanged, the saved file is unchanged). **33 assertions passed in each of the five runs.** The next step, to set the check box, stops: the check box offers the Action interface with **no action** (`nActions` 0, on the node and on its children), so **the check box cannot be operated through the actions of AT-SPI**. The Handoff prohibits a key or a pointer in T-1 instead of an action, so the test stops there ("STOP at the first anomaly"), and what the check box decides ("Save" appends or replaces) is not run through the interface; the 14 tests of `core` (B-4) show it for the logic.

**S-5** (the probes, run `vt017-g-probes-p-6`, `evidence/row-s5.txt`). The program has four probes that run after the two calls: `read` (opens `/etc/hosts`), `write` (creates `/tmp/vt017-probe`), `exec` (runs `/usr/bin/id`), and `network` (connects to 127.0.0.1 port 9, where the rig has a listener). The runs are made for four variants: the package, the trial program with both calls (as the package), with `unveil` only, and with `pledge` only; each under `ktrace`. Which of the two refused the probe:

| Probe | Package | Both calls | `unveil` only | `pledge` only |
|---|---|---|---|---|
| `read` `/etc/hosts` | **refused by `unveil`**: `open` returns `ENOENT` ("No such file or directory") | the same | the same | **not refused**: 35 bytes read (the promise `rpath` allows it) |
| `write` `/tmp/vt017-probe` | **refused by `unveil`**: `ENOENT`; no file made | the same | the same | **not refused**: the file was made (5 bytes) (`wpath`, `cpath`) |
| `exec` `/usr/bin/id` | **refused by `unveil`** ("No such file or directory"); no `PLDG` line | the same | the same | **refused by `pledge`**: `fork`, the promise `proc`, `errno 1`, then SIGABRT (status 134) |
| `network` connect to 127.0.0.1:9 | **refused by `pledge`**: `socket`, the promise `inet`, `errno 1`, SIGABRT (status 134, "Abort trap (core dumped)") | the same | **not refused**: "connected to 127.0.0.1 port 9" | **refused by `pledge`**: the same line |

So the two calls cover each other: the file operations are stopped by `unveil` and not by `pledge` (the promises `rpath wpath cpath` allow them), and the network is stopped by `pledge` and not by `unveil` (which knows paths only). The exec probe is stopped by `unveil` in the package; whether `pledge` would stop it after that is shown by the variant `pledge` only (the call `fork` needs `proc`). **What a refusal looks like:** an `unveil` refusal is an error the program can handle (the probes print it); a `pledge` refusal is SIGABRT of the process, with the call and the promise in the `ktrace` record (`PLDG`). **What the system reports:** the kernel writes one line to the terminal of the process, `vt017-proto[PID]: pledge "inet", syscall 97` (and for the exec probe `pledge "proc", syscall 2`), and the shell adds "Abort trap (core dumped)"; the line is in the typescript of `script(1)` (a second run of each probe; the first run of the probes had an empty typescript because `script -c` returns before the command ends, section 7, item 13). The line is **not** in `dmesg` and **not** in `/var/log/messages` (the run prints both after the probes, and no line names the pledge abort or the program); the `ktrace` record has the line `PLDG` with the call and the promise. The run did not start a program without a terminal (from a desktop launcher); by what it shows, the terminal is the only place that the line reaches, and what a user of a launcher sees of a refusal is **Not determined** here (the status 134 of the process and the record of `ktrace` are what remain).

**B-6** (`vt017-g-b6-p-env-1`, `evidence/row-b6.txt`; the run before it, `vt017-g-b6-p-1`, is the one that failed, section 7, item 12). The job runs in the session guest without a sign-in at the screen of the display manager (the job starts as root, and `su -l tester` runs the test; the log shows no process of `tester` before it and none after it). The test `t-b6.sh` starts, as `tester` in a shell with no `DISPLAY`, no `DBUS_SESSION_BUS_ADDRESS`, and no `XDG_RUNTIME_DIR`: (1) a session bus, `dbus-run-session`; (2) `Xvfb :99 -screen 0 1366x768x24 -nolisten tcp` (the X server without a screen, in the base system); (3) `/usr/local/libexec/at-spi-bus-launcher --launch-immediately`, which the session bus starts through `org.a11y.Bus` (it answered after 0 s); the bus of AT-SPI is a socket in a directory of the test (`…/at-spi/bus`), `XDG_RUNTIME_DIR` is that directory; and (4) `t-vt017.py tree` of A-1 against the package (`GSK_RENDERER=cairo` is the package's own). **The tree is the same as in the session of A-1**: the two files of the tree (without time and process numbers) have 111 lines each and `diff` shows no difference. **What the test needs besides Xvfb and the session bus of the base system:** `at-spi2-core` (the launcher `at-spi-bus-launcher` and the registry `at-spi2-registryd`, which the bus starts), `py3-atspi` (the Python binding that `t-vt017.py` uses), `python3`, and the fonts and the theme of the program (the window of the package needs `Greybird`, section 4.9). The session guest has them (`evidence/guest-vt017-g-packages.txt`). **Not determined:** whether the build host `vt017-b` has `at-spi2-core` and `py3-atspi` as well; I did not read its package list for these two in this part (level 2 of B-5 uses neither), so I state no difference between the two guests. **One difference of the test:** Xvfb has no `AT_SPI_BUS` property on the root window (`xprop` says "no such atom"; the launcher is not started by the desktop), and the confined program does not reach the session bus (not unveiled), so the program cannot find the bus; the test gives the address with `AT_SPI_BUS_ADDRESS`. The first run with the package and without that variable ended with "not found within 60 s: application vt017-proto" (`vt017-g-b6-p-1`). The test of the unconfined trial program in the same setup passed without the variable (`vt017-g-b6-1`: the program uses the session bus), so the variable is the effect of the confinement and not of the display.


### 4.11 Part 4a: the scenes, the final sets, and the final package

The order was: every search with the trial program first, then one fix of the sets, then one build of the final package (commits `236aceb` for the source and its distinfo, made before that build, and `0bf0cdf`). A run that served a search gives no result of a row.

**The scenes (rows S-2 to S-4).** The search of section 4.9 was run again from the sets of S-1, with one of these in use: Orca (the criterion also asks that Orca spoke the title of the window), IBus, and fcitx5 (the keyboard of the rig types "nihongo" and converts it; the text field holds 日本語, read through AT-SPI). Paths and promises that the search found, besides those of S-1:

| Scene | Promises the search kept | Paths the search added and kept |
|---|---|---|
| Orca | `stdio rpath wpath cpath unix` (`prot_exec` and `flock` were not needed; why S-1 needed `prot_exec` and this scene did not is not explained) | none |
| IBus | `stdio rpath wpath cpath unix prot_exec proc` | the socket of the session bus and of the bus of IBus (`rw`), `/usr/local/lib/gtk-4.0/4.0.0/immodules`, `/usr/local/lib/libibus-1.0.so.4.5`, `/etc/machine-id`, and the home directory (`r`) |
| fcitx5 | `stdio rpath wpath cpath unix prot_exec` | the socket of the session bus, the module directory, `/usr/local/lib/libFcitx5GClient.so.0.0`, `/var/cache/fontconfig` (`rw`) |

**What the package fixes, and why** (`source/src/core.rs`). The first call of `pledge(2)` has `stdio rpath wpath cpath unix prot_exec flock proc`: the union of S-1 and the scenes (`proc` is for the client library of IBus, which checks with `kill(pid, 0)` that the daemon lives; `flock` is from S-1). The paths differ from what the searches found as follows:

**What `proc` allows** (pledge(2) of the release) beside the call that needs it: `fork` and `vfork`, `kill` of other processes of the user, `getpriority` and `setpriority`, `setrlimit`, `setpgid`, and `setsid`. It does not allow `execve`, which needs `exec`. The second call of `pledge(2)` removes it.

| The search found | The package names | Why |
|---|---|---|
| `/usr/local/share/themes/Greybird` | `/usr/local/share/themes` | The user chooses the theme; the program cannot know its name when it is built |
| nothing (the fonts of packages were dropped) | `/usr/local/share/fonts` | Without it Japanese text is drawn as boxes (below) |
| the names of the two bus sockets | the sockets named by `DBUS_SESSION_BUS_ADDRESS` and by the file of IBus in `~/.config/ibus/bus` | The names are chosen when the daemons start; the program reads them before it confines itself |
| the home directory (IBus) | `~/.Xauthority` and `~/.config/ibus/bus` | Narrower; the control run of the cost trials passes with these |

A path that a system does not have is left out; this is decided for every path before the first `unveil(2)`, because a path that is not yet unveiled does not exist afterwards. The two library paths carry the version numbers of the packages of this release.

**What the dropped paths cost** (the sets of the package, one path taken away or added; `cost-ibus`, `cost-orca`, `cost-hc` of `60-rows.py`):

| Path | With IBus or Orca | What the program cannot do without it |
|---|---|---|
| `/usr/local/share/fonts` | the text field with Japanese text differs in 6 % (IBus) and 15 % (Orca) of its pixels | show Japanese text: each character is a box. The text is still entered and read through AT-SPI |
| `/usr/local/share/themes` | the window differs in 100 % of its pixels | draw its window with the theme of the session. Under the theme `HighContrast`, which GTK holds itself, nothing differs |
| `/usr/local/share/icons` (added) | no difference | nothing that this window shows (not in the package) |
| `/usr/local/share/locale`, `/usr/share/locale` (added) | no difference | nothing that this window shows; the program runs in the `C` locale (its own message says so) (not in the package) |
| `/etc/machine-id` | IBus converts nothing | enter Japanese text with IBus |

The pictures of the first scene searches were cut from the root window, which did not show a missing glyph under the compositing window manager; the cost trials read the window itself (`xwd -id`). The searches' decisions on fonts therefore do not rest on their pictures; the row on fonts above does.

**Row S-6, the second call** (`later-none`, `later-orca`, `later-ibus`, `later-fcitx`): with the operations of T-1 and the added step of the check box, the promises `stdio rpath wpath cpath` are enough once the window is shown, the same in all four scenes; `rpath`, `wpath`, `cpath` are each needed (without one the run fails), `unix`, `prot_exec`, `flock`, and `proc` are not. The package makes the second call with these four.

**The added step of the check box.** `Component.grabFocus()` returns an AT-SPI error for every element of this window (check box, text field, Save), so the focus cannot be moved through AT-SPI. The step moves it with Shift+Tab of the keyboard of the rig (four presses), then Space and Save: the file holds the text twice.

**The package** (run `vt017-b-port-build-5`, `evidence/port-build.txt`; B-3 again: `vt017-b-port-unsafe-6`, `evidence/port-unsafe.txt`, the added `unsafe` line is refused). 261,501 bytes, SHA-256 `368a2b1a…`. During the build step the data size of every `rustc` process was read every 2 s: the highest was **1,704,896 kB, in `gtk4`** (`gio` 928,076, `glib` 516,616, `gdk4` 324,752). This is above the 1536M (1,572,864 kB) of the class `staff` and of the class `kulea` of the product; the build ran in `pbuild`, and a build under 1536M was not tried. The build host has 76 packages; of what the run of B-6 uses, it has `dbus` and `python` but **not `at-spi2-core`, `py3-atspi`, or `py3-gobject3`**.

**The session guest.** The stage `prototype` installed this package (`vt017-g-prototype-2`, `evidence/guest-vt017-g-prototype.txt`, 283 packages). The recorded state is `vt017-g.qcow2` `a8766860…`, `vt017-g.vars.fd` `ccbbf291…`.

**Runs that were repeated.** The host was restarted during one cost run, which was deleted and run again. One cost run (`vt017-g-cost-ibus-9`) failed in its unconfined reference run, because the heat guard paused the guest while the host typed; it was run once more and passed.

### 4.12 Part 4b: the rows with the final package

Every row of this section ran once with the final package of section 4.11 (`368a2b1a…`; the session rows from the recorded state `vt017-g.qcow2` `a8766860…`, `vt017-g.vars.fd` `ccbbf291…`). Its results replace those of sections 4.5, 4.8, and 4.10 for this package.

**Rows B.** B-2 and B-4: the build of section 4.11 (`evidence/port-build.txt`): the dist file (20,854 bytes) and the 66 crates retrieved from the service of the rig only; `build` 145 s of the clock of the rig, all targets and checks about three minutes; the two rules that block TCP and UDP of uid 55 count 0 packets; `test`: 18 passed; `portcheck` status 0. B-3: `evidence/port-unsafe.txt`, "error: usage of an `unsafe` block". B-5: `evidence/row-b5.txt`, run `vt017-b-b5-2`, the build host from its recorded state (`vt017-b.qcow2` `f64682f9…`); the widget tree now holds the two visible labels beside the text field and the drop-down. B-6: run `vt017-g-b6-p-final-1` (`evidence/row-b6.txt`), the package on `Xvfb` with the address of the accessibility bus handed to it as in section 4.10; the names are the same as in A-1. The build host lacks `at-spi2-core`, `py3-atspi`, and `py3-gobject3` for this run.

**A-1** (`vt017-g-tree-p-2`, `evidence/row-a1.txt`). The names in the tree are the names that the program gives for the text field, the check box, the two buttons, the status line, **and the drop-down, "File"** (the relation with its visible label; in section 4.10 it was named by the selected item). The dialog of "Clear" still has the empty name; the check box still has the interface Action and no action.

**T-1** (five runs `vt017-g-operate-p-b1-1` to `b5-1`, `evidence/row-t1.txt`). In all five every control but the check box is operated through AT-SPI, asserted, and the saved text confirmed by the file; the rule of the row stops at the check box (no action). **The step outside the rule**, in all five: `Component.grabFocus()` raises an AT-SPI error for every element, so the focus goes to the check box with Shift+Tab of the keyboard of the rig; Space checks it; the second Save appends, and the file holds the text twice (70 bytes).

**S-5** (`vt017-g-probes-p-final-1`, `vt017-g-s5-entry-1`, `evidence/row-s5.txt`). With the package: `read`, `write`, and `exec` are refused with "No such file or directory", `network` ends the process (`pledge "inet"`, status 134). The variants "both calls", "`unveil` only", "`pledge` only" use the sets of section 4.9 (not those of the package): they show which of the two calls refuses. The probes run after the first call and before the second, so the first set of the package still allows `proc`; `execve` needs `exec`, which no set has. **Started without a terminal** by two autostart entries of the Xfce session (`network`, and `read` as a sign that the entries run): **the user sees nothing**: no window, no notification (the capture of the display), no line in `~/.xsession-errors`; the administrator finds nothing in `dmesg` or `/var/log/messages`. What remains is the file `vt017-proto.core` (about 22 MB) in the home directory of the user. The output of the `read` probe does not appear in a file that was looked at.

**R-1** (`vt017-g-rest-default-final-1`, `rest-cairo-p-final-1`, `evidence/row-r1.txt`). Cairo (package): window after 0.5 to 0.6 s, 0.02 s of processor time in ten minutes at rest, 68,100 kB resident. Default renderer (GL on `llvmpipe`, trial program, unconfined): 1.0 to 1.6 s, 0.36 s, 140,896 kB resident. These hold for a display without acceleration; a display with acceleration is not observable in the rig. **Added in Part 5:** with this default renderer the window shows nothing on the display (section 4.14); no capture was looked at in this part.

**A-2** (`vt017-g-a2-p-1`, `evidence/row-a2.txt`; Orca 50.2 on the session of section 4.11). Tab goes through Text, File, the check box, Save, Clear, and back to Text; Shift+Tab goes back. Orca says for each: "Text text.", "File combo box Note 1. opens popup", "Append to the file check box not checked.", "Save button.", "Clear button.".

**A-3 and A-4** (`vt017-g-a34-p-1`, `evidence/row-a34.txt`; keyboard only). **A-4:** Space on "Save": the status line reads "Saved 35 bytes to note-1.txt" and Orca says only "space"; the message is not in the transcript, with the focus unmoved. **A-3:** Space on "Clear" opens the dialog (Orca says the question, the text, and "Cancel button"); Space on "Clear" of the dialog: Orca says "space", "VT-017 prototype", "frame", **"The text was cleared"**, "Clear", "button." — the message of the announce call (medium priority) is spoken, while the focus returns to the button. The comparison without confinement (`vt017-g-a34-x-1`, no result of a row) gives the same transcript for both.

**Correction (2026-12-22, after the review of Part 4).** The record first gave A-3 as "Not determined" and said that the message was not in the transcript. That was wrong: the line of the evidence file is long, the message stands after the part that was read, and it was not read to its end. The evidence file and the run are unchanged; only the statement was wrong.

**I-1 and I-2** (`vt017-g-i1-p-1`, `vt017-g-i2-p-1`, `evidence/row-i1.txt`, `row-i2.txt`). In the Xfce session, the package confined, with `GTK_IM_MODULE` and `XMODIFIERS` set for the method: IBus (ibus-anthy 1.5.17, anthy 9100h, module `libim-ibus.so`) and fcitx5 5.1.11 (fcitx-anthy 5.1.5, fcitx-gtk 5.1.3, module `libim-fcitx5.so`; the session starts `fcitx5` by itself, and Ctrl+Space selects the engine). Typed "nihongo" with the keyboard of the rig: with Enter, "にほんご", with Space and Enter, "日本語"; both read through AT-SPI and from `note-1.txt` (UTF-8). The captures of the candidate window (kept in the work area) show the candidates 日本語, にほんご, ニホンゴ with Japanese glyphs for both methods.

**S-2 to S-4 and S-6** are the table of section 4.11; A-2, I-1, and I-2 ran confined with those sets and the second call.

### 4.13 Part 5a: status messages (A-5), services after the second call (S-7), and two trials

These ran with the **trial program** of the committed source (the five means of "Save" chosen by `VT017_MEANS`; the package keeps the label only). No result of this section is a result of the package.

**A-5** (`vt017-g-a5-conf-2`, confined with the sets of the package and both calls; `vt017-g-a5-free-1`, without confinement; `evidence/row-a5.txt`). Orca 50.2 runs, the focus is on "Save" and stays there, Space. The listener is a process of the test that registers for the object events and the window events of AT-SPI. Both runs give the same:

| Means | Event of AT-SPI that the listener receives | In the transcript of Orca |
|---|---|---|
| The label with the role of a status, its text changed | `object:property-change:accessible-name` (and `children-changed:add`); no `text-changed` event | **no** (only "space") |
| The announce call, medium priority | `object:announcement`, priority 1, with the message | **yes** |
| The announce call, high priority | `object:announcement`, priority 2, with the message | **yes** |
| A label with the role of an alert, its text changed | as for the status label | **no** |
| A desktop notification of the application (the one further means: the help of Orca names notifications) | events of the window of `xfce4-notifyd` | **yes** ("Notification Saved 35 bytes to note-1.txt") |

**The settings of Orca.** Live region support is on by default (`live-regions`, `enableLiveRegions`, default true, from `live_region_presenter.py`); the account has no settings of its own (nothing below `/org/gnome/orca/` in dconf, no `~/.local/share/orca`). No setting was changed. From the sources of the package: an announcement event is spoken as it comes (`scripts/default.py`); a change of a live region is spoken only for a `text-changed:insert` event of an object that has the attribute `container-live` (`live_region_presenter.py`, `ax_utilities_role.py`). The events above show that GTK 4.22.5 sends no `text-changed` event for the label; that the label also lacks `container-live` was not read.

**What it gives to A-3 and A-4** (H-003-05, section 14.4, item 1): with the focus unmoved, the status label is not spoken (A-4 stays "Shown not to hold") and the announce call is spoken.

`Component.grabFocus()` raises the same error **without confinement** (`vt017-g-a5-free-1`: the text field, the check box, "Save").

**S-7** (`vt017-g-s7-*`, `evidence/row-s7.txt`; the trial program with the sets of the package, under `ktrace`).

| Service | The program | The service for it afterwards |
|---|---|---|
| Orca started with the window shown | lives | works (the controls are spoken) |
| fcitx5 stopped and started again | lives | works (hiragana to kanji) |
| IBus (`ibus-daemon`) stopped and started again, sets of the package | **killed**: `pledge "proc"`, `kill(2)` | — |
| the same, second set + `proc` | **killed**: `pledge "inet"` | — |
| the same, second set + `proc unix` | lives | **no**: "Could not connect: No such file or directory" (the new socket is not unveiled) |
| the same, second set + `proc unix`, path `/tmp` `rw` | lives | works |
| the same, second set + `proc unix`, the daemon started with a fixed directory for its socket (`--address=unix:dir=...`, at both starts) and that directory `rw` | lives | works |

The daemon of the release, as the session starts it, puts its socket below `/tmp` under a new name at each start. To keep IBus the program therefore needs `proc` and `unix` in the second set **and** either all of `/tmp` or a session that fixes the directory. The first set already holds `proc` and `unix`; the paths are fixed at the first call and cannot be added later.

**The finding, and the three ways** (decided in the review of Part 5a: the final package takes (c)):

| Way | What the program keeps | What it costs |
|---|---|---|
| (a) `proc unix` in the second set, `/tmp` `rw` | lives through a restart of IBus | the second call removes only `prot_exec` and `flock`; every file and socket below `/tmp` that the account may open is open to the program from the first call on |
| (b) `proc unix` in the second set, one directory `rw`, which the session fixes for the daemon | the same | the same for the promises; the paths stay narrow; it rests on a setting of the session that no document specifies |
| (c) the sets as they are | — | a restart of `ibus-daemon` ends the program without a message and leaves a core file that holds what was typed |

**S-5, the promise `error`** (`vt017-g-probe-error-1`, `evidence/row-s5-error.txt`): with `error` added to the first set, the probe `network` receives "Function not implemented" (`ENOSYS`) from `socket(2)`, the program prints it and ends with status 0; no core file.

**What a kill leaves** (`vt017-g-core-1`, in `evidence/row-s7.txt`: the IBus restart with the test text in the field): a file `vt017-proto.core` in the working directory of the program, mode `-rw-------`, owner `tester`, 27,925,664 bytes. **The text that was in the field can be read in it**: one search finds the test text (UTF-8) 3 times. (The S-5 runs of section 4.12 typed no text.)

**The build in the class `staff`** (`vt017-b-port-staff-1`, `evidence/port-staff.txt`): the port without privilege separation, so that `make build` runs as `tester` in `staff` with the command and the environment of the module. **It fails**: "memory allocation of 96 bytes failed" while `rustc` compiles `gtk4`; the highest sampled data size is 1,568,992 kB, the limit of the class 1,572,864 kB (1536M).

**The captures** of the candidate windows of I-1 and I-2 (runs of section 4.12, the guest only, viewed): `evidence/i1-candidates.png`, `evidence/i2-candidates.png`. The runs of R-1 took no capture of the window; the next run of R-1 takes one.

### 4.14 Part 5b: the final package and every row with it

**What changed for the final package** (answer (c) of the review of Part 5a). "Save" sets the status label and also makes the announce call with medium priority (rows A-5). Nothing else of the program changes; the sets are those of Part 4. The other means of A-5 are compiled only into the trial program and the tests. The source was committed before the build (`f7803f0`). A fault of the level-2 program, found during the rows V (below), was fixed after them in `inspect.rs` (`443e8c5`); that file is compiled only with the feature `inspect` and is part of the dist file.

**The package.** The session rows ran with the package of run `vt017-b-port-build-6` (261,276 bytes, SHA-256 `2ee58d34…`, from `f7803f0`), installed by the stage `prototype` (`evidence/guest-vt017-g-prototype.txt`): the program is `/usr/local/bin/vt017-proto`, 586,592 bytes, SHA-256 `e0504cd3…`; the recorded state is `vt017-g.qcow2` `6cbea91f…`, `vt017-g.vars.fd` `a558abb7…`, and every session row started from it with `snapshot`. The fix of level 2 changed the dist file, so the package was built again from `443e8c5` (run `vt017-b-port-build-7`, 261,269 bytes, SHA-256 `35deabd3…`). **It holds the same files as the package that the session rows ran with:** the program is byte-identical (`e0504cd3…`), so is `+DESC`, and `+CONTENTS` differs in its time stamp (`@ts`) alone. I did not run the session rows again for this package.

**Rows B** (`evidence/port-build.txt`, `port-unsafe.txt`, `row-b5.txt`; the build host from `vt017-b.qcow2` `f64682f9…`, `vt017-b.vars.fd` `7722fa3c…`). Run `vt017-b-port-build-7`: the dist file (21,869 bytes) and the 66 crates retrieved from the service of the rig only; `build` 133 s of the clock of the rig; `test`: 19 passed; `portcheck` status 0; the two rules that block TCP and UDP of uid 55 count 0 packets; the highest data size of `rustc` was 1,680,864 kB, in `gtk4` (above 1536M, as in section 4.11). B-3: `vt017-b-port-unsafe-8`, the added `unsafe` line is refused. B-5: `vt017-b-b5-4`, on `Xvfb` with the default theme of GTK: in each variant no text cut off, no overlap, nothing outside the window, no small target; 3 contrast values below the limit and 1 not read. B-6: run `vt017-g-b6f-1` (`evidence/row-b6.txt`), the package on `Xvfb` with the address of the accessibility bus handed to it (section 4.10); its summary lines are the same as those of A-1.

**Rows that read as in Part 4.** A-1 (`vt017-g-a1f-1`), A-2 (`a2f`), T-1 (five runs `t1f1` to `t1f5`), S-5 (`s5f`, `s5e`), I-1 (`i1f`), I-2 (`i2f`): the assertions, refusals, spoken texts, and results are those of section 4.12, line for line (times and process numbers aside). The dialog has no name; the check box has no action, so T-1 stops at it and the added step with the keyboard passes outside the rule.

**A-3 and A-4** (`vt017-g-a34f-1`, `evidence/row-a34.txt`; the message lines read whole). Space on "Save", the focus on "Save": Orca says "space", **"Saved 35 bytes to note-1.txt"**, once. After "Clear" of the dialog Orca says **"The text was cleared"**. So the final package gives the message of "Save" with the focus unmoved, by the announce call (A-3). This run cannot say anything about A-4: both means are in the package, and what is spoken is the announcement. The result of A-4 (the label with the role of status is not spoken) rests on the runs with the label alone: the trial program with the final sets (section 4.13) and the package of Part 4.

**S-7 with the final package** (`s7f-orca`, `s7f-ibus`, `s7f-fcitx`; `evidence/row-s7-package.txt`; the window shown, the second call made).

| Service | The program lives | The service works for it afterwards | What ktrace shows |
|---|---|---|---|
| Orca, started | yes | yes (says the controls at Tab) | no refusal |
| IBus, daemon stopped and started again | **no** (SIGABRT) | — | `pledge`: `kill`, "proc". A core file of 28,281,008 bytes, readable by its owner only, holds the test text three times |
| fcitx5, stopped and started again | yes | yes (converts again) | no refusal |

**S-7 with the promise `error`** (H-003-05, section 14.5; trial program; `s7e-1`, `s7e-2`, `evidence/row-s7-error.txt`). The sets of the package, except that both calls also have `error`. **A difference from the words of section 14.5:** `error` must be in the first set too, because the second call can only reduce (`pledge(2)` answers `EPERM` otherwise), and `GSK_RENDERER=cairo` and the trial switch `VT017_FIXED=1` are set.

| Question | Result (`s7e-2`) |
|---|---|
| Does the program live? | Yes, through the stop and the new start of `ibus-daemon` |
| What does the client library do with the refusal? | `kill(2)` is refused three times within 33 ms (the record of ktrace), and nothing is refused after that; the program used 0.00 s of processor time in the next 60 s. The library wrote no message |
| Does the window still take text from the keyboard without the input method? | Yes: "abc" arrives. A second "nihongo", Space, Return arrives as `nihongo ` without a conversion: the input method does not come back |
| Is a core file written? | No |

`_NET_ACTIVE_WINDOW` read 0 after the restart in both runs, although the typed text reached the field; the cause is not determined. The first run (`s7e-1`) got as far as the 60 s after the restart (the program lived, 0.00 s) and then failed because of my test, which asked `xwininfo` for the window 0; `xwininfo` waits for a click then. I changed the test and ran it once more. The final package does not use `error`.

**R-1** (`r1c`, `r1d`, `evidence/row-r1.txt`; `lookd`, `lookc`, `evidence/row-r1-look.txt`; captures `evidence/r1-cairo.png`, `r1-default.png`).

| | Package: Cairo renderer, confined | Trial program, not confined: the renderer that GTK chooses (`GskGLRenderer` on `llvmpipe`) |
|---|---|---|
| Time to the window in the tree, three starts | 0.57, 0.53, 0.53 s | 1.60, 1.04, 1.55 s |
| Processor time in ten minutes at rest | 0.03 s | 0.36 s |
| Resident size at the end of the rest | 68,064 kB | 140,752 kB |
| **What the window shows** | the controls (the picture of the window has 193 colours) | **nothing** (one colour, 30 s after the start and after input) |

**With the renderer that GTK chooses, the program draws nothing on this display.** It still works: text typed with the keyboard is in the field, the check box is checked by Space, and AT-SPI answers with the whole tree. 239 of its 245 messages are `MESA: error: Failed to attach to x11 shm`; that the two are connected is my inference. The same message is in the runs of Parts 3 and 4, and no capture was looked at then. The times and sizes of the right column are therefore those of a program that shows no content. **It follows for testing that a test that reads AT-SPI only passes on a window that shows nothing.**

**V-1: a text size of 200 %** (`v1f`, `evidence/row-v1.txt`; captures `evidence/v1-*.png`). Two settings of the Xfce profile (channel `xsettings`), each on its own: the font of the interface (`/Gtk/FontName`, "Sans 12" to "Sans 24") and the resolution (`/Xft/DPI`, 96 to 192). 

| | While the program runs | Before the start |
|---|---|---|
| Window, font "Sans 24" | grows from 420 × 176 to 420 × 252 pixels | 420 × 252 |
| Window, resolution 192 | the same | 420 × 252 |
| Controls and labels in the tree (8) | all inside the window, none on another | the same |
| "Save" | writes the file | writes the file |
| Window on the display | **with the resolution, moved down: 39 pixels, with the status line, below the lower edge** (both runs; measured in the second); with the font it moved down too and stayed on the display | wholly on the display |

Level 2 in the session, with each of the two settings: no text cut off, no overlap, nothing outside the window, no target below 24 × 24. Why the window is placed lower after a change while it runs is not determined. **The display of the guest is 1360 by 768**, not the 1366 by 768 of AX-003 (level 2 assumes 1366). **What else shows at 200 %,** outside the program: the names of the desktop icons are cut off ("Ho", "File"), the title in the panel is cut off, and with the resolution the two lines of the panel clock touch.

**V-2: the high contrast theme** (`v2f`, `evidence/row-v2.txt`; captures `evidence/v2-*.png`). Set with `/Net/ThemeName` of the same channel; no `GTK_THEME`. GTK reads the theme name `Greybird` under the profile as it is and `HighContrast` after the setting. The window takes the theme while the program runs and before its start (the picture differs in 100 % of its pixels), has its eight controls and labels inside the window, none on another (420 × 196 pixels under `HighContrast`, 420 × 176 before), and "Save" works.

| Level 2 in the session, contrast against the window (limit 4.5 for text, 3 for a component) | `Greybird` | `HighContrast` |
|---|---|---|
| Text of the labels | 7.01 to 1 | 13.88 to 1 |
| Check box: border, fill | **1.77**, 1.28 | 5.68, 1.02 |
| Buttons "Save" and "Clear": border | not read (no color node) | 4.05 |
| Drop-down: border, "fill" | 0.00, 7.01 (the fill reads as the color of text: it is probably the arrow) | 4.05, 13.88 |
| Components below the limit / not read | 1 / 3 | 0 / 1 |
| Targets below 24 × 24 (AX-012) | **1: the check box, 396 × 23** | 0 |

The text of the text field is not read: the field is empty. GTK prints parser errors for the style sheet of `Greybird` at each start.

**The focus indicator** (judged from the pixels around "Save" in the captures of four runs of V-2: `v2f-1`, `v2x`, `v2y`, `v2f-2`; the runs `v2x` and `v2y` read the error of level 2):

| "Save" has the keyboard focus | Runs with a visible ring |
|---|---|
| Theme of the session (`Greybird`) | **0 of 4** |
| `HighContrast`, set while the program runs | **0 of 4** |
| `HighContrast`, set before the start | 3 of 4 |

Under `Greybird` the check box also looks the same before and after it gets the focus (V-3, the pictures of "Focus to the check box"). Why one run under `HighContrast` shows no ring is not determined.

**V-3: animations switched off** (`v3f`, `evidence/row-v3.txt`; captures `evidence/v3-*.png`). The setting is `/Gtk/EnableAnimations` = 0 (the property does not exist in the profile and was created; the name is in `libgtk`); GTK then reads "animations false". The means: `xwd` of the window as fast as it returns (about 110 pictures a second), from 1 s before a key to 2 s after it; the pictures of one control that are neither the first nor the last are counted.

| Transition | Animations on | Off, set while running | Off, set before the start |
|---|---|---|---|
| Space checks the check box | **13 pictures between, 392 ms** | 0 | 0 |
| Focus to the check box, focus away from it, Space on "Save" | 0 | 0 | 0 |

The check box is the one place where this window animates, and the setting stops it, in a running program too. The other transitions show no animation in any setting. A dialog, the list of the drop-down, and scrolling were not recorded, and an animation shorter than about 10 ms would be missed.

**M-1: resident memory** (`m1c1` to `m1d3`, `evidence/row-m1.txt`; each run a first start from the recorded state, the program read 30 s after its start; the range of three runs).

| Reading | Cairo renderer (package) | Default renderer (trial program, not confined; shows nothing, see R-1) |
|---|---|---|
| The program, resident size (`ps`) | 67,864 to 68,040 kB | 135,684 to 135,988 kB |
| Active real memory of the session (`top`), without the program | 329 to 330 MB | 331 MB |
| The same, with the program | 367 to 368 MB (**38 MB more**) | 432 to 433 MB (**101 to 102 MB more**) |
| `vmstat` avm, without and with | 329 to 330, and 367 to 368 MB | 330, and 431 to 432 MB |
| Resident sizes of the other processes added up (80 processes), without the program | 667,288 to 670,884 kB | 671,080 to 672,516 kB |

The sum of resident sizes leaves out the processes of the test, and by a mistake of mine also their children, of which the program is one: the sum read "with the program" (668,896 to 674,332 kB) does not hold the program and is not the memory of the session with it.

**The final sets** (rows S-1 to S-4 and S-6; `source/src/core.rs`, `confine.rs`).

| Promise | First call | Second call | The row that needs it |
|---|---|---|---|
| `stdio` | yes | yes | S-1: every row |
| `rpath` | yes | yes | S-1: A-1, T-1; after the window too (S-6) |
| `wpath`, `cpath` | yes | yes | S-1: T-1 ("Save", the data directory) |
| `unix` | yes | no | S-1: the X server and the accessibility bus; S-3, S-4: the buses |
| `prot_exec` | yes | no | S-1, S-3, S-4 |
| `flock` | yes | no | S-1 |
| `proc` | yes | no | S-3: the client library of IBus (`kill(pid, 0)`) |

| Path | Permission | The row that needs it |
|---|---|---|
| `/tmp/.X11-unix/X<n>` (from `DISPLAY`) | `rw` | S-1: every row |
| `$XAUTHORITY`, else `$HOME/.Xauthority` | `r` | S-1 |
| `$XDG_RUNTIME_DIR/at-spi` | `rw` | S-1: A-1, T-1; S-2 |
| the data directory `$XDG_DATA_HOME/vt017-proto` | `rwc` | T-1 |
| `/etc/fonts/fonts.conf`, `/etc/fonts/conf.d`, `/etc/fonts/conf.avail` | `r` | S-1 |
| `/usr/X11R6/lib` | `r` | S-1 |
| `/usr/local/share/themes` | `r` | S-1, V-2 |
| `/usr/local/share/fonts` | `r` | I-1, I-2: Japanese text |
| the socket of `DBUS_SESSION_BUS_ADDRESS` | `rw` | S-3, S-4 |
| the socket of the bus of IBus (from its file) | `rw` | S-3 |
| the directory `ibus/bus` of the configuration | `r` | S-3 |
| `/usr/local/lib/gtk-4.0/4.0.0/immodules` | `r` | S-3, S-4 |
| `/usr/local/lib/libibus-1.0.so.4.5` | `r` | S-3 |
| `/usr/local/lib/libFcitx5GClient.so.0.0` | `r` | S-4 |
| `/etc/machine-id` | `r` | S-3 |
| `/var/cache/fontconfig` | `rw` | S-4 |

**Runs that were repeated, and why.** (1) `s7e`: above. (2) `v1` and `v2`: in the first runs the level-2 program stopped with a panic under `Greybird` (status -6) before it printed the contrast; two further runs of `v2` (`v2x`, `v2y`) read the error: `src/inspect.rs:441`, a byte range that starts after its end. The reader of colours took the next `(` and the next `)` after the letters `rgb`; it now reads a colour only where `(` follows `rgb` or `rgba`. V-1 and V-2 ran again with the fixed program, and B-5 too. The assertions of the first runs had passed; their evidence is kept beside the new runs.

### 4.15 Part 6: the password field (A-6)

**The window and the build.** The window of the row is in `source/src/trial.rs`, which only the feature `trial` compiles (commit `3e25724`): an ordinary text field and a `GtkPasswordEntry` with its icon that shows the text, each with a visible label related to it. The environment variable `VT017_WINDOW=password` selects it. **The package is not changed:** one build of the port from that commit (run `vt017-b-port-build-8`, `evidence/port-build-a6.txt`; the dist file 22,729 bytes, 19 tests passed, `portcheck` status 0, the two block rules 0 packets) gives the program `e0504cd36ac30483dc479f99c464f8e94a29547e4678249c270a23efe2abf495`, the one of section 4.14; the package holds the same files as that of run `vt017-b-port-build-7`, and `+CONTENTS` differs in `@ts` alone. The program of the row is the trial program, 892,496 bytes, SHA-256 `863fab4b…` (`evidence/dev-trial-a6.txt`).

**The sets of the package do not allow the field** (run `vt017-g-a6k-1`, `evidence/row-a6-pledge.txt`; both calls, traced with `ktrace`). The program starts and shows the window; at the first letter typed into the password field it maps 16 KiB and calls `mlock(2)` on them, `pledge(2)` refuses (`PLDG mlock, ""`), and the program ends with SIGABRT. It leaves a core file of 27,395,432 bytes, mode 600, in the home directory. No promise allows the call: the table `pledge_syscalls` of `sys/kern/kern_pledge.c` of the release has no entry for `mlock`, and `pledge_syscall` refuses a call without one. The source of GTK agrees: the archive of the release (`gtk-4.22.5.tar.xz` from the `distfiles` directory of the OpenBSD mirror, its SHA-256 and size those of `x11/gtk+4/distinfo`, read on 2026-12-23) has `gtkpasswordentrybuffer.c` hold the text with `gtk_secure_realloc`, and `gtksecurememory.c` call `mlock` on each new block; a block that cannot be locked is given back, and the text goes into ordinary memory. So the row ran under `unveil(2)` with the paths of the package and **without `pledge(2)`**.

**The row** (run `vt017-g-a6g-1`; Orca 50.2 running, the account without settings of its own; from `vt017-g.qcow2` `6cbea91f…`, unchanged after the run). The host types one text into the ordinary field and another into the password field with the keyboard of the rig; neither is a password of the rig. The text is shown and hidden again. What the row found, in short:

- The field is marked as a password field: role `password text`, name `Password` (from the related label).
- While the text is hidden, the events of a change of text carry bullets, and Orca speaks bullets, while the text is typed and when the focus comes back to the field. While it is shown, both give the text.
- While the text is hidden, a client of the accessibility bus of the session nevertheless obtains the content, in more than one way. A second client, which shares no library with the first and was started after the text was typed, obtains it too (run `vt017-g-a6d-1`).

**Result: Shown not to hold.** The field is marked as a password field, and the screen reader does not speak its hidden content. Its content is nevertheless exposed, while hidden, to a client of the accessibility bus of the session.

**What this record withholds.** The fault is one of GTK, not of the prototype. The project owner decided on 2026-12-23 that it is reported to the maintainers of GTK in private before the way is published. Until they have corrected it or agreed to its publication, or until a date that the project owner sets, this record does not state how the content is obtained, and these stay unpublished: the full text of this section and of the first variant of section 4.16, the procedures of the row and of its variants (the additions to `60-rows.py`, `70-evidence.py`, and `t-vt017.py`), and the evidence of the row and of the first variant (`evidence/row-a6.txt`, `evidence/row-a6-v1.txt`). They are kept and are published in this place afterwards. The shortened texts were written by the architecture role from the full ones of the developer role. The two captures (`evidence/a6-hidden.png`, `evidence/a6-shown.png`) show the window in both states.

**What is public about the fault** (read on 2026-12-23). (1) Issue 7334 of the tracker of GTK, "Gtk password inputs should expose the displayed text (e.g. black circles) via AT-SPI; not the underlying value": opened and closed on 2025-02-12, not confidential; it names the events and the text that a viewer reads. (2) Issue 7756, "The any_data of accessible text-changed events for GtkPasswordEntry should contain the displayed text": opened 2025-09-15, closed 2026-02-22, not confidential. (3) The source, in release 4.22.5 (the archive above) and on the branch `main` of `gitlab.gnome.org/GNOME/gtk`: the events are mended, and the ways of this row are in the current code. Neither the title nor the description of either issue names them; their comments were not read.

### 4.16 Part 7: two variants of row A-6

The question behind the variants (H-003-05, section 14.7): can a GTK 4 program take a password, confined, without exposing it.

**The build.** The window of variant 1 is in `source/src/trial.rs` (commit `ef0cbbe` of the withheld branch; on `main` the same change is commit `c6b7405`), selected by `VT017_WINDOW=entry`; variant 2 needs no source of its own, the trial program takes the promises from the environment. **The package is not changed:** one build of the port from that commit (run `vt017-b-port-build-9`, `evidence/port-build-a7.txt`; the dist file 22,921 bytes, 19 tests passed, `portcheck` status 0, the two block rules 0 packets) gives the program `e0504cd3…` of section 4.15; `+CONTENTS` differs from that of run `vt017-b-port-build-8` in `@ts` alone. The trial program is 898,080 bytes, SHA-256 `7ceb93b9…` (`evidence/dev-trial-a7.txt`). Both runs start from `vt017-g.qcow2` `6cbea91f…`, unchanged after them.

**Variant 1: a `GtkEntry` whose visibility is off and whose input purpose is a password** (run `vt017-g-7v1-1`, `evidence/row-a6-v1.txt`, `evidence/a6-v1.png`; **the sets of the package and both calls of `pledge(2)`**; Orca running; hidden only, the control has no action that shows the text). The role is `password text` (40), the name `Password`, the states `editable focusable has-popup sensitive showing visible` (and `focused`), the action `activate` alone. **The program lives** through the typing, the steps of the test, the deletion, and the typing again. It was not traced; a call of `mlock(2)` under these sets would have ended it. The control makes an ordinary `GtkEntryBuffer` (`gtktext.c` of the release), so the text is in memory that is not locked.

What the control exposes while its text is hidden is what the `GtkPasswordEntry` of section 4.15 exposes: bullets in the events and from Orca, and the content to a client of the accessibility bus. The table of the means is withheld (section 4.15). The answers are those of the `GtkPasswordEntry` of section 4.15, hidden.

**Variant 2: the `GtkPasswordEntry` with the promise `error` in both sets** (run `vt017-g-7v2-1`, `evidence/row-a6-v2.txt`, `evidence/a6-v2.png`; traced with `ktrace`; no Orca). **The program lives** through the typing. It calls `mlock(2)` once, on 16 KiB; `pledge(2)` refuses the call, which returns -1 with `ENOSYS` (78, "Function not implemented") where it ended the program before. GTK writes one message on the standard error, `couldn't lock 16384 bytes of memory (gtk): Function not implemented`, and takes ordinary memory. The field takes and holds the 12 characters, and `Text.GetText` answers with bullets. There is no core file: the line `core file:` of the evidence lists the working directory, because `find` found no file and `xargs` ran `ls` with no argument. What the control exposes was not read again; it is the control of section 4.15. The promise `error` holds for the whole program: **every other call that `pledge` refuses also returns an error instead of ending the program**, and the kernel writes no line about it (`pledge_fail` of `sys/kern/kern_pledge.c` returns before it prints).

**The answer to the question, as far as these trials go.** A GTK 4 program can take a password under `pledge(2)` in two ways: with a `GtkEntry` whose visibility is off, or with the `GtkPasswordEntry` and the promise `error`. Neither holds the text in locked memory. No control of the toolkit that was tried keeps the text from a client of the accessibility interface.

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
| 12 | `python3 -I -B validation/vt-017/10-guest.py vt017-g prototype` | Installs the package in the session guest and records the new state (section 4.7) |
| 13 | `python3 -I -B validation/vt-017/60-rows.py vt017-g RUN` (RUN: `tree-p`, `operate-p`, `rest-cairo-p`, `rest-default`, `probes-p`, `b6-p-env`, and for S-1 `pledge-cairo`, `pledge-default`, `unveil-cairo`, `unveil-default-seeded`, …) | The rows of the session, each in the guest started with `snapshot` from the recorded state; the tests are `t-vt017.py`, `t-sets.py`, `t-run.sh`, `t-b6.sh` |
| 14 | `python3 -I -B validation/vt-017/25-dev.py b5` | Row B-5 in the build host from its recorded state (`evidence/row-b5.txt`) |
| 15 | `python3 -I -B validation/vt-017/70-evidence.py NAME RUN…` | Writes `evidence/row-NAME.txt` (NAME: `a1 t1 r1 s1 s5 b6`) from the stored runs, without the empty lines and the lines of the theme parser |
| 16 | `python3 -I -B validation/vt-017/60-rows.py vt017-g RUN` with RUN `scene-NAME`, `later-NAME`, `cost-NAME` | The searches of section 4.11 (they give no result of a row) |
| 17 | `60-rows.py vt017-g a2-p`, `a34-p`, `i1-p`, `i2-p`, `s5-entry` (`job-s5.sh`), and the runs of rows 13 and 14 again | The rows of section 4.12; `70-evidence.py` writes `row-a2`, `a34`, `i1`, `i2` too |
| 18 | `60-rows.py vt017-g RUN LABEL` with RUN `tree-p`, `b6-p-env`, `operate-p` (five times), `a2-p`, `a34-p`, `i1-p`, `i2-p`, `probes-p`, `s5-entry`, `s7p-orca`, `s7p-ibus`, `s7p-fcitx`, `v1-p`, `v2-p`, `v3-p`, `m1-cairo` and `m1-default` (three times each), `rest-cairo-p`, `rest-default`, `look-cairo`, `look-default`, `s7-ibus-error` | The rows of section 4.14, each from the recorded state; the rows V and the runs `rest-default`, `m1-default`, and `s7-ibus-error` need the programs that step 9 makes (`inspect`, `trial`) |
| 19 | `25-dev.py trial`, `40-port.py`, `50-build.py vt017-b build`; the procedures of the row, withheld for now (section 4.15) | Row A-6 (section 4.15) |
| 20 | `25-dev.py trial`, `40-port.py`, `50-build.py vt017-b build`; the procedures of the variants, withheld for now (section 4.15) | The two variants of row A-6 (section 4.16) |

Every run of a guest goes through the heat guard (`python3 -I -B validation/vt-027/guard.py LABEL -- COMMAND`), at the lowest priority, one guest at a time. The files of the guest are `guest-*.sh` (console) and `job-*.sh` (agent).

## 6. Observations

1. **The data size that the compilation of the crate `gtk4` needs** (`evidence/dev-limits.txt`; the run `vt017-d-dev-22`, in the scratch guest, the same `cargo check --offline --locked` of the source each time, in a new target directory, with the data size of every `rustc` process read every 2 seconds). The class `staff` of the developer has `datasize-cur` 1536M (1,572,864 kB), `datasize-max` infinity; the class `pbuild` of the ports framework has `datasize-cur` 16G, `datasize-max` infinity. The highest data size of one process was always the compilation of `gtk4`, then `gio` (about 0.8 GB), `glib` (0.3 to 0.4 GB), `syn`, `gdk4`:

| Run | Class and limit (`ulimit -Sd`, `-Hd`) | Result | Highest data size of `rustc`, in kB (crate `gtk4`) |
|---|---|---|---|
| a | `staff`, 1,572,864 and 134,217,728, the default profile (with debug information) | passed, 54 s | 1,482,068 (94 % of the limit) |
| a2 | `staff`, the same, without debug information (`CARGO_PROFILE_DEV_DEBUG=0`) | passed, 70 s | 1,526,008 (97 %) |
| b | `staff` after `ulimit -d 16777216`, 16,777,216 and 16,777,216 | passed, 65 s | 1,467,932 |
| c | `pbuild`, 16,777,216 and 134,217,728 | passed, 51 s | 1,548,296 |

What this shows: the compilation of `gtk4` in the class `staff` **passed in both runs of this record**, with a margin of 3 to 6 % between its highest data size and the limit; the highest value differs by 5 % between runs of the same compilation. A raise with `ulimit -d` with a number is accepted in `staff` (run b), because the hard limit is infinity. **What I cannot show:** the failures that I saw in the first development runs ("memory allocation of … bytes failed" and "rustc-LLVM ERROR: out of memory" in the crate `gtk4`, as `tester`, also in a guest with 8192 MB) are not in the committed evidence; I did not keep that output, and I did not reproduce the failure in runs a and a2. The first runs may have been `cargo test` or `cargo check` with a heavier profile or with other crates compiled at the same time. So the statement is: the compilation of `gtk4` needs about 1.5 GB of data size, which is 94 to 98 % of the 1536M of the class `staff`; a failure in that class is plausible and was seen, and it was not reproduced. **The failing call `ulimit -d unlimited`** (the line "ksh: ulimit: -d exceeds allowable limit" in the earlier development evidence) says nothing about the class: the hard limit of both classes reads 134,217,728 kB (128 GB), the bound of the kernel, and "unlimited" is above it; the call fails in `staff` and in `pbuild` alike (the review of Part 2 found the cause). `guest-dev.sh` no longer makes the call, and its comment states the facts above. For the proposed consequences: with the class `kulea` at 1536 MB and no way to raise it (KOS-SEC-03, section 2.2), a developer account may fail to compile `gtk4` by a margin of a few percent.
2. **The framework needs the sites of the crates on the command line.** `SITES.cargo` is set by the module after `/etc/mk.conf`; a line in `mk.conf` does not reach it. The port of the task does not name a site of crates; a build host without network has the site of the crates as a variable of the command line.
3. **A `pkg_info -I 'name-*'` asks the mirror.** The first script called it for a version line and the service of the rig saw two requests to `/pub/OpenBSD/`; I replaced it with `pkg_info | grep`, so that the runs of the rows ask the service for the files of the task only (the run `vt017-b-port-build-3` has 67 requests of `_pfetch`, all for the dist file and the crates, and 3 of root for the files of the rig).
4. **The time of the build is short.** 160 seconds in all in the build host in the final run (the compilation 131 s), against the two hours of the limit; risk 11 of the Handoff (a build that cannot end within two hours) did not occur.
5. **Two properties of the toolkit that level 2 cannot read** (section 4.6): the name of a control that the program sets with the accessibility property, and the contrast of a control against neighbors other than the window. Level 2 of KOS-SEC-05, section 2.3, is therefore established for the properties that the table names as "Yes", and the others are checked through AT-SPI (Part 3).

6. **The names, the roles, and the actions that AT-SPI presents** (A-1, sections 4.10 and 4.12). The name in the tree is the name that the program gives for every control once the control is related to a visible label; without that relation the drop-down was named by its selected item. **The dialog of "Clear" has the empty name.** **The check box has the interface Action and no action** (`nActions` 0), and `Component.grabFocus()` raises an error for every element, so a test that uses AT-SPI only cannot operate the check box. Orca speaks its name and state, and Space on the focused check box operates it (A-2, T-1 step).
7. **The renderer decides whether the program can be pledged** (section 4.9). The renderer that GTK 4.22.5 chose in the session guest is the GL renderer on Mesa `llvmpipe`; its first call that no promise allows is `shmget(2)`. With the Cairo renderer the sets of the package are the seven promises of section 4.9. R-1 shows the Cairo renderer uses less processor time and memory at rest; the speed of drawing was not measured (section 8).
8. **The two calls stop different things** (S-5, section 4.10). `unveil` stops the files (read, write, exec) and `pledge` stops the network; `pledge` alone lets the program read and write any file that `rpath wpath cpath` allow, and `unveil` alone lets it connect to the network. A refusal by `pledge` ends the process (SIGABRT, status 134, one line on its terminal); a refusal by `unveil` is an error of the call.
9. **The session bus is not needed, and the program does not reach it.** The confined program runs with the message "Unable to acquire session bus"; it finds the accessibility bus through the X server (the property `AT_SPI_BUS` of the root window), as the test of B-6 shows by the case in which that property is not there. Whatever needs the session bus (the portals of GTK, a unique application) is not available to the package with these sets; the program of the task does not use it.
10. **The fonts decide whether the test sees a window that is wrong** (S-1, section 4.9): the first searches for `unveil` passed with no font at all, and the tree of AT-SPI was complete. A test of confinement that reads the tree only does not see this; the picture of the window and the messages of fontconfig are in the criterion of the trials.

**Proposed consequences for the documents** (the architect decides what is stated; each line names a document statement and the correction the facts ask for).

| Fact | Statement of a document | Correction asked |
|---|---|---|
| Two paths of the sets are libraries with their version in the name (`libibus-1.0.so.4.5`, `libFcitx5GClient.so.0.0`). The source leaves a path that is absent out, so after a release that changes such a name the input method fails for the program without a message (what the source does; not observed) | KOS-SEC-05, section 2.3, the rules for the sets | The documents say how the sets of a component follow the versions of the libraries of a release |
| The package build needs 1,704,896 kB of data size in `gtk4` (section 4.11), above 1536M, and in the class `staff` as it is the build fails (section 4.13); `cargo check` needs 1.47 to 1.55 GB (observation 1) | KOS-SEC-03, section 2.2: the class `kulea` has the data size `default`, upper value 1536 MB since version 0.12.0, and it cannot be raised | In that class the package build of `gtk4` fails (run `vt017-b-port-staff-1`, 3,872 kB below the limit); either the class for builds has a higher value, or the statement says that the build of a GTK 4 program is not done in the class |
| The default theme of GTK (the one that the means of level 2 read on Xvfb) has contrast values of 1.05 to 1 and 1.09 to 1 for the fill of a button and a check box against the window, and 1.54 to 1 and 1.80 to 1 for their borders (level 2, `evidence/row-b5.txt`; the limit of the component is 3 to 1) | AX-004 and the theme of the profile | Under the theme of the session the border of the check box is 1.77 to 1 and under `HighContrast` 5.68 to 1 (V-2): the documents name the theme of the profile by the values that it must reach, and a check reads them under that theme, not under the default of GTK |
| The check box of GTK 4.22.5 has no action in AT-SPI and `grabFocus` fails; the dialog of `GtkAlertDialog` has no name; the drop-down needs a related visible label | KOS-SEC-05, section 2.3, the rules of the test through AT-SPI | A test through AT-SPI states which controls it cannot operate and that the keyboard is used there; the component rules ask for a related visible label |
| Orca 50.2 does not say the status message of the label with the role of status (A-4); it says the message of the announce call, after a dialog and with the focus unmoved (A-3) | ADR-0007, section 8.2; AX-002 | A product component does not rely on the label with the role of status to tell a user a result; rows A-5 show which means is spoken |
| A program started without a terminal that `pledge` kills leaves only a core file in the home directory (S-5); the file is readable by its owner only and holds the text that the user had typed (section 4.13) | NFR-SEC-006, the logging statements, and the login class (KOS-SEC-03), which can set the size of a core file | The documents state whether a refusal must be reported, by what, and whether a component may leave a core file with the data of the user |
| A confined program survives a restart of fcitx5 with the four promises of the second call. With IBus it needs `proc`, `unix`, and a directory for the socket of the daemon that it can know before it confines itself (S-7) | ADR-0025 and VT-019, the choice of the input method framework | That is a criterion for the choice of the framework |
| With IBus and the session as the release starts it, the daemon puts its socket below `/tmp` under a new name at each start; started with a fixed directory (`--address=unix:dir=...`), the program survived a restart with `proc`, `unix`, and that directory alone (S-7, the trial program) | KOS-ARC-04, the session profile | If IBus is used, the session starts its daemon with a fixed directory for the socket |
| The renderer that GTK chooses on a display without acceleration calls `shmget(2)`, which no promise allows | RFC 003, the statement that a GTK 4 program runs under `pledge` | The statement adds that the program sets the Cairo renderer, and says what that costs (R-1). The same choice is needed without `pledge`: on this display the other renderer shows nothing |
| Level 2 reads each property as "yes" or "partly" (section 4.6), the names through AT-SPI (A-1), and the program runs on Xvfb with the buses that a test starts (B-6) | KOS-SEC-05, section 2.3 | The wording of level 2 names, for each property, whether the means reads it, and that the names are read through AT-SPI |
| A window that shows nothing passes every check that reads AT-SPI only: all controls are in the tree and can be operated (R-1) | KOS-SEC-05, section 2.4, the test through AT-SPI | A level of test includes a picture of the window |
| With the theme of the session, keyboard focus on "Save" and on the check box changes no pixel (V-2, V-3); under `HighContrast` the ring is there after a start, not after a change while the program runs | AX-004 and the keyboard requirements; KOS-ARC-04, the theme of the profile | The profile names a theme whose focus indicator is visible under GTK 4, or the components draw their own; a check looks at the pixels |
| With the theme of the session the check box is 23 pixels high (V-2) | AX-012, targets of 24 by 24 | The theme or the component rules give the height |
| After a change of the resolution to 192 while the program runs, the lower part of the window was below the display; the names of the desktop icons and the title in the panel are cut off at 200 % (V-1) | AX-003, "fully operable at 200 %" on 1366 by 768; AT-AX-03 | The acceptance test says whether a setting changed in a running session counts, and it covers the desktop too |
| GTK 4.22.5 exposes the content of a hidden password field to a client of the accessibility bus; its events and Orca give bullets (A-6) | ADR-0024, section 8, item 4, and its security aspect 2; AX-002 | The statement that a GTK 4 component does not expose the content of a password field does not hold. The mark as a password field keeps the content from the speech, not from a client of the bus. The documents state what a component that takes a password does, and whether the fault is reported to GTK |
| A client of the accessibility bus reads a password that it did not see being typed (one typed before it started: the second look of section 4.15); the pictures of the window show bullets only | ADR-0024, security aspect 1: "In an X11 session this adds no capability that programs of the session do not already have" | The sentence is checked against this case |
| The defect of the row above is one of the toolkit. Reported to the upstream project: by the project owner; decision of 2026-12-23 | ADR-0024, section 6, item 7 | The state of the report is followed; a release of GTK that mends it is verified by this row again |
| A program under `pledge(2)` ends with SIGABRT at the first character typed into a `GtkPasswordEntry` (`mlock(2)`, which no promise allows), and leaves a core file (A-6) | NFR-SEC-006; ADR-0007, section 8.4; the authentication dialog of ADR-0008 | A component that takes a password under `pledge` needs the promise `error` or another control (section 4.16). With either, the password is not in locked memory. The documents state which is chosen and that cost, before such a component is designed |
| A `GtkEntry` whose visibility is off exposes what the `GtkPasswordEntry` exposes (A-6, variant 1) | ADR-0024, section 8, item 4; AX-002 | No control of the toolkit that was tried keeps the content of a password from the accessibility bus; the documents do not count on a change of control |
| With the promise `error`, a refused call returns `ENOSYS`, the program goes on, and the kernel writes no line (A-6, variant 2; `kern_pledge.c`) | ADR-0007, section 8.4; NFR-SEC-006 | A component that takes this promise for the password field gives up the stop at a violation, and its visible trace, for every call. The documents state whether that is accepted |
| The display of the session guest is 1360 by 768 (V-1) | AT-AX-03, 1366 by 768 | The rig states the width that it gives, or the test uses another display mode |

## 7. Differences

1. **The stage `packages` of the build host was repeated once.** The first run (`vt017-b-packages-1`) failed at the sign-in: the heat guard paused the guest while the rig typed the password of `root`, and the guest answered "Login incorrect" (the hazard that the record of VT-032 names, design rule 1). The rig stopped, the recorded state was put back, and the stage was run again without a change; it ended with status 0. The cause is the rig's, and the run is a repeat for that cause.
2. **The first run of the lock stage failed for a cause of mine.** The configuration of cargo was in a directory that cargo does not read from there ("no matching package named `gtk4`"). I moved the file to `.cargo` of the directory above the sources, as the module does, deleted the run by name, and ran the stage again.
3. The Handoff asks that the crate list be taken from the list of one port. The list of B-1 is the lock file, which holds 66 of the 68 candidates, not all 108 crates of that port.
4. **The port changed after the first build.** `lib-depends-check` reported four libraries of the first `WANTLIB` as "Extra" (`cairo`, `gdk_pixbuf-2.0`, `graphene-1.0`, `pango-1.0`). I removed them, committed the port again (`8e745fb`), and ran the build again; the rows of this record are those of the later runs. The first build ran after the first commit (`f09b0dd`), as the Handoff asks.
5. **The source changed after the first commit** for the level 2 means (the feature `inspect`, `src/inspect.rs`) and the wrapping of the status line (`ui.rs`). The distinfo file was made again (the dist file is now 16,783 bytes) and the source and the port were committed (`1196772`) before the builds of the rows that this record states. The first builds of the unchanged package and the runs of the unsafe trial before that commit are not used.
6. **The rows B ran again** in Part 3 for the source of the commit `7959d74`, because the package of the session rows is the one that the sets of S-1 make, and the Handoff asks that the rows of the session run with the final package. The rows B of this record are those runs (section 4.5); item 15 says what a later change of the sets means.
7. **Repeats of runs, and the cause.** (a) The unsafe trial: the first run (`vt017-b-port-unsafe-1`) failed in the target `extract` with "ftp: connect: Connection refused" from the service of the rig, in the retrieval of `gio` (the 20th file; the line of unsafe code was not added, because the step stopped before it); I ran it once more, and the run ended as the trial should. The cause is the rig's. (b) Three runs of the Part 2 were damaged by the heat guard, which paused the guest while the rig typed the delivery of a file: `vt017-d-dev-check` once, `vt017-d-dev-trial` once, and `vt017-b-port-unsafe-3` once. The rig stops safely (no line `RIGSHA`), and each was run once more without a change. (c) The development runs before the correction of the times of the files (the tar archive gives every file the time 0, and cargo then did not see a change) were run again; the evidence files are those of the later runs.
8. **The record names the commits.** The review of the procedure files of this task is by the commit; the files `50-build.py`, `guest-port.sh`, and `25-dev.py` changed after their first run only in the ways that the items above name (the line of the version output, the guard column in the evidence, and the mode `inspect`).

9. **A choice of mine in the fixed design: the drop-down names the file.** The Handoff fixes one file for "Save". The program writes the text to the file that the drop-down names (three files), and the check box "Append to the file" decides whether the file is appended or replaced. The reason: with one file, the drop-down and the check box would be controls with no effect, and rows A-1, A-2, and T-1 could not show that every control is operated and read. The cost: three files instead of one; the status line names the file. The review of Parts 1 and 2 found the choice sound and asked for this statement.

10. **The searches of S-1 that did not end in a set.** The first combined searches (`vt017-g-sets-default-1` to `-5`, `vt017-g-sets-cairo-1`) searched both sets at once and ended without a result (the logs are in the work area, not in the evidence), and the criterion of the first searches passed a window without fonts (section 4.9). I changed `t-sets.py` (the order of the additions, the picture and the messages as the criterion, the minimization in a second phase), searched for each of the two calls alone, and ran the final sets together (A-1 and T-1 of the package). The search for `unveil` with the renderer of GTK from scratch (`vt017-g-unveil-default-1`) stopped at a fontconfig message in its first tries and was not repeated; the seeded run shows that the eight paths pass. The runs `vt017-g-unveil-cairo-1` to `-12` and `vt017-g-pledge-cairo-1` are earlier searches of the same kind, made before the last changes of the test; the evidence holds the last runs (section 4.9). **A repeat by the rig:** `vt017-g-unveil-cairo-5` ended with "no event SHUTDOWN after 180 s" (the guard paused the guest while it shut down); I ran it once more (`-6`) without a change.
11. **The first runs of R-1 were cut by a limit of mine.** The test had a limit of 300 s for the whole run; the rest takes 600 s, and the runs `vt017-g-rest-cairo-p-1` and `vt017-g-rest-default-1` ended with "Alarm clock" (status 142). I set the limit of the mode `rest` to 1300 s and ran both again (`-2`); the runs `-1` are in the evidence and are not used.
12. **The first run of B-6 with the package failed** (`vt017-g-b6-p-1`: "not found within 60 s: application vt017-proto"); the cause is the confinement and the display without the property of the bus (section 4.10). The test hands the address of the bus to the program (`B6_ENV`, the run `vt017-g-b6-p-env-1`) and I state it as a property of the setup. **B-6 ran once for the package with that variable**, after A-1, as the Handoff asks; the run `vt017-g-b6-1` (the trial program, no confinement) is a diagnostic run of the test and is in the evidence only as the file of the other setup.
13. **The runs of the probes of S-5.** Six runs: `vt017-g-probes-p-1` ended because `script -q` is not an option of the `script` of OpenBSD; `-2` because the files of `ktrace` in the result directory were more than the 32 MiB that the archive of the rig takes; `-3` ended with "more than 32 members" (the result directory held two files per probe); `-4` ran, but the trace followed the wrapper `script` and not the program, and the typescript was empty; `-5` traced the program and still read the typescript at once, and the diagnostic runs `vt017-g-diag-10` and `-11` showed that the typescript of a command that `script -c` runs is written after `script` has returned; `-6` waits for it and is the run of the evidence. All are causes of mine.
14. **The rows B ran again once**, for the source of `7959d74` (section 7, item 6): `vt017-b-port-build-4`, `vt017-b-port-unsafe-5`, and `vt017-b-b5-1`; the earlier ones are the Part 2 runs. In the run `vt017-d-dev-inspect-31` (the scratch guest) the guard paused the guest 13 times, and the rig did not read the line `RIGSHA` within 120 s; the repeat `-32` ended with status 0. The scratch guest is not a recorded state; the rerun of B-5 is the run `vt017-b-b5-1` (the build host, from its recorded state, as the review asks).
15. **The sets of S-1 are those of A-1 and T-1.** The rows I-1, I-2, and S-2 to S-4 may need more paths (the input method modules; section 4.9). A change of the sets makes a new package; the rows of this part that run with the package (R-1, A-1, T-1, S-5, B-6) then run again for it, and the rows B too. I ask whether the architect wants those rows run again at the end of Part 4 for the final package, or only when a set changed (Question 3 of the review request).

16. **Part 5b.** (a) The other means of A-5 are now compiled only with the feature `trial` or in the tests. (b) `error` is in the first set of the S-7 variant too (section 4.14). (c) The session rows ran with the package of `f7803f0`; the final package of `443e8c5` holds the same files and the rows were not run again for it. (d) V-1 has two settings (font and resolution) where the row names "a larger text size". (e) V-3 reads pictures of the window, which the Handoff does not name as a means. (f) The captures of the look at the renderers (`lookd`, `lookc`) stay in the work area.
17. **Repeats in Part 5b:** `s7e` (a fault of my test), `v1` and `v2` (a fault of the level-2 program), both in section 4.14.
18. **Part 6.** (a) The row ran under `unveil(2)` without `pledge(2)`, as section 4.15 explains. (b) The window is compiled with the feature `trial`, not with a feature of its own, so that neither `Cargo.toml` nor a line of the code of the package changes. (c) One more difference concerns the procedure of the row and is withheld with it (section 4.15). (d) Repeats: section 4.15.
19. **Part 7.** (a) Variant 1 ran as the row did, with Orca, hidden only; every event of the run is also searched, those outside the steps of the test among them. (b) No run of a variant was repeated.

## 8. Limits

The crate list is the result of one resolution of cargo from the candidate crates; a change of a feature of `gtk4` or of a dependency of the prototype can change it. One window with a few controls is not a component of the product: the build, the package, and level 2 show that the means exist and work for this window; they do not show that a window with many screens, with a list or a text view, or with a language that is longer than English by 40 % has none of the breaks that the means looks for. The variants of the text size, the width, and the length of the message are those of section 4.6 (two sizes, two widths, two lengths); the matrix of KOS-SEC-05, section 2.3, rule 2, that asks every combination, is not run. The means of level 2 runs on `Xvfb` with the renderer Cairo and without the accessibility bus; the rows of the session read the same window on the display of the Xfce session, and B-6 shows that the program runs on `Xvfb` with the buses that a test starts and gives the same tree.

**Of Part 3.** (1) **R-1** is one run of each program on one display without acceleration: the time to the window is measured by the poll of the test (0.5 s), as the moment that the window is in the AT-SPI tree and not as the moment that its pixels are drawn; the rest is ten minutes without input; the resident size is the one of `ps`; the speed of drawing is not measured, so the cost of the Cairo renderer in a window with much to draw is not stated. (2) **A-1 and T-1** read one window and one dialog; T-1 operates every control through the actions of AT-SPI except the check box, which has none, and so the behavior of "Save" with the check box set (append) is **not run through the interface** (the unit tests of `core` cover it; B-4). The screen reader (Orca) is not used in these rows (A-2 to A-4, Part 4). (3) **S-1:** the sets are the smallest that pass a criterion (the tree, the messages, the picture within 2 %); a path that the program needs in a situation that the run did not make (another locale, another theme, a document opened from another directory, the input method) is not in them; the first phase of the search depends on the order of the refusals and a different order may end in a different set; the sets are those of the Xfce session of the guest (the theme `Greybird`, the display `:0`). The `unveil` search with the renderer of GTK ended in a set only with the seed of the Cairo paths. (4) **S-5:** each probe is one call at one place (`/etc/hosts`, `/tmp/vt017-probe`, `/usr/bin/id`, the loopback port 9); it shows that the two calls refuse these four things for the sets of the package, not that no other way exists. A program started without a terminal was not run (section 4.10). (5) **B-6:** one run; the test hands the address of the accessibility bus to the program; whether the build host has the packages that the test needs is **Not determined** (section 4.10). (6) **The font for Japanese glyphs** is not in the session guest; the stage `noto-cjk` (Part 4) adds it, and the rows of Part 4 run in the state after it (section 4.7). (7) **The runs are on one machine and one clock**: the figures of R-1 are what this guest did, and the heat guard paused some runs (the time of the rig does not count the pauses).

**Of Part 5.** (1) The rows V are one window on one theme pair and one display without acceleration; the focus indicator is judged from captures of one button (and the check box under one theme), the counts are of four runs. (2) The contrast means reads colour nodes: a component drawn with an image is not read. (3) V-3 sees what differs between pictures taken about every 9 ms; a dialog, the list of the drop-down, and scrolling were not recorded. (4) M-1 is three first starts for each renderer; memory after long use is not measured. (5) The S-7 variant with `error` is one complete run.

**Of Part 6.** (1) The row is one run of one control of one version of the toolkit, in the X11 session. The variants of Part 7 are one run each. Not tried: a `GtkEntry` with its visibility off and no input purpose of a password; a control of the project's own that draws its bullets; a `GtkEntry` with another accessible role. What the `GtkPasswordEntry` exposes under the promise `error` was not read again. (2) The search looks for two texts of letters; the settings of Orca for echo are the defaults. (3) The events that the test listens to are those of text, its selection and caret, properties, states, announcements, children, values, attributes, focus, and windows. (4) What GTK knows of the fault is stated as read on 2026-12-23 (section 4.15); a later version of GTK was not run.

## 9. Coverage of the rows (state after Part 7)

| Row | Result word | State |
|---|---|---|
| B-1 | Shown | Sections 4.5, 4.12, and 4.14: the lock file of 66 crates, unchanged |
| B-2 | Shown | Section 4.14: the final package |
| B-3 | Shown | Section 4.14 |
| B-4 | Shown | Section 4.14: 19 tests |
| B-5 | Shown | Section 4.14: from the recorded state of the build host; the properties of the table in section 4.6; the names of the entry and drop-down and the contrast against neighbors other than the window are not read by the means |
| B-6 | Shown | Section 4.14; the build host lacks `at-spi2-core`, `py3-atspi`, `py3-gobject3` |
| R-1 | Shown not to hold | Section 4.14: the program starts and is operated with both renderers, but with the one that GTK selects the window shows nothing; display without acceleration only |
| A-1 | Shown | Section 4.14: the dialog has no name; the check box has no action |
| A-2 | Shown | Section 4.14: every control is spoken |
| A-3 | Shown | Section 4.14: the announce call of "Save" is spoken with the focus unmoved on the button; so is that of "Clear" after its dialog |
| A-4 | Shown not to hold | The message of the label is not in the transcript, the focus unmoved (the package of section 4.12, and the label alone in section 4.13); the final package cannot show it, because it also announces |
| A-5 | Shown | Section 4.13 (trial program): the announce call at both priorities and a notification are spoken; the status label and an alert label are not |
| A-6 | Shown not to hold | Section 4.15: marked as a password field, and Orca does not speak the hidden content; a client of the accessibility bus obtains it nevertheless (how, is withheld for now); without `pledge`, which ends the program. Variants (4.16): a `GtkEntry` with visibility off exposes the same and lives under `pledge`; with the promise `error` the program lives, the buffer not locked |
| T-1 | Shown not to hold | For the check box (no action in AT-SPI); every other control in five runs; the added step with the keyboard passes, outside the rule |
| S-1 | Shown | Sections 4.9 and 4.11: the sets of the package and the place `Start` |
| S-2 | Shown | Section 4.11: Orca needs no more |
| S-3 | Shown | Section 4.11: IBus |
| S-4 | Shown | Section 4.11: fcitx5 |
| S-5 | Shown | Section 4.14; a refusal of a program without a terminal leaves only a core file |
| S-6 | Shown | Section 4.11: `stdio rpath wpath cpath` after the window is shown |
| S-7 | Shown | Sections 4.13 and 4.14: Orca and fcitx5 need nothing; IBus kills the program on its restart unless the sets are widened |
| I-1 | Shown | Section 4.14 |
| I-2 | Shown | Section 4.14 |
| V-1 | Shown | Section 4.14: the program's layout holds at 200 %; after a change of the resolution while it runs, part of the window is below the display |
| V-2 | Shown | Section 4.14: the theme is followed; under `Greybird` the focus is not visible and the check box is below the limits |
| V-3 | Shown | Section 4.14: the one animation of the window stops |
| M-1 | Shown | Section 4.14 |

## 10. Decisions

Decided by the architecture role and approved by the project owner with version 0.13.0 of the project (`CHANGELOG.md`). The lines follow the proposed consequences of section 6. ADR-0007, ADR-0024, and ADR-0025 stay Proposed; gate G1 decides them. No value of the design is decided here.

| Consequence | Decision |
|---|---|
| The rows as a whole | The headers of ADR-0007, ADR-0024, and ADR-0025 record the results. No failure of items 2, 3, or 4 of ADR-0007, section 8, remained that a configuration or a choice in the program does not resolve; alternative F is not validated. |
| The sets, the two calls, the Cairo renderer | KOS-ARC-03, section 8, item 5, and KOS-SEC-02, section 5.5: stated as the sets of this prototype, with their conditions. They are no rule for every component. |
| The paths with a version of a library in the name | No change yet. How the sets of a component follow the libraries of a release is stated when the first component is specified; the row is repeated at each adoption of a baseline release (ADR-0007, section 8, item 10). |
| Level 2 and what it reads | KOS-SEC-05, section 2.3, rule 6: level 2 is established for the properties that the means read, for one program in a guest. |
| Controls without an action; the related visible label; the dialog without a name | KOS-SEC-05, section 2.4, rule 3: a test states the control and uses the keyboard there. The header of ADR-0024 names the three facts. The rule for components is written with the first component specification. |
| A window that shows nothing passes a test through AT-SPI | KOS-SEC-05, section 2.4: a run that states that a program can be used includes a check of the picture. |
| The status message | The header of ADR-0007: a component announces a result and does not rely on a label with the role of status. |
| The password field is exposed (A-6 and variant 1) | The header of ADR-0024: item 4 is not shown in its second part, and security aspect 1 does not hold for the case. KOS-ARC-04, section 10: a limitation. KOS-PMG-03: RSK-53. The defect is reported to the maintainers of GTK by the project owner (decision of 2026-12-23), and KOS-OPS-05, section 5.6, states the rule that this record follows. What a component that takes a password does is an open question for gate G1; a control of the project's own was not tried. |
| `mlock(2)` under `pledge(2)`, and the promise `error` (A-6 and variant 2) | KOS-ARC-04, section 10: a limitation, with both ways and their cost. KOS-ARC-03, section 8. The choice between `unveil(2)` alone, the promise `error`, and another control is made at gate G1, and before the authentication dialog is specified. |
| A refusal by `pledge(2)` shows nothing; the core file | KOS-ARC-04, section 10: a limitation. KOS-SEC-03, section 2.2: the class sets no size for a core file. Both are open questions for gate G1. |
| The data size of a build of `gtk4` | KOS-SEC-03, section 2.2: stated. The builds of the project run in the class of the ports framework. Whether a user of the product can build such software in the class `kulea` is an open question for gate G1. |
| The theme: focus, contrast, height of the check box | KOS-ARC-04, section 10: a limitation. The theme of the profile for GTK 4 programs is chosen at gate G1. |
| 200 % while the program runs; the names on the desktop; the width of the display of the rig | KOS-ARC-04, section 10, for the first. No change of AT-AX-03 yet: whether a setting changed in a running session counts is decided with the acceptance tests of the first component. The rig gives 1360 by 768; a test at 1366 by 768 needs another display mode. |
| IBus and fcitx5 after a restart; the fixed directory of the IBus socket | The header of ADR-0025 and KOS-PMG-04, VT-019: a criterion for the choice of the framework. No change of the session profile before that choice. |
| The memory of the program and of the session | No change. The figures are those of one guest and no budget. |
| Observations 2 to 4 (the sites of the crates, `pkg_info`, the time of the build) | No change of a document. They are used in the procedures of later tasks. |
