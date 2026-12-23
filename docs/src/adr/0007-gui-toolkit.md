# ADR-0007: GUI toolkit for distribution applications

| Field | Value |
|---|---|
| Decision ID | ADR-0007 |
| Title | GUI toolkit for distribution applications |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |
| Result of VT-017 | 2026-12-23, on OpenBSD 8.0 in guests of the test rig, with GTK 4.22.5 and the binding crate 0.11.3 (record of VT-017). Section 8, item 1: shown. Item 2: shown for the tree and for the reading of every control; a status message is spoken when the program announces it, and not when it is only a label with the role of status. Item 3: shown, with IBus and with fcitx5. Item 4: recorded. The program runs under `unveil(2)` and under two calls of `pledge(2)`, with the screen reader and each input method active, and sets the Cairo renderer. A restart of the IBus daemon ends the confined program; a restart of fcitx5 does not. A password field of the toolkit ends a program under `pledge(2)` at the first character, because the toolkit locks the memory of the field; the program lives with the promise `error` or with another control, and the memory is then not locked. Item 5: shown with the Cairo renderer; with the renderer that the toolkit selects on that display, the window shows nothing. Item 6: recorded. The text size and the theme are followed, and the animation stops; with the theme of the session, the keyboard focus is not visible on a button and on the check box. Item 7: recorded. Item 8: shown except for the check box, which has no action in the interface. No failure of items 2, 3, or 4 remained that a configuration or a choice in the program does not resolve, and alternative F is not validated. The exposure of a hidden password field is recorded in the header of ADR-0024. |

## 1. Context

The component inventory contains six graphical programs: the Installer, the Setup Assistant, the Update Manager, Settings, Backup, and the Hardware Report ([KOS-ARC-01](../architecture/system.md), section 6). They are written in Rust (ADR-0006), run without privilege (AR-4), and use one toolkit that operates on X11 and on Wayland (KOS-ARC-01, section 8). The toolkit decides whether the accessibility and localization requirements can be met at all, because a screen reader presents only what the toolkit exposes and an input method reaches only the text fields that the toolkit connects to it.

The following facts bear on the decision. None of them was observed on OpenBSD: no toolkit was built or run in preparing this record.

1. The default desktop profile is Xfce on X11 (ADR-0009). The Xfce libraries are built on GTK 3, and the roadmap for Xfce 4.22 names GTK 3 as the toolkit of that release ([S-PORTS-XFCE], [S-XFCE-RELEASES]).
2. GTK 3 (3.24.52) and GTK 4 (4.22.5 in the ports tree of the release) are official packages. Both are built with the X11 and the Wayland libraries. The GTK 3 package depends on the AT-SPI service and links its bridge. The GTK 4 port names no dependency on the AT-SPI package, and it builds GTK without the test suite of GTK ([S-PORTS-GTK]).
3. GTK documents that its accessibility layer uses "AT-SPI on Linux/BSD", and that input methods are attached through an input method interface with loadable modules ([S-GTK-A11Y], [S-GTK-IM]).
4. The AT-SPI service, the Orca screen reader, a speech service, and a synthesizer are packaged. The input method frameworks fcitx5 and IBus are packaged, each with a module for GTK 4 ([S-PORTS-A11Y], [S-PORTS-INPUTMETHODS]).
5. Eight ports build programs with the Rust bindings for GTK 4 through the cargo module, and the package index of OpenBSD 8.0 contains a package from each for amd64 and aarch64 ([S-PORTS-GTK-RS-APPS]).
6. Toolkits written in Rust that draw their own interface reach assistive technology through the AccessKit library, whose Unix adapter "implements the AT-SPI D-Bus interfaces". Its adapter for the winit windowing library enables that adapter for OpenBSD targets. AccessKit states that its adapters "don't yet support all types of UI elements" ([S-ACCESSKIT], [S-CRATES-INDEX]).
7. No port lists a crate of iced, egui, or a Rust binding for Qt. One port lists the Slint crates ([S-PORTS-TREE], [S-PORTS-QT], [S-PORTS-GTK-RS-APPS]).
8. The upstream projects of the winit windowing library, of AccessKit, and of the Qt bindings do not test on OpenBSD in their continuous integration ([S-WINIT], [S-ACCESSKIT], [S-CXX-QT]).
9. The original project drafts assign desktop applications to Rust and name no toolkit.
10. The development rules of the project require that a graphical interface support several languages, that the logic of an interface be tested without rendering it, and that automated tests of a rendered interface act through AT-SPI and not through synthesized pointer input. They name toolkits as examples, iced among them, and prescribe none.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| AX-001, AX-012 | Keyboard operation, visible focus, and pointer target sizes are properties of the toolkit's widgets. |
| AX-002 | Every interactive element and status message is exposed through AT-SPI. A toolkit without an AT-SPI path cannot meet this requirement. |
| AX-003, AX-004, AX-011 | Text enlargement, contrast, and reduced animation follow the settings of the desktop. |
| AX-014, AX-015 | The Installer is operable with the keyboard, with enlarged text, and with the screen reader in the installation environment. |
| LN-002, LN-010, LN-012 | Message catalogs with plural forms, layouts that tolerate longer text, and right-to-left scripts. |
| LN-005 | Text entry through an input method in the kulea OS components. |
| NFR-SEC-006 | Graphical programs restrict themselves with `pledge(2)` and `unveil(2)`. The toolkit must operate under such restrictions. |
| NFR-MNT-003, NFR-MNT-004 | The toolkit builds offline with the baseline toolchain, and every compiled-in dependency is reviewed. |
| NFR-LIC-007 | Compiled-in code is under an approved license ([KOS-OPS-06](../operations/licensing.md), section 4). |
| DP-3, DP-11, NG-2 | Few parts, accessibility and localization from the start, and no toolkit development by the project. |

## 3. Alternatives considered

**A. GTK 4 through the gtk4-rs bindings.** The components link the GTK 4 library of the official package and use it through the `gtk4` crates.

**B. iced.** A toolkit written in Rust that draws its interface through a graphics library or a software renderer.

**C. egui with eframe.** An immediate-mode toolkit written in Rust, with accessibility through AccessKit.

**D. Slint.** A toolkit written in Rust with its own renderers and optional accessibility through AccessKit.

**E. Qt 6 through Rust bindings.** The components link the Qt 6 libraries of the official packages and use them through the CXX-Qt bindings.

**F. GTK 3 through the gtk3-rs bindings.** The components link the GTK 3 library, which the default desktop already uses, through the `gtk` crate.

Toolkits that present the interface in an embedded web engine were not evaluated. The one port that lists such crates is built without its graphical interface ([S-PORTS-GTK-RS-APPS]).

## 4. Technical and security evaluation

The criteria are those that the requirements make decisive: availability for the baseline release, an offline build with the stable compiler, accessibility through AT-SPI, input methods, localization, license, and maintenance.

| Criterion | A: GTK 4, gtk4-rs | B: iced | C: egui, eframe | D: Slint | E: Qt 6, CXX-Qt | F: GTK 3, gtk3-rs |
|---|---|---|---|---|---|---|
| Packaged for the baseline release | Library: official package. Bindings: used by eight ports with packages for amd64 and aarch64. | No port. | No port. | One port lists the crates (1.10.0). It installs the GTK 4 front end of its program, not the Slint front end, and it excludes big-endian architectures because of a crash of Slint in a build step. | Library: in the ports tree (6.12.1). Bindings: no port. | Library: official package, used by the default desktop. Bindings: one packaged program, with version 0.8.1 of the crate. Two ports list version 0.18.2 and do not build that interface. |
| Builds with the stable compiler, offline | Shown by the packages of OpenBSD 8.0. Current crates declare Rust 1.92. | Release 0.14.0 uses registry crates. The development branch uses Git dependencies, which the crate list helper of the cargo module does not cover. | Declares Rust 1.95 and uses registry crates. Not shown by a package. | Declares Rust 1.95. Not shown by an installed program. | Declares Rust 1.85. The build generates and compiles C++ code. | Current crate (0.19.0) declares Rust 1.92. Not shown by a package for a current version. |
| Accessibility through AT-SPI | Documented by GTK for BSD systems. Service and screen reader are packaged. | None found: the crates of release 0.14.0 declare no accessibility dependency, and README and change log do not mention accessibility. | Through AccessKit, enabled for OpenBSD targets in its windowing adapter. The egui README names Windows and macOS only. | Optional, through AccessKit. | Not examined. | The package links the AT-SPI bridge. Same path as the programs of the desktop. |
| Input methods | Input method interface with loadable modules. Modules of fcitx5 and IBus for GTK 4 are packaged. | Added in release 0.14.0. | No statement for desktop systems was found in the project's documentation. | No statement was found in the project's documentation. | Not examined. | Modules of fcitx5 and IBus for GTK 3 are packaged. |
| Localization | gettext through a binding crate, as used by the packaged programs. Text layout by Pango with the libraries for complex and bidirectional text. | Not examined. | Not examined. The README states that immediate mode "makes layout more difficult". | Not examined. | Not examined. | gettext and Pango, as for A. |
| License | GTK: LGPL, linked dynamically. Bindings: MIT. | MIT. | MIT or Apache-2.0. | A choice of GPL version 3, a royalty-free license of the vendor, or a commercial license. | Qt: mostly LGPL. Bindings: MIT or Apache-2.0. | GTK: LGPL, linked dynamically. Bindings: MIT. |
| Maintenance | Bindings 0.11.5 of 2026-09-20, with a development version in progress. The GTK 4 port carries two patches that adapt the file chooser to programs that use `unveil(2)`. | Latest release 0.14.0 of 2025-12-07. The README states: "Iced is currently experimental software." | Release 0.38.0 of 2026-12-01. The README states: "If you want something that doesn't break when you upgrade it, egui isn't for you (yet)." | Release 1.19.1 of 2026-11-24. | The README states: "CXX-Qt is in early development and the API changes frequently." It provides no Rust bindings for the Qt Widgets interfaces. | Crate 0.19.0 of 2026-09-08. The repository is active. |

Sources: A [S-PORTS-GTK], [S-PORTS-GTK-RS-APPS], [S-GTK4-RS], [S-GTK-A11Y], [S-GTK-IM], [S-PORTS-INPUTMETHODS], [S-CRATES-INDEX]; B [S-ICED], [S-CRATES-INDEX], [S-PORTS-TREE]; C [S-EGUI], [S-ACCESSKIT], [S-CRATES-INDEX]; D [S-SLINT], [S-CRATES-INDEX], [S-PORTS-GTK-RS-APPS]; E [S-CXX-QT], [S-PORTS-QT], [S-CRATES-INDEX]; F [S-GTK3-RS], [S-PORTS-GTK], [S-PORTS-GTK-RS-APPS], [S-PORTS-INPUTMETHODS], [S-CRATES-INDEX].

The evaluation leads to the following observations.

1. **Alternative B does not meet AX-002 in its current release.** The evaluation found no path by which a program written with iced 0.14.0 exposes its interface through AT-SPI. The same absence removes the interface through which the project's test rules operate a rendered interface. The project describes its software as experimental. The alternative is not selected. It is evaluated again when a release documents an accessibility implementation.
2. **Alternatives C and D reach AT-SPI through a younger path that nobody tests on OpenBSD.** AccessKit implements the AT-SPI interfaces itself and states that its adapters do not cover all element types. The path is enabled for OpenBSD in source code and has no continuous integration on a BSD system. Input method support on desktop systems is not documented for either toolkit. The license terms of D differ from the licenses that the project admits elsewhere and would need a separate decision. Both alternatives would have to pass the same validation as A, starting from less evidence.
3. **Alternative E conflicts with the language policy.** The bindings compile generated C++ code during the build, which the language policy excludes for components ([KOS-ARC-03](../architecture/languages-toolchain.md), section 4.1). The bindings describe themselves as in early development, are not tested on OpenBSD, and do not cover the widget interfaces of Qt. The accessibility and input method criteria were therefore not examined.
4. **Alternatives A and F share the platform path and differ in what the baseline release demonstrates.** Both use the toolkit's own AT-SPI and input method support with packaged services and modules, both obtain the library and its security fixes from OpenBSD, and both use gettext and Pango. F has the advantage that the default desktop uses the same toolkit version, so that theme, text size, and contrast settings apply through one mechanism and no second GTK version is loaded. A has the advantage that the baseline release itself demonstrates the route: eight programs built with the current bindings through the cargo module are packaged, whereas no packaged program is built with a current version of the GTK 3 bindings. GTK 4 is the newer major version of the toolkit. Both packages are built for X11 and for Wayland.
5. **The toolkit is linked dynamically in A, E, and F and compiled into every program in B, C, and D.** With a dynamically linked toolkit, a security fix arrives as a package update from OpenBSD (PC-4). With a toolkit compiled into the programs, every fix requires a new build and release of the kulea packages, and the toolkit's full dependency tree is part of the project's dependency review.

The security relevance of the toolkit is bounded by the architecture. Graphical programs hold no privilege and request privileged operations from the Privileged Helper through a validated protocol (AR-4, NFR-SEC-012). A defect in the toolkit affects the session user's own processes. The toolkit decision does not change the exposure of keyboard input to other clients of an X11 session, which is a property of the display system and is treated in the threat model ([KOS-SEC-01](../security/threat-model.md)).

The evidence for A is documentary. Three things are not shown by any source and decide the recommendation: that a GTK 4 program on OpenBSD is read by the screen reader, that it accepts text from an input method, and that it runs under `pledge(2)` and `unveil(2)` with promise and path sets that are acceptable for the components. A fourth concerns the Installer: the installation environment runs on computers whose graphics hardware is not yet set up with its firmware (PC-9), so the toolkit has to operate on a display without hardware acceleration.

### Review against the design principles

| Principle | Assessment of alternative A |
|---|---|
| DP-1 Build on the upstream system as released | The toolkit is the official package, unmodified. |
| DP-2 Reuse before authoring | Accessibility, input methods, text layout, and translation mechanisms are those of the toolkit and of the packaged services. The project authors no widget library. |
| DP-3 Fewer parts | No toolkit code is compiled into the components. The default installation contains two GTK versions, 3 for the desktop and 4 for the components, which F would avoid. |
| DP-5 Safe defaults, explicit changes | Unaffected. |
| DP-10 Evidence before claims | The recommendation is conditional on VT-017. No accessibility or input method support is claimed before it. |
| DP-11 Accessibility and localization from the start | These are the deciding criteria of the evaluation. |
| DP-13 Sustainable pace with upstream | Toolkit updates arrive with the packages of each baseline release. The binding version follows the GTK version of the baseline. |

## 5. Maintenance implications

1. The binding crates are dependencies under the dependency policy (KOS-ARC-03, section 7). Their version is selected for the GTK 4 version of each baseline release and reviewed when the baseline changes.
2. Security fixes for GTK reach installed systems as updated stable packages of OpenBSD. The monitoring of those packages includes GTK and the libraries it links ([KOS-OPS-05](../operations/maintenance-support.md), section 4).
3. The default installation carries GTK 3 for the desktop and GTK 4 for the components. Both are maintained in the ports tree. The integration of theme, text size, contrast, and animation settings between the two is configuration of the desktop profile ([KOS-ARC-04](../architecture/desktop.md)) and is tested for each baseline.
4. The components use the widgets of GTK 4. An additional widget library is a new dependency and is decided under the dependency policy.
5. Automated interface tests use AT-SPI, the same interface that AX-002 requires. A regression in the toolkit's accessibility support is therefore detected by the functional tests ([KOS-SEC-05](../security/verification-testing.md), section 3).
6. A change of the default desktop profile, or a later Xfce release built on GTK 4, does not change this decision. It changes the theme integration of item 3.

## 6. Selected approach

**Recommendation:** GTK 4 through the gtk4-rs bindings.

This is alternative A. The recommendation holds under the condition that validation task VT-017 produces the evidence listed in section 8. The decision is taken at gate G1 with the record of that task.

1. All graphical components use GTK 4 from the official package of the baseline release, through the `gtk4` crates, on X11 in the default desktop profile.
2. Interface text is obtained from message catalogs through the gettext mechanism (LN-002, ADR-0025).
3. State and decisions of each program are kept outside toolkit types, so that they are tested without a display (KOS-ARC-03, section 8).
4. Each graphical program restricts itself with `pledge(2)` and `unveil(2)` after initialization, with the sets that VT-017 determines (NFR-SEC-006).
5. If VT-017 fails for GTK 4 in a way that the project cannot resolve by configuration, alternative F is validated with the same task, because it uses the same platform services through the toolkit version of the desktop. Alternatives C and D are considered only if both fail, and then with their own validation and, for D, a license decision.

## 7. Consequences

**Positive**

- Accessibility and input methods rest on the toolkit's own implementation and on services that OpenBSD packages.
- The build route is demonstrated by packages of the baseline release.
- The toolkit is updated by OpenBSD and is not part of the kulea packages.
- The same toolkit serves an X11 profile and a Wayland profile.

**Negative**

- Two GTK major versions are installed and loaded in the default desktop profile, with the memory cost that VT-017 records.
- Visual and settings integration between GTK 3 programs of the desktop and GTK 4 components needs configuration and a test for each baseline.
- The bindings contain `unsafe` code that wraps a large C library. This code is outside the project's control of `unsafe` code and is covered by dependency review only.
- GTK is built in the port without its test suite, so regressions of the toolkit on OpenBSD are found by the tests of its users, including this project.
- The recommendation departs from the toolkit that the project's development rules use as their example of a native toolkit.

**Neutral**

- The decision makes no statement about the toolkits of packaged applications.
- A verification tool of the Linux verification lane does not cover toolkit code under any alternative (ADR-0019).

## 8. Verification requirements

Validation task VT-017 builds a GTK 4 program with gtk4-rs, offline, with the baseline toolchain, and discards it afterward ([KOS-PMG-04](../project/backlog.md), section 2). Its record MUST contain the following.

1. The build through the ports cargo module with outbound network access blocked, with the versions of GTK and of the binding crates.
2. The accessibility tree of the program as the AT-SPI service presents it, and a recording or transcript of the screen reader reading every interactive element and a status message, in an Xfce session of the default desktop profile (AX-002).
3. Entry of Japanese text into a text field of the program through each input method framework that ADR-0025 considers (LN-005).
4. The `pledge(2)` promises and `unveil(2)` paths with which the program runs, including with the screen reader and the input method active, and each operation that fails under them (NFR-SEC-006).
5. Operation on a display without hardware acceleration, as in the installation environment, in the virtual reference machine (HW-015).
6. The effect of the desktop's text size, contrast theme, and animation settings on the program (AX-003, AX-004, AX-011).
7. Resident memory of the program, and of the session with and without it.
8. Operation of the program by an automated test that acts only through AT-SPI.

The following requirements apply after the decision.

9. Every release MUST pass the accessibility tree test and the keyboard operation test of every graphical component (AX-001, AX-002).
10. The baseline conformance suite MUST repeat items 2 to 6 for every baseline release with one component (NFR-MNT-002).
11. A graphical component MUST NOT contain `unsafe` code (NFR-SEC-015).

VT-017 decides. Items 2, 3, and 4 are each necessary: a failure of one of them that configuration does not resolve leads to the validation of alternative F under section 6, item 5. VT-018 (accessibility stack) and VT-019 (Japanese localization stack) provide the services that items 2 and 3 use and are scheduled before or together with VT-017.

## 9. Supporting references

- [S-PORTS-GTK], [S-PORTS-GTK-RS-APPS], [S-PORTS-XFCE], [S-PORTS-A11Y], [S-PORTS-INPUTMETHODS], [S-PORTS-QT], [S-PORTS-TREE], [S-XFCE-RELEASES], [S-GTK-A11Y], [S-GTK-IM], [S-GTK4-RS], [S-GTK3-RS], [S-ICED], [S-EGUI], [S-SLINT], [S-CXX-QT], [S-ACCESSKIT], [S-WINIT], [S-CRATES-INDEX]
- [KOS-PMG-02](../project/decisions.md), section 5.3 (register entry) and section 5.4 (dependence on ADR-0006, ADR-0024, ADR-0025)
- [KOS-REQ-04](../requirements/accessibility-localization.md) (requirements AX and LN, platform facts)
- [KOS-ARC-01](../architecture/system.md), section 8 (profile interfaces); [KOS-ARC-03](../architecture/languages-toolchain.md), sections 7 and 8
- ADR-0006 (language policy), ADR-0009 (default desktop profile), ADR-0019 (verification environments), ADR-0024 (accessibility baseline), ADR-0025 (localization and input methods)
- Validation tasks VT-017, VT-018, VT-019, VT-002 ([KOS-PMG-04](../project/backlog.md), section 3)

<!-- source-links -->
[S-ACCESSKIT]: ../reference/sources.md#s-accesskit
[S-CRATES-INDEX]: ../reference/sources.md#s-crates-index
[S-CXX-QT]: ../reference/sources.md#s-cxx-qt
[S-EGUI]: ../reference/sources.md#s-egui
[S-GTK-A11Y]: ../reference/sources.md#s-gtk-a11y
[S-GTK-IM]: ../reference/sources.md#s-gtk-im
[S-GTK3-RS]: ../reference/sources.md#s-gtk3-rs
[S-GTK4-RS]: ../reference/sources.md#s-gtk4-rs
[S-ICED]: ../reference/sources.md#s-iced
[S-PORTS-A11Y]: ../reference/sources.md#s-ports-a11y
[S-PORTS-GTK]: ../reference/sources.md#s-ports-gtk
[S-PORTS-GTK-RS-APPS]: ../reference/sources.md#s-ports-gtk-rs-apps
[S-PORTS-INPUTMETHODS]: ../reference/sources.md#s-ports-inputmethods
[S-PORTS-QT]: ../reference/sources.md#s-ports-qt
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-PORTS-XFCE]: ../reference/sources.md#s-ports-xfce
[S-SLINT]: ../reference/sources.md#s-slint
[S-WINIT]: ../reference/sources.md#s-winit
[S-XFCE-RELEASES]: ../reference/sources.md#s-xfce-releases
