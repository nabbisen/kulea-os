# Desktop Environment Strategy

| Field | Value |
|---|---|
| Document ID | KOS-ARC-04 |
| Version | 1.0.10 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document specifies layer L6 of the system architecture ([KOS-ARC-01](system.md), section 3): the evaluation of the candidate desktop environments, the composition of the default desktop profile, sign-in and session start, the session services, the Session Agent (KC-09), the desktop profile packages (KC-13), the proposed alternative profile, and the interface contract between a desktop profile and the distribution layer.

The content is the specified design. It follows the recommendations of ADR-0009, ADR-0010, ADR-0011, ADR-0016, ADR-0024, ADR-0025, ADR-0030, and ADR-0031, of which ADR-0009 is Accepted and the others have the status Proposed ([KOS-PMG-02](../project/decisions.md)). It has no implementation.

The evidence for this document is the content of the OpenBSD 8.0 package indexes, the OpenBSD ports and source trees, the Xenocara sources, and the documentation and repositories of the upstream projects. VT-039 checked the facts taken from the development trees against the 8.0 release ([KOS-REF-02](../reference/sources.md)). No candidate was installed or run for the evaluation of section 2. The Xfce profile was run in guests of the test rig by validation tasks; a statement that rests on one of them names the record of the task and holds for that guest. Every other statement about run-time behavior on OpenBSD is a design statement, and the validation task that establishes the behavior is named ([KOS-PMG-04](../project/backlog.md), section 3).

## 2. Candidate evaluation

### 2.1 Candidates, criteria, and method

Eight candidates are evaluated: Xfce, niri, Cinnamon, COSMIC, MATE, LXQt, GNOME, and KDE Plasma. The criteria are compatibility with OpenBSD, upstream maintenance activity, package and architecture availability, memory and processor requirements, usability, accessibility, localization, application ecosystem, security integration, maintenance burden for the project, and long-term sustainability.

The evaluation follows these rules.

1. Each statement is a fact read in a primary source, with the source named. A conclusion of the project is marked as such in sections 2.8 and 2.9.
2. The evaluation states the facts that determine whether a candidate suits this product. It does not rank the upstream projects.
3. A compositor is not a desktop environment. For niri, the evaluation covers the set of programs that form a session (section 8).
4. The entry "Not assessed" means that the reviewed primary sources contain no statement on the property for OpenBSD. The property is assessed only if the candidate is reconsidered.
5. The state of each candidate is reviewed at every adoption of a baseline release ([KOS-PMG-03](../project/risks.md), RSK-04).

### 2.2 Package availability, architectures, and upstream activity

| Candidate | Kind | Latest upstream release | Package in OpenBSD 8.0 | Display path on OpenBSD |
|---|---|---|---|---|
| Xfce | Desktop environment | 4.20, released 2024-12-15. The roadmap of 4.22, as read on 2026-12-05, schedules the first pre-release for 2026-12-15 and sets no date for 4.22 ([S-XFCE-RELEASES]). | `xfce-4.20.0p0` | X11, with every component. The port describes Wayland support as initial and names two other compositors for it ([S-PORTS-XFCE]). |
| niri | Wayland compositor | 26.04, released 2026-04-25. One release in the 12 months before 2026-12-05 ([S-NIRI-REPO]). | `niri-26.04` | Wayland only. |
| MATE | Desktop environment | 1.28, released 2024-02-27. Development tags of 1.29 in November 2026 ([S-MATE-SITE]). | `mate-1.28` | X11. |
| LXQt | Desktop environment | 2.5.0, released 2026-11-05 ([S-LXQT-RELEASES]). | `lxqt-2.4.0p0`. The ports tree of 2026-12-05 contains 2.5.0 and a Wayland session package ([S-PORTS-LXQT]). | X11. Wayland with one of four packaged compositors. |
| GNOME | Desktop environment | 51, released 2026-09-16 ([S-GNOME-RELEASES]). | `gnome-49p8`, with shell 49.10, session manager 49.alpha.1, and display manager 48.0 ([S-PORTS-GNOME]). | X11 only. The port builds the window manager without its Wayland back end. |
| KDE Plasma | Desktop environment | 6.8, released 2026-10-14. Latest update 6.8.4 of 2026-12-01 ([S-KDE-ANNOUNCE]). | `kde-plasma-6.7.5p0` | X11. The port documentation states that the Wayland session "does not work out-of-box yet" ([S-PORTS-KDE]). |
| Cinnamon | Desktop environment | 6.8.4, tagged 2026-11-20 ([S-CINNAMON-REPO]). | None. The ports tree contains no Cinnamon port ([S-PORTS-TREE]). | Not applicable. |
| COSMIC | Desktop environment | Epoch 1.12.0, published 2026-12-01 ([S-COSMIC-REPO]). | None. The ports tree contains no COSMIC port ([S-PORTS-TREE]). | Not applicable. |

Package names are those of the 8.0 package index for amd64 ([S-MIR-80-PKG-AMD64]). The six packaged candidates are also present in the 8.0 package index for arm64 ([S-MIR-80-PKG-AARCH64]). OpenBSD publishes updated stable packages for amd64 and i386 only. The listing dated 2026-12-04 contains no package whose name begins with `xfce`, `xfwm4`, `thunar`, `mate-`, `lxqt`, `kde`, `plasma`, `kwin`, `gnome-shell`, `gnome-session`, `mutter`, or `niri` ([S-MIR-STABLE-80]). The niri port builds only on the architectures that have the Rust toolchain ([S-PORTS-ARCH-DEFINES], [S-PORTS-NIRI]).

### 2.3 Compatibility with OpenBSD

| Candidate | Treatment of platform assumptions in the OpenBSD port | Session start described by the port |
|---|---|---|
| Xfce | The session manager is built without systemd support. Upstream build definitions contain an OpenBSD back end for the session manager and the power manager ([S-XFCE-BUILD-FILES]). The mixer is built for `sndio(7)`. The screen locker checks the password with a helper that uses BSD Authentication. The settings program is built without its libinput and color management parts ([S-PORTS-XFCE]). The ports tree has no volume manager for the file manager, and the virtual filesystem layer on which the file manager depends is built without its storage management, camera, and media transfer back ends ([S-PORTS-TREE], [S-PORTS-GNOME]). | `startxfce4` from the `.xsession` file of a session started by `xenodm(1)`. Shutdown and restart work for members of the `_shutdown` group. Otherwise they require ConsoleKit2, polkit, and the system message bus ([S-PORTS-XFCE]). |
| niri | Built with the default features turned off and with the D-Bus and screen-casting features turned on. The systemd feature is off. The port carries 12 patches and depends on the OpenBSD implementations of the udev and libinput libraries and on the seat management daemon. Its patch to the default configuration removes the key bindings for volume, media, brightness, and the screen reader ([S-PORTS-NIRI]). | A script started from a text console, with `xenodm(1)` stopped ([S-PORTS-NIRI]). |
| MATE | The meta-package depends on ConsoleKit ([S-PORTS-MATE]). | `ck-launch-session mate-session` from `.xsession`. The system message bus is required ([S-PORTS-MATE]). |
| LXQt | The session component is built without udev support. Power management requires the system message bus ([S-PORTS-LXQT]). | `startlxqt` from `.xsession`. The Wayland session is started from a text console or by a Wayland login manager ([S-PORTS-LXQT]). |
| GNOME | The window manager is built without udev, without logind, and without the native back end. The shell is built without NetworkManager and without systemd. The session manager and the display manager are held at earlier versions, and the port records that they cannot be updated because of the dependencies of later upstream versions ([S-PORTS-GNOME]). | The GNOME display manager is required. Without it, the port documentation states that screen locking and session tracking do not work properly ([S-PORTS-GNOME]). |
| KDE Plasma | The X11 window manager and the Wayland window manager are separate ports, and the Plasma meta-package depends on the X11 window manager. The port documentation lists the network applet among the components that are not ported and recommends a login class with raised resource limits ([S-PORTS-KDE]). | `ck-launch-session startplasma-x11` from `.xsession` ([S-PORTS-KDE]). |
| Cinnamon | No port. The upstream build definitions require PAM. The native back end of its window manager requires logind and udev. The components of the desktop are absent from the ports tree: none of the twelve that were searched is a port (record of VT-039, section 10; [S-CINNAMON-REPO], [S-PORTS-TREE]). | Not applicable. |
| COSMIC | No port. The desktop consists of about 30 component repositories and operates on Wayland only. The default features of its compositor, session, and greeter name systemd and logind, and the greeter requires PAM ([S-COSMIC-REPO]). | Not applicable. |

### 2.4 Memory and processor requirements

None of the reviewed sources contains a measurement of a candidate on OpenBSD. This document therefore gives no figure and no comparative description of the memory or processor use of any candidate.

Memory in use after sign-in and processor time of an idle session are measured for the Xfce profile in VT-015 and, for every release, as indicators of NFR-PRF-002 (VT-041). VT-015 measured both in one guest of the test rig (record of VT-015, section 6.6). The figures are those of that guest and are no budget. A candidate that is reconsidered is measured by the same procedure before a comparison is made.

One verified fact concerns the kind of hardware and not a quantity: the niri documentation states "Working hardware acceleration is required for running niri." ([S-NIRI-WIKI]). The consequence for platforms whose display is a firmware frame buffer is recorded in [KOS-REQ-03](../requirements/hardware.md), section 5.

### 2.5 Usability, accessibility, and localization

| Candidate | Desktop elements | Accessibility | Localization and text input |
|---|---|---|---|
| Xfce | The panel package contains plugins for the application menu, the window list, the workspace switcher, the clock, the status tray, and the session actions. The notification service package contains a panel plugin ([S-PORTS-XFCE]). | Upstream documents an Assistive Technologies setting that loads the toolkit modules for the Orca screen reader, and settings for sticky keys, slow keys, bounce keys, and pointer control from the keyboard ([S-XFCE-DOCS-A11Y]). The default settings of the window manager turn on desktop zoom ([S-XFCE-XFWM4-DEFAULTS]). GTK 3 in the ports tree is linked with the AT-SPI bridge ([S-PORTS-GTK]). | The Japanese message catalogs of 16 components contain no untranslated entry on the development branch on 2026-12-05. The 4.20 branch was not measured, and translation quality was not assessed ([S-XFCE-L10N]). A keyboard layout plugin for the panel is packaged ([S-PORTS-XFCE]). |
| niri | The compositor arranges windows as scrollable tiles. Upstream states: "niri by itself is not a complete desktop environment." A panel, a notification service, portals, and an authentication agent are separate programs that upstream lists as needed and that the port does not depend on ([S-NIRI-REPO], [S-NIRI-WIKI], [S-PORTS-NIRI]). | Upstream describes "basic support for screen readers (specifically, Orca)" for a compositor started as a full session, with Xwayland and hardware acceleration as conditions, and states: "There's no built-in zoom yet" ([S-NIRI-WIKI]). No on-screen keyboard for Wayland sessions is packaged ([S-PORTS-A11Y]). | Upstream reads the keyboard layout from a systemd service. On OpenBSD the layout is set in the configuration file, of which the port installs a sample ([S-NIRI-WIKI], [S-PORTS-NIRI]). The packaged fcitx5 is built without Wayland support ([S-PORTS-INPUTMETHODS]). |
| MATE | A desktop environment with packaged panel, control center, and file manager ([S-PORTS-MATE]). | The upstream site names screen reader support, high contrast themes, and keyboard navigation ([S-MATE-SITE]). Not assessed on OpenBSD. | Not assessed. |
| LXQt | A desktop environment with packaged panel and session components ([S-PORTS-LXQT]). | Not assessed. | Not assessed. |
| GNOME | A desktop environment with its own shell ([S-PORTS-GNOME]). | The meta-package depends on the Orca screen reader. It is the only desktop meta-package in the ports tree that does ([S-PORTS-GNOME]). | The meta-package depends on the IBus modules for GTK ([S-PORTS-GNOME]). |
| KDE Plasma | A desktop environment with its own shell ([S-PORTS-KDE]). | A separate meta-package contains a magnifier, a pointer-click tool, and a speech tool ([S-PORTS-KDE]). | Not assessed. |
| Cinnamon | Not applicable: no port. | Not applicable. | Not applicable. |
| COSMIC | Not applicable: no port. | The upstream settings program contains entries for a screen reader, high contrast, color filters, a magnifier, and an on-screen keyboard ([S-COSMIC-REPO]). | The Japanese catalog of the upstream settings program defines 608 of 837 message units on the development branch ([S-COSMIC-REPO]). |

Two facts apply to every candidate.

1. No candidate brings a graphical tool for network configuration on OpenBSD. The ports tree contains no NetworkManager, connman, iwd, or wicd port, the GNOME shell is built without NetworkManager support, and the Plasma network applet is listed as not ported ([S-PORTS-TREE], [S-PORTS-GNOME], [S-PORTS-KDE]). The network page of Settings and the network status item are kulea OS components for any profile ([KOS-ARC-07](network-services.md), section 4).
2. None of the sources is a usability study. The usability of the configured default profile is evaluated by the walkthroughs of NFR-USA-004 (VT-042).

### 2.6 Application ecosystem and security integration

| Candidate | Toolkit and bundled applications | Authentication and privilege components | Separation between programs of one session |
|---|---|---|---|
| Xfce | GTK 3. The base meta-package contains a file manager, a terminal, a text editor, and an image viewer. A screenshot tool, a media player, and an archive plugin are separate packages ([S-PORTS-XFCE]). | The screen locker verifies the password through a helper that uses BSD Authentication and is installed set-group-ID `auth`. The session manager is linked with the polkit library. The polkit package contains two programs installed set-user-ID root and is built for BSD Authentication with ConsoleKit session tracking ([S-PORTS-XFCE], [S-PORTS-SESSION]). | X11: a client connected to the X server obtains the pressed state of every key through a query of the core protocol ([S-MAN-XQUERYKEYMAP]). |
| niri | None beyond a terminal and a launcher, which are dependencies of the port ([S-PORTS-NIRI]). | The packaged screen locker uses BSD Authentication, is installed set-group-ID `auth`, and is built with PAM disabled. The packaged Wayland login manager authenticates through OpenPAM. Seat management grants access to members of a dedicated group ([S-PORTS-WAYLAND], [S-PORTS-DISPLAY-MANAGERS]). | The upstream security model treats programs that run without a sandbox as trusted. A program with access to the Wayland socket can record the screen, emulate input, and read the clipboard ([S-NIRI-WIKI]). |
| MATE | GTK 3. A document viewer, an archive manager, and a calculator are packaged ([S-PORTS-MATE], [S-PORTS-APPS]). | ConsoleKit and the system message bus are required ([S-PORTS-MATE]). | X11, as for Xfce. |
| LXQt | Qt 6. | The session depends on a separately packaged screen locker. Power management requires the system message bus ([S-PORTS-LXQT]). | X11, as for Xfce. In the Wayland session, as defined by the selected compositor. |
| GNOME | GTK 4. | The GNOME display manager is required and authenticates through OpenPAM ([S-PORTS-GNOME], [S-PORTS-DISPLAY-MANAGERS]). | X11, as for Xfce. |
| KDE Plasma | Qt 6. | The screen locker depends on OpenPAM. The session is started through ConsoleKit ([S-PORTS-KDE], [S-PORTS-DISPLAY-MANAGERS]). | X11, as for Xfce. |
| Cinnamon | Not applicable: no port. | Upstream requires PAM ([S-CINNAMON-REPO]). | Not applicable. |
| COSMIC | Not applicable: no port. | The upstream greeter requires PAM ([S-COSMIC-REPO]). | Not applicable. |

The browser, the email client, and the office suite of the default application set are packaged independently of every desktop environment ([S-PORTS-BROWSERS], [S-PORTS-MAIL], [S-PORTS-OFFICE]).

### 2.7 Maintenance burden and long-term sustainability

| Candidate | Work that the project would own | Facts that bear on sustainability |
|---|---|---|
| Xfce | The default configuration, the session script, the power and lock integration of section 5, and the components that no candidate provides (network page, status items). | Upstream states the intention to "Keep X11 compatibility for the foreseeable future". Its X11 window manager stays X11-only, and its separate Wayland compositor has preview releases and no OpenBSD port. The 4.22 series stays on GTK 3 ([S-XFCE-WAYLAND-ROADMAP], [S-XFCE-RELEASES], [S-PORTS-TREE]). The two latest stable series were released 24 months apart ([S-XFCE-RELEASES]). The X server is part of the base system (PC-13). |
| niri | The integration set of section 8, and the qualification of a second session type for every release. | One account authored 2590 of the 3125 commits of the repository. The niri documentation states that the compositor library on which niri is built has no regular stable releases, that niri uses development snapshots of it, and that its interfaces and behavior change frequently. The continuous integration of the upstream project has no OpenBSD job ([S-NIRI-REPO], [S-NIRI-WIKI]). The release notes of OpenBSD 7.9 list niri among the Wayland compositors, and the release notes of OpenBSD 7.8 do not ([S-OB-78], [S-OB-79]). The session device access of the base system changed after the 8.0 release ([S-SRC-LOGIN-WSCONS]). |
| MATE | As for Xfce, with ConsoleKit and the system message bus as fixed parts of the session. | The three latest stable series were released in February 2020, August 2021, and February 2024. Wayland work is in the development series ([S-MATE-SITE]). |
| LXQt | As for Xfce, with the Qt 6 libraries as an additional stack beside the GTK stack of the kulea OS components. | Upstream releases twice a year. The release notes of 2.5.0 record that a KDE library on which the monitor settings depend ended its X11 support ([S-LXQT-RELEASES]). |
| GNOME | Not determined: the packaged version cannot follow upstream. | Upstream releases from 50 on contain no X11 back end, and the upstream session manager relies on the systemd service manager from 49 on ([S-GNOME-RELEASES]). The port keeps the session manager at a pre-release of 49 and the display manager at 48 ([S-PORTS-GNOME]). |
| KDE Plasma | Not determined: the packaged series is the last with an X11 session. | Upstream 6.8 starts Wayland sessions only, and upstream supports the X11 session of the earlier series "into early 2027" ([S-KDE-ANNOUNCE]). |
| Cinnamon | The creation and maintenance of the ports of the desktop: no port of Cinnamon exists, and none of the twelve components that were searched is a port (section 2.3). ADR-0004 and ADR-0005 exclude this work. | No porting work for OpenBSD was found in the archive of the OpenBSD ports mailing list ([S-MARC-PORTS]). |
| COSMIC | The creation and maintenance of ports for about 30 component repositories. ADR-0004 and ADR-0005 exclude this work. | Upstream published ten feature releases between 2026-07-14 and 2026-12-01 ([S-COSMIC-REPO]). No porting work for OpenBSD was found ([S-MARC-PORTS]). |

### 2.8 Constraints taken from the evaluation

The following constraints of the desktop upstreams and of their OpenBSD packages bind the design of sections 3 to 9. They are the constraints to which [KOS-FND-04](../foundation/principles.md), section 3, refers.

1. No packaged graphical network configuration tool exists (section 2.5).
2. The Xfce power manager is not part of the Xfce meta-package. Its port documentation states that it requires the system message bus and the UPower daemon, and it depends on the polkit and ConsoleKit2 packages ([S-PORTS-XFCE]). The UPower port documentation requires `apmd(8)` and the system message bus ([S-PORTS-SESSION]).
3. The polkit package is a library dependency of the Xfce session manager. It is therefore installed with every Xfce installation, whether or not the session uses it for authorization ([S-PORTS-XFCE]).
4. Xfce session actions for shutdown and restart work either through membership in the `_shutdown` group or through ConsoleKit2, polkit, and the system message bus. The port documentation ties suspend from the session dialog to ConsoleKit2 and polkit ([S-PORTS-XFCE]). The upstream documentation states: "The Xfce Desktop requires an active ConsoleKit session to function properly." ([S-XFCE-SESSION-DOCS]).
5. Every packaged graphical login manager other than `xenodm(1)` authenticates through OpenPAM ([S-PORTS-DISPLAY-MANAGERS]).
6. A Wayland session requires kernel mode setting with hardware acceleration for niri, and the device access model for such sessions changed in the base system after the 8.0 release ([S-NIRI-WIKI], [S-SRC-LOGIN-WSCONS]).
7. The Orca screen reader is not a dependency of Xfce. The speech service is a separate package that Orca does not depend on. The Orca port of the baseline release, version 50.2, builds no component with the Rust toolchain. The port of the development tree, version 51.2, builds one, which limits that version to the architectures of the toolchain ([S-PORTS-A11Y], [S-PORTS-ARCH-DEFINES]).
8. The packaged fcitx5 is version 5.1.11 and is built without Wayland support. The packaged IBus is 1.5.34 in the 8.0 release. The Mozc engine has no port ([S-PORTS-INPUTMETHODS], [S-MIR-80-PKG-AMD64]).
9. Official packages install their system-wide default files as samples under `/etc/xdg`. A kulea package cannot install a file at the same path (NFR-CMP-004), so the defaults of a profile are delivered in a directory of their own (section 3.3).

### 2.9 Result

The following conclusions are the project's own and are the basis of ADR-0009 and ADR-0010.

1. Xfce 4.20 on X11 is the proposed default profile. Its upstream release, its OpenBSD package, and the port documentation describe the same configuration, every program of the session is an official package of the baseline release, and its display path depends only on the base system.
2. niri is proposed as an experimental profile after the first general release, under the conditions of section 8.3. It is a compositor, and the session around it is an integration product that the project would own.
3. MATE and LXQt are the recorded alternatives for the default profile. Their evaluation is completed, with measurements and assessments of the entries marked "Not assessed", only if a fact of section 2.7 about Xfce changes.
4. GNOME and KDE Plasma are not proposed. The packaged versions are the last upstream series with an X11 session, and the port documentation records that the later series cannot be adopted in their present form.
5. Cinnamon and COSMIC are not proposed. Neither has a port, and the project takes third-party software only from the official packages (ADR-0004, ADR-0005).

## 3. Xfce profile composition

### 3.1 Form of the profile

The Xfce profile is delivered as a desktop profile package (KC-13): a kulea package that contains the session start file of section 4.4, the defaults of section 3.3, and the commands of section 9, and whose dependencies name the official packages of section 3.2, except those for which the table of that section states another origin. The official packages are installed unmodified from the OpenBSD package repository (ADR-0004). The resolution of dependencies across the two repositories is specified in [KOS-ARC-06](packages-updates.md), section 6, which states what VT-009 observed.

The profile depends on the base meta-package `xfce` and on individually named additional packages. It does not depend on the meta-package `xfce-extras`, which adds six applications, three file manager plugins, and 23 panel plugins ([S-PORTS-XFCE]). The profile names the packages among them that a requirement calls for (DP-3).

### 3.2 Packages

Versions are those of the 8.0 package index for amd64 ([S-MIR-80-PKG-AMD64]). The contents of the meta-package and the build options are those of the ports tree ([S-PORTS-XFCE]).

| Function | Package | Origin in the profile |
|---|---|---|
| Window manager and compositor | `xfwm4-4.20.0p2` | Meta-package `xfce-4.20.0p0` |
| Panel: application menu, window list, workspace switcher, clock, status tray, session actions | `xfce4-panel-4.20.8` | Meta-package |
| Session manager and session start script | `xfce4-session-4.20.4` | Meta-package |
| Desktop settings and settings storage | `xfce4-settings-4.20.5`, `xfconf-4.20.0` | Meta-package |
| Desktop background and icons | `xfdesktop-4.20.2` | Meta-package |
| File manager and thumbnails | `thunar-4.20.10`, `tumbler-4.20.2` | Meta-package |
| Notifications | `xfce4-notifyd-0.9.7p0` | Meta-package |
| Screen locker | `xfce4-screensaver-4.20.2p0` | Meta-package |
| Volume control for `sndio(7)` | `xfce4-mixer-4.20.0p0` | Meta-package |
| Application finder, task manager | `xfce4-appfinder-4.20.0p0`, `xfce4-taskmanager-1.6.0` | Meta-package |
| Theme | `greybird-3.23.4p0`, `xfwm4-themes-4.10.0p0` | Meta-package |
| Terminal, text editor, image viewer | `xfce4-terminal-1.2.0`, `mousepad-0.7.0`, `ristretto-0.14.0` | Meta-package. They are candidates of the default application set (section 6). |
| Battery indicator, display brightness, display power management | `xfce4-power-manager-4.20.1` | Named by the profile. The package is in neither Xfce meta-package. |
| Keyboard layout indicator | `xfce4-xkb-0.9.0p0` | Named by the profile |
| Lock request receiver | `xidle(1)` | Base system (section 5.2) |
| Fonts for the supported languages | Selected by ADR-0025 | Named by the profile |
| Input method framework and engine | Selected by ADR-0025 | Packages of the default package set of the installation media, installed when a language that needs them is selected (LN-005) |
| Screen reader, speech service, synthesizer | Selected by ADR-0024 | Named by the profile |
| Automatic mounting of removable storage | Selected by ADR-0031 | Named by the profile |
| Default applications outside the meta-package | Selected by ADR-0030 | Packages of the default package set of the installation media. They are not dependencies of the profile package (section 6). |

The following packages are installed as dependencies of the packages above. Their role in authorization depends on the variant of section 5.1.

| Package | Required by | Privileged content |
|---|---|---|
| `dbus-1.16.2p1v0` | Session message bus of the desktop. System message bus for the power manager. | The service `messagebus`. A helper for starting system services, installed set-user-ID root and executable by one group ([S-PORTS-SESSION]). |
| `upower-1.91.3` | `xfce4-power-manager` (library dependency) | A daemon started on demand by the system message bus. The port is limited to architectures with power management support ([S-PORTS-SESSION]). |
| `polkit-127p0` | `xfce4-session` (library dependency), `xfce4-power-manager` | A daemon that runs as a dedicated user and is started on demand by the system message bus. Two programs installed set-user-ID root ([S-PORTS-SESSION]). The updated stable packages contain `polkit-128` ([S-MIR-STABLE-80]). |
| `consolekit2-1.2.7p0` | `xfce4-power-manager` (run dependency) | A daemon started on demand by the system message bus ([S-PORTS-SESSION]). |

### 3.3 Default configuration of the profile

The profile package supplies the following defaults. It does not write into home directories.

| Default | Content | Requirement |
|---|---|---|
| Panel layout | One panel with the application menu, the window list, the workspace switcher with two workspaces, the status tray, the notification plugin, the volume control, the keyboard layout indicator, the power indicator on machines with a battery, the clock, and the session menu | FR-DSK-004 |
| Screen lock | Lock on request, lock after 10 minutes without input, password required to unlock | FR-DSK-002, NFR-SEC-009 |
| Notifications | Notification service started with the session, with its log enabled and the level of the log set so that a displayed notification is logged | FR-DSK-011 |
| Window manager | Desktop zoom enabled, as in the upstream default | AX-007 |
| Accessibility | The Assistive Technologies setting of Xfce enabled, and the key combination that starts and stops the screen reader (ADR-0024) | AX-002, AX-006 |
| Appearance | One theme with a variant of increased contrast, and the interface font and size from which text scaling starts | AX-003, AX-004 |
| File type associations | The associations of FR-APP-003 for the default application set | FR-APP-003 |
| Session programs | Start entries for the lock request receiver, the input method framework, and, when enabled, the assistive programs | Section 5 |
| Artwork | Background and sign-in screen artwork of the project (KC-15). No artwork of OpenBSD or of another project is used without a permission recorded in [KOS-OPS-06](../operations/licensing.md), section 8. | NFR-LIC-006 |

Delivery follows constraint 9 of section 2.8.

1. The defaults are files in a directory that the profile package owns. The session start file of the profile places this directory ahead of `/etc/xdg` in the configuration search path of the session. The location of the directory is assigned in [KOS-ARC-08](configuration.md), section 3.
2. Files that official packages install under `/etc/xdg` are not replaced and not edited.
3. The start entries of the kulea OS components that belong to the distribution layer (Session Agent, Setup Assistant) are installed by the packages of those components, with file names that begin with `kulea-`, in the start entry location that KOS-ARC-08, section 8, assigns. They are not part of a profile.
4. VT-015 shows that the defaults of the profile are read through the search path: the panel layout, the start entries, the settings store, a file type association, a preferred application, and a keyboard shortcut each took effect from a file in the directory of the profile, and none needed another mechanism (record of VT-015, sections 6.2 and 6.6). The file manager and the thumbnail service have no default in the table above and were not examined.
5. The settings store merges the files of one channel from the directories of the search path, property by property (KOS-ARC-08, section 8.1). The profile therefore delivers, for a channel, only the properties that it sets.

A user changes any of these defaults with the settings programs of Xfce. The change is stored in the user's home directory by Xfce and takes precedence over the defaults of the profile.

## 4. Sign-in and session start

### 4.1 Display manager

The sign-in screen is presented by `xenodm(1)` of the base system (ADR-0011). The service is enabled at installation with the flags `-config /etc/kulea/xenodm/xenodm-config`, written to `/etc/rc.conf.local` through `rcctl(8)` (deviation DEV-02, [KOS-ARC-02](openbsd-integration.md), section 6). The option names the configuration file that the display manager reads in place of its default file ([S-MAN-XENODM]). No file under `/etc/X11/xenodm` is changed (NFR-CMP-001).

### 4.2 Configuration files

The directory `/etc/kulea/xenodm` is delivered by the default configuration package (KC-12) and contains four files. They are common to all profiles.

| File | Content |
|---|---|
| `xenodm-config` | The resources of the display manager. The entries for the server list, the authorization directory, and the exported environment keep the values of the default configuration file of the baseline release and name the unmodified files of the base system. The startup and reset entries of the console display name the two session record programs of the project ([KOS-SEC-03](../security/privilege-trust.md), section 6.2). The entries for the widget resources, the setup script, and the session script name the three files below. The resource `autoLogin` is not set in the delivered file. Operation OP-32 sets it, and operation OP-22 removes it. |
| `Xresources` | The resources of the sign-in widget: prompts, greeting, faces, colors, key translations, and `allowRootLogin` set to false. With the default configuration of OpenBSD 8.0, a sign-in as root at the sign-in screen starts an X session for root (record of VT-032), so this setting is necessary, and AT-DSK-01 tests it. The file defines the translation table of the widget in full and does not extend the built-in table. The built-in table binds a key combination to an action that disables the access control of the X server ([S-XENOCARA-XENODM], [S-MAN-XENODM]). The kulea table contains the editing keys, the keys that complete a field, and the keys of the fallback session (section 4.6), and it does not contain that action. |
| `Xsetup_0` | The script that prepares the screen before the sign-in widget is shown. It sets the background, applies the keyboard layout of `/etc/kulea/keyboard` ([KOS-ARC-08](configuration.md), section 8), removes the session record, and starts no window. The manual states that windows started by this script remain operable with the pointer while the widget holds the keyboard ([S-MAN-XENODM]). The setup script of the base system starts a console log window ([S-XENOCARA-XENODM]). The kulea script does not. |
| `Xsession` | The session script of section 4.4. It executes the session start file that the profile package delivers. |

The session record programs write and remove the record from which the Privileged Helper determines the local session user. Each of them then executes the program that the default configuration of the baseline release names for its entry, unchanged and with the same environment (KOS-SEC-03, section 6.2). The programs of the base system that run as root when a session starts and ends are therefore named, not copied, and a change of these programs in a later baseline release takes effect without a change of the profile. Two of them changed in the development tree after the 8.0 release ([S-XENOCARA-XENODM]). The default configuration file of the base system is an interface on which this design depends. It is entry UI-21 of the upstream interface inventory (KOS-ARC-02, section 7), and its content is compared with the kulea file at every baseline adoption.

### 4.3 Authentication and session context

`xenodm(1)` verifies the account name and password through BSD Authentication, with the authentication style of the login class of the account. It refuses an account whose shell is not listed in `/etc/shells`. It then applies the user context of the login class and runs the session script as the user ([S-XENOCARA-XENODM], [S-MAN-XENODM]). The resource limits and the file creation mask of the class reach the session. Of the environment that the class sets, the session receives only the variables that the configuration of the display manager names for export (record of VT-014, section 7.1). No PAM library takes part in sign-in.

The consequences for the design are:

1. The login class `kulea` of ADR-0028 governs the resource limits of the graphical session. VT-014 shows this for a class supplied in `/etc/login.conf.d`: in a session that `xenodm(1)` starts, in the fallback session, and in a program that a start entry of the session runs (record of VT-014, section 6). The class sets no environment: the environment of the session comes from the session start file of the profile.
2. The default configuration file of the display manager exports the run-time directory variable that the user context sets ([S-XENOCARA-XENODM]). The kulea file keeps the entry.
3. Direct sign-in of the root account is refused by the widget resource and, independently, by the disabled root password (ADR-0028).

### 4.4 Session script

The session script runs with the privileges of the signed-in user. It performs the following steps in order.

1. It redirects its output to the error file in the home directory, as the session script of the base system does ([S-XENOCARA-XENODM]).
2. If the sign-in widget passed the argument `failsafe`, it starts the fallback session of section 4.6 and ends.
3. If the home directory contains a `.xsession` file, it runs that file in place of the default session and ends. This keeps the documented OpenBSD behavior for users who maintain their own session (NFR-CMP-006).
4. It sets the language of the session from the per-user language setting, or from the system default language where the user has set none (LN-008).
5. It applies the keyboard layout of `/etc/kulea/keyboard` to the X server. Layouts that the user has configured in the keyboard settings of Xfce are applied by Xfce afterward and take precedence.
6. It sets the input method variables of ADR-0025 when the language of the session requires an input method.
7. It executes the session start file of the installed profile. The session start file of the Xfce profile places the defaults directory of the profile ahead of `/etc/xdg` in the configuration search path (section 3.3) and starts the Xfce session with `startxfce4`. In variant B of section 5.1 it passes the option that starts the session under ConsoleKit ([S-PORTS-XFCE]).

When the session ends, the display manager resets the X server and presents the sign-in screen again ([S-MAN-XENODM]). The location of the system default language and of the per-user language setting is assigned in KOS-ARC-08. The script contains no secret and takes no input other than the session argument and the files named above.

A session that a user starts from an own `.xsession` file is outside the profile. The defaults of section 3.3 and the session services of section 5 then apply only as far as that file starts them.

### 4.5 Presentation of the sign-in screen

| Property | Specified design | Requirement |
|---|---|---|
| Fields | An account name field and a password field. The password is not echoed. | FR-DSK-001 |
| Operation | Keyboard only. The translation table of the widget binds every action to a key ([S-XENOCARA-XENODM]). | AX-020 |
| Text size and contrast | Faces of at least 18 points and colors with a contrast ratio of at least 4.5 to 1, set in `Xresources`. The typeface is one that the X sets of the base system contain. | AX-020 |
| Text | Prompts, greeting, and failure message are resources. The widget draws them with the functions of the font library for strings of eight-bit characters ([S-XENOCARA-XENODM], [S-MAN-XFT]). It therefore does not display Japanese text. The sign-in screen is presented in English in the first general release, and the release notes state this, as LN-013 permits. VT-019 confirms the finding on the baseline release. | LN-013 |
| Keyboard layout | The system keyboard layout. It is one selection, which operation OP-17 writes to `/etc/kbdtype` for the console ([S-MAN-KBD]) and to `/etc/kulea/keyboard` for the sign-in screen and the sessions (KOS-ARC-08, section 8). The X server by itself takes its layout from the keyboard encoding of the console when it starts ([S-XENOCARA-XSERVER-WSCONS]). The setup script applies the value of the second file, so that a changed selection takes effect at the next start of the sign-in screen. The table that relates the identifiers of the two files follows the table of the X server (ADR-0025). | LN-004 |
| Session selection | One session type. The Return key starts the default session. | ADR-0011 |
| Automatic sign-in | Off. An administrator turns it on through operation OP-32, which is destructive action DA-05. | FR-ACC-006 |
| Assistive technology | The widget is not exposed to assistive technology, and the sign-in screen has no speech output. | AX-021, section 10 |
| Artwork | No logo of another project. The default resource file of the base system names OpenBSD logo files ([S-XENOCARA-XENODM]). The kulea file does not. | NFR-LIC-006 |

### 4.6 Fallback session

The fallback session provides one terminal window without a desktop environment (FR-DSK-010). A user starts it by pressing F1 or Ctrl+Return in place of Return after typing the password. These are the key translations of the default resource file of the base system, which the kulea resource file keeps ([S-XENOCARA-XENODM]). The greeting line of the sign-in screen and the user guide state the key.

Two further properties follow from the display manager.

1. When the session program cannot be executed, the display manager starts its fail-safe client, which is a terminal by default ([S-MAN-XENODM]).
2. When the default session starts and ends at once, for example because of a damaged user configuration, the sign-in screen returns (section 4.4), and the user enters the fallback session with the key.

## 5. Session services

### 5.1 Power actions

The base system provides five facts on which the design rests.

1. `shutdown(8)` is executable by members of the `_shutdown` group, which has no members by default ([S-MAN-SHUTDOWN]).
2. Suspend and hibernation on request pass through `apmd(8)`, which is disabled by default. Its request socket is accessible to root and to the members of the group `wheel` only ([S-MAN-APMD], [S-SRC-APMD]).
3. By kernel defaults, closing the lid suspends the computer and the power button shuts it down. The source of the button driver shows that the kernel hands a lid or sleep-button event to a process that holds the power device open, and starts the suspend itself only when no process does ([S-MAN-ACPIBTN]). VT-013 observed the case that this source does not cover: with the fixed power button of ACPI set to suspend (`machdep.pwraction=2`), the kernel starts the suspend itself and does not ask `apmd(8)`, also while `apmd(8)` runs. Only the resume reaches `apmd(8)` (record of VT-013, section 6.7).
4. The source of `apmd(8)` shows one suspend path for a kernel event, a request on its socket, and the automatic action at a battery level: it runs the hook script in `/etc/apm`, waits until the script ends, and then requests the suspend. After resume it runs the resume hook ([S-SRC-APMD]). It logs the exit status of a hook script and requests the suspend whatever the status is.
5. A suspend that the kernel refuses returns no error to the requester: `zzz(8)` ends as it does after a suspend (record of VT-013, section 6.1).

`apmd(8)` is enabled in the default configuration (KOS-ARC-07, section 2). The default configuration leaves the power button at the kernel default, shut down, and offers no setting that makes it suspend, because that suspend does not pass through the hook scripts (fact 3; ADR-0009, section 6, rule 5). Every other suspend path of the default configuration passes through `apmd(8)` and its hook scripts. VT-013 observed this for `zzz(8)`, `ZZZ(8)`, the entries of the profile, and the requests of Xfce. The lid and the battery level are not observable in the test rig and stay for hardware qualification.

Two variants of the session integration are specified. Variant A is the preferred design. VT-013 examined both (record of VT-013). The choice between them is made at gate G1 under ADR-0009, section 6, rule 5, together with ADR-0031.

| Action | Variant A: without session tracking | Variant B: with ConsoleKit2 and polkit |
|---|---|---|
| Shut down, restart | The Xfce session dialog asks ConsoleKit2, which does not authorize a session that it does not track, and then runs `shutdown(8)`. Accounts created by the Installer and by Settings are members of `_shutdown`. For an account that is not a member, the entries end the session and leave the computer on. | The Xfce session dialog requests the action through ConsoleKit2, whose rule authorizes the members of `_shutdown`. For every other active local session the session manager runs its own helper as root through `pkexec`, which the policy of the Xfce package allows. Accounts are not members of `_shutdown`. |
| Suspend, hibernate on request | The session menu entry runs the session action command (section 7), which requests operation OP-05 of the Privileged Helper. The helper accepts the request from the local session user without authentication (class A) and passes it to `apmd(8)`. The Suspend entry and the Suspend and Hibernate buttons of Xfce do not use the helper: the session manager runs `zzz(8)` itself for a member of `wheel` and suspends nothing for another account. A default of the profile removes them. | The Xfce session dialog and the power manager request the action through ConsoleKit2, whose rule authorizes the members of `wheel`. For every other active local session the session manager runs its own helper as root through `pkexec`. Operation OP-05 is not used. |
| Lock before suspend and hibernation | The hook scripts of section 5.2, for every path. | The same hook scripts. The Xfce screen locker is built for ConsoleKit session management ([S-PORTS-XFCE]). |
| Lid, power button | Lid: the kernel default, with the suspend performed by `apmd(8)`; this is taken from the source and is not observable in the test rig. Power button: the kernel default, shut down. | As variant A. |
| `zzz(8)` and `ZZZ(8)` in a terminal | Available to administrators, through the socket permissions of `apmd(8)`. | As variant A. |
| Session start | `startxfce4` | `startxfce4` with the ConsoleKit option. The session depends on the system message bus. |

The packages polkit and ConsoleKit2 are installed in both variants, because they are dependencies of Xfce packages (section 3.2). The variants differ in whether session actions depend on them. In variant A the authorization of power actions lies in two places that the project specifies and tests: group membership for shutdown, and the operation catalog of the helper for suspend ([KOS-SEC-03](../security/privilege-trust.md), section 4). This is independent of the desktop environment and therefore also serves a later profile (AR-7). In variant B the authorization lies in the rules that the official packages ship for polkit. VT-013 shows that these are two sets of rules that disagree: the rule of ConsoleKit2 asks for a group, and the policy of the helpers of Xfce allows every active local session (record of VT-013, section 6.4).

The system message bus is part of the default service set of the Xfce profile in both variants, because the power manager requires it together with the UPower daemon (section 2.8, constraint 2). With the system message bus running, the daemons of polkit and ConsoleKit2 are startable on demand in both variants. VT-015 shows that they run in a default session of variant A: the session manager asks the system message bus for ConsoleKit2 although the session is started without the ConsoleKit option, ConsoleKit2 asks for polkit, and the power manager asks for the UPower daemon, each within seconds of the start of the session (record of VT-015, section 6.6). VT-013 shows that ConsoleKit2 then holds no session for the user, that polkit grants such a session nothing without the authentication of an administrator, and that no authentication agent runs (record of VT-013, section 6.4). In variant A the power manager can therefore neither suspend after an idle period nor run its backlight helper. Whether the brightness control of FR-DSK-006 operates in variant A is not established: the test rig has no backlight.

The session menu of FR-DSK-003 offers Lock, Sign out, Suspend, Restart, and Shut down. It offers Hibernate on a computer whose installation is prepared for hibernation. The session menu of Xfce offers no Restart by default, and its entry Switch User ends the session without a question. A default of the profile sets the entries: it adds Restart and removes Switch User (record of VT-013, section 6.5). In variant A the profile supplies the entries for Suspend and Hibernate as desktop entries that run the session action command. The packaged panel plugins do not present them together with the entries of Xfce as one menu: the session menu of Xfce takes no other entry, and a launcher with two entries is a button with a menu of one (VT-015, row V-7; VT-013, row M-3). The layout of variant A is therefore not fixed. It is decided with the choice of the variant. In variant B all entries are those of Xfce.

#### Battery

The defaults of FR-DSK-009 are:

| Item | Default |
|---|---|
| Low charge level | 10 percent of capacity remaining, on battery power |
| At the low level | A notification that remains until dismissed, and the low state of the power indicator |
| Critical charge level | 5 percent of capacity remaining, on battery power |
| At the critical level | Hibernate, on a computer whose installation is prepared for hibernation ([KOS-ARC-05](install-boot-storage.md), section 4). Suspend on every other computer. |
| Suspend after an idle period | Off. The display is turned off after the idle period of the screen lock. |

The action at the critical level is performed by `apmd(8)`, through its option for automatic hibernation or suspend at a stated battery percentage ([S-MAN-APMD]). It therefore takes effect at the sign-in screen, in a locked session, and in the fallback session, does not depend on the authorization path of a session, and passes through the hook scripts of section 5.2. The option is part of the service flags that the default configuration writes on a computer that reports a battery (DEV-02). The corresponding action of the Xfce power manager is set to none, so that one mechanism acts. The power manager supplies the indicator, the notification at the low level, and the brightness control of FR-DSK-006.

Three statements bound this design.

1. Suspend at the critical level keeps the session in memory and reduces consumption. Unsaved work is lost if the battery is exhausted before external power is connected. Hibernation does not have this limit, which is the reason for selecting it where the installation is prepared for it. Hibernation is qualified per model (HW-009), and the qualified hardware list states the models for which it is not qualified.
2. The levels and the action are system settings. The first general release provides no graphical control for them. An administrator changes them with the service flags of `apmd(8)`, as the OpenBSD documentation describes, and the user guide states the procedure.
3. VT-013 examined the idle suspend setting of the power manager: it suspends through ConsoleKit2 in variant B and suspends nothing in variant A. The action at the critical level, the indicator of the battery, the notification at the low level, and the brightness control are not observable in the test rig, which has no battery and no backlight, and stay for hardware qualification (record of VT-015, rows V-2 and V-5). VT-015 observed that the power manager and the UPower daemon run and that the UPower daemon reports no battery; the popup of the indicator was not opened (row V-4).

### 5.2 Screen lock

The screen locker is `xfce4-screensaver`. It verifies the password of the session user with a helper that uses BSD Authentication ([S-PORTS-XFCE]). The lock command of the profile (section 9) asks the locker to lock and returns when the locker reports that it is active.

| Case | Mechanism |
|---|---|
| On request | Session menu entry and keyboard shortcut, which run the lock command |
| After the idle period | The idle timer of the screen locker, 10 minutes by default. The user sets 1 to 60 minutes in Settings (FR-SEC-003). Turning the idle lock off is destructive action DA-09. |
| Before suspend and hibernation | The hook scripts `/etc/apm/suspend` and `/etc/apm/hibernate` (deviation DEV-06) |
| After resume | The hook script `/etc/apm/resume`, which repeats the lock request |

Lock before suspend works as follows.

1. The session runs `xidle(1)` of the base system as the lock request receiver, with no corner position, no inactivity timeout, and the lock command as its program. In this configuration `xidle(1)` runs its program only when it receives the signal SIGUSR1 ([S-MAN-XIDLE]).
2. The hook script reads the session record (KOS-SEC-03, section 6.2) and sends this signal to the `xidle(1)` process of the recorded account. A signal to this program is the mechanism that the manual of `apmd(8)` gives as its example of a suspend hook ([S-MAN-APMD]).
3. The lock command, run by `xidle(1)` inside the session, locks the session and then records the time of the completed lock in a lock state file in the run-time directory of the session.
4. The hook script waits until the lock state file is newer than its signal, for at most five seconds, and ends. `apmd(8)` waits for the hook script before it requests the suspend (section 5.1, fact 4).
5. When no session record exists, the hook script ends at once. This is the state at the sign-in screen, where no session is open.

The hook scripts run as root. They read the session record, send one signal, and compare the time of one file. They perform no other operation on a file that the session user can write, and they take no input. If the lock state file does not become current within five seconds, the hook script writes a record to the system log and ends, and the computer suspends. The hook script cannot prevent the suspend (section 5.1, fact 4). The resume hook repeats the request, so that a session that locked too late is locked when the computer resumes. A session whose lock request receiver does not act stays unlocked across the suspend and after the resume. VT-013 observed this with a stopped receiver. The design does not close this case; a measure for it is decided at gate G1.

VT-013 examined the paths in guests of the test rig, with an ACPI table, a disk controller, and a keyboard of the rig that let a guest suspend, hibernate, and keep its session (record of VT-013, sections 3 and 6.7). On the paths through `apmd(8)`, which are `zzz(8)`, `ZZZ(8)`, the entries of the profile, the entries of Xfce, and in variant B the idle suspend of the power manager, the result is the same in both variants: the lock was complete about one second before the suspend request, the display showed nothing of the session after the wake, typed text did not reach the session, and the password unlocked the same session. With the power button set to suspend, the session was not locked before the suspend and was locked by the resume hook after it. That path is not offered (section 5.1). The lid and the critical battery level are not observable in the rig.

NFR-SEC-009 is met only when the session is shown locked on resume on every suspend path of the default configuration. The paths that the rig cannot present, and every path on the firmware and the display of a computer, are examined in hardware qualification. In the rig a session did not survive a resume when its only keyboard was a USB keyboard. Whether a computer behaves in the same way is examined there too.

The idle period is a setting of the screen locker, stored per user. Settings reads and writes it through the lock configuration command of the profile (section 9). The preferences dialog of the screen locker remains available. A value that a user sets there outside the range of Settings is shown by Settings as a custom configuration and is left unchanged (KOS-ARC-08, section 5).

### 5.3 Notifications

The notification service is `xfce4-notifyd`, started with the session. Its package contains the service for the session message bus and a panel plugin ([S-PORTS-XFCE]). kulea OS components raise notifications through the desktop notification interface of the session message bus and through no interface specific to Xfce. The profile enables the notification log and sets the level of the log so that a displayed notification is logged: the property `/log-level` of the channel `xfce4-notifyd`, with the value `always`. With the log enabled and the level at its default, a displayed notification is not logged. The panel plugin lists logged notifications until they are dismissed (FR-DSK-011). Both are shown with a default of the profile (record of VT-015, sections 6.7 and 6.8).

### 5.4 Audio

Audio is provided by `sndio(7)` of the base system (ADR-0016). The panel shows the volume control of `xfce4-mixer`, which the port builds for `sndio(7)` ([S-PORTS-XFCE]). The output device is selected with the device control of the audio server. The server does not switch to a device that is attached while it runs ([S-MAN-SNDIO]). VT-015 shows that the mixer does not present the device control: it lists the audio server as its only sound card (record of VT-015, row A-4). Settings therefore presents the control, as a setting that the desktop environment does not provide on OpenBSD (KOS-ARC-01, section 5.4). The control needs no privilege. Recording of audio and video is off in the default configuration and is turned on by an administrator in Settings (operation OP-35).

### 5.5 Removable storage

Attachment and detachment of removable storage are specified by ADR-0031. The profile contributes two things: the file manager shows the mounted storage, and a notification announces attachment and safe removal (FR-FIL-002 to FR-FIL-004). The file manager of the profile has no volume management of its own on OpenBSD (section 2.3).

### 5.6 Keyboard layout and input method

1. The keyboard layout of the session at its start is the system keyboard layout (section 4.5). A user adds layouts in the keyboard settings of Xfce and switches between them with the layout indicator of the panel or with the documented key combination (FR-DSK-007).
2. A change of the system keyboard layout in Settings (operation OP-17) writes both files of section 4.5. The sign-in screen and new sessions use the new layout at their next start, and the console at the next start of the computer (KOS-ARC-08, section 4). Settings applies the same layout to the running session with the keyboard settings of the profile.
3. When the language of the session requires an input method, the session script exports the three variables that the port documentation of the selected framework names, and the framework is started with the session ([S-PORTS-INPUTMETHODS]). The framework, the engine, and the switching key are selected by ADR-0025.
4. The indicator of the input method framework shows the active input method. Where the framework also manages keyboard layouts, the profile shows one indicator and not two. VT-019 fixes the arrangement.

### 5.7 Accessibility

The assistive functions of the profile are selected by ADR-0024.

| Function | Provided by | Requirement |
|---|---|---|
| Accessibility interface | The AT-SPI service, started with the session. Xfce starts it when its Assistive Technologies setting is enabled ([S-XFCE-DOCS-A11Y]), and the profile enables this setting by default (section 3.3). | AX-002 |
| Screen reader with speech | Orca, the speech service, and its synthesizer, started and stopped with a documented key combination in the session | AX-006 |
| Magnification | Desktop zoom of the window manager | AX-007 |
| Keyboard assistance | Sticky keys, slow keys, bounce keys, and pointer control from the keyboard, in the accessibility settings of Xfce | AX-008 |
| Text scaling, contrast, reduced animation | Toolkit settings supplied by the settings daemon of Xfce to GTK 3 and GTK 4 programs | AX-003, AX-004, AX-011 |
| On-screen keyboard | The one packaged on-screen keyboard for X11, subject to its evaluation | AX-018 |

Speech reaches the audio device through the audio output library of the speech service and `sndio(7)` ([S-PORTS-A11Y]). Audible speech in an Xfce session on OpenBSD is established by VT-018.

### 5.8 Network status and other services

1. The network status item and the list of wireless networks are provided by the Session Agent and by Settings (section 7, KOS-ARC-07), because no candidate brings them (section 2.5).
2. Display arrangement and resolution are set with the display settings of Xfce (FR-DSK-006).
3. Printing to printers is not part of the profile in the first general release (FR-DSK-013).

## 6. Default application set

The default application set is selected by ADR-0030. One application is installed for each of the twelve functions of FR-APP-001, each from an official package (FR-APP-002). An application that is part of the Xfce meta-package belongs to the profile. Every other default application is installed as a package of its own and not as a dependency of a kulea package, so that an administrator can remove it for good (FR-APP-007, ADR-0021). The profile supplies the file type associations (section 3.3).

Four functions are covered by applications that the Xfce base meta-package contains, and one by a separate Xfce package. These are candidates of ADR-0030 and are not fixed by this document.

| Function | Candidate that belongs to Xfce | Package |
|---|---|---|
| File manager | Thunar | In the meta-package |
| Terminal emulator | Xfce Terminal | In the meta-package |
| Text editor | Mousepad | In the meta-package |
| Image viewer | Ristretto | In the meta-package |
| Screenshot tool | Xfce Screenshooter | `xfce4-screenshooter-1.11.3`, a separate package |

The seven other functions (web browser, email client, office suite, PDF viewer, audio and video player, archive manager, calculator) are covered by packages outside Xfce.

The default browser keeps the confinement configuration of its package (FR-APP-004). The profile sets the download directory of the session to the directory that this configuration permits, and the Setup Assistant states the directories that the browser reads and writes (FR-APP-005).

## 7. Session Agent

The Session Agent (KC-09) is the one background process that the project adds to a graphical session (KOS-ARC-01, section 6).

| Aspect | Specification |
|---|---|
| Start | By its start entry (section 3.3). One instance per session. A second instance ends at once. |
| Privilege | Runs as the session user. It restricts itself as NFR-SEC-006 requires. |
| Status items | Network state, available updates, and age of the last backup, shown through the status item interface of the profile (section 9) |
| Notifications | Notifications of kulea OS components that have no window open: available updates, end of maintenance, backup due |
| Scheduled update check | Once per day, when a network is available, it requests operation OP-01 of the Privileged Helper. It opens no network connection of its own (DP-12). |
| Network state | It receives state changes from the event sources of the base system (KOS-ARC-07) and does not poll with a period shorter than 60 seconds (NFR-PRF-005). |

Rules:

1. The Session Agent performs no privileged operation. Each privileged effect is a request to the Privileged Helper from the fixed operation catalog (AR-4).
2. The session is complete without the agent. If the agent is not running, the status items and its notifications are absent, the desktop, the applications, and Settings operate, and the Update Manager checks for updates when opened (NFR-REL-003).
3. The screen lock does not depend on the agent. Lock on request, after the idle period, and before suspend use the screen locker and the lock request receiver of the profile (section 5.2).
4. The agent uses the profile only through the interfaces of section 9 (AR-7).
5. The agent keeps no copy of system state. It reads state when an event arrives and when a status item is opened (AR-3).

The session action command is a second program of the component. It is started by a session menu entry, sends one request for operation OP-05 to the Privileged Helper, reports a refusal to the user, and ends. It is not a background process. It is part of the product only if variant A of section 5.1 is chosen at gate G1, and it extends the responsibility that KOS-ARC-01, section 5.8, states for the component.

## 8. niri profile

### 8.1 Scope

The niri profile is not part of the first general release (ADR-0010). It is proposed as an experimental profile for a later release, on amd64 machines whose graphics device has a kernel mode setting driver with hardware acceleration, installed through Settings after installation (FR-DSK-014). It is labeled in the interface and in the user guide wherever its evaluation records an unmet requirement among AX-006 to AX-008 (AX-017). No kulea OS component is written for it in the first general release, and none of sections 3 to 7 depends on it.

### 8.2 Integration set

niri is a compositor. A session requires the following functions, each of which the project would select, configure, test, and maintain. The table states what the OpenBSD packages provide ([S-PORTS-NIRI], [S-PORTS-WAYLAND], [S-NIRI-WIKI]).

| Function | Packaged candidate | State in the niri port | Work owned by the project |
|---|---|---|---|
| Login path | The Wayland login manager with a GTK greeter, which authenticates through OpenPAM. Or the start from a text console. | Not a dependency. The port documentation describes the start from a text console with `xenodm(1)` stopped. Upstream states that a compositor started from a console returns to an unlocked shell when it ends. | A login path that offers both profiles, whose authentication, device access, and exit behavior are verified (ADR-0011), and that provides the session record of KOS-SEC-03, section 6.2. |
| Seat and device access | The seat management daemon, with access for members of its group | Library dependency | Configuration for the baseline release, and re-verification at each adoption, because the device access model of the base system changed after 8.0 ([S-SRC-LOGIN-WSCONS]). |
| Panel and status items | A packaged panel for Wayland | Not a dependency. The upstream default configuration starts it. | Configuration, and verification of the status item interface for the Session Agent. |
| Notifications | Two packaged notification services that operate on Wayland | Not a dependency | Selection, configuration, and start. |
| Portals | The portal service with its GTK and GNOME back ends | The port installs the portal configuration file. The portal packages are not dependencies. | Start of the portals, and verification of the file chooser and of screen sharing. |
| Screen lock | The packaged screen locker, which uses BSD Authentication | Run dependency | The lock command of the contract, and lock before suspend through the hook scripts of section 5.2 with a lock request receiver for Wayland. |
| Idle handling | The packaged idle manager, built without logind support | Not a dependency | Idle lock configuration. |
| Keyboard layout | The configuration file of the compositor | A sample file is installed | Writing the system keyboard layout into the configuration, with a per-user override. |
| Input method | IBus, whose package contains a Wayland helper. The fcitx5 package is built without Wayland support ([S-PORTS-INPUTMETHODS]). | None | An extension of VT-019 to the Wayland session. |
| X11 applications | The packaged Xwayland integration | Run dependency | Verification of the default application set. |
| Start of session programs | None. Upstream relies on the systemd user session for start entries. | The port starts the compositor under a session message bus. | Start entries in the compositor configuration for the Session Agent, the input method, the notification service, and the panel. |
| Volume, brightness, and media keys | None | The port removes the upstream bindings from the default configuration | Key bindings to the controls of `sndio(7)` and of the backlight. |
| Accessibility | Orca through Xwayland. No magnification. No on-screen keyboard. | The port removes the key binding that starts the screen reader | Restoring the binding, the evaluation against AX-006 to AX-008, and the label of AX-017. |
| Authentication agent | Agents of other desktops | None | None, unless a program of the profile requires polkit. The Privileged Helper does not. |

### 8.3 Conditions

The niri profile is offered only when all of the following conditions are met. ADR-0010 records them as conditions of the decision.

1. The first general release with the Xfce profile has been published.
2. The baseline release provides device access for Wayland sessions on the console without a change of device ownership by the user. The mechanism was committed to the base system after the 8.0 release ([S-SRC-LOGIN-WSCONS]).
3. A login path that starts both profiles is selected by a revision of ADR-0011, with its authentication path and its additions to the trusted computing base reviewed.
4. VT-016 is complete: a session with panel, notifications, screen lock, idle handling, and keyboard layout, a locked session on resume on every suspend path, and a recorded result for a virtual machine without accelerated graphics.
5. Every interface of section 9 is provided and tested in the profile.
6. niri and every program of the integration set are official packages of the baseline release for amd64.
7. The accessibility evaluation of the profile is complete, and the labels of AX-017 are in place.
8. The work per baseline adoption measured in VT-016 is accepted by the project owner as part of the release alignment objective ([KOS-OPS-01](../operations/build-release.md), section 3).

## 9. Profile interface contract

The distribution layer depends on a desktop profile only through the interfaces of KOS-ARC-01, section 8. The table states how each interface is provided and which validation task establishes its behavior. VT-013, VT-015, and VT-017 are complete, and sections 3, 5, and 10 state what they observed for the Xfce profile.

| Interface | Used by | Xfce profile | niri profile | Established by |
|---|---|---|---|---|
| Graphical toolkit display connection | All graphical components | X server of the base system | Wayland compositor | VT-015, VT-016, VT-017 |
| Status item and notification interfaces | Session Agent, all components | Status tray plugin of the panel, built with the status item menu library. Notification service of Xfce ([S-PORTS-XFCE]). | Packaged panel and notification service | VT-015, VT-016 |
| Session start hook | Session Agent, Setup Assistant | Start entries, which the Xfce session processes. The Xfce packages register their own session programs in the same way ([S-PORTS-XFCE]). | Start entries in the compositor configuration | VT-015, VT-016 |
| Screen lock command | Suspend operation of the Privileged Helper and every other suspend path, through the hook scripts. Session actions. | Lock command of the profile, which drives `xfce4-screensaver` | Lock command of the profile, which drives the packaged screen locker | VT-013, VT-016 |
| Accessibility interface (AT-SPI) | All graphical components | AT-SPI service started by the session | AT-SPI service started by the session, with the limits of section 8.2 | VT-017, VT-018 |
| Input method interface of the toolkit | All graphical components | Framework selected by ADR-0025, started by the session | Framework with Wayland support | VT-017, VT-019 |
| Text scaling, theme, and animation settings | All graphical components | Settings daemon of Xfce | Toolkit settings files written by the profile | VT-015, VT-017 |

Three details refine the contract for the screen lock.

1. The lock command locks the session, returns after the locker reports that it is active, and reports failure otherwise. When it is run by the lock request receiver, it records the time of the completed lock in the lock state file (section 5.2).
2. The lock request receiver is a session process of the profile that runs the lock command on a signal from the hook scripts. In the Xfce profile it is `xidle(1)` of the base system.
3. The lock configuration command reads and sets the idle period and the idle lock state of the profile's screen locker, per user and without privilege. Settings uses it for FR-SEC-003 and for DA-09.

The lock command and the lock configuration command are scripts in the profile package. A profile that does not provide one of the interfaces is not offered (KOS-ARC-01, section 8). A profile with another display manager also provides the session record through programs that its display manager runs as root (KOS-SEC-03, section 6.2). Replacing the default profile, should a fact of section 2.7 require it, means providing this contract with another desktop environment: a profile package, a session start file, the two commands, the lock request receiver, the defaults of section 3.3, and a new run of VT-013, VT-015, VT-018, and VT-019. The components of the distribution layer do not change ([KOS-PMG-03](../project/risks.md), DEP-10).

## 10. Limitations

The following limitations belong to the specified design. They are published in the user guide and, where they concern assistive functions, in the accessibility conformance statement (AX-016).

1. **X11 input observation.** In an X11 session, a program connected to the X server can read which keys are pressed, including while a password is typed in another window of the same session ([S-MAN-XQUERYKEYMAP]). The design does not separate the programs of one session from each other. The threat model records the residual risk ([KOS-SEC-01](../security/threat-model.md)).
2. **Sign-in screen.** The sign-in screen has no speech output and is not exposed to assistive technology (AX-021). It offers one session type and is operated with the keyboard. Its text is in English, because the sign-in widget displays only text of eight-bit characters (section 4.5, LN-013).
3. **One local session.** The display manager is configured for one display and one session at a time. A second user signs in after the first has signed out.
4. **Shutdown authorization in variant A.** Membership in `_shutdown` permits `shutdown(8)` from every context in which the account runs commands, including a remote login session when an administrator has turned remote login on, and not only from the console ([S-MAN-SHUTDOWN]).
5. **Installed and unused authorization software.** The polkit and ConsoleKit2 packages, with two set-user-ID root programs, are present on the system in both variants of section 5.1 because Xfce packages depend on them ([S-PORTS-XFCE], [S-PORTS-SESSION]).
6. **Dependencies of the lock before suspend.** The lock before suspend requires `apmd(8)`, the lock request receiver, the screen locker, and the session message bus to be running. `apmd(8)` is part of the default service set. A session started from an own `.xsession` file, and a system on which an administrator has turned `apmd(8)` off, do not have this lock. If the lock is not confirmed within five seconds, the computer suspends, the event is logged, and the lock is requested again on resume (section 5.2). A session whose lock request receiver does not act stays unlocked.
7. **Battery settings.** The critical battery level and its action have no graphical control in the first general release (section 5.1).
8. **Integration verified in part.** VT-015 observed the sign-in, the start of the session, the defaults of the profile, the panel, the screen lock on request, and audio output in a guest of the test rig (record of VT-015). VT-013 observed the power actions, the lock before suspend and on resume, and the log of notifications in guests of the rig, with additions of the rig that a computer does not have (record of VT-013, section 3). The lid, the battery, the backlight, and the behavior of the firmware and the display of a computer at a suspend are not observed. Accessibility and input are the subject of VT-018 and VT-019. No service is described as supported before its evidence exists (DP-10).
9. **Resource figures.** The only memory and processor figures for the profile are those of one guest of the test rig (record of VT-015, section 6.6). They are no budget. The budgets of NFR-PRF-004 are approved on the measurements of the development previews on the reference machines (VT-041).
10. **Devices that present themselves as media devices.** The virtual filesystem layer of the file manager is built without its back ends for media transfer devices and cameras ([S-PORTS-GNOME]). Access to telephones and cameras that use these protocols is not provided by the profile.
11. **Graphics requirement of the alternative profile.** The niri profile does not operate on a display without kernel mode setting and hardware acceleration ([S-NIRI-WIKI]).
12. **Wayland.** The default profile is an X11 session. The Wayland compositor of the Xfce project has preview releases and no OpenBSD port ([S-XFCE-WAYLAND-ROADMAP], [S-PORTS-TREE]). A change of the display path of the default profile is a new decision that replaces ADR-0009.
13. **Speech in Japanese.** No packaged synthesizer speaks Japanese text that contains kanji ([S-ESPEAK-LANGS], [S-PORTS-A11Y]).
14. **A resource limit that a program reaches is not reported to the user.** In VT-014 the browser, with a limit of the data size set below its use, showed a message that named a damaged video file, and ended some minutes later without a message. With a low limit of open files it did not appear at all. No message named a limit (record of VT-014, section 14). The limits of the class `kulea` are set with a margin above the measured use for this reason ([KOS-SEC-03](../security/privilege-trust.md), section 2.2). A user whose use exceeds them is not told the cause.
15. **A hidden password in a field is exposed to programs of the session.** With GTK 4.22.5, a program of the same session obtains through the accessibility interface the content of a password field while it is hidden, and of an entry whose text is hidden. The screen reader and the events of the interface give bullets (record of VT-017, sections 4.15 and 4.16). Limitation 1 states that a program of the session can observe the keys while they are pressed. This adds that a program which starts later obtains a password that still stands in a field. The defect is one of the toolkit and is reported to its maintainers; how the content is obtained is not published before they have dealt with it ([KOS-OPS-05](../operations/maintenance-support.md), section 5.6). What a component that takes a password does about it is an open question for gate G1.
16. **A password in a graphical component under `pledge(2)` is not in locked memory.** The password field of the toolkit locks the memory that holds its text with `mlock(2)`. No promise allows that call, and a component under `pledge(2)` ends at the first character that is typed. It lives with the promise `error`, with which every refused call returns an error and the kernel reports none, or with an entry whose text is hidden. In both cases the text is in ordinary memory (record of VT-017, section 4.16). Under `unveil(2)` alone, which NFR-SEC-006 requires of a graphical component, the field works unchanged. The choice is made at gate G1.
17. **A component that the kernel ends for a refused call shows nothing.** A program under `pledge(2)` that makes a call outside its promises is ended. Started from the desktop, it disappears without a message and without a line in a log. It leaves a core file in the home directory, readable by its owner only, which in VT-017 held the text that had been typed into the program (record of VT-017, sections 4.10 and 4.13). Whether a refusal is reported, and whether a component may leave a core file, are open questions for gate G1.
18. **Keyboard focus and contrast of GTK 4 programs under the theme of the session.** With the theme of the profile, the keyboard focus on a button and on a check box of a GTK 4 program changes no pixel, the border of the check box has a contrast of 1.77 to 1, and the check box is 23 pixels high (AX-004, AX-012). With the high-contrast theme the focus is drawn when the theme is set before the program starts (record of VT-017, sections 4.14 and 6). The theme of the profile for GTK 4 programs is chosen at gate G1.
19. **Text size changed while a program runs.** A GTK 4 program that starts at 200 % keeps its layout. After a change to 200 % while it ran, the lower part of its window was below the display of the guest (record of VT-017, section 4.14).
20. **Automatic sign-in leaves no sign-in window.** When automatic sign-in is turned on, it takes effect at the next sign-out: the account that is named is signed in, whoever signed out. A sign-out of that account signs it in again at once. No sign-in window appears, and no other account can sign in at the display until an administrator turns automatic sign-in off. The setup script of the display manager (section 4.2) does not run for such a sign-in, so nothing that a session needs depends on it alone (record of VT-012, section 6.6). Whether the product offers automatic sign-in in this form is an open question for gate G1.
21. **No sign-in window after an abnormal end of the display manager.** If the main process of the display manager ends during a session, the session goes on. The display manager cannot be started again while the X server of the ended one runs, and after the sign-out no sign-in window appears (record of VT-012, section 6.6). A restart of the computer ends that X server; that the sign-in window then appears was not tried. What the product does in this state is an open question for gate G1.

<!-- source-links -->
[S-CINNAMON-REPO]: ../reference/sources.md#s-cinnamon-repo
[S-COSMIC-REPO]: ../reference/sources.md#s-cosmic-repo
[S-ESPEAK-LANGS]: ../reference/sources.md#s-espeak-langs
[S-GNOME-RELEASES]: ../reference/sources.md#s-gnome-releases
[S-KDE-ANNOUNCE]: ../reference/sources.md#s-kde-announce
[S-LXQT-RELEASES]: ../reference/sources.md#s-lxqt-releases
[S-MAN-ACPIBTN]: ../reference/sources.md#s-man-acpibtn
[S-MAN-APMD]: ../reference/sources.md#s-man-apmd
[S-MAN-KBD]: ../reference/sources.md#s-man-kbd
[S-MAN-SHUTDOWN]: ../reference/sources.md#s-man-shutdown
[S-MAN-SNDIO]: ../reference/sources.md#s-man-sndio
[S-MAN-XENODM]: ../reference/sources.md#s-man-xenodm
[S-MAN-XFT]: ../reference/sources.md#s-man-xft
[S-MAN-XIDLE]: ../reference/sources.md#s-man-xidle
[S-MAN-XQUERYKEYMAP]: ../reference/sources.md#s-man-xquerykeymap
[S-MARC-PORTS]: ../reference/sources.md#s-marc-ports
[S-MATE-SITE]: ../reference/sources.md#s-mate-site
[S-MIR-80-PKG-AARCH64]: ../reference/sources.md#s-mir-80-pkg-aarch64
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-NIRI-REPO]: ../reference/sources.md#s-niri-repo
[S-NIRI-WIKI]: ../reference/sources.md#s-niri-wiki
[S-OB-78]: ../reference/sources.md#s-ob-78
[S-OB-79]: ../reference/sources.md#s-ob-79
[S-PORTS-A11Y]: ../reference/sources.md#s-ports-a11y
[S-PORTS-APPS]: ../reference/sources.md#s-ports-apps
[S-PORTS-ARCH-DEFINES]: ../reference/sources.md#s-ports-arch-defines
[S-PORTS-BROWSERS]: ../reference/sources.md#s-ports-browsers
[S-PORTS-DISPLAY-MANAGERS]: ../reference/sources.md#s-ports-display-managers
[S-PORTS-GNOME]: ../reference/sources.md#s-ports-gnome
[S-PORTS-GTK]: ../reference/sources.md#s-ports-gtk
[S-PORTS-INPUTMETHODS]: ../reference/sources.md#s-ports-inputmethods
[S-PORTS-KDE]: ../reference/sources.md#s-ports-kde
[S-PORTS-LXQT]: ../reference/sources.md#s-ports-lxqt
[S-PORTS-MAIL]: ../reference/sources.md#s-ports-mail
[S-PORTS-MATE]: ../reference/sources.md#s-ports-mate
[S-PORTS-NIRI]: ../reference/sources.md#s-ports-niri
[S-PORTS-OFFICE]: ../reference/sources.md#s-ports-office
[S-PORTS-SESSION]: ../reference/sources.md#s-ports-session
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-PORTS-WAYLAND]: ../reference/sources.md#s-ports-wayland
[S-PORTS-XFCE]: ../reference/sources.md#s-ports-xfce
[S-SRC-APMD]: ../reference/sources.md#s-src-apmd
[S-SRC-LOGIN-WSCONS]: ../reference/sources.md#s-src-login-wscons
[S-XENOCARA-XENODM]: ../reference/sources.md#s-xenocara-xenodm
[S-XENOCARA-XSERVER-WSCONS]: ../reference/sources.md#s-xenocara-xserver-wscons
[S-XFCE-BUILD-FILES]: ../reference/sources.md#s-xfce-build-files
[S-XFCE-DOCS-A11Y]: ../reference/sources.md#s-xfce-docs-a11y
[S-XFCE-L10N]: ../reference/sources.md#s-xfce-l10n
[S-XFCE-RELEASES]: ../reference/sources.md#s-xfce-releases
[S-XFCE-SESSION-DOCS]: ../reference/sources.md#s-xfce-session-docs
[S-XFCE-WAYLAND-ROADMAP]: ../reference/sources.md#s-xfce-wayland-roadmap
[S-XFCE-XFWM4-DEFAULTS]: ../reference/sources.md#s-xfce-xfwm4-defaults
