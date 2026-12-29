# ADR-0030: Default application set

| Field | Value |
|---|---|
| Decision ID | ADR-0030 |
| Title | Default application set |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G2 |
| Result of VT-015 | 2026-12-15, on OpenBSD 8.0 in a guest of the test rig (record of VT-015). Section 8, item 6: shown. Firefox ESR and the three candidate players mpv, VLC, and Parole play through `sndio(7)` with no sound server. |
| Result of VT-010 | 2026-12-29, by computation from the package index of OpenBSD 8.0 for amd64 (record of VT-010, row C-2). Section 7, item 6: the 18 candidates of the five open functions add between 0.2 and 958.3 MiB of package files to the profile with the browser and the email client. The office suite decides most of it: about 100 MiB (`abiword` with `gnumeric`), about 275 MiB (`libreoffice`), and 958 MiB (`calligra`). `zathura` shows no PDF without one of its two plugin packages. `xfce4-screenshooter` is not held by the meta-package `xfce`; by section 6, rule 9, it is a name of the package set |

## 1. Context

FR-APP-001 requires one application for each of twelve functions in a default installation. This decision fixes the criteria by which the applications are selected, the candidates for each function, the proposed default browser, and the way in which the set is fixed for a release. The source of the applications is decided by ADR-0004: the official packages of the baseline release and the updated stable packages, installed unmodified.

The original project drafts name Firefox ESR or Chromium, LibreOffice, Thunderbird, zathura or mupdf, mpv, and Geany as preinstalled applications. They propose that the project rebuilds the browser, the office suite, and the email client. ADR-0004 decides against the rebuild.

No candidate was run on OpenBSD for this decision. The facts that bear on it are:

1. **Updates between releases.** OpenBSD publishes updated stable packages for the most recent release, for amd64 and i386 only (PC-4 in [KOS-ARC-02](../architecture/openbsd-integration.md)). On 2026-12-04, 45 days after the release of OpenBSD 8.0, the browsers and the email client of fact 2 had been updated (ADR-0004, fact 4). The listing for amd64 read on 2026-12-08 contains 388 packages without debug packages ([S-MIR-STABLE-80]).
2. **Versions of the browsers and the email client.**

   | Package | OpenBSD 8.0 index | Updated stable packages, read 2026-12-08 | Size of the updated package file |
   |---|---|---|---|
   | `firefox-esr` | 153.4.0 | 153.8.0 | 118 MB |
   | `firefox` | 157.0p0 | 161.0.1 | 124 MB |
   | `chromium` | 154.0.8037.92 | 156.0.8078.73 | 198 MB |
   | `thunderbird` | 153.4.0 | 153.8.0 | 119 MB |

   Firefox ESR, the extended-support release of Firefox, is a port of its own. Its package stayed at major version 153 over this period, while the Firefox package moved from major version 157 to 161. The packages of Firefox ESR and Thunderbird carry the same version numbers at both dates ([S-MIR-80-PKG-AMD64], [S-MIR-STABLE-80], [S-PORTS-BROWSERS], [S-PORTS-MAIL]).
3. **Browser confinement.** The ports of Firefox, Firefox ESR, and Chromium ship configuration files for `pledge(2)` and `unveil(2)`, one pair per process type, installed in the system configuration directory. With the shipped files the main process of Firefox writes to the directory `Downloads` of the home directory and to `/tmp` when it saves a file, and reads its own profile and the desktop configuration. The corresponding file of Chromium permits the same two directories and its own configuration directory. The port documentation of Firefox states that a file with the single word `disable` turns the restriction off. Three further ports of the same category ship such files: LibreWolf, Iridium, and ungoogled-chromium ([S-PORTS-BROWSERS]).
4. **Programs started by the browser.** The file for the main process of Firefox ESR permits execution for the directory of the browser itself and for the print command `lpr(1)`, and for no other program. The port documentation states that an application that the browser is to start for a file type must be added to this file ([S-PORTS-BROWSERS]).
5. **Browser and devices.** The port documentation of Firefox ESR states that screen sharing requires turning off `pledge(2)` for the main process, and that camera and microphone use requires the capture controls of the system and access to the video device (ADR-0016).
6. **Email client.** The Thunderbird port is configured with the sandbox of the application disabled, with the port comment that the pledge strings are not defined, and it ships no `pledge(2)` or `unveil(2)` file. No port of the mail category ships such a file ([S-PORTS-MAIL]).
7. **Language packs.** The Japanese language packs are separate packages: `firefox-esr-i18n-ja-153.4.0`, `firefox-i18n-ja-157.0`, `thunderbird-i18n-ja-153.4.0`, and `libreoffice-i18n-ja-26.8.0.3v0`. A language pack package of Firefox ESR depends on a browser package of at least its own version. The listing of updated stable packages read on 2026-12-08 contains no language pack package ([S-MIR-80-PKG-AMD64], [S-MIR-STABLE-80], [S-PORTS-BROWSERS]).
8. **Other candidates and updates.** Of the candidates of the other ten functions, one appears in the listing of updated stable packages read on 2026-12-08: the image viewer `eog`, at 50.4. LibreOffice, the PDF viewers, and the media players do not appear ([S-MIR-STABLE-80]).
9. **Architectures.** LibreOffice is built for amd64 and arm64 only, and the two Firefox ports for amd64, arm64, and riscv64. The Chromium port is marked as broken on i386 and on powerpc64. The three browsers, Thunderbird, LibreOffice, and the Xfce applications are in the 8.0 package index for arm64 ([S-PORTS-OFFICE], [S-PORTS-BROWSERS], [S-MIR-80-PKG-AARCH64]).
10. **Applications of the desktop environment.** The base meta-package of Xfce contains a file manager, a terminal emulator, a text editor, and an image viewer. The screenshot tool of Xfce is a separate package, and its media player is part of the second meta-package, which the profile does not install ([S-PORTS-XFCE], [KOS-ARC-04](../architecture/desktop.md), sections 3 and 6).
11. **Sound.** The port module of the Mozilla applications links `sndio(7)`, Chromium is built with its sndio output, and mpv, VLC, and the base plugins of GStreamer are linked with the sndio library ([S-PORTS-BROWSERS], [S-PORTS-APPS]).
12. **Toolkit.** Firefox and Xfce 4.20 use GTK 3 ([S-PORTS-BROWSERS], [S-PORTS-XFCE]).

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-APP-001 | One application for each of: web browser, email client, office suite, PDF viewer, image viewer, audio and video player, text editor, file manager, archive manager, terminal emulator, calculator, and screenshot tool. |
| FR-APP-002, NFR-CMP-004, NG-4 | The applications are official packages, installed as published. The project rebuilds no packaged application. |
| FR-APP-003 | File types are associated with the default applications. |
| FR-APP-004, NFR-SEC-010, FR-APP-005 | The packaged confinement of the browser is preserved, and the product states which directories the browser reads and writes. |
| FR-APP-006 | Development tools are governed by their own requirement and are not part of the set. |
| FR-APP-007 | An administrator can remove a default application that the profile and the components do not require. |
| FR-DSK-012 | The browser, the office suite, and the document viewer print to PDF. |
| AX-006, LN-005 | The screen reader reads the default browser. Text entry with the input method works in the browser, the office suite, the terminal, and the file manager. |
| ADR-0003, ADR-0004, ADR-0005, ADR-0021 | Architectures and tiers, package sources, scope of the kulea repository, and the rule that no kulea package depends on a removable default application. |
| ADR-0016 | An application is admitted only if its package plays sound through `sndio(7)`. |
| DP-3, DP-5, DP-13 | Fewer parts, safe defaults, and a sustainable pace with upstream. |
| RSK-03, DEP-13 | A missing security update of a default application is a recorded risk, and the default applications are recorded dependencies ([KOS-PMG-03](../project/risks.md)). |

## 3. Alternatives considered

**A. One application per function by published criteria, with Firefox ESR as the proposed default browser.** The candidates are evaluated by VT-020 against the criteria of section 4, and the project owner fixes the set at gate G2.

**B. The same procedure with Firefox as the default browser.**

**C. The same procedure with Chromium as the default browser.**

**D. The application list of the drafts, fixed without evaluation.**

**E. Several applications per function.** For example two browsers, or one application of each desktop environment.

**F. No default application set.** The profile installs the desktop environment, and the user installs applications.

**G. Applications from other sources.** Applications are built by the project or taken from their developers, to obtain newer versions or applications that are not packaged.

Doing nothing corresponds to alternative F.

## 4. Technical and security evaluation

**Selection criteria.** Criteria 1 to 4 are conditions of admission. Criteria 5 to 9 order the admitted candidates, in this sequence.

1. The application is an official package of the baseline release for amd64, the architecture of Tier 1 and Tier 2 (FR-APP-002, ADR-0003).
2. Shipped confinement is used unchanged, and the application performs its function with it (FR-APP-004).
3. An application that plays sound does so through `sndio(7)` (ADR-0016).
4. The application operates in the default profile with the selected input method and with Japanese text (LN-005, ADR-0025).
5. For an application that processes content from the network: updates in the updated stable packages over one release cycle, with their dates.
6. Shipped confinement for an application that processes content from the network.
7. Exposure of the interface to the screen reader (ADR-0024), and a Japanese interface available as an official package.
8. Libraries: an application whose libraries the profile already installs is preferred. The added installed size is recorded.
9. Upstream state: the date of the latest upstream release, and the relation of the packaged version to it.

**Browser (alternatives A, B, and C).**

| Property | A: Firefox ESR | B: Firefox | C: Chromium |
|---|---|---|---|
| Package at the release and seven weeks later | 153.4.0 and 153.8.0 | 157.0p0 and 161.0.1 | 154.0.8037.92 and 156.0.8078.73 |
| Major version at the two dates | 153 and 153 | 157 and 161 | 154 and 156 |
| Shipped `pledge(2)` and `unveil(2)` files | Yes | Yes | Yes |
| Japanese language pack | Package of version 153.4.0, same major version as the updated browser | Package of version 157.0, four major versions behind the updated browser | Not assessed |
| Entry for an input method in the confinement file of the main process | fcitx5 | fcitx5 | fcitx5 and IBus |
| Accessibility interface | The confinement file of the main process permits a directory named `at-spi` in the cache directory of the user. Reading by the screen reader is established by VT-018. | As A | The confinement file permits the same directory. Reading by the screen reader was not assessed. |
| Sound | `sndio(7)` | `sndio(7)` | `sndio(7)` |
| Architectures | amd64, arm64, riscv64 | amd64, arm64, riscv64 | In the index for amd64 and arm64. Marked as broken on i386 and powerpc64. |
| Package file | 118 MB | 124 MB | 198 MB |

All three candidates meet criteria 1, 3, and 6 on the evidence read, and all three received updates in the observed period (criterion 5). The latency of these updates relative to the security releases of the developers was not measured.

The difference that the evidence shows lies in what changes within a release series. A change of the major version of the browser changes its interface and its preferences. The user guide, the statement of FR-APP-005, the acceptance tests, the defaults that the profile sets for the browser, and the confinement files are verified against one version. With alternative A they were verified against the major version that the package kept during the observed period. With alternative B the same verification falls due at every change of the major version, and the package moved from major version 157 to 161 in seven weeks. The language pack points the same way: no updated language pack is published (fact 7), so the language pack of the release meets an updated browser of the same major version with alternative A and of a later one with alternative B. Whether the Japanese interface remains in either case is established by VT-020.

Alternative C has entries for both input method frameworks in its confinement file, where the Firefox ports have an entry for one (ADR-0025, fact 7). Its package file is the largest of the three, and its package moved from major version 154 to 156 in the period.

Firefox ESR is proposed. Chromium is the recorded alternative for the case that VT-018, VT-019, or VT-020 shows a failure of an admission criterion with Firefox ESR.

**Consequences of the unchanged browser confinement.**

1. A file outside the permitted directories cannot be uploaded or saved directly. The profile sets the download directory of the session to the permitted one, and the product states the directories (FR-APP-005).
2. With the shipped file the browser starts no other application (fact 4). A downloaded file is opened from the file manager, and a mail address link in a page does not start the email client. VT-020 confirms this behavior on the baseline release.
3. Screen sharing from the browser is not available (fact 5).
4. The product never writes the word `disable` into a confinement file, and Settings offers no control for it.

**Email client.** Thunderbird is the one candidate with updates in the observed period (fact 2). It processes messages and attachments without a sandbox and without `pledge(2)` or `unveil(2)` (fact 6), so a defect in it that is exploited by a message acts with the full rights of the user. No port of the mail category ships such files. The project does not rebuild the application (NG-4). The limitation is stated in the user guide, and the threat model records it as a residual risk (T-06 and T-29 in [KOS-SEC-01](../security/threat-model.md)). FR-APP-001 requires an email client. Leaving the function to the browser, with web mail inside its confinement, would require a change of that requirement by the project owner.

**Office suite, PDF viewer, and media player.** These applications open files that come from the network, without shipped confinement, and none of their candidates appears in the updated stable packages of the observed period (fact 8). Whether OpenBSD publishes security updates for them over a release cycle is recorded by VT-020. A fix that is not published is handled by the advisory procedure of [KOS-ARC-06](../architecture/packages-updates.md), section 8.

**Candidates.** Versions are those of the 8.0 package index for amd64 ([S-MIR-80-PKG-AMD64], [S-PORTS-APPS], [S-PORTS-OFFICE], [S-PORTS-MAIL]).

| Function | Candidates | Position before VT-020 |
|---|---|---|
| Web browser | `firefox-esr-153.4.0`, `firefox-157.0p0`, `chromium-154.0.8037.92` | Firefox ESR proposed |
| Email client | `thunderbird-153.4.0`, `claws-mail-4.4.0p1`, `geary-46.0p2`, `evolution-3.60.2` | Thunderbird, as the one candidate with observed updates |
| Office suite | `libreoffice-26.8.0.3v0`; `abiword-3.0.9pre20260702` with `gnumeric-1.12.62`; `calligra-26.08.1p0` | Open |
| PDF viewer | `atril-1.28.6`, `papers-50.3`, `mupdf-1.28.5`, `zathura-0.5.14`, `xpdf-4.06v0` | Open |
| Image viewer | `ristretto-0.14.0`, `eog-50.3`, `gpicview-0.3.1`, `geeqie-2.9v0`, `gthumb-3.12.11` | Ristretto, part of the Xfce meta-package |
| Audio and video player | `mpv-0.41.0p1`, `vlc-3.0.24`, `parole-4.20.0` | Open |
| Text editor | `mousepad-0.7.0`, `gedit-50.0`, `pluma-1.28.1`, `featherpad-1.5.1p0`, `geany-2.0p0` | Mousepad, part of the Xfce meta-package |
| File manager | `thunar-4.20.10` | Thunar, part of the Xfce meta-package |
| Archive manager | `xarchiver-0.5.4.23p0`, `engrampa-1.28.3p0`, `file-roller-44.7p0` | Open. The archive plugin of the file manager operates with each of the three. |
| Terminal emulator | `xfce4-terminal-1.2.0` | Xfce Terminal, part of the Xfce meta-package |
| Calculator | `galculator-2.1.4p9`, `gnome-calculator-50.0p0`, `mate-calc-1.28.0`, `kcalc-26.08.1` | Open |
| Screenshot tool | `xfce4-screenshooter-1.11.3`, `flameshot-13.1.0`, `scrot-2.0.0`, `maim-5.8.2` | Xfce Screenshooter, a component of the desktop environment |

The four applications of the Xfce meta-package are installed with the profile in any case. A second application for one of their functions would place two entries for one function in the application menu, which FR-APP-001 excludes.

**Alternative D.** The list of the drafts names two candidates each for the browser and the PDF viewer, and no application for the image viewer, the archive manager, the calculator, and the screenshot tool. It fixes applications before their operation with the input method, the screen reader, and the sound system has been observed.

**Alternative E.** Each further application adds a package to the monitored set, to the installation media, and to the tests of every release (DP-3). FR-APP-001 requires exactly one application per function in the application menu.

**Alternative F.** FR-APP-001 is not met. A user would select and install a browser before reading the first web page.

**Alternative G.** Excluded by ADR-0004 and ADR-0005, for the reasons recorded there.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | Every application is an official package, with the confinement that OpenBSD ships. |
| DP-2 Reuse before authoring | The project writes no application for a function of FR-APP-001. |
| DP-3 Fewer parts | One application per function. Four functions are covered by the desktop environment. |
| DP-5 Safe defaults, explicit changes | The confinement of the browser stays in force, with the stated effect on file access. |
| DP-7 Transparent configuration | The confinement files remain those of the package, at the documented paths. |
| DP-10 Evidence before claims | The set is fixed after VT-020. The limitation of the email client is stated. |
| DP-13 Sustainable pace with upstream | The default browser keeps its major version during the observed period. |

## 5. Maintenance implications

**Alternative A.** The set is evaluated once per baseline adoption, by a repetition of VT-020 as a regression suite. Every application of the set belongs to the monitored set of [KOS-OPS-05](../operations/maintenance-support.md), section 4, for which the project compares the security releases of the developers with the updated stable packages. The user guide describes twelve applications to the extent of their first use.

**Alternatives B and C.** The work of alternative A, and a verification of documentation, defaults, and acceptance tests at each change of the major version of the browser.

**Alternative D.** The evaluation is omitted before the release and takes place afterward, in the form of defect reports.

**Alternative E.** The work of alternative A for each further application.

**Alternative F.** None, and no knowledge of the applications in use.

**Alternative G.** A build and publication service for applications, and responsibility for their security updates.

## 6. Selected approach

**Recommendation:** One application per listed function, selected by published criteria from the official packages. The extended-support release of Firefox is the proposed default browser.

The rules of the decision are:

1. **One application per function.** A default installation contains one application for each function of FR-APP-001. An application that covers two functions counts for both.
2. **Source.** Every application is an official package of the baseline release, installed unmodified, and updated only from the updated stable packages (ADR-0004). The project builds and publishes no package for the set.
3. **Criteria.** Candidates are admitted and ordered by the criteria of section 4. The criteria and the evaluation record of VT-020 are published with the release records.
4. **Default browser.** Firefox ESR is the proposed default browser. It is confirmed when VT-018, VT-019, and VT-020 show no failure of an admission criterion. Chromium is the recorded alternative.
5. **Confinement.** The confinement files of the browser are those of its package. The product does not change them and offers no control that does (FR-APP-004).
6. **Applications of the desktop environment.** The file manager, the terminal emulator, the text editor, and the image viewer are the applications of the Xfce meta-package, and the screenshot tool is the one of Xfce (ADR-0009).
7. **Remaining functions.** The email client, the office suite, the PDF viewer, the audio and video player, the archive manager, and the calculator are selected from the candidates of section 4 after VT-020.
8. **Decision.** The project owner fixes the set for the first general release at gate G2, on the record of VT-020. The fixed set is entered in this ADR.
9. **Installation form.** An application outside the Xfce meta-package is installed as a package of its own from the default package set of the installation media. No kulea package depends on it, so that its removal by an administrator is permanent (FR-APP-007, ADR-0021). The Japanese language packs are installed when Japanese is selected (ADR-0025).
10. **Stated limitations.** The user guide and the release notes state the directories of the browser, the behavior of rule 5 for downloaded files, the missing confinement of the email client, and the update source of the applications on each architecture.
11. **Change of the set.** The set is fixed for a release series. It changes at a baseline adoption, by a decision of the project owner, and the release notes name the change. An application that the baseline release no longer contains, or that fails an admission criterion, is replaced by the next candidate of its function.
12. **Review triggers.** This ADR is reopened when the Firefox ESR port is removed or ceases to receive updates in the stable packages, when a port of a selected application drops its confinement, or when OpenBSD changes the publication of updated packages.

## 7. Consequences

1. The versions of the applications are those that OpenBSD publishes. The product offers no newer version.
2. On arm64, which ADR-0003 limits to Tier 3, no application receives an update between releases, because updated packages are published for amd64 and i386 only (fact 1). The default browser of such an installation stays at the version of the release until the next release ([KOS-REQ-03](../requirements/hardware.md), section 3).
3. A user saves and uploads files through one directory, and opens downloaded files from the file manager (section 4).
4. The email client and the office suite process content from the network with the full rights of the user.
5. The Japanese interface of the browser and of the email client after an update depends on a language pack that is not updated (fact 7). VT-020 establishes the behavior before Japanese is offered.
6. Twelve applications and their dependencies determine most of the size of the installation media and of the installed system (VT-010).
7. A change of the major version of Firefox ESR within a release series, when OpenBSD publishes one, requires the verification that section 4 describes for alternative B.
8. The applications named in the drafts that are not selected remain installable through the software tool.

## 8. Verification requirements

1. VT-020 MUST record, for each function, the candidates, their versions in the release and in the updated stable packages over one release cycle with the date of each change, their shipped confinement, and the installed size that each adds to the default profile.
2. VT-020 MUST record, for the browser candidates and the email client, the date of each security release of the developers and the date of the corresponding updated package.
3. VT-020 MUST record the interface language of the browser and of the email client after each update, with the language pack of the release installed.
4. VT-020 MUST record the behavior of the default browser with unchanged confinement files for a downloaded file, a mail address link, printing to PDF, and an upload from a directory outside the permitted ones.
5. VT-018 MUST show that the screen reader reads the default browser, and VT-019 MUST show text entry with the input method in the browser, the office suite, the terminal, and the file manager (AX-006, LN-005).
6. VT-015 MUST show sound output through `sndio(7)` from the browser and from the audio and video player.
7. The acceptance tests MUST compare the confinement files of the installed browser with those of its package (FR-APP-004) and MUST show one entry per function in the application menu (FR-APP-001).
8. The acceptance tests MUST show that the office suite stays removed after its removal, across an update and a release upgrade (FR-APP-007).

A result of VT-020 that contradicts a fact of section 1 is a reason to reopen this ADR.

## 9. Supporting references

- [S-PORTS-BROWSERS], [S-PORTS-MAIL], [S-PORTS-OFFICE], [S-PORTS-APPS], [S-PORTS-XFCE]
- [S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64], [S-MIR-STABLE-80]
- [KOS-REQ-01](../requirements/functional.md) (FR-APP-001 to FR-APP-007); [KOS-REQ-03](../requirements/hardware.md)
- [KOS-ARC-02](../architecture/openbsd-integration.md) (PC-4); [KOS-ARC-04](../architecture/desktop.md), sections 3 and 6; [KOS-ARC-06](../architecture/packages-updates.md), section 8
- [KOS-SEC-01](../security/threat-model.md); [KOS-OPS-05](../operations/maintenance-support.md), section 4; [KOS-PMG-03](../project/risks.md) (RSK-03, DEP-13)
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry); [KOS-PMG-04](../project/backlog.md) (VT-010, VT-015, VT-018, VT-019, VT-020)
- ADR-0003 (architectures), ADR-0004 (package sources), ADR-0005 (repository scope), ADR-0009 (default profile), ADR-0016 (audio and capture), ADR-0021 (packaging), ADR-0024 (accessibility), ADR-0025 (localization)

<!-- source-links -->
[S-MIR-80-PKG-AARCH64]: ../reference/sources.md#s-mir-80-pkg-aarch64
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-PORTS-APPS]: ../reference/sources.md#s-ports-apps
[S-PORTS-BROWSERS]: ../reference/sources.md#s-ports-browsers
[S-PORTS-MAIL]: ../reference/sources.md#s-ports-mail
[S-PORTS-OFFICE]: ../reference/sources.md#s-ports-office
[S-PORTS-XFCE]: ../reference/sources.md#s-ports-xfce
