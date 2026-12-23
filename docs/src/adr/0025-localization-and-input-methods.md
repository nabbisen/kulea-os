# ADR-0025: Localization and input methods

| Field | Value |
|---|---|
| Decision ID | ADR-0025 |
| Title | Localization and input methods |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |
| Result of VT-017 | 2026-12-23, on OpenBSD 8.0 in guests of the test rig (record of VT-017). Japanese text, hiragana and kanji, was entered in a text field of the GTK 4 prototype through IBus and through fcitx5, each with its Anthy engine, with the program confined by `unveil(2)` and `pledge(2)`. A restart of the IBus daemon ends the confined program; a restart of fcitx5 does not. This is one criterion for the choice of the framework, which VT-019 prepares. |

## 1. Context

This decision covers the languages of the first general release, the way in which the text of kulea OS components is held and translated, the input method for a language that needs one, the fonts, the keyboard layouts that can be selected, and the rule by which a further language is added.

The original project drafts require English and Japanese at the first release and propose one input method framework, fcitx5, with the Anthy and libkkc engines.

No input method was run on OpenBSD for this decision. The facts that bear on it are:

1. **Locale support of the base system.** The C library of the base system supports the selection of the character encoding only, with UTF-8 as the one multibyte encoding. Translated messages and the formats of dates and numbers come from packaged software ([S-MAN-SETLOCALE]). The port documentation of Xfce shows the message language of a session set through an environment variable before the session starts ([S-PORTS-XFCE]).
2. **Text of third-party software.** The Japanese message catalogs of the 16 Xfce components measured on the development branch contain no untranslated entry. The 4.20 branch was not measured, and translation quality was not assessed ([S-XFCE-L10N]). Japanese language packs of Firefox, Thunderbird, and LibreOffice are separate official packages ([S-MIR-80-PKG-AMD64]). Messages of the base system are in English.
3. **Input method frameworks.** Two frameworks with Japanese engines are packaged, and their port states differ.

   | Item | IBus | fcitx5 |
   |---|---|---|
   | Package in the OpenBSD 8.0 index | 1.5.34 | 5.1.11 |
   | Upstream on 2026-12-05 | 1.5.35, released 2026-11-05. The development ports tree is at this version. | 5.1.25, released 2026-12-01. Version 5.1.11 dates from 2024-10-08. |
   | Port maintainer | Named | No maintainer line |
   | Toolkit modules | GTK 3 in the main package. GTK 4 and GTK 2 in subpackages. | Separate packages for GTK and Qt |
   | Wayland | The package contains a Wayland helper | Built with Wayland support turned off |
   | Japanese engines packaged | Anthy 1.5.17, libkkc, SKK 1.4.4 | Anthy 5.1.5, libkkc 5.1.5. Upstream of both is at 5.1.12. |

   Two older frameworks are also packaged, uim 1.8.9 and SCIM 1.4.9, and upstream of uim is at 2.0.0 ([S-PORTS-INPUTMETHODS], [S-IME-UPSTREAM], [S-MIR-80-PKG-AMD64]).
4. **Conversion engines.** The packaged Anthy library is the original Anthy. A derived project, anthy-unicode, published its version 1.0.0.20260213 and is not in the ports tree. The last upstream tag of libkkc dates from 2018-01-19. The SKK library is at its upstream version 1.1.1 of 2026-02-25. Conversion results of the engines were not compared ([S-PORTS-INPUTMETHODS], [S-IME-UPSTREAM]).
5. **Mozc.** The ports tree contains no Mozc port. The upstream project states: "There is no stable version." Its build requires a version of its build tool that is newer than the one in the ports tree ([S-MOZC-README], [S-PORTS-TREE]).
6. **Session environment.** The port documentation of each framework names three environment variables that select the framework for GTK, for Qt, and for X11 clients, and a command that starts the framework daemon. The fcitx5 documentation states that the daemon starts through a start entry where the desktop environment processes such entries. The IBus documentation states that use within `xterm(1)` requires a UTF-8 character encoding, and it names Ctrl+Space as the activation key ([S-PORTS-INPUTMETHODS]).
7. **Browser confinement.** The confinement file that the Firefox packages ship for the main process permits reading the configuration directory of fcitx5 and contains no entry for IBus. The corresponding file of Chromium contains entries for both ([S-PORTS-BROWSERS]).
8. **Fonts.** Noto CJK is packaged under the SIL Open Font License 1.1, with further Japanese font packages ([S-PORTS-INPUTMETHODS]).
9. **Updates.** No framework, engine, or font package of facts 3, 4, and 8 appears in the updated stable packages of OpenBSD 8.0 as listed on 2026-12-04 ([S-MIR-STABLE-80]).
10. **Keyboard layouts.** The kernel defines 28 named keyboard encodings for the console, among them `us` and `jp`. The X server of the base system maps the console encoding to a layout of the X keyboard configuration when it starts ([S-XENOCARA-XSERVER-WSCONS], [S-MAN-KBD]).
11. **Sign-in screen and console.** The sign-in widget displays text of eight-bit characters only (ADR-0011). The console fonts of the kernel contain no glyphs for Japanese ([S-SRC-WSFONT]).
12. **Speech.** No packaged synthesizer speaks Japanese text that contains kanji (ADR-0024).

## 2. Requirements involved

| Item | Relevance |
|---|---|
| LN-001, LN-009 | A release provides the components and the default profile in English and in each additional language selected under this ADR. A language is offered only with complete catalogs that a second fluent person has reviewed. |
| LN-002, LN-003, LN-007, LN-010 | Text in message catalogs with plural forms and reorderable arguments, UTF-8 processing, date and time forms, and tolerance for longer text. |
| LN-004, FR-DSK-007 | One keyboard layout selection for console, sign-in screen, and session. Switching of layout and input method with a documented key and an indicator. |
| LN-005 | Framework and engine are installed and enabled when a language that needs them is selected, and text entry works in the components, the default browser, the office suite, the terminal, and the file manager without a further setting. |
| LN-006 | The default installation contains fonts for the scripts of every supported language, installed without network access. |
| LN-008 | The installation language is the default for new accounts, and each user changes the own language without administrator authentication. |
| LN-011, LN-012, LN-013 | Translated user guide (SHOULD), right-to-left scripts (MAY, priority P3), language of the sign-in screen (SHOULD). |
| FR-APP-004, NFR-SEC-010 | The packaged confinement of the default browser is not changed. |
| ADR-0004, ADR-0005 | Third-party software comes from official packages only. |
| ADR-0007 | The components are written with GTK 4, which uses gettext catalogs for its own text. |
| DP-3, DP-11, DP-12 | Few parts, localization from the start, and privacy by default. |
| DEP-15 | The input method framework, the engines, and the fonts are recorded dependencies ([KOS-PMG-03](../project/risks.md)). |

## 3. Alternatives considered

**A. English and Japanese, with the input method selected by evaluation.** English is the reference language, and Japanese is the first additional language. All interface text of the components is held in message catalogs. One packaged framework and one engine are selected after VT-019 has run the candidates of facts 3 and 4.

**B. English only in the first general release.** Japanese and its input method follow in a later release.

**C. Framework and engine fixed without evaluation.** fcitx5 with the Anthy and libkkc engines, as the original drafts propose.

**D. Mozc as the Japanese engine.** The project builds and publishes a Mozc package.

**E. Every language of the desktop environment.** The release offers all languages for which Xfce has catalogs. The kulea OS components appear in English where they have no translation.

**F. Both frameworks installed.** IBus and fcitx5 are installed, and the user chooses.

Doing nothing corresponds to alternative B.

## 4. Technical and security evaluation

**Alternative A.** A second language in the first release exercises the parts of the design that a single language leaves untested: catalogs with plural forms and reordered arguments, text that is longer or shorter than the English text, a script outside the Latin range in every text field, fonts, and an input method in every component (DP-11). Japanese requires all of these. The selection of framework and engine depends on behavior that no source states: text entry in each application of LN-005, in particular in the default browser with its packaged confinement (fact 7). The facts on the ports point in different directions. The IBus port is at the upstream version and has a maintainer, and the confinement file of Firefox does not name it. The fcitx5 package is a version of October 2024, while its upstream released version 5.1.25 in December 2026, and the port has no maintainer line. The confinement file of Firefox names its configuration directory (facts 3 and 7). The evaluation therefore precedes the selection.

**Alternative B.** The cost of the first release is lower. The components would be written and tested with one language, and defects of the kinds listed under alternative A would be found when the second language is added. This alternative remains the result for a release in which the Japanese catalogs do not meet LN-009.

**Alternative C.** The selection would rest on the package list alone. It would fix the framework whose package is the older one relative to its upstream (fact 3) without a test in the applications of LN-005.

**Alternative D.** No port exists, the upstream project publishes no stable version, and the build tool in the ports tree is older than the one required (fact 5). The project would become the maintainer and publisher of a third-party package, which ADR-0004 and ADR-0005 exclude.

**Alternative E.** A session would mix languages: the desktop in the selected language and the kulea OS components in English. LN-009 excludes offering a language in this state.

**Alternative F.** Two framework daemons, two sets of toolkit modules, and two configurations would be installed and validated, and the session environment selects one framework in any case (fact 6). The parts of the unused framework have no function (DP-3).

**Evaluation criteria for VT-019.** The candidates are IBus and fcitx5, each with its packaged Japanese engines. A candidate is admitted only if it meets criteria 1 to 3.

1. Entry of the reference Japanese text works in a GTK 4 prototype component, the default browser, the office suite, the terminal, and the file manager (LN-005).
2. It works in the default browser with the confinement files of the browser package unchanged (FR-APP-004).
3. It works after the first sign-in without a setting by the user, with the session environment that the profile supplies.
4. The state of the port: version relative to upstream, maintainer, and updates in the stable packages.
5. The state of the engine: upstream activity, and the conversion result on the reference text.
6. One indicator in the panel shows input method and keyboard layout (FR-DSK-007).

Among admitted candidates, criterion 4 decides before criterion 5, because a framework that is not kept at its upstream version is a recurring cost at each baseline adoption (DP-13).

**Security and privacy aspects.**

1. The framework daemon and the engine run as the session user and receive the text that is entered through them. They are official packages, installed unchanged.
2. The selected configuration needs no network service. VT-019 records the sockets that framework and engine open and the files that they write in the home directory, among them the files in which an engine stores learned words.
3. The confinement of the default browser is not widened for an input method. A candidate that needs a changed confinement file is not admitted (criterion 2).
4. The language setting of a user is stored in the home directory of the user and is changed without privilege. The system default is changed through operation OP-17 ([KOS-SEC-03](../security/privilege-trust.md), section 4).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | Framework, engine, fonts, and language packs are official packages. The console and X keyboard tables of the base system define the selectable layouts. |
| DP-2 Reuse before authoring | The project writes catalogs and a session environment. It writes no input method and no font. |
| DP-3 Fewer parts | One framework, one engine, and one font family for Japanese. |
| DP-4 One clear workflow for each task | Language and keyboard layout are selected in one place, at installation and in Settings. |
| DP-10 Evidence before claims | Japanese is offered only after VT-019 and after the completeness check of LN-009. |
| DP-11 Accessibility and localization from the start | A second language with an input method is part of the first release. Speech in Japanese and Japanese text at the sign-in screen are stated limitations. |
| DP-12 Privacy by default | No input method component that contacts a network service is installed. |
| DP-13 Sustainable pace with upstream | The state of the port is a selection criterion. |

## 5. Maintenance implications

**Alternative A.** Every change of interface text requires an update of the Japanese catalog and its review before a release (LN-009). The catalogs are checked for completeness in continuous integration. At each baseline adoption VT-019 is repeated as a regression suite, and the versions of framework, engine, and fonts are recorded. These packages change only with a new OpenBSD release (fact 9), so a defect found between releases is documented and not corrected by the project.

**Alternative B.** None for the first release. The later addition includes the correction of the defects that the second language reveals.

**Alternative C.** The work of alternative A, with the risk that the fixed framework fails criterion 1 or 2 after components have been written against it.

**Alternative D.** A port and a package of Mozc for every release series.

**Alternative E.** No translation work, and a product in mixed languages.

**Alternative F.** The validation of alternative A twice.

## 6. Selected approach

**Recommendation:** English as the reference language and Japanese as the first additional language. Message catalogs for all interface text. A packaged input method framework and engine selected by evaluation.

The rules of the decision are:

1. **Languages.** The first general release offers English and Japanese. English is the reference language: source text, specifications, and the terms of the glossary are written in it. Japanese is offered only if its catalogs meet LN-009 at the release. Otherwise the release is published in English alone.
2. **Catalogs.** All text that a kulea OS component presents is held in message catalogs in the gettext format, with plural forms and with named arguments that a translation can reorder (LN-002). The catalogs are kept in the source repository of the component and are installed by its package.
3. **Framework and engine.** One input method framework and one Japanese engine are installed, both official packages. They are selected from the candidates of section 1 by the criteria of section 4 after VT-019, and the selection is recorded in this ADR before gate G1. Mozc is not a candidate.
4. **Installation.** Framework, engine, and the toolkit modules are installed and enabled when Japanese is selected at installation or later in Settings (LN-005). They are not installed with English alone.
5. **Session environment.** The session script sets a UTF-8 character encoding for every session, the message language of the session, and, where the language of the session needs an input method, the three variables that the port documentation of the selected framework names. The framework is started with the session. VT-019 fixes the exact set of variables ([KOS-ARC-04](../architecture/desktop.md), sections 4.4 and 5.6).
6. **Switching.** One documented key switches between direct input and the input method, and one indicator in the panel shows the state (FR-DSK-007). VT-019 fixes the key.
7. **Fonts.** Noto CJK is part of every default installation, so that Japanese text is displayed in a session of any language (LN-006). The licensing record of the fonts is in [KOS-OPS-06](../operations/licensing.md), section 7.
8. **Third-party text.** The Japanese language packs of the default applications are installed with Japanese. Text of the base system and of its tools stays in English, and the components present their own translated messages for the operations that they perform.
9. **Keyboard layouts.** The selectable system keyboard layouts are the console keyboard encodings of the baseline release for which the X server has a layout. One selection sets the console, the sign-in screen, and the session ([KOS-ARC-08](../architecture/configuration.md), section 8). The table that relates the two identifiers in the core library follows the table of the X server and is compared with it at each baseline adoption.
10. **Sign-in screen.** The sign-in screen is presented in English, and the release notes state this (ADR-0011, LN-013).
11. **Further languages.** A language is added by a decision of the project owner for a release, when its catalogs meet LN-009, fonts for its script are official packages, an input method is available where the language needs one, and the applications of LN-005 have been tested with it. Right-to-left scripts require the evaluation of LN-012 first.
12. **Review triggers.** This ADR is reopened if the selected framework or engine is removed from the ports tree, if a baseline release contains a Mozc package, or if VT-019 admits no candidate.

## 7. Consequences

1. Component specifications and tests include a second language from the beginning: catalogs, layout tolerance, and text entry through an input method.
2. Every release requires a translation and a review by a second fluent person before Japanese is offered. A release without them is published in English.
3. The Japanese engine is one of three engines whose upstream states differ (fact 4), and Mozc is not available. The release notes name the selected engine.
4. Framework, engine, and fonts receive no updates between OpenBSD releases (fact 9).
5. The boot loader, the disk passphrase prompt, the text console, and the sign-in screen are presented in English. The disk passphrase is typed before the selected keyboard layout is in effect (KOS-REQ-04, section 6).
6. Japanese is offered without speech output in Japanese (ADR-0024).
7. If VT-019 admits no candidate, Japanese is not offered in the first general release, and this ADR is reopened.

## 8. Verification requirements

1. VT-019 MUST record, for each candidate framework with each of its engines, the entry of the reference Japanese text in a GTK 4 prototype component, the default browser, the office suite, the terminal, and the file manager, with the confinement files of the browser package unchanged.
2. VT-019 MUST record the session environment that each candidate needs, the switching key, and the arrangement of the panel indicator.
3. VT-019 MUST record the conversion result of each engine on the reference text, the files that framework and engine write in the home directory, and the sockets that they open.
4. VT-019 MUST show the reference text displayed without substitute glyphs in the components, the browser, and the office suite after an installation without network access (LN-006).
5. VT-019 MUST record, for each selectable keyboard layout, that the console, the sign-in screen, and the session use it (LN-004).
6. Continuous integration MUST fail a release build in which a catalog of an offered language lacks a message (LN-009).
7. Every graphical component MUST pass its screen tests with text that is 40 % longer than the English text (LN-010) and with Japanese text in every free-text field (LN-003).
8. The release readiness record MUST contain the name of the reviewer of each translation ([KOS-PMG-05](../project/release-readiness.md)).

A result of VT-019 that contradicts a fact of section 1 is a reason to reopen this ADR.

## 9. Supporting references

- [S-MAN-SETLOCALE], [S-MAN-KBD], [S-SRC-WSFONT], [S-XENOCARA-XSERVER-WSCONS]
- [S-PORTS-INPUTMETHODS], [S-IME-UPSTREAM], [S-MOZC-README], [S-PORTS-BROWSERS], [S-PORTS-XFCE], [S-XFCE-L10N], [S-PORTS-TREE]
- [S-MIR-80-PKG-AMD64], [S-MIR-STABLE-80]
- [KOS-REQ-04](../requirements/accessibility-localization.md), sections 3, 5, and 6; [KOS-ARC-04](../architecture/desktop.md), sections 4.4, 4.5, and 5.6
- [KOS-ARC-08](../architecture/configuration.md), sections 4 and 8; [KOS-SEC-03](../security/privilege-trust.md), section 4 (OP-17)
- [KOS-OPS-06](../operations/licensing.md), section 7; [KOS-PMG-03](../project/risks.md) (DEP-15); [KOS-PMG-05](../project/release-readiness.md)
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry); [KOS-PMG-04](../project/backlog.md) (VT-017, VT-019)
- ADR-0004 (package sources), ADR-0007 (toolkit), ADR-0009 (default profile), ADR-0011 (display manager), ADR-0024 (accessibility), ADR-0030 (applications)

<!-- source-links -->
[S-IME-UPSTREAM]: ../reference/sources.md#s-ime-upstream
[S-MAN-KBD]: ../reference/sources.md#s-man-kbd
[S-MAN-SETLOCALE]: ../reference/sources.md#s-man-setlocale
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-MOZC-README]: ../reference/sources.md#s-mozc-readme
[S-PORTS-BROWSERS]: ../reference/sources.md#s-ports-browsers
[S-PORTS-INPUTMETHODS]: ../reference/sources.md#s-ports-inputmethods
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-PORTS-XFCE]: ../reference/sources.md#s-ports-xfce
[S-SRC-WSFONT]: ../reference/sources.md#s-src-wsfont
[S-XENOCARA-XSERVER-WSCONS]: ../reference/sources.md#s-xenocara-xserver-wscons
[S-XFCE-L10N]: ../reference/sources.md#s-xfce-l10n
