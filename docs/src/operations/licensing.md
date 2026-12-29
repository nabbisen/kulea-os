# Licensing and Third-Party Software Policy

| Field | Value |
|---|---|
| Document ID | KOS-OPS-06 |
| Version | 1.0.2 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document defines how kulea OS handles licenses: the license of the work that the project authors (section 2), the terms for work contributed to upstream projects (section 3), the licenses under which third-party code may be compiled into kulea OS components (section 4), the obligations that arise from redistributing OpenBSD file sets and packages (section 5) and firmware (section 6), the treatment of fonts and media formats (section 7), the use of names, marks, and artwork (section 8), and the terms for contributors (section 9).

The policy decision is recorded in ADR-0022, which is Accepted. The requirements that this document serves are NFR-LIC-001 to NFR-LIC-007 in [KOS-REQ-02](../requirements/non-functional.md).

Two limits apply to the whole document.

1. The document records the project's reading of the license texts it cites. It is not legal advice. The project owner decides whether a legal review precedes the first general release.
2. At the date of this document no release exists. No inventory, firmware license review, source archive, or record of permissions has been produced. The sections below specify them.

## 2. License of project work

### 2.1 Scope

All work that is authored for the project is licensed under the Apache License, Version 2.0 ([S-APACHE-2]). The license defines its source form to include documentation source and configuration files, so one license covers every class of project work.

| Class of work | Components ([KOS-ARC-01](../architecture/system.md), section 6) |
|---|---|
| Programs and libraries | KC-01 to KC-11 |
| Default configuration and desktop profile packages | KC-12, KC-13 |
| User guide and this documentation set | KC-14 |
| Artwork | KC-15 |
| Release descriptor | KC-16 |
| Media builder and ports directory | KC-17, KC-18 |
| Test suites, formal models, and verification harnesses | KC-19, KC-20 |
| Translations of interface text and of the user guide | All components with user-visible text |

Work that is written for an upstream project is outside this scope (section 3).

### 2.2 Marking

1. Every project-authored source file begins with a copyright line and the SPDX license identifier ([S-SPDX]), in the comment syntax of its language:

   ```text
   Copyright <year> nabbisen
   SPDX-License-Identifier: Apache-2.0
   ```

2. A file whose format has no comment syntax, such as an image, is assigned its license by the license manifest of its repository, which lists paths and their SPDX identifiers.
3. Every repository contains the license text in a file named `LICENSE` and a file named `NOTICE` with the project's copyright statement. The statement names the project owner, as the copyright line of item 1 does. A contributor from outside the project team keeps the copyright in a contribution (section 9); how a file then names the contributor is decided with the contributor terms.
4. A third-party file that is kept in a project repository retains its own header and is listed in the license manifest with its origin and its license.
5. Generated files and build outputs are not marked individually. They carry the license of the sources from which they are generated.

### 2.3 Packages

Every kulea package installs, in its documentation directory, the license text, the `NOTICE` file, and the third-party notice file of the component (section 4.6). A redistributor of a kulea package who keeps these files meets the conditions of section 4 of the license for the unmodified package ([S-APACHE-2]).

### 2.4 Check

An automated license check runs for every proposed change before it is merged ([KOS-OPS-02](ci.md), section 3). It fails when a source file has no SPDX identifier, or has an identifier other than `Apache-2.0` and is not listed in the license manifest as an upstream contribution or as a third-party file. This check is the verification of NFR-LIC-001.

## 3. Contributions to upstream

1. Work that the project contributes to an upstream project follows that project's language, style, and licensing practice ([KOS-FND-01](../foundation/charter.md), section 7, and [KOS-ARC-03](../architecture/languages-toolchain.md), section 5).
2. **OpenBSD.** OpenBSD prefers the ISC license for new code and does not include code under the Apache License 2.0 ([S-OB-POLICY]). A new file contributed to OpenBSD carries the ISC text of the OpenBSD license template with the copyright line of its author ([S-SRC-LICENSE-TEMPLATE]). A change to an existing OpenBSD file is contributed under the license of that file.
3. **Separation.** Work for OpenBSD is written for that purpose. Code is not copied from a kulea OS component into such work unless every copyright holder of the copied code has agreed in writing to the ISC license. The agreement is kept with the project records. The project itself cannot grant this, because it receives contributions under the Apache License 2.0 only (section 9).
4. **Other upstream projects.** Before submitting work to another upstream project, the contributor reads that project's contribution terms and submits under them. Terms that require an agreement with the upstream project are accepted by the contributor personally.
5. **Storage.** Upstream contributions that are kept in a project repository while they are under review upstream are placed in a directory that the license manifest marks as upstream contributions with the upstream license. This is the exception that NFR-LIC-001 names.
6. **Direction of flow.** Code from OpenBSD under the ISC license or a two-clause or three-clause BSD license may be included in a kulea OS component with its notices retained, because these licenses are on the approved list of section 4. Code under any other license is not copied into a component.

## 4. Approved license list for compiled-in dependencies

### 4.1 Scope

The approved list applies to every third-party work that becomes part of a kulea OS component or of a kulea package:

1. every crate named in the lock file of a component, including crates that are used only during the build or the tests;
2. source code copied from another work into a project file;
3. data files that are compiled into a component, such as character property tables.

The list does not apply to software that is used without becoming part of a component: the compiler and build tools, shared libraries that are loaded at run time from official packages (section 4.4), and programs that a component starts as separate processes. These are official packages and are handled under section 5.

### 4.2 Criteria

A license is on the list when all of the following hold.

1. It permits use, modification, and distribution in source and binary form, for any purpose, without a fee.
2. It places no condition on the license of the component that contains the licensed work.
3. Its conditions are met by keeping notices and license texts with the distributed component.
4. It has an identifier on the SPDX license list, so that the automated check can evaluate it ([S-SPDX]).

### 4.3 The list

| SPDX identifier | License | Condition that the project meets, and how |
|---|---|---|
| `Apache-2.0` | Apache License 2.0 | License text and NOTICE content accompany the package ([S-APACHE-2], section 4). |
| `MIT` | MIT License | Copyright and permission notice in the third-party notice file. |
| `MIT-0` | MIT No Attribution | None. |
| `BSD-2-Clause` | BSD 2-Clause "Simplified" License | Notice, conditions, and disclaimer in the third-party notice file. |
| `BSD-3-Clause` | BSD 3-Clause "New" or "Revised" License | As BSD-2-Clause. The names of the copyright holders are not used to endorse the product. |
| `ISC` | ISC License | Copyright and permission notice in the third-party notice file. |
| `0BSD` | BSD Zero Clause License | None. |
| `Zlib` | zlib License | The origin is not misrepresented. The dependency is used unaltered, or altered source is marked. |
| `BSL-1.0` | Boost Software License 1.0 | Notice in the third-party notice file. |
| `Unicode-3.0` | Unicode License v3 | Copyright and permission notice in the third-party notice file. |

The conditions in the third column are taken from the license texts ([S-SPDX-TEXTS]).

One license exception is admitted: `Apache-2.0 WITH LLVM-exception`. The exception only adds permissions to the Apache License 2.0 ([S-SPDX-TEXTS]).

The list contains the licenses that the crates of the planned components declare, as far as they are known at the date of this document. The binding crates of the toolkit recommended in ADR-0007 declare `MIT`. Widely used crates declare `MIT OR Apache-2.0`, and one of them declares `(MIT OR Apache-2.0) AND Unicode-3.0` ([S-CRATE-LICENSES]). The third-party license policy of the Apache Software Foundation classifies licenses for inclusion in works under the Apache License 2.0. Its category of licenses that may be included names the two-clause and three-clause BSD licenses, the MIT license, MIT No Attribution, the ISC license, the zero-clause BSD license, the zlib license, the Boost Software License 1.0, and the Unicode license agreement for data files and software. Its category of licenses that are not included names the GNU General Public License, the GNU Affero General Public License, and the GNU Lesser General Public License ([S-ASF-3RDPARTY]). That policy is an informative reference. It does not bind the project.

### 4.4 Libraries under copyleft licenses

1. **LGPL libraries are used as packaged shared libraries.** GTK 4 and GLib are official packages. Their sources state the GNU Lesser General Public License, version 2 or version 2.1, "or (at your option) any later version" ([S-PORTS-GTK], [S-GTK-LICENSE]). kulea OS components link to these and to every other library under the LGPL dynamically. At run time a component uses the copy of the library that the official package installed, and it works with any later version of that package that keeps the interface. This is the shared library mechanism of section 6(b) of the LGPL, version 2.1 ([S-LGPL-21]). No part of such a library is linked statically into a kulea OS binary or copied into a kulea package.
2. **Conditions that follow.** Section 6 of that license asks for a notice that the library is used and is covered by the LGPL, for a copy of the license, and, where the work displays copyright notices, for the notice of the library among them. The third-party notice file of each component that uses such a library lists the libraries and contains the license text, and the About view of a graphical component refers to that file. Section 6 also asks that the terms of the work permit modification for the user's own use and reverse engineering for debugging such modifications. The Apache License 2.0 permits modification, and no term of the project prohibits such reverse engineering.
3. **Bindings.** The Rust binding crates are compiled into the component. They are published under the MIT license and contain declarations of the library interface. Section 5 of the LGPL leaves unrestricted the use of numerical parameters, data structure layouts and accessors, and small macros and inline functions from library headers ([S-LGPL-21]).
4. **Not permitted without an exception.** Static linking of code under the LGPL, any linking to a library under the GNU General Public License or the GNU Affero General Public License, and compiling in a crate under such a license are not permitted.
5. **File-level copyleft.** A crate under the Mozilla Public License 2.0 is not on the list. It is admitted only as a recorded exception (section 4.7), used unmodified, with its source placed in the source archive of section 5.4, because that license requires that the source form of the covered files stays available to recipients of the executable ([S-MPL-2]).

### 4.5 License expressions

Crates declare their license as an SPDX expression. The check evaluates expressions as follows.

1. `A OR B`: admitted when at least one alternative is on the list. The chosen alternative is recorded in the dependency review, and the notice file reproduces the notices of that alternative.
2. `A AND B`: admitted when both licenses are on the list.
3. `A WITH E`: admitted when the license is on the list and the exception is the one admitted in section 4.3.
4. A crate without a declared license, or with a license given only as a file, is not admitted by the check. It enters the list only after a review of its license text under section 4.7.

### 4.6 Notice file

The third-party notice file of a component is generated by the release build from the reviewed dependency list ([KOS-SEC-06](../security/supply-chain.md), section 6). For every compiled-in dependency it states the name, the version, the license, and the copyright notices, and it contains each license text once. It also lists the shared libraries of section 4.4. A release build fails when a dependency in a lock file is absent from the reviewed list (NFR-MNT-004) or when a notice required by the list cannot be generated.

### 4.7 Check and changes

1. An automated check evaluates the lock files of every component against the list for every proposed change and for every release ([KOS-OPS-02](ci.md), section 3). It reports only licenses on the approved list when it passes. This check is the verification of NFR-LIC-007.
2. A license is added to the list by a change of this document that the project owner approves. The change states the license text that was read and how each condition is met.
3. An exception for one dependency under a license that is not on the list is approved by the project owner and recorded in the dependency review with the dependency, the license, the reason, and the conditions.

## 5. Redistribution of OpenBSD and packages

### 5.1 What the project redistributes

| Material | Where the project distributes it | Form |
|---|---|---|
| OpenBSD file sets, kernels, and installer files of the baseline release | Installation image | Unmodified, as published by OpenBSD |
| Official packages: the desktop, the default application set, and their dependencies | Installation image | Unmodified, with their OpenBSD signatures |
| Firmware packages | Installation image | Unmodified, under the conditions of section 6 |
| kulea packages | Installation image and kulea package repository | Project work under section 2 |
| Source archive | Download location of the image | Section 5.4 |

Base patches, updated packages, and firmware that an installed system obtains after installation come from OpenBSD's servers and mirrors. The project does not redistribute them. The kulea package repository contains kulea packages only (ADR-0005).

OpenBSD states that all of its parts have copyright terms that permit free redistribution, and that some optional components may not be freely redistributable ([S-OB-FAQ-INTRO], [S-OB-POLICY]). For packages, the ports framework records per port whether the package may be distributed, and only packages that may be distributed are published ([S-MAN-PORTS7]). The project relies on these statements for the permission to redistribute and takes on the conditions that the individual licenses attach to redistribution. Sections 5.2 to 5.5 implement those conditions.

### 5.2 Inventory

1. The Media builder (KC-17) generates the inventory of every installation image from the contents of the image ([KOS-OPS-01](build-release.md), section 10). The inventory is not written by hand.
2. Each entry contains the name, the version, the license, the license class, the origin, and the SHA-256 checksum of the item.
3. The entries are produced as follows.

| Item | Name and version | License | Origin |
|---|---|---|---|
| OpenBSD file set or kernel | File name and release | "OpenBSD, licenses of the individual files", with a reference to the OpenBSD source archives | OpenBSD release directory |
| Official package | Package name | The license statement of the port from which the package was built | Port path recorded in the package, and the package directory from which it was taken |
| Firmware package | Package name | The license recorded in the firmware license review | Firmware server directory |
| kulea package | Package name | `Apache-2.0`, with a reference to the third-party notice file | Tag in the project repository |

4. Every official package records the path of its port in its packing list ([S-SRC-PKG-ADD]). The license statement of a port is the comment that precedes its distribution permission in the ports tree, which the ports manual asks port authors to write ([S-MAN-PORTS7]). It is a summary by the port maintainer. The inventory names it as such, and the license texts inside the package and its source remain the authoritative terms.
5. Each distinct license statement is assigned once to a license class: permissive, copyleft with a source obligation, font license, or individually reviewed. The assignment table is kept with the Media builder. A statement that is not in the table stops the release build until it is reviewed.
6. An automated comparison of the inventory, which is generated from the image, with the inputs of the assembly runs in the assembly of the image (KOS-OPS-01, section 6.6, check 8). A file on the image without an entry, or an entry without a file, stops the assembly. This comparison is the verification of NFR-LIC-002.
7. The inventory is published with the release as part of the release records.

### 5.3 Notices

1. File sets and official packages are placed on the image as published. No file, including a license file, is removed from or changed in a package (NFR-LIC-004, NFR-CMP-004).
2. For the base system, OpenBSD refers for all applicable copyrights and credits to its source archives ([S-OB-80]). The project keeps copies of those archives in the source archive (section 5.4), and the notice document of the image names them.
3. Every image contains a notice document at its top level. It states that the image is a collection of separately licensed works, names the inventory, states where the source archive is and for how long it is kept, reproduces the license of the project's own work, and states the relationship to OpenBSD in the words of section 8.2.
4. The same notice document is installed with the default configuration package and is reachable from the About view of Settings.

### 5.4 Source availability

Several licenses of the software on the image attach a source condition to the distribution of binaries: the GNU General Public License, versions 2 and 3, the GNU Lesser General Public License, and the Mozilla Public License ([S-GPL-2], [S-GPL-3], [S-LGPL-21], [S-MPL-2]). The project distributes images by download. For this form the licenses accept equivalent access to the source from the same place (section 3 of the GPL version 2, section 6(d) of the GPL version 3, section 4 of the LGPL version 2.1), and the MPL asks that recipients are told how to obtain the source by reasonable means.

The project meets these conditions with one mechanism for all packages.

1. **Source archive.** For every installation image the project keeps a source archive that contains:
   1. the source archives of the baseline release as published by OpenBSD, which are `src.tar.gz`, `sys.tar.gz`, `xenocara.tar.gz`, and `ports.tar.gz`, with the signed checksum file that covers them ([S-MIR-80-TOP]);
   2. for every official package and every firmware package on the image whose port permits distribution of its distribution files, the port directory at the revision from which the package version was built and the distribution files that it names;
   3. the tagged source of every kulea package on the image with its vendored dependencies and the ports directory (KC-18) at the tag;
   4. a manifest that maps each package file on the image to these entries with SHA-256 checksums.
2. **All packages, not a selection.** The archive covers every package on the image, whatever its license class. Completeness then does not depend on the classification of section 5.2, and the source of every binary on the image can be examined.
3. **Mapping.** The entry for an official package is found from the port path recorded in the package and the revision of the ports tree of the release branch at which the port produces that package name. Distribution files are fetched with the ports framework, which checks them against the checksums recorded in the port ([S-MAN-PORTS7]). The framework provides a fetch-only mode for this purpose, and OpenBSD operates distribution file sites as a fallback for upstream sites ([S-MAN-DPB], [S-PORTS-INFRA]). The procedure and the size of the archive for one release are established by VT-037.
4. **Publication.** The source archive is offered from the download location of the image. The download page names it next to the image, and the notice document on the image names it.
5. **Period.** The archive stays available for as long as the project offers the image, and for three years after the image is withdrawn from the download location. Three years is the minimum validity that the written-offer form of the GPL sets ([S-GPL-2], [S-GPL-3]). The project adopts it as its retention period although it uses the equivalent-access form. The period continues after the end of maintenance of the release series.
6. **Storage.** Distribution files are stored once and referenced by checksum from the manifests of all images that use them.
7. **No physical media.** The project distributes images by download only. Physical distribution by the project would bring the accompanying-source or written-offer forms of the licenses into play and requires an amendment of this section first.

A person who redistributes a kulea OS image is a distributor in their own right. The notice document tells them where the corresponding source is kept and for how long.

### 5.5 Retrieval test

The retrieval test shows that the published procedure delivers the source. It is performed for every release that publishes an installation image, before the release readiness review, by a person or job that uses only the published instructions, from a host outside the build network.

The sample consists of:

1. the four OpenBSD source archives;
2. the five official packages on the image with the largest source entries;
3. one package for each distinct license statement in the class "copyleft with a source obligation";
4. the ten packages with the lowest SHA-256 digests of the text formed by the release version, a colon, and the package file name;
5. every package whose entry failed in the preceding retrieval test.

For each package of the sample the test retrieves the entries, verifies them against the manifest, and confirms that the distribution files match the checksums recorded in the archived port directory. For the package of group 4 with the smallest source entry, the port is built from the archive on a host of the baseline release without network access, and the list of file names in the resulting package is compared with that of the official package.

The test passes when every entry is retrieved and verified and the build completes with an equal list of file names. The result is recorded in the release readiness record (RRC-36). A release whose retrieval test fails does not publish an installation image.

### 5.6 License review of a release

Before the release readiness review of a release that publishes an installation image, the architecture role reviews:

1. the differences between the inventory and that of the preceding image: new packages, changed license statements, and changed license classes;
2. the firmware license review (section 6);
3. the fonts and media format libraries on the image (section 7);
4. the record of permissions (section 8);
5. the result of the retrieval test.

The review is recorded as evidence for RRC-36 and RRC-37 of [KOS-PMG-05](../project/release-readiness.md). These two criteria are not waived.

## 6. Firmware

### 6.1 Facts

1. Firmware with a license that OpenBSD accepts is part of the base system. Firmware that "may not be freely distributed with OpenBSD" is distributed separately and installed by `fw_update(8)` ([S-MAN-FW-UPDATE], [S-OB-FAQ-INSTALL]).
2. The ports tree contains 34 firmware ports. Their common settings mark package and distribution files as "proprietary" unless a port states otherwise ([S-PORTS-FIRMWARE]):

| Group | Ports | Count |
|---|---|---|
| Marked in the port as redistributable | apple-boot, arm64-qcom-dtb, athn, qcpas, qwx, qwz, riscv64-spacemit-dtb, vmm | 8 |
| Default marker, no redistribution statement in the port | acx, amd, amdgpu, amdsev, bwfm, bwi, ice, intel, inteldrm, ipw, iwi, iwm, iwn, iwx, malo, mtw, mwx, ogx, otus, pgt, radeondrm, uath, upgt, uvideo, wpi | 25 |
| Not distributed by OpenBSD | ulpt | 1 |

3. The firmware server of OpenBSD offers 33 firmware packages for OpenBSD 8.0 with a signed checksum file ([S-MIR-FIRMWARE]).
4. The second group contains the firmware for Intel and AMD graphics (inteldrm, amdgpu, radeondrm), for Intel wireless adapters (iwm, iwx), and the processor microcode packages (intel, amd). These seven packages have a combined size of about 79 MiB ([S-MIR-FIRMWARE]).
5. The port of the firmware images that `vmd(8)` uses for its guests states the LGPL version 3 as its license ([S-PORTS-FIRMWARE]). If it is placed on an image, section 5.4 applies to it.
6. The project has not read the license texts of the individual firmware files. That is the subject of VT-036.

### 6.2 Rule

A firmware package is placed on the installation image only when the firmware license review of the release contains an entry for it with the conclusion that its license permits redistribution by the project (NFR-LIC-003). The marker in the OpenBSD port is an input to the review and does not replace it: it states what OpenBSD concluded for its own distribution.

### 6.3 Firmware license review

The review has one entry for each firmware package considered. An entry contains:

1. the package name, its version, its checksum, and the files it installs;
2. the license text, copied into the record, and where it was found;
3. who may redistribute under the text: anyone, a class of distributors, or a named party;
4. the conditions on redistribution, for example unmodified files, the license text accompanying the files, or a restriction to use with the vendor's hardware;
5. the conclusion: eligible, eligible under a recorded permission of the rights holder (section 8.5), or not eligible;
6. the reviewer, the date, and the approval of the project owner.

A package is eligible when the license text is available, permits redistribution by any party or by a class of parties that includes the project, in the form in which the project distributes it, which is an unmodified package inside an installation image offered for download without charge, and attaches no condition that the project cannot meet. A permission that a rights holder gave to OpenBSD by name does not extend to the project. A package without a license text is not eligible.

When OpenBSD publishes a changed firmware package, the entry is reviewed again. An entry whose files and license text are unchanged is carried forward to the next release with a reference to the original review.

### 6.4 Handling on the image and after installation

1. Eligible packages are placed on the image unmodified, together with the signed checksum file of the firmware server. `fw_update(8)` verifies firmware from a local directory against that file with the OpenBSD firmware key ([S-SRC-FW-UPDATE]). The security treatment of firmware is defined in [KOS-SEC-06](../security/supply-chain.md), section 10.
2. The license files that the packages install remain in place.
3. Firmware that is not eligible is not on the image. After installation the Setup Assistant offers to obtain missing firmware from OpenBSD's firmware server with `fw_update(8)` when a network is connected (FR-FBS-003). The firmware then comes from OpenBSD, not from the project.
4. A device that needs firmware that is not on the image does not work during an installation without network access (PC-9). The qualification record of each model lists every firmware package with its source (HW-014), and the qualified hardware list states the limitation.

## 7. Fonts and media formats

### 7.1 Fonts

1. Fonts reach an installed system from the X font set of the base system and from official font packages. The project authors no fonts and modifies none.
2. The license statements of the font ports considered for the default configuration are the SIL Open Font License 1.1 for the Noto families, the Source Han families, and the Liberation fonts, a BSD license for VL Gothic, and the IPA Font License for Migu ([S-PORTS-FONTS], [S-PORTS-INPUTMETHODS]).
3. The SIL Open Font License permits bundling and redistribution with software when each copy contains the copyright notice and the license, does not permit selling the fonts by themselves, and reserves font names for unmodified versions. It does not apply to documents created with the fonts ([S-SPDX-TEXTS]). Redistribution of the unmodified official package inside an image that is offered without charge keeps within these terms.
4. A font package under another license is reviewed individually before it enters the default configuration, and the review is recorded with the inventory (section 5.2, class "font license" or "individually reviewed").
5. Font ports that OpenBSD does not distribute as packages for license reasons, among them several fonts of Microsoft, are not on the image and not in the kulea package repository ([S-PORTS-FONTS]). A document that names such a font is displayed with a substituted font. The user guide states this limitation (FR-DOC-004).

### 7.2 Media formats

1. Libraries for audio and video formats reach the image only as official packages, as dependencies of the applications of the default application set (ADR-0030). The project builds no codec and adds none that OpenBSD does not package.
2. The dependency lists of the ports show which libraries a media player brings with it. The FFmpeg package depends on the x264, x265, and LAME libraries. The mpv and VLC packages depend on a DVD reading library whose own dependency is a library that descrambles DVD content ([S-PORTS-MEDIA]). Official packages are installed with the dependencies that OpenBSD defines, so the project cannot leave out one library of a package that it places on the image.
3. The copyright licenses of these libraries are handled as for all packages: inventory, notices, and source archive. Several are under the GPL or the LGPL ([S-PORTS-MEDIA]).
4. A copyright license does not settle whether patents apply to a media format or whether the law of a place restricts software that descrambles protected content. The ports tree asks port authors to note patent matters next to the distribution permission, and one of the ports named above carries such a note ([S-MAN-PORTS7], [S-PORTS-MEDIA]). The project has made no assessment of patent claims or of such restrictions.
5. The decision which media players and format libraries are on the image is therefore taken at the level of applications, with the default application set, and it is reviewed for every release under section 5.6, item 3. The review lists the format libraries on the image and records the position that the project owner has taken on them. A media application whose dependencies the project owner does not accept for redistribution is left out of the image. Users can install it from OpenBSD's package servers, in which case it is distributed by OpenBSD.

## 8. Names, marks, and artwork

### 8.1 Facts

1. The website tree of OpenBSD contains no trademark policy and no policy on the use of the name OpenBSD. Its artwork page states no license terms for the logo, the mascot, or the release artwork ([S-OB-WWW-SEARCH], [S-OB-ARTWORK]).
2. The absence of a published policy is not evidence that no rights exist. The project treats the name OpenBSD and the associated artwork as belonging to the OpenBSD project and to the artists.
3. The Apache License 2.0 grants no permission to use the names or marks of a licensor beyond describing the origin of the work ([S-APACHE-2], section 6). The license of project work therefore gives nobody a right to the name kulea OS.
4. No search for earlier or conflicting uses of the name "kulea" has been made at the date of this document. VT-038 produces that search and the project's recorded position on the OpenBSD name and artwork.

### 8.2 Names of other projects

1. The name of another project is used only to identify that project's software (NFR-LIC-006). Examples are the statement of the baseline release, the name of an application in a menu, and the origin column of the inventory.
2. Wherever the project names OpenBSD in a prominent place, which includes the project site, the notice document of the image, the About view, and the release notes, it states its independence in these words: "kulea OS is an independent project. It is based on OpenBSD and is not affiliated with, sponsored by, or endorsed by the OpenBSD project."
3. The name of another project is not part of the name of a kulea OS release, component, package, or domain. The version scheme keeps the OpenBSD release number out of the kulea OS version for the same reason (ADR-0026).
4. Text does not suggest that an upstream project supports kulea OS. Statements about upstream support refer to the baseline release, not to kulea OS.

### 8.3 Logos and artwork of other projects

1. A logo or artwork of another project is used on kulea OS media, in the default desktop configuration, in documentation, or on the project site only under a license or a written permission that is recorded in section 8.5.
2. The OpenBSD logo, the mascot, and the release artwork are not used in any kulea OS material unless such a record exists.
3. Names, icons, and artwork that are contained in an official package are redistributed as part of the unmodified package and are displayed as the package provides them. The project does not alter the branding of packaged software.
4. Where the owner of a mark publishes a policy for those who redistribute its software, the policy is read in the license review of the release (section 5.6), and the result is recorded in section 8.5.
5. Every image in the documentation set and in the user guide has a provenance record with its author, its source, and its license. A screenshot that shows third-party software is recorded with the software shown.

### 8.4 Project name and artwork

1. The Artwork component (KC-15) is a kulea package that contains the desktop background, the background of the sign-in screen, the project logo, and the theme settings that select the icon theme and the widget theme from official packages.
2. Every image in the component is made for the project or carries a recorded license that permits its distribution in a kulea package. Each image has a provenance record in the repository. Artwork that the project authors is under the Apache License 2.0 (section 2).
3. The artwork does not imitate the logo, the mascot, or the trade dress of another project or product.
4. Images that lie behind text meet the contrast requirements for the default theme and for the sign-in screen (AX-004, AX-020).
5. The project publishes a statement on the use of its name. Its proposed content is: unmodified copies of a published kulea OS release may be redistributed under the name; a modified version is distributed under a different name or with a clear statement that it is modified and is not a kulea OS release; the name and the logo are not used in a way that suggests endorsement by the project. The project owner approves the statement after VT-038.

### 8.5 Record of permissions

The record of permissions lists every license or permission on which the use of a third-party name beyond identification, a logo, an artwork, or a firmware package under section 6.3 rests.

| Field | Content |
|---|---|
| Item | The logo, artwork, mark, or firmware package |
| Rights holder | The person or organization that granted the license or permission |
| Basis | The license with its identifier, or the written permission with its date |
| Scope | Where and in which form the item may be used |
| Evidence | The location of the license text or of the correspondence in the project records |
| Recorded | The date and the person who made the entry |

At the date of this document the record contains no entry. An inspection of the media, the default desktop configuration, and the project site against this record is part of the license review of each release and is the verification of NFR-LIC-006.

## 9. Contributor terms

ADR-0022, section 6, rule 6, decides the principle: contributions are received under the license under which the project publishes them, without an assignment of copyright. The following terms apply that principle. They are proposed, and the project owner decides them before the first contribution from outside the project team ([KOS-PMG-02](../project/decisions.md), section 7).

1. **Inbound license.** A contribution to a project repository is licensed to the project and to all recipients under the Apache License, Version 2.0, the license under which the project publishes it. Section 5 of the license states this as the default for contributions ([S-APACHE-2]).
2. **Copyright.** Contributors keep the copyright in their contributions. The project asks for no assignment of copyright and for no contributor license agreement.
3. **Sign-off.** Every commit carries a sign-off line with the name and the electronic mail address of the contributor. With the sign-off the contributor certifies the statements of the Developer Certificate of Origin, version 1.1: that they have the right to submit the contribution under the license indicated, and that the contribution and the sign-off are a public record ([S-DCO]). The text of the certificate is kept in every repository.
4. **Third-party material.** A contribution that contains material from another work names the work, its origin, and its license. Such material is accepted only under section 3, item 6, or section 4.
5. **Scope.** The terms apply equally to source code, configuration, documentation, translations, and artwork.
6. **Upstream work.** Work that a contributor prepares for an upstream project is governed by section 3, not by this section.
7. **Record.** The version control history with its sign-off lines is the record of contributions. The release build fails when a commit since the preceding tag lacks a sign-off.

Two consequences follow from these terms and are accepted with them. The project cannot relicense its work without the consent of every contributor, and it cannot offer code from its components to OpenBSD under the ISC license without the agreement described in section 3, item 3.

<!-- source-links -->
[S-APACHE-2]: ../reference/sources.md#s-apache-2
[S-ASF-3RDPARTY]: ../reference/sources.md#s-asf-3rdparty
[S-CRATE-LICENSES]: ../reference/sources.md#s-crate-licenses
[S-DCO]: ../reference/sources.md#s-dco
[S-GPL-2]: ../reference/sources.md#s-gpl-2
[S-GPL-3]: ../reference/sources.md#s-gpl-3
[S-GTK-LICENSE]: ../reference/sources.md#s-gtk-license
[S-LGPL-21]: ../reference/sources.md#s-lgpl-21
[S-MAN-DPB]: ../reference/sources.md#s-man-dpb
[S-MAN-FW-UPDATE]: ../reference/sources.md#s-man-fw-update
[S-MAN-PORTS7]: ../reference/sources.md#s-man-ports7
[S-MIR-80-TOP]: ../reference/sources.md#s-mir-80-top
[S-MIR-FIRMWARE]: ../reference/sources.md#s-mir-firmware
[S-MPL-2]: ../reference/sources.md#s-mpl-2
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-ARTWORK]: ../reference/sources.md#s-ob-artwork
[S-OB-FAQ-INSTALL]: ../reference/sources.md#s-ob-faq-install
[S-OB-FAQ-INTRO]: ../reference/sources.md#s-ob-faq-intro
[S-OB-POLICY]: ../reference/sources.md#s-ob-policy
[S-OB-WWW-SEARCH]: ../reference/sources.md#s-ob-www-search
[S-PORTS-FIRMWARE]: ../reference/sources.md#s-ports-firmware
[S-PORTS-FONTS]: ../reference/sources.md#s-ports-fonts
[S-PORTS-GTK]: ../reference/sources.md#s-ports-gtk
[S-PORTS-INFRA]: ../reference/sources.md#s-ports-infra
[S-PORTS-INPUTMETHODS]: ../reference/sources.md#s-ports-inputmethods
[S-PORTS-MEDIA]: ../reference/sources.md#s-ports-media
[S-SPDX]: ../reference/sources.md#s-spdx
[S-SPDX-TEXTS]: ../reference/sources.md#s-spdx-texts
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-LICENSE-TEMPLATE]: ../reference/sources.md#s-src-license-template
[S-SRC-PKG-ADD]: ../reference/sources.md#s-src-pkg-add
