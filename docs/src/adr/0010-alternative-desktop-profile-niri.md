# ADR-0010: Alternative desktop profile: niri on Wayland

| Field | Value |
|---|---|
| Decision ID | ADR-0010 |
| Title | Alternative desktop profile: niri on Wayland |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G3 |

## 1. Context

FR-DSK-014 permits an alternative desktop profile that is installed after installation through Settings and selected at sign-in. This decision determines whether the first general release contains a second profile built on the niri compositor, and under which conditions such a profile is added to a later release.

The original project drafts propose niri as an optional alternative desktop on Wayland for amd64, with preconfigured shell components, selected through a session chooser, and without a separate edition of the product.

No Wayland session was run on OpenBSD for this decision. The facts that bear on it are:

1. **The compositor.** niri is a Wayland compositor that arranges windows as scrollable tiles, published under the GPL-3.0 license. Its upstream project states: "niri by itself is not a complete desktop environment." It names a notification service, portals, an authentication agent, and an Xwayland integration as programs that a session needs in addition ([S-NIRI-REPO], [S-NIRI-WIKI]).
2. **Upstream activity.** Version 26.04 was released on 2026-04-25. It is the one release in the twelve months before 2026-12-05, and the preceding version 25.11 dates from 2025-11-29. The repository lists 239 contributors, and one account is the author of 2590 of its 3125 commits. The upstream documentation states that the compositor library crates on which niri is built "don't currently have regular stable releases, so niri uses git snapshots" ([S-NIRI-REPO], [S-NIRI-WIKI]).
3. **OpenBSD package.** `niri-26.04` is in the OpenBSD 8.0 package index for amd64 and arm64. The release notes of OpenBSD 7.9 and 8.0 list niri among the Wayland compositors, and the release notes of OpenBSD 7.8 do not. The port carries 12 patches and is built without the systemd feature. It depends on the seat management daemon, on the OpenBSD implementations of the input and device libraries, on a terminal, a launcher, a screen locker, and the Xwayland integration. A panel, a notification service, the portals, and an authentication agent are not dependencies. The upstream project runs no continuous integration job for OpenBSD ([S-PORTS-NIRI], [S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64], [S-OB-78], [S-OB-79], [S-OB-80], [S-NIRI-REPO]).
4. **Start of a session.** The port documentation describes the start of the compositor with a session script from a text console, with `xenodm(1)` stopped. The upstream documentation states: "Running niri directly from a TTY means that exiting or crashing niri will put the user straight into an unlocked shell prompt. Set up a display manager to avoid this." `xenodm(1)` starts X11 sessions only. The two other packaged display managers authenticate through OpenPAM, and one packaged greeter is described as listing sessions of both kinds, while no port documents the configuration of a sign-in screen that offers an X11 session and a Wayland session (ADR-0011, facts 10 and 14; [S-PORTS-NIRI], [S-NIRI-WIKI], [S-PORTS-DISPLAY-MANAGERS]).
5. **Device access.** The seat management daemon gives access to the members of its group, and its port documentation states that users of Wayland compositors are to be added to that group. A presentation on OpenBSD input support of 2026 names device ownership as a current issue, with a manual change of the owner of the input devices. A change that assigns the console input devices at login was committed to the OpenBSD source tree on 2026-11-07, after the 8.0 release ([S-PORTS-WAYLAND], [S-OB-PAPERS-INPUT-2026], [S-SRC-LOGIN-WSCONS]).
6. **Graphics.** The upstream documentation states: "Working hardware acceleration is required for running niri." For virtual machines it requires three-dimensional acceleration. A presentation on Wayland on OpenBSD of 2023 names the direct rendering infrastructure as a requirement. The virtual reference machine of the project has a firmware frame buffer without kernel mode setting ([S-NIRI-WIKI], [S-OB-PAPERS-WAYLAND-2023], [KOS-OPS-03](../operations/hardware-qualification.md), section 3.1).
7. **Input devices.** The same presentation of 2026 describes the OpenBSD implementation of the input library as "minimal support for pointers and keyboards" and states that touch screens are not supported ([S-OB-PAPERS-INPUT-2026]).
8. **Session services.** Upstream reads the keyboard layout from a systemd service and starts session programs through the systemd user session. Neither exists on OpenBSD. The patch of the port to the default configuration removes the key bindings for volume, media, and brightness and the key binding that starts the screen reader ([S-NIRI-WIKI], [S-PORTS-NIRI]).
9. **Separation between programs.** The upstream documentation states: "Niri assumes that programs running unsandboxed on the host are trusted." A program with access to the Wayland socket can record the screen, emulate input, and read the clipboard through protocols that the compositor offers ([S-NIRI-WIKI]).
10. **Accessibility.** The upstream documentation describes basic support for the Orca screen reader in a full desktop session and states: "There's no built-in zoom yet". The ports tree contains no on-screen keyboard for Wayland ([S-NIRI-WIKI], [S-PORTS-TREE]).
11. **Input method.** The fcitx5 package is built without Wayland support, and the IBus package contains a Wayland helper (ADR-0025).
12. **Packaged session programs.** The 8.0 package index contains a panel, two notification services, an idle manager built without logind support, a screen locker that authenticates with BSD Authentication, and the portal service ([S-PORTS-WAYLAND], [S-MIR-80-PKG-AMD64]).
13. **OpenBSD documentation.** The FAQ of OpenBSD contains no guidance on Wayland sessions ([S-OB-FAQ-X]).
14. **Xfce on Wayland.** The port documentation of Xfce states that Xfce 4.20 has initial Wayland support and advises the use of one of two packaged compositors. The Xfce project lists its screen locker, its keyboard layout plugin, and the key handling of its power manager as not ready for Wayland ([S-PORTS-XFCE], [S-XFCE-WAYLAND-ROADMAP]).

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-DSK-014 | The product MAY offer an alternative desktop profile, installed through Settings and selected at sign-in (priority P2). |
| FR-DSK-002, NFR-SEC-009 | A session is locked on request, after the idle delay, and on resume from suspend. |
| AX-006 to AX-008, AX-017 | Screen reader, magnification, and keyboard assistance. A profile that does not meet them is labeled. |
| LN-004, LN-005 | The system keyboard layout applies in the session, and the input method works in it. |
| NFR-CMP-004, ADR-0004, ADR-0005 | Third-party software is installed from official packages as published. |
| NG-2, NG-6 | The project develops no desktop environment, shell, or compositor, and publishes no editions. |
| Profile interface contract | Every profile provides the interfaces of [KOS-ARC-04](../architecture/desktop.md), section 9. |
| ADR-0003, KOS-REQ-03 | amd64 is the architecture of Tier 1 and Tier 2. Tier 3 includes machines whose display is a firmware frame buffer. |
| ADR-0009, ADR-0011, ADR-0024 | The default profile, the sign-in path, and the accessibility baseline on which this decision depends. |
| DP-3, DP-8, DP-10, DP-13 | Fewer parts, safe failure, evidence before claims, and a sustainable pace with upstream. |

## 3. Alternatives considered

**A. A niri profile in the first general release.** The profile is developed together with the Xfce profile and offered at the first release, as the drafts propose.

**B. A niri profile after the first general release, as an experimental profile under stated conditions.** The first release contains the Xfce profile alone. The niri profile is added to a later release when the conditions of section 6 are met.

**C. No alternative profile.** The product has one profile. The niri package remains installable as any official package, without integration by the project.

**D. A second X11 desktop environment as the alternative profile.** MATE or LXQt, the recorded alternatives of ADR-0009.

**E. Another Wayland session as the alternative profile.** The Xfce components on one of the compositors that the Xfce port names, or another packaged compositor.

Doing nothing corresponds to alternative C.

## 4. Technical and security evaluation

**Alternative A.** A compositor is one part of a session. The integration set of KOS-ARC-04, section 8.2, lists fourteen functions that the project would select, configure, test, and maintain for niri, among them the login path, device access, the panel, notifications, the screen lock, the keyboard layout, the start of session programs, and the keys for volume and brightness. On the baseline of OpenBSD 8.0 four preconditions are not met:

1. No login path that starts both an X11 session and a Wayland session is documented for OpenBSD or was observed (fact 4). The start from a text console ends at a shell when the compositor ends, which the upstream project names as a reason to use a display manager.
2. Device access is given through membership in a group or through a change of device ownership (fact 5). Neither is bound to the session at the console.
3. The virtual reference machine has no accelerated graphics, which the upstream project requires (fact 6). VT-016 records the behavior there. Until then no automated test of the continuous integration covers the profile.
4. Magnification and an on-screen keyboard are not available (fact 10).

The same release would carry the validation of the Xfce profile, of which the choice of the session variant and the items for hardware qualification are open (VT-013, VT-015).

**Alternative B.** The first release is not affected, apart from one obligation: the profile interface contract is written so that a second profile can implement it. Each gap of alternative A becomes a condition that can be tested. Two of them depend on changes outside the project: the device assignment at login in a future OpenBSD release, and a login path for both session types.

**Alternative C.** FR-DSK-014 has the keyword MAY, so no requirement is unmet. The product keeps one display path and one set of session services. The question returns when OpenBSD changes the preconditions of alternative A.

**Alternative D.** A second desktop environment on X11 uses the same display path, sign-in program, and security integration as the default profile. It adds a second set of settings programs, panels, and session services for the functions that the default profile already provides (DP-3), and it doubles the validation of a release. It provides neither the display path nor the window arrangement that the drafts name as the purpose of the alternative profile.

**Alternative E.** The preconditions 1 to 3 of alternative A follow from Wayland sessions on OpenBSD 8.0 and not from niri. They apply to every compositor. For Xfce on Wayland the Xfce project lists the screen locker, the keyboard layout plugin, and the power key handling as not ready (fact 14), which are three functions of the profile interface contract. The choice of the compositor is therefore not what delays the profile, and VT-016 is run with niri as the drafts propose.

**Security aspects.**

1. The product makes no statement that programs of a niri session are separated from each other more strongly than programs of the X11 session. The compositor offers protocols for screen capture, input emulation, and clipboard access to programs of the session (fact 9).
2. Device access by group membership is a permanent property of an account. A process of that account outside the local session has the same access to input devices. Condition 2 of section 6 therefore requires an assignment that is bound to the session at the console.
3. A login manager that authenticates through OpenPAM places the PAM library, its modules, a greeter, and the compositor that displays the greeter before authentication. ADR-0011 evaluates these additions and selects `xenodm(1)` for the first release.
4. The end of the compositor, by exit or by failure, must return to the sign-in screen and not to a shell (fact 4, DP-8).
5. The lock before suspend of the default profile uses a lock request receiver for X11. The niri profile needs a receiver for Wayland. VT-016 establishes the mechanism, given that the packaged idle manager is built without logind support (fact 12).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | The profile waits for a baseline release that provides device assignment for Wayland sessions. The project does not carry the change itself. |
| DP-2 Reuse before authoring | The integration set consists of official packages. The project writes configuration and no shell component. |
| DP-3 Fewer parts | The first general release has one profile. |
| DP-8 Fail safe, stay recoverable | A session whose compositor ends returns to the sign-in screen. A start from a text console does not meet this. |
| DP-9 Specify before implementing | The conditions and the contract are fixed before any work on the profile. |
| DP-10 Evidence before claims | No property of a niri session on OpenBSD is stated before VT-016. |
| DP-11 Accessibility and localization from the start | The profile is labeled where it does not meet AX-006 to AX-008, and the input method is verified before Japanese is offered in it. |
| DP-13 Sustainable pace with upstream | The work per baseline adoption is measured before the profile is accepted (condition 8). |

## 5. Maintenance implications

**Alternative A.** The integration set is validated for the first release in addition to the Xfce profile, on hardware, because the virtual reference machine lacks the accelerated graphics that upstream requires.

**Alternative B.** No work for the first release. VT-016 has priority C in the backlog and may follow the first general release. After acceptance, each baseline adoption requires a validation of the packages of the integration set and of the configuration that the project maintains for them. The upstream project released one version in the observed twelve months and builds on snapshots of its compositor library (fact 2), and the port carries 12 patches that OpenBSD maintains (fact 3). The amount of this work is measured by VT-016.

**Alternative C.** None.

**Alternative D.** A second desktop environment with its own release cycle, validated for every release.

**Alternative E.** As alternative B, with a different set of packages.

## 6. Selected approach

**Recommendation:** Not part of the first general release. Scheduled afterward as an experimental profile on amd64 hardware with kernel mode setting, subject to stated conditions.

The rules of the decision are:

1. **First general release.** The first general release contains the Xfce profile alone. No kulea OS component, package, or documentation is produced for niri in that release, and no component of the release depends on it.
2. **Later scope.** After the first general release the niri profile is proposed as an experimental profile for amd64 machines whose graphics device has a kernel mode setting driver with hardware acceleration. It is installed through Settings after installation and selected at sign-in (FR-DSK-014).
3. **Meaning of experimental.** The profile is not the default. It is outside the qualification of the hardware tiers, a defect in it does not block a release, and it can be withdrawn at a baseline adoption with a notice in the release notes. It is labeled in the interface and in the user guide wherever its evaluation records an unmet requirement among AX-006 to AX-008 (AX-017).
4. **Conditions.** The profile is offered only when all of the following conditions are met (KOS-ARC-04, section 8.3):
   1. The first general release with the Xfce profile has been published.
   2. The baseline release provides device access for Wayland sessions on the console without a change of device ownership by the user.
   3. A login path that starts both profiles is selected by a revision of ADR-0011, with its authentication path and its additions to the trusted computing base reviewed.
   4. VT-016 is complete: a session with panel, notifications, screen lock, idle handling, and keyboard layout, a locked session on resume on every suspend path, and a recorded result for a virtual machine without accelerated graphics.
   5. Every interface of the profile interface contract is provided and tested in the profile.
   6. niri and every program of the integration set are official packages of the baseline release for amd64.
   7. The accessibility evaluation of the profile is complete, and the labels of AX-017 are in place.
   8. The work per baseline adoption measured in VT-016 is accepted by the project owner as part of the release alignment objective ([KOS-OPS-01](../operations/build-release.md), section 3).
5. **Composition.** The profile consists of official packages (ADR-0004) and of one profile package that contains configuration, the session start file, and the commands of the contract. The project writes no compositor, panel, or shell component and carries no patch to a packaged program (NG-2).
6. **Contract.** The profile provides the session record, the lock command, the lock before suspend, the system keyboard layout, the session environment of the input method, and the status item of the Session Agent, as the contract specifies them.
7. **Statements.** The documentation of the profile states the facts of section 4 on the separation between programs and makes no comparison of security with the default profile that VT-016 does not support.
8. **One product.** The profile is an addition to an installed system. No separate image and no edition is published for it (NG-6).
9. **Decision to add.** When the conditions are met, the project owner decides for which release the profile is offered. The decision is recorded as a revision of this ADR.
10. **Review triggers.** This ADR is reopened when a baseline release contains the device assignment of fact 5, when a program of the base system starts Wayland sessions, when the niri port is removed or its requirements change, or when the Xfce project declares its Wayland session complete.

## 7. Consequences

1. The first general release does not provide FR-DSK-014. The roadmap states this ([KOS-PMG-01](../project/roadmap.md)).
2. The profile interface contract is exercised by one implementation in the first release. Its suitability for a second profile is established by VT-016.
3. Every user of the first general release has an X11 session, with the properties that ADR-0009 states for it.
4. The niri profile is not offered on arm64 at this baseline (ADR-0003) or on machines without accelerated graphics. Unless VT-016 shows that it runs on the virtual reference machine, its tests run on hardware.
5. A user who installs the niri package without the profile has a session that the project has not integrated: started from a text console, without the session record, and without lock before suspend. The support statement does not cover it.
6. Two conditions depend on OpenBSD and on a revision of ADR-0011. The project cannot set a date for the profile.
7. The backlog keeps the profile as one item that is conditional on the acceptance of this ADR (BL-102 in [KOS-PMG-04](../project/backlog.md)).

## 8. Verification requirements

1. VT-016 MUST show, on the baseline release in question, a niri session with panel, notification service, screen locker, idle handling, and the system keyboard layout, started by each candidate login path.
2. VT-016 MUST record the device access model: which accounts can open the input and graphics devices during a session, after sign-out, and from a remote login.
3. VT-016 MUST show the session locked on resume on every suspend path, and the return to the sign-in screen when the compositor exits or is terminated.
4. VT-016 MUST record the behavior in a virtual machine without accelerated graphics.
5. VT-016 MUST record the packages and configuration files of the integration set and the changes that a new version of each package required during the task, as the measure for condition 8.
6. The profile MUST be evaluated against AX-006 to AX-008, with the screen reader, before the labels of AX-017 are written. Text entry with the input method in the Wayland session MUST be shown, as an extension of VT-019, before Japanese is offered in the profile.
7. Every interface of the profile interface contract MUST have a test that runs against both profiles.
8. The acceptance test of FR-DSK-014 MUST show both profiles selectable at sign-in, and the state of a default installation after the removal of the profile.

A result of VT-016 that contradicts a fact of section 1 is a reason to reopen this ADR.

## 9. Supporting references

- [S-NIRI-REPO], [S-NIRI-WIKI], [S-PORTS-NIRI], [S-PORTS-WAYLAND], [S-PORTS-DISPLAY-MANAGERS], [S-PORTS-XFCE], [S-PORTS-TREE]
- [S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64], [S-OB-78], [S-OB-79], [S-OB-80], [S-OB-FAQ-X]
- [S-OB-PAPERS-WAYLAND-2023], [S-OB-PAPERS-INPUT-2026], [S-SRC-LOGIN-WSCONS], [S-XFCE-WAYLAND-ROADMAP]
- [KOS-ARC-04](../architecture/desktop.md), sections 2, 8, and 9; [KOS-ARC-01](../architecture/system.md), section 8
- [KOS-REQ-01](../requirements/functional.md) (FR-DSK-014); [KOS-REQ-03](../requirements/hardware.md), section 3; [KOS-REQ-04](../requirements/accessibility-localization.md) (AX-017)
- [KOS-OPS-01](../operations/build-release.md), section 3; [KOS-OPS-03](../operations/hardware-qualification.md), section 3.1; [KOS-PMG-01](../project/roadmap.md)
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry); [KOS-PMG-04](../project/backlog.md) (VT-013, VT-015, VT-016, VT-019, BL-102)
- ADR-0003 (architectures), ADR-0004 (package sources), ADR-0009 (default profile), ADR-0011 (display manager), ADR-0024 (accessibility), ADR-0025 (localization)

<!-- source-links -->
[S-MIR-80-PKG-AARCH64]: ../reference/sources.md#s-mir-80-pkg-aarch64
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-NIRI-REPO]: ../reference/sources.md#s-niri-repo
[S-NIRI-WIKI]: ../reference/sources.md#s-niri-wiki
[S-OB-78]: ../reference/sources.md#s-ob-78
[S-OB-79]: ../reference/sources.md#s-ob-79
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-FAQ-X]: ../reference/sources.md#s-ob-faq-x
[S-OB-PAPERS-INPUT-2026]: ../reference/sources.md#s-ob-papers-input-2026
[S-OB-PAPERS-WAYLAND-2023]: ../reference/sources.md#s-ob-papers-wayland-2023
[S-PORTS-DISPLAY-MANAGERS]: ../reference/sources.md#s-ports-display-managers
[S-PORTS-NIRI]: ../reference/sources.md#s-ports-niri
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-PORTS-WAYLAND]: ../reference/sources.md#s-ports-wayland
[S-PORTS-XFCE]: ../reference/sources.md#s-ports-xfce
[S-SRC-LOGIN-WSCONS]: ../reference/sources.md#s-src-login-wscons
[S-XFCE-WAYLAND-ROADMAP]: ../reference/sources.md#s-xfce-wayland-roadmap
