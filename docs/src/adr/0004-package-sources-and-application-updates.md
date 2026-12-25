# ADR-0004: Package sources and application update strategy

| Field | Value |
|---|---|
| Decision ID | ADR-0004 |
| Title | Package sources and application update strategy |
| Status | Accepted |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Verified |
| Decision gate | G0 |
| Decision date | 2026-12-08 |
| Conditions | None. VT-007 verifies the decided approach after the decision (section 8). |
| Result of VT-007 | 2026-12-24, on OpenBSD 8.0 in guests of the test rig, first part (record of VT-007). Section 8, item 2: established. `pkg_add -u -s -I -x` lists the candidates and `pkg_add -u -I -x` installs them, both without interaction and run as a daemon runs them. The exit status does not carry the result: the dry run ends with 1 when updates are available, and the installation ends with 0 when the source lacks one of the updated packages. The outputs and statuses under six failures are in section 2.1 of the record. One form of a missing package is not determined. |

## 1. Context

A desktop system consists mostly of software that the project does not write: the desktop environment, the browser, the email client, the office suite, and their libraries. This decision determines where that software comes from and who is responsible for its security updates. It sets the size of the project's build and signing work, and it sets the latency with which a vulnerability in a browser is corrected on an installed system.

The following facts bear on the choice.

1. OpenBSD 8.0 provides 13,060 packages for amd64 and 12,907 for arm64 ([S-OB-80], [S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64]).
2. The OpenBSD FAQ states: "Security fixes for third party software installed via packages are normally only backported to the most recent release." It names two ways to obtain them. The first is "Use binary packages (available on amd64 and i386)", and the second is the -stable ports tree ([S-OB-FAQ-SYSMGMT]).
3. The mirror carries updated stable packages for amd64 and i386 only. The directory for arm64 does not exist. The updated packages for 7.9 were last changed on 2026-10-21, the day after the 8.0 release ([S-MIR-STABLE-80], [S-MIR-STABLE-79]).
4. On 2026-12-04, 45 days after the release, the updated stable packages for 8.0 on amd64 numbered 386 without debug packages. Firefox had moved from 157.0p0 to 161.0.1, Firefox ESR from 153.4.0 to 153.8.0, Chromium from 154.0.8037.92 to 156.0.8078.73, and Thunderbird from 153.4.0 to 153.8.0. LibreOffice had no updated package ([S-MIR-80-PKG-AMD64], [S-MIR-STABLE-80]).
5. The FAQ states about the ports tree: "The ports tree is tied to OpenBSD's flavors. Do not check out a -current ports tree and expect it to work on a release or -stable system." It continues: "If you follow -current, you need both a -current base system and a -current ports tree. Because no intrusive changes are made in -stable, it is possible to use a -stable ports tree on an OpenBSD release and vice versa." And: "In contrast to the base system, the -stable ports tree only gets security backports for the latest release." ([S-OB-FAQ-PORTS])
6. The FAQ states: "The ports collection does not go through the same thorough security audit that is performed on the OpenBSD base system." ([S-OB-FAQ-PKG])
7. `pkg_add(1)` searches the updated stable packages before the release packages without configuration. It accepts a package signed by any package key in `/etc/signify`, for any repository and any name ([S-MAN-PKG-ADD], [S-SRC-PKG-PATH]). A package repository of the project that contains applications therefore places those applications under the authority of the project's key ([KOS-SEC-06](../security/supply-chain.md), section 3.3).
8. The project's initial drafts proposed an overlay repository: the browser, the office suite, the email client, and the project's own tools were to be built on project servers from the head of the ports tree against the stable base system, signed with a project key, and installed by the updater together with the official updates.
9. The project has a small team (RC-1 in [KOS-FND-04](../foundation/principles.md)).

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-APP-002 | Every default application is installed from an official package of the baseline release, without modification. |
| FR-SWM-004, NFR-SEC-004 | Every package is verified against a trust anchor before installation. |
| FR-SWM-005 | The software tool uses the OpenBSD package repository of the baseline release and the kulea package repository, and no other source. |
| FR-UPD-001, FR-UPD-004 | Updated official packages are one of the update categories, installed after verification. |
| NFR-CMP-004 | Official packages are installed as published and are not shadowed by packages of the project. |
| NFR-SEC-014 | Vulnerabilities are handled through published advisories. |
| PC-4, PC-5 | Package fixes exist for the most recent release only and as binary packages for amd64 and i386. Ports of the development branch are not supported on a release. |
| HW requirements, ADR-0003 | The availability of updated packages decides which architectures are eligible for Tier 1 and Tier 2. |
| DP-1, DP-2, DP-13, RC-1 | Build on the upstream system as released, reuse before authoring, keep a pace that a small team sustains. |

## 3. Alternatives considered

**A. Official release packages and updated stable packages.** Third-party software is installed from the package repository of OpenBSD for the baseline release. Security updates are the updated stable packages that OpenBSD publishes. The project builds no third-party package. A written policy states what the project does when a fix for a security-critical application is late or missing.

**B. Package overlay built from the development ports tree.** The project builds selected applications from the head of the ports tree for the release, signs them with its own key, and serves them from its repository in place of the official packages. This is the proposal of the initial drafts.

**C. Own builds of the -stable ports tree.** The project builds packages from the -stable ports tree of the baseline release on its own hosts and signs them with its own key, for all packages or for a selection, in place of or ahead of the updated stable packages of OpenBSD.

**D. Third-party application formats or repositories.** Applications are obtained from sources other than OpenBSD packages: bundles published by application vendors, or a package collection that is not the one of OpenBSD, installed by an additional tool.

## 4. Technical and security evaluation

| Criterion | A | B | C | D |
|---|---|---|---|---|
| Agreement with what OpenBSD documents as supported | Yes. It is the first of the two documented ways (fact 2). | No. The FAQ warns against a development ports tree on a release (fact 5). | Yes. It is the second documented way. | Outside the documentation of OpenBSD. |
| Publisher of application binaries | OpenBSD | The project | The project | Further publishers |
| Trust anchors used for applications | Keys of OpenBSD | The project's package key | The project's package key | Additional anchors, or none |
| Build work of the project | None for third-party software | Builds of the largest applications and of every dependency that the development tree has changed, for every update | Builds of the selected ports and their dependencies, for every update | None, or packaging work per format |
| Signing sessions (KOS-SEC-06, section 4) | For kulea packages only | For every application update | For every application update | Not applicable |
| Security monitoring that the project must perform | Monitoring of latency for a defined set (section 6) | Full responsibility for every package in the overlay | Full responsibility for every package it builds | Depends on each publisher |
| Latency of a browser fix | That of OpenBSD's updated packages | Under the project's control, limited by its build and test capacity | Close to OpenBSD's, since the source is the same branch | That of each publisher |
| Coverage of arm64 | None between releases | Possible at the same cost again | Possible at the same cost again | Depends on each publisher |
| Effect on NFR-CMP-004 and FR-APP-002 | Met | Not met: official packages are replaced | Not met where a build replaces an official package | Not met for applications from other sources |

**Alternative B.** The FAQ states that a development ports tree needs a development base system (fact 5). A port at the head of the tree is maintained against the libraries of that base system and against the other ports at that head. An overlay that is built on a release has no documented basis, and each application in it draws in the versions of its dependencies at that head, so that the overlay grows from the selected applications toward their dependency closure. Each overlay package replaces an official package of the same name, which is the shadowing that NFR-CMP-004 excludes. Every application in the overlay is signed with the project's package key, so that a browser build made on project hosts carries the authority described in fact 7. The project becomes responsible for following the security releases of everything in the overlay. OpenBSD documents this arrangement as one that is not expected to work (fact 5).

**Alternative C.** The -stable ports tree is the source from which OpenBSD builds its updated packages. Own builds of it produce the same software, earlier or later than OpenBSD depending on the project's capacity. The gain is limited to timing and to arm64. The cost is that of alternative B for building and signing, and the official packages are replaced by packages under the project's key.

**Alternative D.** Each additional source is a further publisher whose software is installed either without verification against the trust anchors of the system or with additional trust anchors, and it needs an installation mechanism beside `pkg_add(1)`. This contradicts FR-SWM-005, the architecture rule against a package manager of the project (AR-10 in [KOS-ARC-01](../architecture/system.md)), and DP-3. The initial drafts did not propose it. It is recorded because users of other systems expect it.

**Alternative A.** The observed state of the updated packages (fact 4) shows that OpenBSD updated the browsers and the email client several times within 45 days of the release. The latency of these updates relative to the security releases of the applications has not been measured. VT-020 records the versions over one release cycle. Alternative A leaves two gaps that the other alternatives could narrow at their cost: a fix that OpenBSD publishes late or not at all, and the absence of updated packages for arm64 and for the previous release. The policy of section 6 states the response to the first gap. The second gap is answered by the tier limit for arm64 (ADR-0003) and by the release alignment objective (ADR-0002).

**Cost of the policy.** The policy of section 6 costs the following. The project follows the security releases of the monitored applications for each maintained series and compares them with the mirror. It writes advisories and reports to OpenBSD. During the latency of an update, users are exposed, and the project can offer a mitigation and not a correction. An exception, in which the project builds a correction itself, needs a build host that can build the application, a rehearsed procedure including the return to the official package, and a signing session. It also places a package under an official name and the project's key on installed systems, which the signer check of [KOS-ARC-06](../architecture/packages-updates.md), section 3.2, reports and which ADR-0005 excludes. An exception is therefore a separate decision of the project owner each time.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | Alternative A installs the packages that OpenBSD publishes and replaces none. Alternatives B and C replace them. |
| DP-2 Reuse before authoring | The update mechanism, the builds, and the security backports of OpenBSD are reused. |
| DP-3 Fewer parts | No build farm for third-party software, no overlay, no second installation mechanism. |
| DP-6 Least privilege | The project's package key covers the project's packages only. It does not come to cover browser-sized binaries built by the project. |
| DP-10 Evidence before claims | The project states the latency that it measures and does not claim faster correction than OpenBSD provides. |
| DP-13 Sustainable pace with upstream | The recurring work is monitoring and communication. It does not grow with the number of applications that users install. |

## 5. Maintenance implications

Alternative A requires, for each maintained series: the monitoring of the defined package set ([KOS-OPS-05](../operations/maintenance-support.md), section 4), the tracking job that records changes of the updated packages ([KOS-OPS-02](../operations/ci.md), section 5), advisories, and reports to OpenBSD. Corrections to ports are contributed to OpenBSD ([KOS-ARC-03](../architecture/languages-toolchain.md), section 5), which is work with an uncertain schedule that the project does not control.

Alternatives B and C require build hosts sized for the largest applications, a build for every security release of every covered application, the two-person signing session for each, and continuous security monitoring of everything covered. For alternative B this work is repeated at every baseline release, because the overlay has to be rebuilt against the new release.

## 6. Selected approach

**Decision:** Third-party software comes only from OpenBSD's release packages and its updated stable packages. The project does not build a package overlay from the development ports tree. A written policy governs security-critical application updates.

The approach is alternative A. Its rules are:

1. Third-party software on an installed system comes from the package repository of OpenBSD for the baseline release: the release packages and the updated stable packages. The repository is selected through `/etc/installurl`.
2. The project builds, rebuilds, patches, and publishes no third-party package. The kulea package repository contains packages of the project only (ADR-0005).
3. Software that the product needs and that OpenBSD does not package is contributed to the OpenBSD ports tree, or the product is designed without it. It is not added to the kulea package repository.
4. The policy for security-critical application updates is the one specified in KOS-ARC-06, section 8:
   1. Security updates of applications are the updated stable packages of OpenBSD, installed by the routine update.
   2. For a defined set of packages per series, the project records the latency between the security release of the software and the availability of the updated package.
   3. When a fix for a default application is not available within the threshold of KOS-OPS-05, section 4, the project reports the missing update to OpenBSD and publishes an advisory with a mitigation.
   4. The project builds an update of an official package itself only as an exception that the project owner approves for one vulnerability and one package, and only with a procedure that has been specified and rehearsed beforehand.
   5. When OpenBSD publishes the following release, application updates for the installed release end. The response is the release upgrade within the release alignment objective and the end-of-maintenance notice.

## 7. Consequences

1. The correction of a vulnerability in a packaged application reaches users when OpenBSD has published the updated package and the user installs it. The project cannot shorten the first part.
2. arm64 receives no application updates between OpenBSD releases. arm64 is therefore not eligible for Tier 1 or Tier 2 while this holds (ADR-0003), and the documentation for Tier 3 states the limit.
3. An installed release stops receiving application updates when the next OpenBSD release is published. The release alignment objective of 7 days for the upgrade path (ADR-0002) is the direct consequence, and a delay of the upgrade path is a period without application updates.
4. Applications that have no updated stable package keep their release version for the life of the series. On 2026-12-04 this was the case for LibreOffice.
5. Users receive the application versions that OpenBSD packages, and not newer feature releases.
6. The project operates no build infrastructure for third-party software, and its package key signs no third-party binary.
7. The proposal of the initial drafts for an overlay is not followed. The parts of the drafts that depend on it, the overlay key and the overlay build servers, have no place in the architecture.
8. The default application set (ADR-0030) is chosen among official packages, with the presence of updated stable packages as a selection criterion.

## 8. Verification requirements

1. The package conformance test MUST show for every release that each installed package whose name does not begin with `kulea-` carries the signature of the OpenBSD package key of the baseline release, and that the kulea package repository contains no other names (NFR-CMP-004).
2. VT-007 MUST establish, before the Update Manager is implemented, how `pkg_add(1)` is run to list and to install updated packages without interaction, including its output and exit status under each failure.
3. VT-020 MUST record, over one release cycle, the versions of each candidate default application in the release packages and in the updated stable packages, with the dates of change on the mirror.
4. The monitored package set and the latency threshold of KOS-OPS-05, section 4, MUST be approved by the project owner before the first general release.
5. The latency record of each maintained series MUST be published with its maintenance reports.
6. An exception under rule 4.4 MUST NOT be used before its procedure has been rehearsed on a test system, including the return to the official package.
7. The baseline tracking job SHOULD report within one day when an updated stable package of the monitored set appears on the mirror.

## 9. Supporting references

- [S-OB-FAQ-SYSMGMT], [S-OB-FAQ-PORTS], [S-OB-FAQ-PKG], [S-OB-80], [S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64], [S-MIR-STABLE-80], [S-MIR-STABLE-79], [S-MAN-PKG-ADD], [S-SRC-PKG-PATH]
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry)
- [KOS-ARC-06](../architecture/packages-updates.md), sections 2, 6, and 8
- [KOS-SEC-06](../security/supply-chain.md), section 3
- [KOS-OPS-05](../operations/maintenance-support.md), sections 4 and 5
- ADR-0001 (distribution model), ADR-0002 (release alignment), ADR-0003 (architectures and tiers), ADR-0005 (repository scope), ADR-0030 (default application set)

<!-- source-links -->
[S-MAN-PKG-ADD]: ../reference/sources.md#s-man-pkg-add
[S-MIR-80-PKG-AARCH64]: ../reference/sources.md#s-mir-80-pkg-aarch64
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-STABLE-79]: ../reference/sources.md#s-mir-stable-79
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-FAQ-PKG]: ../reference/sources.md#s-ob-faq-pkg
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-OB-FAQ-SYSMGMT]: ../reference/sources.md#s-ob-faq-sysmgmt
[S-SRC-PKG-PATH]: ../reference/sources.md#s-src-pkg-path
