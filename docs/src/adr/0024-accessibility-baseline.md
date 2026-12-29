# ADR-0024: Accessibility baseline

| Field | Value |
|---|---|
| Decision ID | ADR-0024 |
| Title | Accessibility baseline |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |
| Result of VT-015 | 2026-12-15, on OpenBSD 8.0 in a guest of the test rig (record of VT-015, row D-4). Section 4, row on text enlargement, contrast, and reduced animation: a theme, a font size, and the setting that turns animations off, set in the settings of Xfce, reach a GTK 3 program of the session. |
| Result of VT-017 | 2026-12-23, on OpenBSD 8.0 in guests of the test rig, with GTK 4.22.5 and Orca 50.2 (record of VT-017). Section 8, item 4, first part: shown. The component exposes names, roles, and states, and the screen reader reads every control. A control needs a related visible label for its name, the dialog of `GtkAlertDialog` has no name, and the check box has no action. Second part: not shown. The screen reader and the events of the interface give bullets for a hidden password, but a client of the accessibility bus of the session obtains the content of a hidden password field, and of an entry whose text is hidden. The project owner decided on 2026-12-23 to report the defect to the maintainers of the toolkit; how the content is obtained is not published before they have dealt with it. Section 4, security aspect 1, does not hold for this case: a program that starts after a password was typed obtains it while it stands in the field. The aspect and the item are corrected with the decision at gate G1. Section 4, row on text enlargement, contrast, and reduced animation: for a GTK 4 program of the project the layout holds at 200 %, the theme is followed, and the animation stops; under the theme `Greybird` the keyboard focus is not visible on a button and on the check box, and the check box is below the limits of contrast (rows V-1 to V-3). |

## 1. Context

The product consists of components that the project writes and of third-party software that it installs unchanged: the desktop environment, the sign-in program of the base system, and the default applications. This decision fixes the standard against which accessibility is measured, the part of the product for which the project asserts conformance, the assistive functions that the default desktop profile provides, and the form in which results and limits are published.

The original project drafts ask for keyboard and pointer operation, readable typography, and high-contrast themes in every desktop session. They name no standard and no assistive software.

No assistive function was run on OpenBSD for this decision. The facts that bear on it are:

1. **Standards.** WCAG 2.2 is a W3C Recommendation of 12 December 2024. WCAG2ICT, a W3C Group Note of 11 December 2025, gives informative guidance on applying the WCAG success criteria to software that is not web content. EN 301 549 V4.1.1 of September 2026 contains the requirements for software in its clause 11, aligned with WCAG 2.2 ([S-W3C-WCAG22], [S-W3C-WCAG2ICT], [S-ETSI-EN301549]).
2. **Accessibility interface.** Assistive technology on the desktop reads applications through the AT-SPI interface. The GTK 3 port links the bridge to this interface, GTK 4 contains its implementation, and the service is an official package ([S-PORTS-GTK], [S-GTK-A11Y], [S-PORTS-A11Y]).
3. **Xfce.** The Xfce documentation describes a setting named Assistive Technologies, with which the session loads what the toolkit needs to communicate with the screen reader, and the settings Sticky Keys, Slow Keys, Bounce Keys, and Mouse Emulation. The default settings of the Xfce window manager enable zooming of the desktop ([S-XFCE-DOCS-A11Y], [S-XFCE-XFWM4-DEFAULTS]).
4. **Screen reader.** Orca is packaged: version 50.2 in the OpenBSD 8.0 package index and 50.3 in the updated stable packages, with upstream at 51.2 since 2026-11-21. Orca reads applications that support AT-SPI. Among the desktop meta-packages only that of GNOME depends on it. The speech service is not a dependency of the Orca port. The port of the baseline release builds no part with the Rust toolchain. The port of the development tree, at version 51.2, builds one of its parts with it, so that version exists only on the architectures of that toolchain ([S-ORCA-README], [S-PORTS-A11Y], [S-A11Y-UPSTREAM], [S-MIR-80-PKG-AMD64], [S-MIR-STABLE-80], [S-PORTS-ARCH-DEFINES]).
5. **Speech.** The speech service is packaged at version 0.12.1, built with the eSpeak NG synthesizer and with an audio output library that has a back end for `sndio(7)`. Its outputs for PulseAudio and PipeWire are disabled in the port, and the upstream project has no output for `sndio(7)` of its own. No reviewed source states that speech is audible on OpenBSD ([S-SPEECHD-REPO], [S-PORTS-A11Y]).
6. **Languages of speech.** The synthesizer lists Japanese with the note "With Hiragana and Katakana syllabary." The ports tree contains no other synthesizer with Japanese support ([S-ESPEAK-LANGS], [S-PORTS-TREE]).
7. **Braille.** The braille display software is packaged without its application interface, which the braille output of the screen reader requires ([S-PORTS-A11Y], [S-ORCA-README]).
8. **On-screen keyboard.** The ports tree contains one on-screen keyboard for X11, whose latest upstream release dates from 2020-05-04, and none for Wayland ([S-PORTS-A11Y], [S-A11Y-UPSTREAM], [S-PORTS-TREE]).
9. **Sign-in and early start.** The sign-in widget of `xenodm(1)` has no accessibility interface (ADR-0011). The boot loader, the passphrase prompt of disk encryption, and the text console have no speech output ([KOS-REQ-04](../requirements/accessibility-localization.md), section 6).
10. **Third-party software.** The project installs official packages as published and does not rebuild them (ADR-0004, NFR-CMP-004). It cannot correct an accessibility defect of a packaged program in the product.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| KOS-REQ-04, section 2 | WCAG 2.2 at Levels A and AA is the reference, WCAG2ICT is the informative guide to its application, and clause 11 of EN 301 549 gives the structure of the conformance statement. |
| AX-001 to AX-005, AX-009 to AX-013 | Requirements on the kulea OS components: keyboard operation, exposure to assistive technology, text enlargement, contrast, color, sound, time limits, animation, target size, and input errors. |
| AX-006, AX-007, AX-008 | The default desktop profile provides a screen reader with speech in English (SHOULD), magnification, and keyboard assistance (MUST). |
| AX-014, AX-015 | Installation with keyboard, enlarged text, and high contrast. A screen reader during installation is a requirement of priority P2. |
| AX-016 | Every general release has a published accessibility conformance statement. |
| AX-017 | A desktop profile that does not meet AX-006 to AX-008 is labeled. |
| AX-018, AX-019 | On-screen keyboard (SHOULD, priority P2) and braille output (MAY, priority P3). |
| AX-020, AX-021 | Operation and legibility of the sign-in screen (MUST). Speech at the sign-in screen (SHOULD, priority P2). |
| ADR-0007 | The kulea OS components are written with GTK 4. |
| ADR-0009, ADR-0011, ADR-0016 | The profile, the sign-in program, and the audio system on which the assistive functions depend. |
| DP-10, DP-11 | Evidence before claims. Accessibility from the start. |

## 3. Alternatives considered

**A. A stated standard for project components, selected assistive functions, and a conformance statement.** WCAG 2.2 Level AA, read with WCAG2ICT, is the target for the components that the project writes. The default profile provides the assistive functions of Xfce on X11 and the packaged screen reader. Every general release publishes a statement of what was evaluated and with which result.

**B. No stated standard.** The product relies on what the toolkit and the desktop provide, without a target and without a statement.

**C. A conformance claim for the whole product.** WCAG 2.2 Level AA, or clause 11 of EN 301 549, is claimed for the product including the desktop environment and the default applications.

**D. A lower target for project components.** Level A only, or an earlier version of WCAG.

**E. Closing the gaps with software of the project.** The project packages or writes the missing parts for the first general release: a synthesizer for Japanese, an on-screen keyboard, and a sign-in program with speech.

Doing nothing corresponds to alternative B.

## 4. Technical and security evaluation

**Alternative A.** The assertion covers the code that the project controls and can correct. For this code the success criteria are testable: each component is one GTK 4 program, and the toolkit implements the accessibility interface (fact 2). For third-party software the project decides what it installs and how it is configured, tests the functions that the requirements name, and reports each result, including a failure. WCAG2ICT is informative, so it guides the reading of a criterion and creates no conformance claim of its own. Conformance is asserted only in the statement of AX-016.

**Alternative B.** No requirement of the group AX would be testable against a published reference, AX-016 would not be met, and a limitation such as the sign-in screen would remain unstated (DP-10, DP-11).

**Alternative C.** The project can neither evaluate all third-party software of a release nor correct it (fact 10). A claim for the whole product would rest on software for which no evidence exists.

**Alternative D.** Level A omits the criteria on contrast, text resizing, and visible keyboard focus, which Level AA contains and which AX-003 and AX-004 require ([S-W3C-WCAG22]). An earlier version of WCAG would differ from the version with which the cited edition of EN 301 549 is aligned (fact 1).

**Alternative E.** Packaging third-party software is excluded by ADR-0004 and ADR-0005, and writing desktop software by NG-2. A sign-in program of the project would be new code that receives every password (ADR-0011).

**State of the assistive functions of alternative A.**

| Function | Provided by | State of the evidence |
|---|---|---|
| Keyboard assistance (AX-008) | Sticky keys, slow keys, bounce keys, and pointer control from the keyboard in the accessibility settings of Xfce | Documented by Xfce (fact 3). Operation on OpenBSD is established by VT-018. |
| Magnification (AX-007) | Desktop zoom of the Xfce window manager | Enabled in the upstream defaults (fact 3). The zoom factor, and whether the view follows the keyboard focus as AX-007 requires, are established by VT-018. |
| Screen reader with speech (AX-006) | Orca, the speech service, the synthesizer, the audio output library, and `sndio(7)` | Every part is an official package for amd64 (facts 4 and 5). Audible speech is established by VT-018. |
| Text enlargement, contrast, reduced animation (AX-003, AX-004, AX-011) | Toolkit settings that the settings daemon of Xfce supplies to GTK 3 and GTK 4 programs | The settings reach the programs (VT-015, VT-017). Under the theme `Greybird` the focus of a GTK 4 program is not visible and its check box is below the limits of contrast (header, result of VT-017). |
| On-screen keyboard (AX-018) | The one packaged program for X11 | Evaluated by VT-018 (fact 8). |
| Braille (AX-019) | None | Not available with the packages of the baseline release (fact 7). |
| Speech in Japanese | None | Not available for text that contains kanji (fact 6). |
| Speech at the sign-in screen (AX-021) | None | Not available (fact 9). |

**Screen reader and the accessibility interface.** AX-006 has the keyword SHOULD because its fulfilment depends on a chain of five packaged parts whose joint operation on OpenBSD no source states. The chain is installed in the default installation and not on request, because a user who cannot see the screen cannot use a graphical installation step without help. For the same reason the profile enables the accessibility interface of the session by default, so that the screen reader operates when its key combination is pressed for the first time. VT-018 records the memory and processor cost of this default.

**Sign-in.** The sign-in screen is operated with the keyboard in a fixed sequence: account name, Return, password, Return (ADR-0011). It gives no audible indication of success or failure. A user who relies on speech presses the key combination of the screen reader after sign-in, or adds the screen reader to the programs that start with the session, in which case its first speech confirms the sign-in. An administrator can turn on automatic sign-in for such a user, with the loss of protection that destructive action DA-05 states.

**Security aspects.**

1. The accessibility interface lets a program of the session read the content of other programs of the same session and send them input. In an X11 session this adds no capability that programs of the session do not already have (ADR-0009, section 4). The interface is not reachable from other accounts.
2. The screen reader speaks text that is typed and displayed. Password fields of the kulea OS components are marked as such in the accessibility interface, so that their content is not spoken (AX-002).
3. Assistive software runs as the session user. No part of it is installed with elevated privilege by the project.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-2 Reuse before authoring | The assistive functions are those of the desktop environment and of official packages. |
| DP-3 Fewer parts | One screen reader, one synthesizer, one magnifier. The chain of the screen reader is installed by default for the reason stated above. |
| DP-5 Safe defaults, explicit changes | Automatic sign-in stays off and is an explicit, confirmed change. |
| DP-9 Specify before implementing | The target is fixed before the first component is written, so that it is part of each component specification. |
| DP-10 Evidence before claims | Conformance is stated per criterion with its evidence. A function is named as provided only after VT-018. |
| DP-11 Accessibility and localization from the start | Met for the components and the session. Not met for the sign-in screen, the early start, braille, and Japanese speech, each of which is a stated limitation. |

## 5. Maintenance implications

**Alternative A.** Each component carries accessibility tests in its test suite, and the statement is produced for every general release. At each baseline adoption VT-018 is repeated as a regression suite, and the versions of the screen reader, the speech service, and the synthesizer are recorded. The screen reader receives updates in the updated stable packages (fact 4), and such an update is followed by a run of the speech test.

**Alternative B.** No recurring work, and no knowledge of the state of the product.

**Alternative C.** An evaluation of every default application for every release.

**Alternative D.** The work of alternative A with fewer criteria.

**Alternative E.** Maintenance of ports and of a sign-in program for every release series.

## 6. Selected approach

**Recommendation:** WCAG 2.2 Level AA, as applied to software by WCAG2ICT, for project-authored components, the assistive functions of Xfce on X11, and a published conformance statement for every release.

The rules of the decision are:

1. **Target for components.** Every graphical kulea OS component meets the success criteria of WCAG 2.2 at Levels A and AA, read as WCAG2ICT applies them to software. The requirements AX-001 to AX-005 and AX-009 to AX-013 are the testable form of this target. A criterion that WCAG2ICT describes as not applicable to software is recorded as such.
2. **Third-party software.** The project asserts no conformance for the desktop environment, the sign-in program, or the default applications. It tests the functions that AX-006 to AX-008, AX-018, and AX-020 name and reports the results.
3. **Assistive functions of the default profile.** The profile provides keyboard assistance and magnification through Xfce, and it installs the screen reader, the speech service, and the synthesizer by default. The accessibility interface of the session is enabled by default. A documented key combination starts and stops the screen reader.
4. **Selection.** One program is installed per function. The on-screen keyboard is installed only if VT-018 shows that it operates the kulea OS components and the default browser.
5. **Sign-in screen.** The sign-in screen meets AX-020 through the configuration of ADR-0011. AX-021 is not met in the first general release.
6. **Conformance statement.** Every general release publishes a statement with the structure of clause 11 of EN 301 549. For each applicable criterion and each requirement of the group AX it gives one result (met, partly met, not met, not applicable, not evaluated) and the evidence. It names the evaluated components and their versions, and it lists the limitations of rule 7. It is part of the release artifacts and of the built-in user guide.
7. **Stated limitations.** The statement and the user guide state: no speech and no braille at the boot loader, the passphrase prompt, the text console, and the sign-in screen; no braille output in the session; no speech for Japanese text that contains kanji; and every function of rule 3 for which VT-018 has not produced a positive result.
8. **Other profiles.** A profile that does not meet AX-006 to AX-008 is offered only with the label of AX-017 (ADR-0010).
9. **Release rule.** A general release is not published with an unmet requirement of the group AX that has the keyword MUST. An unmet requirement with the keyword SHOULD is published as a limitation, by a recorded decision of the project owner.
10. **Review triggers.** This ADR is reopened when a new version of WCAG becomes a W3C Recommendation, when a baseline release provides a synthesizer for Japanese, a braille interface, or an accessible sign-in program, or when VT-018 shows that a function of rule 3 cannot be provided.

## 7. Consequences

1. Each component specification contains its accessibility requirements, and the definition of done of a component includes its accessibility tests ([KOS-OPS-04](../operations/quality-assurance.md)).
2. The default installation contains the screen reader, the speech service, and the synthesizer on every system, including the systems of users who do not use them.
3. A user who relies on a screen reader needs assistance, or automatic sign-in, to pass the boot loader, the disk passphrase prompt where disk encryption is in use, and the sign-in screen. The product states this before installation, in the published statement.
4. The interface language Japanese is offered without speech output in Japanese (ADR-0025).
5. The product publishes results that include failures. A release can state that AX-006 is not met.
6. The accessibility interface runs in every default session.
7. The project reports defects of packaged assistive software to OpenBSD or to the upstream project and does not carry corrections of its own (ADR-0004).

## 8. Verification requirements

1. VT-018 MUST show audible speech from the screen reader in a session of the default profile, started with the documented key combination, reading a kulea OS prototype component (VT-017), the panel and the file manager of the desktop, and the default browser.
2. VT-018 MUST show sticky keys, slow keys, bounce keys, and pointer control from the keyboard, and MUST record the largest zoom factor of the magnifier and whether the magnified view follows the pointer and the keyboard focus (AX-007, AX-008).
3. VT-018 MUST record the result of the on-screen keyboard evaluation (AX-018), the installed size of the screen reader with its speech service and synthesizer, and the memory and processor use of a session with the accessibility interface enabled.
4. VT-017 MUST show that a GTK 4 component built with the project toolchain exposes names, roles, and states to the screen reader and does not expose the content of a password field (AX-002).
5. Every graphical component MUST pass, before a general release, the tests of AX-001 to AX-005 and AX-009 to AX-013: operation with the keyboard alone, inspection of its accessibility tree, operation at the enlarged text size, and operation with the high-contrast theme.
6. The acceptance tests MUST measure the text size and the contrast ratio of the sign-in screen (AX-020).
7. The release readiness record MUST contain the conformance statement and, for each unmet requirement with the keyword SHOULD, the decision of the project owner ([KOS-PMG-05](../project/release-readiness.md)).
8. The speech test SHOULD be repeated after an update of the screen reader, the speech service, or the synthesizer in the updated stable packages.

A result of VT-018 that contradicts a fact of section 1 is a reason to reopen this ADR.

## 9. Supporting references

- [S-W3C-WCAG22], [S-W3C-WCAG2ICT], [S-ETSI-EN301549]
- [S-GTK-A11Y], [S-PORTS-GTK], [S-XFCE-DOCS-A11Y], [S-XFCE-XFWM4-DEFAULTS]
- [S-ORCA-README], [S-SPEECHD-REPO], [S-ESPEAK-LANGS], [S-A11Y-UPSTREAM], [S-PORTS-A11Y], [S-PORTS-ARCH-DEFINES], [S-PORTS-TREE]
- [S-MIR-80-PKG-AMD64], [S-MIR-STABLE-80]
- [KOS-REQ-04](../requirements/accessibility-localization.md), sections 2 to 4 and 6; [KOS-ARC-04](../architecture/desktop.md), sections 4.5, 5.7, and 10
- [KOS-OPS-04](../operations/quality-assurance.md); [KOS-PMG-05](../project/release-readiness.md)
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry); [KOS-PMG-04](../project/backlog.md) (VT-015, VT-017, VT-018)
- ADR-0004 (package sources), ADR-0007 (toolkit), ADR-0009 (default profile), ADR-0010 (alternative profile), ADR-0011 (display manager), ADR-0016 (audio), ADR-0025 (localization)

<!-- source-links -->
[S-A11Y-UPSTREAM]: ../reference/sources.md#s-a11y-upstream
[S-ESPEAK-LANGS]: ../reference/sources.md#s-espeak-langs
[S-ETSI-EN301549]: ../reference/sources.md#s-etsi-en301549
[S-GTK-A11Y]: ../reference/sources.md#s-gtk-a11y
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-ORCA-README]: ../reference/sources.md#s-orca-readme
[S-PORTS-A11Y]: ../reference/sources.md#s-ports-a11y
[S-PORTS-ARCH-DEFINES]: ../reference/sources.md#s-ports-arch-defines
[S-PORTS-GTK]: ../reference/sources.md#s-ports-gtk
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-SPEECHD-REPO]: ../reference/sources.md#s-speechd-repo
[S-W3C-WCAG22]: ../reference/sources.md#s-w3c-wcag22
[S-W3C-WCAG2ICT]: ../reference/sources.md#s-w3c-wcag2ict
[S-XFCE-DOCS-A11Y]: ../reference/sources.md#s-xfce-docs-a11y
[S-XFCE-XFWM4-DEFAULTS]: ../reference/sources.md#s-xfce-xfwm4-defaults
