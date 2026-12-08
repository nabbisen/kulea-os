# ADR-0022: Licensing of kulea-authored work and third-party redistribution

| Field | Value |
|---|---|
| Decision ID | ADR-0022 |
| Title | Licensing of kulea-authored work and third-party redistribution |
| Status | Accepted |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Policy |
| Decision gate | G0 |
| Decision date | 2026-12-08 |
| Conditions | None. VT-036, VT-037, and VT-038 follow the decision (section 8). |

## 1. Context

kulea OS distributes four kinds of material: work that the project authors, the file sets of the OpenBSD release, packages that OpenBSD builds from third-party software, and device firmware. Each kind has its own license situation, and the project needs one decision on the license of its own work and one set of rules for redistributing the work of others.

The following facts bear on the decision.

1. **Present state.** The project repository carries the text of the Apache License, Version 2.0, as its license file, and project constraint RC-4 of [KOS-FND-04](../foundation/principles.md) names that license for the components the project authors.
2. **OpenBSD copyright policy.** OpenBSD states the goal of providing code "that can be freely used, copied, modified, and distributed by anyone and for any purpose". The ISC license is the preferred license for new code. The policy states that code under version 2 of the Apache license "is subject to additional restrictions and cannot be included into OpenBSD", and it names the termination of rights on a patent claim. No additional software under the GNU General Public License is considered for the base system ([S-OB-POLICY], [S-OB-GOALS]). The license template for new OpenBSD code is the ISC text, which permits use, copying, modification, and distribution "for any purpose with or without fee" on the condition that the copyright notice and the permission notice appear in all copies. The text contains no provision on patents and none on names ([S-SRC-LICENSE-TEMPLATE]).
3. **Apache License 2.0.** The license grants a copyright license (section 2) and a patent license from each contributor, which ends for a licensee who starts patent litigation over the work (section 3). Redistribution requires a copy of the license, notices in modified files, retention of existing notices, and reproduction of the attribution notices of a NOTICE file (section 4). A contribution submitted for inclusion is under the same license unless the contributor states otherwise (section 5). The license grants no permission to use names and marks (section 6). Its definitions of source and object form include documentation and configuration files ([S-APACHE-2]).
4. **OpenBSD as redistributed material.** OpenBSD states that all parts of it have copyright terms that permit free redistribution, and that "OpenBSD as a whole is freely redistributable, but some optional components may not be" ([S-OB-FAQ-INTRO], [S-OB-POLICY]). The base system contains components under licenses other than BSD licenses ([S-SRC-GNU]).
5. **Packages.** The ports framework marks for every port whether its package may be distributed (`PERMIT_PACKAGE`), and only packages marked "Yes" are copied to the distribution directory ([S-MAN-PORTS7]). Packages considered for the default application set are under a range of licenses, among them the GNU Lesser General Public License for GTK and GLib, the Mozilla Public License for the web browser and the email client, and the GNU General Public License for several applications ([S-PORTS-GTK], [S-PORTS-BROWSERS], [S-PORTS-MAIL], [S-PORTS-APPS]). These licenses attach conditions to the distribution of binaries, in particular the availability of source code ([S-GPL-2], [S-GPL-3], [S-LGPL-21], [S-MPL-2]).
6. **Firmware.** OpenBSD distributes firmware that "may not be freely distributed with OpenBSD" separately through `fw_update(8)` ([S-MAN-FW-UPDATE]). Of the 34 firmware ports, 8 are marked as redistributable, 25 carry the default marker "proprietary" without a redistribution statement in the port, and 1 is not distributed by OpenBSD at all ([S-PORTS-FIRMWARE]). The redistribution terms of the 25 have to be read file by file.
7. **Names and artwork.** The OpenBSD website tree contains no trademark policy and no policy on the use of the project's name, and its artwork page states no license terms ([S-OB-WWW-SEARCH], [S-OB-ARTWORK]).
8. **Original drafts.** The original project drafts propose a BSD-style license for all code and configuration and a BSD-style or Creative Commons Attribution license for documentation. They accept bundled software under copyleft licenses and leave the treatment of firmware open.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| NFR-LIC-001 | Project-authored source files are under Apache-2.0 and carry the SPDX identifier, except contributions to upstream projects. |
| NFR-LIC-002, NFR-LIC-004 | Every item on the installation media is inventoried with its license, and license texts and notices remain present. |
| NFR-LIC-003, FR-INS-014 | Firmware is on the media only when its license permits redistribution by the project. |
| NFR-LIC-005 | Source code is available where a license requires it. |
| NFR-LIC-006 | Names of other projects identify their software only. Logos and artwork need a recorded license or permission. |
| NFR-LIC-007 | Dependencies compiled into kulea OS components are under a license on the approved list. |
| FR-INS-011 | Installation without network access requires packages on the media, which makes the project a redistributor of them. |
| PC-9, PC-17, RC-4 | Firmware distribution by OpenBSD, OpenBSD's license policy, and the project's license constraint. |
| [KOS-FND-01](../foundation/charter.md), section 7 | Independence from upstream projects, and contributions that follow upstream practice. |

## 3. Alternatives considered

**A. Apache License 2.0 for all project-authored work, upstream licenses for upstream contributions.** Source code, configuration, build descriptions, tests, models, documentation, translations, and artwork are under Apache-2.0. Work written for an upstream project is under that project's license, which for OpenBSD is the ISC license. Material of others is redistributed only where its license permits, with recorded evidence.

**B. ISC or two-clause BSD license for all project-authored work.** The proposal of the original drafts for code and configuration, and the license family that OpenBSD prefers.

**C. A copyleft license for project-authored work.** For example the GNU General Public License, version 3 or later.

**D. Apache License 2.0 for code and a separate license for documentation.** The original drafts propose a separate documentation license.

The redistribution rules of section 6 are common to all four alternatives. They follow from the licenses of the redistributed material, not from the license of the project's own work.

## 4. Technical and security evaluation

| Criterion | A | B | C | D |
|---|---|---|---|---|
| Express patent license from every contributor | Yes, with termination on patent litigation ([S-APACHE-2], section 3) | None in the license text ([S-SRC-LICENSE-TEMPLATE]) | Yes for GPL version 3 ([S-GPL-3], section 11) | As A for code |
| Project code can be included in OpenBSD | No ([S-OB-POLICY]) | Yes, the preferred license | No ([S-OB-POLICY], [S-OB-GOALS]) | No |
| Project software can be packaged by OpenBSD | Yes: the ports tree distributes packages of Apache-licensed software ([S-PORTS-PRINTING], [S-PORTS-BACKUP]) | Yes | Yes | Yes |
| Covers documentation and configuration by its own definitions | Yes ([S-APACHE-2], section 1) | The text speaks of "software" | Yes: it applies to any copyrightable work ([S-GPL-3], section 0) | Yes, through a second license |
| Licenses that a contributor has to handle | One, and the upstream license for upstream work | One | One | Two, with a rule for text that moves between programs and documentation |
| Obligations on a redistributor of kulea OS components | License copy, notices, NOTICE content | Notices | Source provision with every binary ([S-GPL-3], section 6) | As A, and the terms of the documentation license |

Apache-2.0 also states that it grants no permission to use the names and marks of the licensor ([S-APACHE-2], section 6). The name policy of [KOS-OPS-06](../operations/licensing.md), section 8, is therefore independent of the copyright license.

**Alternative B** removes the obstacle between kulea OS code and OpenBSD, and it is the shorter text. It grants no express patent license. For a product whose components handle installation, updates, and privileged operations, and to which several contributors and possibly their employers contribute, the express patent license with its defensive termination is the property that alternative A adds. The obstacle that alternative A creates is limited in practice by the scope of the product: kulea OS components are graphical tools and distribution configuration, which are not candidates for the OpenBSD base system, and corrections to OpenBSD are written against OpenBSD's own files under OpenBSD's license.

**Alternative C** would make kulea OS components unusable as a source for OpenBSD in the same way as alternative A and would in addition bind every redistributor of kulea OS components to source provision. The project does not need reciprocity to reach its objectives, and a copyleft license narrows reuse of the project's tools by other projects that work with OpenBSD.

**Alternative D** separates material that is not separate in the product. Interface text, the built-in help, the user guide, and examples in the documentation move between programs and documents, and translations cover both. Two licenses require a rule for each such movement and a second set of notices. Apache-2.0 defines documentation and configuration files as forms of the licensed work, so one license covers all of it.

**Contributions to OpenBSD under alternative A.** Work intended for OpenBSD is written for that purpose under the ISC license. Code is not copied from a kulea OS component into such work unless every copyright holder of the copied code agrees to the ISC license, because the project receives contributions under Apache-2.0 only (section 6, rule 6) and holds no right to relicense them.

**Dependencies.** Components the project authors are written in Rust and use GTK 4 through its Rust bindings (ADR-0006, ADR-0007). The binding crates declare the MIT license, and widely used crates declare `MIT OR Apache-2.0` ([S-CRATE-LICENSES]). GTK and GLib are under the LGPL ([S-PORTS-GTK]) and are used as shared libraries from official packages, which is the mechanism of section 6(b) of that license ([S-LGPL-21]). Alternatives A, B, and D are equal in this respect. The approved license list is defined in [KOS-OPS-06](../operations/licensing.md), section 4.

**Security.** The license of the project's work has no direct effect on the security properties of the product. Three indirect effects exist. First, the rule that file sets and packages are redistributed unmodified keeps their OpenBSD signatures verifiable on the media (FR-INS-012, FR-INS-013). Second, the source availability rule means that the source of every copyleft-licensed binary on the media can be obtained and examined. Third, firmware remains code that the project cannot examine: the redistribution rule decides only whether a firmware file is on the media, and the security treatment of firmware is defined in [KOS-SEC-06](../security/supply-chain.md), section 10.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | File sets and packages are redistributed as published, with their licenses, notices, and signatures. Nothing is relicensed or repackaged. |
| DP-2 Reuse before authoring | The approved license list admits the licenses under which the reused libraries are published, and names the mechanism for libraries under the LGPL. |
| DP-3 Fewer parts | One license for all project-authored work. No contributor agreement and no copyright assignment. |
| DP-10 Evidence before claims | Every statement that an item may be redistributed rests on a record: the inventory, the firmware license review, the record of permissions. |
| DP-13 Sustainable pace with upstream | The inventory, the license check, and the notice files are generated by the release build. The firmware license review is repeated only for files that changed. |

## 5. Maintenance implications

1. Each release requires the generated inventory, the license check of the lock files, the notice files, an update of the firmware license review for firmware that changed, and the retention of source archives. The size of the archive for one release is established by VT-037.
2. Each new dependency requires a license entry in the dependency review ([KOS-SEC-06](../security/supply-chain.md), section 6).
3. Each contribution to OpenBSD is prepared as separate work under the ISC license. This cost occurs per contribution and is absent under alternative B.
4. A later change of the project license requires the consent of every contributor, because contributions are received under Apache-2.0 without an assignment of copyright.

## 6. Selected approach

**Decision:** Apache License 2.0 for project-authored work, the upstream project's license for contributions, and redistribution only of software and firmware whose license permits it.

The rules are:

1. **Project-authored work.** Source code, configuration, build descriptions, tests, formal models, documentation, translations, and artwork that the project authors are licensed under the Apache License, Version 2.0. Every source file carries the identifier `SPDX-License-Identifier: Apache-2.0` ([S-SPDX]). Details are in [KOS-OPS-06](../operations/licensing.md), section 2.
2. **Contributions to upstream projects.** Work contributed to an upstream project is licensed under that project's license and follows its conventions. Work intended for OpenBSD is licensed under the ISC license in the form of the OpenBSD license template. Details are in [KOS-OPS-06](../operations/licensing.md), section 3.
3. **Compiled-in dependencies.** Third-party code compiled into a kulea OS component is admitted only under a license on the approved list of [KOS-OPS-06](../operations/licensing.md), section 4. Libraries under the LGPL are used as shared libraries from official packages.
4. **Redistribution.**
   1. OpenBSD file sets are redistributed unmodified, as published and signed by OpenBSD.
   2. Third-party software is redistributed only in the form of official packages, unmodified and with their OpenBSD signatures. The project does not build and distribute a port that OpenBSD does not distribute as a package. The exception procedure of [KOS-ARC-06](../architecture/packages-updates.md), section 8, includes a license review of the package concerned.
   3. A firmware file is placed on the installation media only when the firmware license review of the release records its license text and the conclusion that the license permits redistribution by the project.
   4. For every package version on the media whose license requires the availability of source code, the source is retained and offered as the license requires.
   5. Every item on the media is listed in the inventory with its license, and the license texts and notices that the items provide remain present.
   6. Material whose license does not permit redistribution by the project is not placed on the media or in the kulea package repository. Where its own distributor offers it, the documentation names that mechanism, which for firmware is `fw_update(8)`.
5. **Names and artwork.** Names of other projects are used only to identify their software. Logos and artwork of other projects are used only under a license or permission that is recorded in [KOS-OPS-06](../operations/licensing.md), section 8. The project states its independence wherever it names OpenBSD.
6. **Contributor terms.** Contributions are received under the license under which the project publishes them, without an assignment of copyright. The proposed terms are in [KOS-OPS-06](../operations/licensing.md), section 9.

This ADR and KOS-OPS-06 record the project's reading of the license texts cited. They are not legal advice. The project owner decides whether a legal review precedes the first general release.

## 7. Consequences

1. Code written for kulea OS components cannot be included in OpenBSD under OpenBSD's current policy. A function that belongs in OpenBSD is proposed there as separate work under the ISC license.
2. Every kulea package contains the license text and a notice file, and a redistributor of kulea packages has to keep them.
3. The installation media are a collection of works under many licenses and have no single license. The inventory is the statement of what the media contain and under which terms.
4. The project takes on the duties of a distributor of binaries for the packages on the media. The duty to offer source code continues after a release has reached its end of maintenance, for the period that the licenses set.
5. Devices whose firmware the project may not redistribute do not work during an installation without network access. This is a documented limitation (PC-9, FR-DOC-004).
6. The license grants no right to the project name. The use of the name and of project artwork by others is governed by a separate statement ([KOS-OPS-06](../operations/licensing.md), section 8).
7. The documentation set and the user guide are under Apache-2.0. Translations and excerpts carry the license notice.

## 8. Verification requirements

The choice of license for project-authored work is a policy decision and requires no validation task. The redistribution rules take effect under the following conditions.

1. An automated check MUST confirm for every merged change that each project-authored source file carries the SPDX identifier `Apache-2.0` or is recorded as an upstream contribution (NFR-LIC-001).
2. An automated check of the lock files MUST report only licenses on the approved list for every release (NFR-LIC-007).
3. VT-036 MUST record, for each firmware file considered for the installation media, the license text and the conclusion on redistribution. No firmware file is placed on media before its entry exists.
4. VT-037 MUST establish the mapping from each package on the media to its source archives, the size of the archive for one release, and a completed retrieval test, before the first release candidate.
5. VT-038 MUST record a search for conflicting uses of the project name and the project's position on the use of the OpenBSD name and artwork.
6. For every release that publishes installation media, an automated comparison MUST show that the inventory equals the contents of the image (NFR-LIC-002).

A result of VT-036 that permits no firmware beyond the files that OpenBSD marks as redistributable leaves the decision unchanged and reduces the firmware on the media to those files.

## 9. Supporting references

- [S-APACHE-2], [S-OB-POLICY], [S-OB-GOALS], [S-OB-FAQ-INTRO], [S-SRC-LICENSE-TEMPLATE], [S-SRC-GNU], [S-SPDX]
- [S-GPL-2], [S-GPL-3], [S-LGPL-21], [S-MPL-2], [S-CRATE-LICENSES]
- [S-MAN-PORTS7], [S-PORTS-GTK], [S-PORTS-BROWSERS], [S-PORTS-MAIL], [S-PORTS-APPS], [S-PORTS-PRINTING], [S-PORTS-BACKUP], [S-PORTS-FIRMWARE], [S-MAN-FW-UPDATE]
- [S-OB-WWW-SEARCH], [S-OB-ARTWORK]
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry)
- [KOS-OPS-06](../operations/licensing.md) (licensing and third-party software)
- ADR-0005 (kulea package repository scope), ADR-0006 (programming language policy), ADR-0007 (GUI toolkit), ADR-0021 (packaging)
- [KOS-PMG-04](../project/backlog.md), VT-036, VT-037, VT-038

<!-- source-links -->
[S-APACHE-2]: ../reference/sources.md#s-apache-2
[S-CRATE-LICENSES]: ../reference/sources.md#s-crate-licenses
[S-GPL-2]: ../reference/sources.md#s-gpl-2
[S-GPL-3]: ../reference/sources.md#s-gpl-3
[S-LGPL-21]: ../reference/sources.md#s-lgpl-21
[S-MAN-FW-UPDATE]: ../reference/sources.md#s-man-fw-update
[S-MAN-PORTS7]: ../reference/sources.md#s-man-ports7
[S-MPL-2]: ../reference/sources.md#s-mpl-2
[S-OB-ARTWORK]: ../reference/sources.md#s-ob-artwork
[S-OB-FAQ-INTRO]: ../reference/sources.md#s-ob-faq-intro
[S-OB-GOALS]: ../reference/sources.md#s-ob-goals
[S-OB-POLICY]: ../reference/sources.md#s-ob-policy
[S-OB-WWW-SEARCH]: ../reference/sources.md#s-ob-www-search
[S-PORTS-APPS]: ../reference/sources.md#s-ports-apps
[S-PORTS-BACKUP]: ../reference/sources.md#s-ports-backup
[S-PORTS-BROWSERS]: ../reference/sources.md#s-ports-browsers
[S-PORTS-FIRMWARE]: ../reference/sources.md#s-ports-firmware
[S-PORTS-GTK]: ../reference/sources.md#s-ports-gtk
[S-PORTS-MAIL]: ../reference/sources.md#s-ports-mail
[S-PORTS-PRINTING]: ../reference/sources.md#s-ports-printing
[S-SPDX]: ../reference/sources.md#s-spdx
[S-SRC-GNU]: ../reference/sources.md#s-src-gnu
[S-SRC-LICENSE-TEMPLATE]: ../reference/sources.md#s-src-license-template
