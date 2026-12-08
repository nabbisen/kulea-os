# Accessibility and Localization Requirements

| Field | Value |
|---|---|
| Document ID | KOS-REQ-04 |
| Version | 1.0.0 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-08 |

## 1. Purpose and scope

This document specifies the accessibility requirements (`AX-NNN`) and the localization requirements (`LN-NNN`) of kulea OS. Each requirement is a record with the fields defined in [KOS-REF-03](../reference/conventions.md), section 5.

The requirements distinguish three kinds of software, because the project's control over each differs.

| Kind | Examples | What the project controls | What the requirements state |
|---|---|---|---|
| kulea OS components | Installer, Setup Assistant, Update Manager, Settings, Backup, Hardware Report | Design and implementation | Properties of the component itself |
| Default desktop profile | Desktop environment, sign-in screen, default configuration | Selection and configuration of packaged software | Which assistive and language functions are available and configured |
| Packaged applications | Browser, office suite, email client | Selection only | Selection criteria, in ADR-0030 |

The accessibility decisions are recorded in ADR-0024, and the localization decisions in ADR-0025.

## 2. Reference standards

| Standard | Use in this document | Source |
|---|---|---|
| Web Content Accessibility Guidelines (WCAG) 2.2, W3C Recommendation | The success criteria of Level A and Level AA are the reference for kulea OS components. | [S-W3C-WCAG22] |
| Guidance on Applying WCAG 2 to Non-Web Information and Communications Technologies (WCAG2ICT), W3C Group Note | Interpretation of the WCAG 2.2 success criteria for software that is not web content. The note is informative. | [S-W3C-WCAG2ICT] |
| EN 301 549 V4.1.1, clause 11 (Software) | Reference for the structure of the accessibility conformance statement (AX-016). | [S-ETSI-EN301549] |

The project claims conformance to a standard only through the accessibility conformance statement of a release (AX-016), for the components and criteria that were evaluated.

## 3. Platform facts

The requirements rest on the following facts about the baseline platform. Each fact about run-time behavior that has not been observed on OpenBSD is the subject of a validation task in [KOS-PMG-04](../project/backlog.md).

| Subject | Fact | Source |
|---|---|---|
| Accessibility interface | GTK exposes application interfaces to assistive technology through AT-SPI on BSD systems. The AT-SPI service and its GTK 3 bridge are packaged. | [S-GTK-A11Y], [S-PORTS-A11Y] |
| Screen reader | The Orca screen reader is packaged. Speech output is provided by a separately packaged speech service that is built with one synthesizer and with an audio output library that has an sndio back end. | [S-PORTS-A11Y] |
| Speech languages | The packaged synthesizer lists Japanese with support for the kana syllabaries only. The ports tree contains no synthesizer for Japanese text that contains kanji. | [S-ESPEAK-LANGS], [S-PORTS-A11Y] |
| Braille | The packaged braille service is built without the programming interface that the screen reader uses for braille output. | [S-PORTS-A11Y] |
| Magnification | The window manager of Xfce provides desktop zoom, enabled in its default settings. | [S-XFCE-XFWM4-DEFAULTS] |
| Keyboard assistance | The settings of Xfce provide sticky keys, slow keys, bounce keys, and pointer control from the keyboard. | [S-XFCE-DOCS-A11Y] |
| On-screen keyboard | One on-screen keyboard for X11 is packaged. None is packaged for Wayland sessions. | [S-PORTS-A11Y] |
| Base system and text console | The base system contains no screen reader, speech, or braille software. The standard installer and the text console have no non-visual access path. | [S-SRC-TREE] |
| Base system locale | The C library of the base system supports character encoding selection only (`LC_CTYPE`, UTF-8). Translated messages, and date and number formats, are provided by packaged software. | [S-MAN-SETLOCALE] |
| Text console fonts | The console fonts of the kernel contain no glyphs for Chinese, Japanese, or Korean text. | [S-SRC-WSFONT] |
| Console keyboard layouts | The console keyboard encoding is selected with `kbd(8)` and stored in `/etc/kbdtype`. | [S-MAN-KBD] |
| Input methods | The fcitx5 and IBus frameworks are packaged, with the Anthy, libkkc, and SKK engines for Japanese. The packaged fcitx5 is built without Wayland support. The Mozc engine is not in the ports tree. | [S-PORTS-INPUTMETHODS] |
| Fonts | Font packages that cover Japanese are packaged, including Noto CJK. | [S-PORTS-INPUTMETHODS] |
| Desktop translations | The Japanese message catalogs of the 16 Xfce components measured on the development branch contain no untranslated entry. Translation quality was not assessed. | [S-XFCE-L10N] |

## 4. Accessibility requirements (AX)

### AX-001 Keyboard operation

- **Statement:** Every function of a kulea OS component MUST be operable with the keyboard alone, with a visible focus indicator, in a focus order that follows the reading order, and without a focus trap.
- **Priority:** P1
- **Rationale:** DP-11. Keyboard operation is the basis for use without a pointing device and for assistive technology that emulates a keyboard. WCAG 2.2 success criteria 2.1.1, 2.1.2, 2.4.3, and 2.4.7.
- **Dependencies:** ADR-0007, ADR-0024
- **Acceptance criterion:** Each use-case acceptance test of a kulea OS component passes when executed with the keyboard alone, and the automated focus test visits every interactive element of every screen exactly once per cycle.
- **Verification:** T

### AX-002 Exposure to assistive technology

- **Statement:** Every interactive element and every status message of a kulea OS component MUST expose its name, role, state, and value through AT-SPI.
- **Priority:** P1
- **Rationale:** A screen reader presents what the application exposes. WCAG 2.2 success criteria 1.3.1, 4.1.2, and 4.1.3.
- **Dependencies:** ADR-0007, ADR-0024
- **Acceptance criterion:** The automated accessibility tree test finds, for every screen of every component, no interactive element without a name and role, and every progress and error message is announced as a status change in the event trace.
- **Verification:** T, I

### AX-003 Text enlargement

- **Statement:** A kulea OS component MUST remain fully operable, without loss of content and without horizontal scrolling of dialogs, when the text size of the desktop is set to 200 % of the default.
- **Priority:** P1
- **Rationale:** WCAG 2.2 success criterion 1.4.4.
- **Dependencies:** ADR-0007, LN-010
- **Acceptance criterion:** The use-case acceptance tests of each component pass at 200 % text size on a display of 1366 by 768 pixels, and the machine check of the layout of every screen at that text size reports no truncated and no overlapping text. A person reviews the captures of the worst case (KOS-SEC-05, section 2.5).
- **Verification:** T, I

### AX-004 Contrast

- **Statement:** In the default theme, text in a kulea OS component MUST have a contrast ratio of at least 4.5 to 1 against its background, interface components and focus indicators MUST have a contrast ratio of at least 3 to 1 against adjacent colors, and each component MUST follow a high-contrast theme selected in the desktop settings.
- **Priority:** P1
- **Rationale:** WCAG 2.2 success criteria 1.4.3 and 1.4.11.
- **Dependencies:** ADR-0009, ADR-0024
- **Acceptance criterion:** Automated contrast measurement of every screen in the default theme reports no value below the limits, the same measurement in the high-contrast theme shows that every screen follows that theme, and a person confirms the legibility of the worst-case captures in the high-contrast theme (KOS-SEC-05, section 2.5).
- **Verification:** T, I

### AX-005 Information not conveyed by color alone

- **Statement:** A kulea OS component MUST NOT use color as the only means of conveying a state, a warning, or a required action.
- **Priority:** P1
- **Rationale:** WCAG 2.2 success criterion 1.4.1.
- **Dependencies:** ADR-0024
- **Acceptance criterion:** For every screen, a reviewer views a grayscale rendering and records, for each state, warning, and required action that the specification of the component lists for the screen, the text or symbol that conveys it. The record contains no item without one.
- **Verification:** I

### AX-006 Screen reader in the default desktop profile

- **Statement:** The default desktop profile SHOULD provide a screen reader with speech output in English that a user can start with a documented key combination in the session, and that reads the kulea OS components, the desktop, and the default browser.
- **Priority:** P1
- **Rationale:** Objective O-6. The screen reader, the accessibility service, and the speech service are packaged (section 3). Their operation together on OpenBSD is established by validation before this requirement is confirmed for the first general release.
- **Dependencies:** ADR-0024, ADR-0016, AX-002
- **Acceptance criterion:** On each Tier 1 reference machine, an operator who does not look at the display completes the screen-reader walkthrough of KOS-REQ-05 with speech output.
- **Verification:** D, T

### AX-007 Magnification

- **Statement:** The default desktop profile MUST provide full-screen magnification that a user can turn on, adjust, and turn off from the keyboard and with the pointing device.
- **Priority:** P1
- **Rationale:** Magnification serves people who read enlarged content. The function is part of the default window manager (section 3).
- **Dependencies:** ADR-0009, HW-003
- **Acceptance criterion:** On each Tier 1 reference machine, magnification is turned on, zoomed to at least four times, follows the pointer and the keyboard focus, and is turned off, by the documented controls.
- **Verification:** D

### AX-008 Keyboard assistance

- **Statement:** The default desktop profile MUST provide sticky keys, slow keys, bounce keys, and control of the pointer from the keyboard, each of which a user can turn on in Settings or in the desktop settings without administrator authentication.
- **Priority:** P1
- **Rationale:** These functions serve people who press one key at a time or who do not use a pointing device. They are part of the default desktop environment (section 3).
- **Dependencies:** ADR-0009
- **Acceptance criterion:** Each of the four functions is turned on by a standard account, operates in the session, and persists after sign-out and sign-in.
- **Verification:** D, T

### AX-009 Visual alternative to sound

- **Statement:** A kulea OS component MUST NOT use sound as the only indication of an event, and the default desktop profile MUST provide a visual indication of the system alert sound that a user can turn on.
- **Priority:** P1
- **Rationale:** Events are perceivable without hearing.
- **Dependencies:** ADR-0009
- **Acceptance criterion:** Every event of every kulea OS component that produces a sound also produces a visible notification, and the visual alert setting of the desktop operates.
- **Verification:** T, I

### AX-010 No time limits

- **Statement:** A kulea OS component MUST NOT discard user input or end a workflow because of elapsed time, except an authentication prompt, which MUST be repeatable without loss of the data entered in the workflow.
- **Priority:** P1
- **Rationale:** WCAG 2.2 success criterion 2.2.1.
- **Dependencies:** ADR-0008
- **Acceptance criterion:** Each workflow left idle for 30 minutes at each step continues from that step, and an authentication prompt that has expired is repeated with the workflow data intact.
- **Verification:** T

### AX-011 Flashing and animation

- **Statement:** A kulea OS component MUST NOT present content that flashes more than three times in one second and MUST present no animation when animations are turned off in the desktop settings.
- **Priority:** P1
- **Rationale:** WCAG 2.2 success criterion 2.3.1, and the needs of people for whom motion causes discomfort.
- **Dependencies:** ADR-0007
- **Acceptance criterion:** Design review finds no flashing content, and with animations turned off, a recording of every screen transition shows no intermediate frames.
- **Verification:** I, T

### AX-012 Pointer target size

- **Statement:** Each pointer target in a kulea OS component SHOULD measure at least 24 by 24 logical pixels or be separated from adjacent targets as described in WCAG 2.2 success criterion 2.5.8.
- **Priority:** P1
- **Rationale:** WCAG 2.2 success criterion 2.5.8.
- **Dependencies:** ADR-0007
- **Acceptance criterion:** Automated measurement of the interactive elements of every screen reports no target below the limit without a recorded justification.
- **Verification:** T, I

### AX-013 Identification of input errors

- **Statement:** When a kulea OS component rejects user input, it MUST identify the field in error and describe the error in text next to the field, and MUST expose the error to assistive technology (AX-002).
- **Priority:** P1
- **Rationale:** WCAG 2.2 success criteria 3.3.1 and 3.3.2. Installation and account creation depend on form input.
- **Dependencies:** FR-ACC-004, AX-002
- **Acceptance criterion:** For every validated field, invalid input produces a text message associated with the field in the accessibility tree, and no error is indicated by color or by a dialog without field identification alone.
- **Verification:** T

### AX-014 Installation with keyboard, enlarged text, and high contrast

- **Statement:** The Installer MUST meet AX-001 to AX-005 and MUST offer, on its first screen, controls that enlarge its text to 200 % and select a high-contrast theme.
- **Priority:** P1
- **Rationale:** A person who needs enlarged text or keyboard operation needs it from the first screen, before any desktop setting exists.
- **Dependencies:** ADR-0012, ADR-0024, FR-INS-002
- **Acceptance criterion:** The installation acceptance test passes with the keyboard alone and with both controls turned on from the first screen.
- **Verification:** T

### AX-015 Screen reader during installation

- **Statement:** The Installer SHOULD provide the screen reader with speech output in English, started by a documented key combination that is announced by a sound when the Installer is ready.
- **Priority:** P2
- **Rationale:** Installation without sight requires speech before any configuration exists. It depends on audio hardware operating in the installation environment and on the result of the validation for AX-006.
- **Dependencies:** AX-006, ADR-0012, HW-006
- **Acceptance criterion:** On each Tier 1 reference machine, an operator who does not look at the display completes an installation with speech output.
- **Verification:** D

### AX-016 Accessibility conformance statement

- **Statement:** Each general release MUST be published with an accessibility conformance statement that lists, for each kulea OS component and for the default desktop profile, the result of each requirement of this section and of each WCAG 2.2 Level A and Level AA success criterion that WCAG2ICT applies to software, with the evaluation method and the known limitations.
- **Priority:** P1
- **Rationale:** DP-10. People who depend on assistive functions decide on the basis of a stated, evaluated result. The statement includes the limitations of section 3, such as the absence of braille output and of Japanese speech.
- **Dependencies:** ADR-0024, KOS-OPS-04
- **Acceptance criterion:** The statement published with the release contains a result and a method for every listed item and is referenced from the release notes.
- **Verification:** I

### AX-017 Labeling of desktop profiles below the baseline

- **Statement:** A desktop profile that does not meet AX-006 to AX-008 MUST be labeled as not meeting the accessibility baseline in the interface that offers the profile and in the user guide.
- **Priority:** P2
- **Rationale:** FR-DSK-014 permits an alternative desktop profile. The compositor of the niri profile provides no magnification, and no on-screen keyboard is packaged for Wayland sessions (section 3, [S-NIRI-WIKI]).
- **Dependencies:** ADR-0010, FR-DSK-014
- **Acceptance criterion:** The profile selection interface and the user guide show the label for every profile whose accessibility evaluation records an unmet requirement among AX-006 to AX-008.
- **Verification:** I

### AX-018 On-screen keyboard

- **Statement:** The default desktop profile SHOULD provide an on-screen keyboard that a user can start in the session.
- **Priority:** P2
- **Rationale:** An on-screen keyboard serves people who use a pointing device or a switch in place of a keyboard. The one packaged on-screen keyboard is evaluated before this requirement is scheduled (section 3).
- **Dependencies:** ADR-0024
- **Acceptance criterion:** A signed-in user completes the text entry of the walkthrough with the on-screen keyboard and a pointing device.
- **Verification:** D

### AX-019 Braille output

- **Statement:** The default desktop profile MAY provide braille display output through the screen reader.
- **Priority:** P3
- **Rationale:** The packaged braille service does not provide the interface that the screen reader requires (section 3). Providing it depends on a change in the upstream package.
- **Dependencies:** AX-006
- **Acceptance criterion:** A braille display connected to a Tier 1 reference machine presents the text that the screen reader speaks.
- **Verification:** D

### AX-020 Sign-in screen operation and legibility

- **Statement:** The sign-in screen MUST be operable with the keyboard alone and MUST present its text with a contrast ratio of at least 4.5 to 1 and at a size of at least 18 points in the default configuration.
- **Priority:** P1
- **Rationale:** Every session begins at the sign-in screen. The display manager of the base system presents a name field and a password field whose fonts and colors are set by configuration ([S-MAN-XENODM]).
- **Dependencies:** ADR-0011, ADR-0024
- **Acceptance criterion:** On each Tier 1 reference machine, a user signs in with the keyboard alone, and measurement of one capture of the sign-in screen reports the required contrast and text size. The sign-in screen is not exposed to assistive technology, so the capture is the only source of the measurement.
- **Verification:** T, I

### AX-021 Speech at the sign-in screen

- **Statement:** The sign-in screen SHOULD provide speech output for its fields and messages.
- **Priority:** P2
- **Rationale:** The display manager of the base system does not expose its interface to assistive technology. Speech at sign-in depends on the display manager decision recorded in ADR-0011 and on the result of the validation for AX-006.
- **Dependencies:** ADR-0011, AX-006
- **Acceptance criterion:** An operator who does not look at the display signs in with speech output on each Tier 1 reference machine.
- **Verification:** D

## 5. Localization requirements (LN)

### LN-001 Interface languages

- **Statement:** A release MUST provide the kulea OS components and the default desktop profile in English and in each additional language selected for the release under ADR-0025.
- **Priority:** P1
- **Rationale:** Objective O-6. English is the reference language of the project (RC-3). ADR-0025 proposes Japanese as the first additional language.
- **Dependencies:** ADR-0025, LN-009
- **Acceptance criterion:** With each supported language selected, the use-case acceptance tests pass and the screens of the kulea OS components contain no text in another language, other than names of software and technical identifiers.
- **Verification:** T, I

### LN-002 Translatable text

- **Statement:** All text that a kulea OS component presents to a user MUST be held in message catalogs separate from program code, with support for plural forms and for arguments whose order differs between languages.
- **Priority:** P1
- **Rationale:** DP-11. Text embedded in code or assembled from fragments cannot be translated correctly.
- **Dependencies:** ADR-0007, ADR-0025
- **Acceptance criterion:** A pseudo-localization build that replaces every catalog entry shows no untranslated text on any screen, and source inspection finds no user-visible string literal outside the catalogs and no message assembled by concatenation.
- **Verification:** T, I

### LN-003 Unicode text handling

- **Statement:** kulea OS components MUST process text as UTF-8, MUST accept and display any Unicode text in free-text fields, and MUST display names that are not valid UTF-8, including file names and wireless network names, without failure and without altering the underlying bytes.
- **Priority:** P1
- **Rationale:** The base system supports UTF-8 as its only non-ASCII encoding (section 3). Wireless network names and file names are byte strings that are not required to be valid text.
- **Dependencies:** ADR-0006
- **Acceptance criterion:** Property-based tests with arbitrary byte strings as network names and file names complete without abnormal termination and with unchanged bytes passed to the system, and the acceptance tests pass with Japanese text in every free-text field.
- **Verification:** T, R

### LN-004 Keyboard layouts

- **Statement:** The keyboard layout selected during installation or in Settings MUST apply to the text console, the sign-in screen, and the graphical session, and the set of selectable layouts MUST be the set that all three support.
- **Priority:** P1
- **Rationale:** A password typed with a layout that differs between the Installer, the console, the sign-in screen, and the session cannot be entered again. The disk passphrase is typed at the boot loader before the selected layout is in effect (section 6), which is the reason the Installer lets the user display the typed passphrase (FR-INS-009).
- **Dependencies:** ADR-0025, FR-INS-002, FR-DSK-007
- **Acceptance criterion:** For each selectable layout, a test types the reference character set on the console, at the sign-in screen, and in the session, and obtains the same characters in all three. The reference character set is defined in KOS-REQ-05, section 3.4.
- **Verification:** T

### LN-005 Input methods

- **Statement:** When a supported language requires an input method, the release MUST install and enable an input method framework and engine for that language when the language is selected, and text entry with it MUST work in the kulea OS components, the default browser, the office suite, the terminal, and the file manager.
- **Priority:** P1
- **Rationale:** Japanese text cannot be entered without an input method. Frameworks and engines are packaged (section 3). The selection is recorded in ADR-0025.
- **Dependencies:** ADR-0025, FR-DSK-007, LN-006
- **Acceptance criterion:** With Japanese selected at installation, an operator enters the reference Japanese text in each listed application after first sign-in without changing a setting, and switches between direct input and the input method with the documented key.
- **Verification:** D, T

### LN-006 Fonts

- **Statement:** The default installation MUST include fonts that cover the scripts of every supported language, installed from the installation media without network access.
- **Priority:** P1
- **Rationale:** Text in a supported language is legible immediately after an installation without a network (FR-INS-011).
- **Dependencies:** ADR-0025, ADR-0030, NFR-PRF-003
- **Acceptance criterion:** After an offline installation, the reference text of each supported language is displayed in the kulea OS components, the browser, and the office suite without substitute glyphs.
- **Verification:** T

### LN-007 Dates, times, and numbers

- **Statement:** kulea OS components MUST display dates in the form year-month-day with a four-digit year and times in 24-hour notation with the time zone stated where it is not the local zone, unless the component formats them with a library that implements the selected language.
- **Priority:** P1
- **Rationale:** The C library of the base system does not provide date and number formats for languages (section 3). An unambiguous numeric form is correct in every supported language and avoids a dependency for formatting.
- **Dependencies:** ADR-0025
- **Acceptance criterion:** Inspection of every screen and every log that presents a date or time finds the specified form or the output of the selected formatting library.
- **Verification:** I, T

### LN-008 Language selection

- **Statement:** The language selected during installation MUST become the default language of new accounts, and each user MUST be able to change the language of their own session in Settings without administrator authentication.
- **Priority:** P1
- **Rationale:** People who share a computer do not necessarily share a language.
- **Dependencies:** ADR-0025, FR-INS-002
- **Acceptance criterion:** After an installation in each supported language, a new account uses that language, and a user who selects another supported language sees it in the next session while other accounts are unchanged.
- **Verification:** T

### LN-009 Completeness before a language is offered

- **Statement:** A language MUST be offered for selection only when every message of every kulea OS component is translated into it and the translation has been reviewed by a second person fluent in the language.
- **Priority:** P1
- **Rationale:** A partly translated security or data-loss prompt is worse than a prompt in the reference language.
- **Dependencies:** ADR-0025, KOS-OPS-04
- **Acceptance criterion:** The catalog check in the release build reports no untranslated or unreviewed message for an offered language, and the build excludes a language that fails the check.
- **Verification:** T, I

### LN-010 Layout tolerance for translated text

- **Statement:** The screens of kulea OS components MUST present text that is 40 % longer than the English text without truncation, overlap, or loss of a control.
- **Priority:** P1
- **Rationale:** Translated text differs in length from the English text. The same tolerance serves text enlargement (AX-003).
- **Dependencies:** ADR-0007, AX-003
- **Acceptance criterion:** With the pseudo-localization catalog that lengthens every message by 40 %, the machine check of the layout of every screen at 1366 by 768 pixels reports no truncation, no overlap, and no control outside the window. A person reviews the captures of the worst case (KOS-SEC-05, section 2.5).
- **Verification:** T, I

### LN-011 Translated user guide

- **Statement:** The user guide SHOULD be provided in every supported language.
- **Priority:** P1
- **Rationale:** FR-DOC-001. The English guide is the reference from which translations are derived (RC-3).
- **Dependencies:** FR-DOC-001, ADR-0025
- **Acceptance criterion:** The guide installed with the release exists in each supported language, or the release notes state the languages in which it is provided.
- **Verification:** I

### LN-012 Right-to-left scripts

- **Statement:** kulea OS components MAY support languages written from right to left.
- **Priority:** P3
- **Rationale:** No language written from right to left is proposed for the first general release. Support requires mirrored layouts and its own evaluation.
- **Dependencies:** ADR-0025
- **Acceptance criterion:** With a right-to-left language selected, the screens of every component are mirrored and the acceptance tests pass.
- **Verification:** T, I

### LN-013 Language of the sign-in screen

- **Statement:** The sign-in screen SHOULD present its text in the language selected during installation.
- **Priority:** P1
- **Rationale:** The sign-in screen is the first screen of every session. Its text is set by the configuration of the display manager, and the display of non-Latin text by the display manager of the base system is established by validation (ADR-0011).
- **Dependencies:** ADR-0011, ADR-0025, LN-006
- **Acceptance criterion:** After an installation in each supported language, the prompts of the sign-in screen are displayed in that language without substitute glyphs, or the release notes state that the sign-in screen is presented in English.
- **Verification:** T, I

## 6. Stated limitations

The following limitations follow from the platform facts of section 3. They are published in the user guide and in the accessibility conformance statement.

1. The text console, the boot loader, and the standard installer path present text in English with the console fonts, and have no speech or braille output.
2. The disk passphrase is entered at the boot loader, before any keyboard layout selected in kulea OS is in effect.
3. Speech output is provided in the languages of the packaged synthesizer. Japanese text that contains kanji is not spoken.
4. Braille display output is not provided.
5. Messages of the base system, including messages of the tools that kulea OS components operate, are in English. kulea OS components present their own translated messages and give the original message in the detailed log.
6. The sign-in screen has no speech output (AX-021).

## 7. Summary

| Group | P1 | P2 | P3 | Total |
|---|---|---|---|---|
| AX | 16 | 4 | 1 | 21 |
| LN | 12 | 0 | 1 | 13 |
| Total | 28 | 4 | 2 | 34 |

<!-- source-links -->
[S-ESPEAK-LANGS]: ../reference/sources.md#s-espeak-langs
[S-ETSI-EN301549]: ../reference/sources.md#s-etsi-en301549
[S-GTK-A11Y]: ../reference/sources.md#s-gtk-a11y
[S-MAN-KBD]: ../reference/sources.md#s-man-kbd
[S-MAN-SETLOCALE]: ../reference/sources.md#s-man-setlocale
[S-MAN-XENODM]: ../reference/sources.md#s-man-xenodm
[S-NIRI-WIKI]: ../reference/sources.md#s-niri-wiki
[S-PORTS-A11Y]: ../reference/sources.md#s-ports-a11y
[S-PORTS-INPUTMETHODS]: ../reference/sources.md#s-ports-inputmethods
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
[S-SRC-WSFONT]: ../reference/sources.md#s-src-wsfont
[S-W3C-WCAG22]: ../reference/sources.md#s-w3c-wcag22
[S-W3C-WCAG2ICT]: ../reference/sources.md#s-w3c-wcag2ict
[S-XFCE-DOCS-A11Y]: ../reference/sources.md#s-xfce-docs-a11y
[S-XFCE-L10N]: ../reference/sources.md#s-xfce-l10n
[S-XFCE-XFWM4-DEFAULTS]: ../reference/sources.md#s-xfce-xfwm4-defaults
