# Technical Decision Register

| Field | Value |
|---|---|
| Document ID | KOS-PMG-02 |
| Version | 1.0.4 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2027-01-02 |

## 1. Purpose

This document defines how architectural decisions are made and recorded in the kulea OS project, and lists every Architecture Decision Record (ADR) with its status. The ADRs themselves are in the `adr/` directory. A decision takes effect only when the project owner accepts its ADR (RC-2).

At the date of this document the eight ADRs with gate G0 are Accepted and the other 24 have the status Proposed (section 5.5).

## 2. ADR status values

| Status | Meaning |
|---|---|
| Proposed | The ADR is complete, states a recommendation, and awaits a decision by the project owner. Design documents may describe the recommended approach as the specified design. Implementation that depends on the decision does not start, except prototypes that belong to a validation task. |
| Accepted | The project owner approved the selected approach. The decision is binding on design and implementation. |
| Rejected | The project owner declined the proposal. The ADR is kept as the record of the alternatives and the reasons. |
| Superseded | A later ADR replaces this one. The header of the ADR names the ADR that replaces it. |

An Accepted ADR is not edited, with three exceptions. Its status changes to Superseded. Its header records the result of a condition or of a validation task that the ADR names. An evident error of a reference or of spelling is corrected with the approval of the project owner, and `CHANGELOG.md` names the correction. A change of decision is made by a new ADR.

## 3. Decision process

1. **Proposal.** The architecture role prepares an ADR with the structure of section 4. An ADR states verified facts with their sources, the alternatives that were considered, and one recommendation.
2. **Review.** The ADR is reviewed against the design principles and their review questions ([KOS-FND-04](../foundation/principles.md), section 2) and against the platform constraints. The review result is recorded in the ADR.
3. **Validation.** Where the recommendation depends on behavior that has not been observed on the baseline release, the ADR names the validation tasks (`VT-NNN`, [KOS-PMG-04](backlog.md)) whose results are required. The project owner may accept such an ADR conditionally. The condition is recorded in the ADR and in section 5.
4. **Decision.** The project owner accepts or rejects the ADR, or returns it with questions. The decision, its date, and any condition are recorded in the ADR header and in section 5.
5. **Effect.** After acceptance, the documents that describe the decision are updated where the accepted approach differs from the proposed one, and the affected requirements are reviewed.

A decision request addressed to the project owner states the decision required, its background, the options with their benefits and drawbacks, the risks, the effect on schedule and scope, the recommendation, and the consequence of delaying the decision.

## 4. Structure of an ADR

Every ADR contains the following sections, in this order.

| Section | Content |
|---|---|
| Header | Decision ID and title, status, date, decision owner, evidence class (section 5.1), and, once decided, the decision date and conditions. |
| 1. Context | The problem, the forces, and the verified facts that bear on it, with sources. |
| 2. Requirements involved | The requirements, objectives, principles, and constraints that the decision serves or affects. |
| 3. Alternatives considered | Each alternative, described neutrally, including the alternative of doing nothing where it applies. |
| 4. Technical and security evaluation | Evaluation of each alternative against the requirements, with security consequences and limits. |
| 5. Maintenance implications | Recurring cost of each alternative, in particular the work added to each adoption of a new baseline release. |
| 6. Selected approach | The recommended approach while the ADR is Proposed, and the decided approach once it is Accepted. |
| 7. Consequences | What follows from the selected approach, including the limitations it accepts and the work it creates. |
| 8. Verification requirements | How conformance to the decision is verified, and which validation tasks must be completed. |
| 9. Supporting references | Source register entries and related documents. |

## 5. Register

### 5.1 Evidence classes

Each ADR states the kind of basis on which its recommendation rests.

| Class | Meaning |
|---|---|
| Verified | The facts that determine the recommendation were verified in primary sources. No outstanding validation is expected to change the recommendation. |
| Validation pending | The facts were verified in primary sources, and the recommendation also depends on behavior that had not been observed on the baseline release when the ADR was written. The named validation tasks are required before or as a condition of acceptance. The class of an ADR is reviewed when it is decided or when its condition is met. The header of the ADR records the results of the tasks that are complete. |
| Policy | The choice lies within the discretion of the project owner. Evidence informs the choice and does not determine it. |

### 5.2 Decision gates

The gate is the latest point at which a decision is needed. Phases are defined in [KOS-PMG-01](roadmap.md).

| Gate | Meaning |
|---|---|
| G0 | Needed to approve the documentation baseline and to start Phase 1 (feasibility validation). |
| G1 | Needed at the end of Phase 1, before development of the distribution layer starts. |
| G2 | Needed before development of installation media starts (Phase 3). |
| G3 | Needed before the first release candidate (Phase 4). |

### 5.3 List of decisions

The column Validation names the validation tasks whose results decide the ADR. Section 8 of each ADR names every task that contributes evidence to it. A dash means that the recommendation depends on no validation task.

| ADR | Title | Status | Selected approach in brief | Evidence class | Validation | Gate |
|---|---|---|---|---|---|---|
| [ADR-0001](../adr/0001-distribution-model.md) | Distribution model: integration layer on an unmodified OpenBSD release | Accepted | Install the official OpenBSD file sets unmodified and add kulea OS as packages, default configuration, and installation media. No fork, no rebuilt base system, no private base patches. | Verified | VT-027 | G0 |
| [ADR-0002](../adr/0002-baseline-and-release-alignment.md) | OpenBSD baseline selection and release alignment | Accepted | Use the most recent OpenBSD release as the baseline. Publish one kulea OS release series per OpenBSD release, with an upgrade path within 7 days and installation media within 21 days of the OpenBSD release. Never deliver snapshots. | Policy | VT-008 | G0 |
| [ADR-0003](../adr/0003-architectures-and-hardware-tiers.md) | Target architectures and hardware support tiers | Accepted | amd64 is the only architecture eligible for Tier 1 and Tier 2. arm64 on Apple Silicon and Raspberry Pi 4 is limited to Tier 3 until OpenBSD provides updated packages for arm64 and the listed hardware gaps are closed. | Verified | VT-034, VT-035 | G0 |
| [ADR-0004](../adr/0004-package-sources-and-application-updates.md) | Package sources and application update strategy | Accepted | Third-party software comes only from OpenBSD's release packages and its updated stable packages. The project does not build a package overlay from the development ports tree. A written policy governs security-critical application updates. | Verified | VT-007 | G0 |
| [ADR-0005](../adr/0005-kulea-package-repository-scope.md) | kulea package repository scope | Proposed | The kulea repository contains only packages authored by the project, named `kulea-*` and signed with the project's package key. | Verified | VT-009 | G1 |
| [ADR-0006](../adr/0006-programming-language-policy.md) | Programming language policy | Proposed | Rust on the stable channel of the baseline release for project-authored programs. C for contributions to upstream projects. Shell and make for packaging and build glue within stated limits. No Python in shipped or release-critical tooling. | Verified | VT-031 | G1 |
| [ADR-0007](../adr/0007-gui-toolkit.md) | GUI toolkit for distribution applications | Proposed | GTK 4 through the gtk4-rs bindings. | Validation pending | VT-017 | G1 |
| [ADR-0008](../adr/0008-privilege-elevation-model.md) | Privilege elevation model for graphical administration | Proposed | A single privilege-separated Privileged Helper daemon with a fixed operation catalog, three authorization classes, and authentication through BSD Authentication. | Validation pending | VT-012, VT-013 | G1 |
| [ADR-0009](../adr/0009-default-desktop-profile-xfce.md) | Default desktop profile: Xfce on X11 | Accepted | Xfce 4.20 on X11 from official packages, with default configuration supplied by the project. | Validation pending | VT-015 | G0 |
| [ADR-0010](../adr/0010-alternative-desktop-profile-niri.md) | Alternative desktop profile: niri on Wayland | Proposed | Not part of the first general release. Scheduled afterward as an experimental profile on amd64 hardware with kernel mode setting, subject to stated conditions. | Validation pending | VT-016 | G3 |
| [ADR-0011](../adr/0011-display-manager-and-sessions.md) | Display manager and session selection | Proposed | `xenodm(1)` from the base system, configured through its own configuration option without changing files of the base system. One session type at sign-in in the first general release. | Validation pending | VT-015, VT-019 | G1 |
| [ADR-0012](../adr/0012-installation-architecture.md) | Installation architecture | Proposed | A graphical front end that drives the unmodified OpenBSD installation script with a generated response file, with the standard text installer always available on the media. | Validation pending | VT-001, VT-002, VT-003 | G2 |
| [ADR-0013](../adr/0013-storage-layout-and-disk-encryption.md) | Storage layout and full-disk encryption defaults | Proposed | Separate filesystems following the layout of the baseline release without the source and object filesystems, sized from measurement. Disk encryption with a passphrase is preselected. | Validation pending | VT-004, VT-005 | G2 |
| [ADR-0014](../adr/0014-network-configuration.md) | Network configuration architecture | Proposed | The network daemons and configuration files of the base system, operated through Settings and the Privileged Helper. No additional network management daemon. | Validation pending | VT-023 | G1 |
| [ADR-0015](../adr/0015-default-services-and-firewall.md) | Default service set and host firewall policy | Proposed | Remote login disabled. A default `pf(4)` ruleset that blocks unsolicited inbound traffic. Each service that the project enables or adds is justified by a requirement, and three services of the baseline release are kept as shipped without one. | Validation pending | VT-024, VT-026 | G1 |
| [ADR-0016](../adr/0016-audio-and-capture-defaults.md) | Audio and media capture defaults | Proposed | `sndio(7)` as the audio system. Audio and video recording stay disabled by default and are enabled by an administrator in Settings. | Validation pending | VT-015 | G1 |
| [ADR-0017](../adr/0017-configuration-management.md) | Configuration management model | Proposed | System state lives only in the files that OpenBSD documents. No project configuration database. Project defaults are separate files where the base system supports them and recorded deviations otherwise. | Verified | VT-008, VT-027 | G1 |
| [ADR-0018](../adr/0018-formal-methods-and-assurance-levels.md) | Formal methods and assurance levels | Proposed | Six assurance levels, assigned per component. TLA+ models for the security-critical workflows, bounded verification for selected pure functions, and a fixed vocabulary for verification claims. | Validation pending | VT-028, VT-029, VT-030 | G1 |
| [ADR-0019](../adr/0019-build-ci-and-verification-environments.md) | Build, CI, and verification environments | Proposed | Deliverables are built natively on the baseline release without network access. Verification tools that are unavailable on OpenBSD run in a Linux lane on platform-independent code only. | Validation pending | VT-032 | G1 |
| [ADR-0020](../adr/0020-release-signing-and-trust-anchors.md) | Release signing, key management, and trust anchors | Proposed | `signify(1)` keys per release series, generated and used offline under a two-person procedure, with the next series' public keys shipped in the current series. | Validation pending | VT-025 | G2 |
| [ADR-0021](../adr/0021-packaging-of-kulea-software.md) | Packaging of kulea-authored software | Proposed | OpenBSD packages built with the ports framework from a project ports directory, with vendored dependencies. | Validation pending | VT-009, VT-011 | G1 |
| [ADR-0022](../adr/0022-licensing.md) | Licensing of kulea-authored work and third-party redistribution | Accepted | Apache License 2.0 for project-authored work, the upstream project's license for contributions, and redistribution only of software and firmware whose license permits it. | Policy | VT-036, VT-037, VT-038 | G0 |
| [ADR-0023](../adr/0023-live-environment-and-workspace-portability.md) | Live environment and workspace portability scope | Accepted | Installation media carry a single-purpose installation environment. A persistent live desktop is not part of the first general release. Portability of user data is provided by encrypted backup and restore. | Verified | — | G0 |
| [ADR-0024](../adr/0024-accessibility-baseline.md) | Accessibility baseline | Proposed | WCAG 2.2 Level AA, as applied to software by WCAG2ICT, for project-authored components, the assistive functions of Xfce on X11, and a published conformance statement for every release. | Validation pending | VT-018 | G1 |
| [ADR-0025](../adr/0025-localization-and-input-methods.md) | Localization and input methods | Proposed | English as the reference language and Japanese as the first additional language. Message catalogs for all interface text. A packaged input method framework and engine selected by evaluation. | Validation pending | VT-019 | G1 |
| [ADR-0026](../adr/0026-versioning-and-release-identification.md) | Versioning and release identification | Proposed | Versions of the form `MAJOR.MINOR.PATCH` without a prefix, one MINOR per baseline release, and the baseline release shown with every version. | Policy | — | G1 |
| [ADR-0027](../adr/0027-privacy-and-telemetry.md) | Privacy and telemetry | Accepted | No telemetry and no installation identifier. Every automatic network connection is documented. | Policy | VT-026 | G0 |
| [ADR-0028](../adr/0028-administrative-account-model.md) | Administrative account model | Proposed | The account created at installation is an administrator. Direct root login is disabled. Further accounts are standard accounts unless an administrator changes their role. | Validation pending | VT-012, VT-014 | G1 |
| [ADR-0029](../adr/0029-backup-engine.md) | Backup engine and repository format | Proposed | The packaged restic program, operated by the Backup front end, with encrypted repositories that are restorable without kulea OS. | Validation pending | VT-040 | G1 |
| [ADR-0030](../adr/0030-default-application-set.md) | Default application set | Proposed | One application per listed function, selected by published criteria from the official packages. The extended-support release of Firefox is the proposed default browser. | Validation pending | VT-020 | G2 |
| [ADR-0031](../adr/0031-removable-media-handling.md) | Removable media handling | Proposed | The packaged automounter for `hotplugd(8)`, with restrictive mount options, subject to validation. The alternative is mounting through the Privileged Helper. | Validation pending | VT-021 | G1 |
| [ADR-0032](../adr/0032-update-check-and-installation-defaults.md) | Update check and installation defaults | Proposed | A daily automatic check with notification. Updates are installed when an administrator approves them. Automatic installation is not part of the first general release. | Policy | VT-007 | G1 |

### 5.4 Decisions that depend on each other

| Decision | Depends on | Reason |
|---|---|---|
| ADR-0002, ADR-0004, ADR-0005, ADR-0017 | ADR-0001 | They elaborate the distribution model. |
| ADR-0003 | ADR-0004 | Tier eligibility depends on the availability of updated packages for an architecture. |
| ADR-0007 | ADR-0006, ADR-0024, ADR-0025 | The toolkit is chosen for the selected language and must meet the accessibility and input method requirements. |
| ADR-0008 | ADR-0028 | Authorization classes refer to account roles. |
| ADR-0011, ADR-0016 | ADR-0009 | They configure the default desktop profile. |
| ADR-0010 | ADR-0009, ADR-0011, ADR-0024 | The alternative profile shares the distribution layer and is measured against the accessibility baseline. |
| ADR-0012 | ADR-0001, ADR-0013, ADR-0020 | Installation applies the storage decision and verifies software against the trust anchors. |
| ADR-0014, ADR-0015, ADR-0031, ADR-0032 | ADR-0008 | Their privileged operations are entries of the operation catalog. |
| ADR-0019, ADR-0021 | ADR-0006 | Build and packaging follow the language and toolchain policy. |
| ADR-0029 | ADR-0023 | Backup provides the data portability that the live environment does not. |
| ADR-0030 | ADR-0004, ADR-0009 | Default applications come from the official packages and fit the default desktop profile. |
| ADR-0031 | ADR-0009 | The packaged automounter attaches storage only for a session that is registered with ConsoleKit, and it unmounts through polkit. It is therefore usable only with the session variant of ADR-0009 that uses these services. The two are decided together after VT-013 and VT-021 (RSK-22). |
| ADR-0016 | ADR-0011, ADR-0008 | Access of the session user to video devices is given by the programs that the display manager runs, and turning recording on and off is an operation of the catalog. |
| ADR-0026 | ADR-0002, ADR-0020 | A release series corresponds to one baseline release, and the names of the keys contain the number of that baseline. |
| ADR-0032 | ADR-0027 | The scheduled update check is an automatic connection that the privacy decision documents. |
| ADR-0030 | ADR-0025, ADR-0027 | The default applications provide the additional language, and the rule on data reporting of packaged applications applies to them. |

### 5.5 Decisions of the project owner

The column Selected approach of section 5.3 states the recommendation of an ADR with the status Proposed and the decision of an ADR with the status Accepted.

The column Conditions repeats the conditions as they were set on the date of the decision. Of the validation tasks that it names, VT-027, VT-007, VT-015, and VT-013 are complete, and the header of each ADR records their results.

| ADR | Decision | Date | Conditions |
|---|---|---|---|
| [ADR-0001](../adr/0001-distribution-model.md) | Accepted | 2026-12-08 | None. VT-027 verifies the decided approach after the decision (section 8). |
| [ADR-0002](../adr/0002-baseline-and-release-alignment.md) | Accepted | 2026-12-08 | The objectives of 7 and 21 days apply from the first general release. The project owner confirms or changes the values before it, on the intervals measured during the development previews (section 7, item 7). VT-008 verifies the decided approach after the decision (section 8). |
| [ADR-0003](../adr/0003-architectures-and-hardware-tiers.md) | Accepted | 2026-12-08 | None. VT-034 and VT-035 follow the decision (section 8). |
| [ADR-0004](../adr/0004-package-sources-and-application-updates.md) | Accepted | 2026-12-08 | None. VT-007 verifies the decided approach after the decision (section 8). |
| [ADR-0009](../adr/0009-default-desktop-profile-xfce.md) | Accepted | 2026-12-08 | Accepted on condition of VT-015. A result of VT-013 or VT-015 that contradicts a fact of section 1 reopens this ADR (section 8). The session power design follows section 6, rule 5, on the result of VT-013, which is recorded in this header before gate G1. |
| [ADR-0022](../adr/0022-licensing.md) | Accepted | 2026-12-08 | None. VT-036, VT-037, and VT-038 follow the decision (section 8). |
| [ADR-0023](../adr/0023-live-environment-and-workspace-portability.md) | Accepted | 2026-12-08 | None. |
| [ADR-0027](../adr/0027-privacy-and-telemetry.md) | Accepted | 2026-12-08 | None. VT-026 verifies the decided approach after the decision (section 8). |

## 6. Decisions required before development starts

Development of the distribution layer (Phase 2) starts only when the ADRs with gate G0 and G1 are Accepted. The decision requests, with options and consequences of delay, are prepared for the project owner with the development readiness assessment of the project. The order in which the decisions are best taken is:

1. The distribution model and its direct consequences: ADR-0001, ADR-0002, ADR-0003, ADR-0004, ADR-0022, ADR-0023, ADR-0027.
2. The default desktop profile: ADR-0009.
3. After the Phase 1 validation results: ADR-0005 to ADR-0008, ADR-0011, ADR-0014 to ADR-0019, ADR-0021, ADR-0024 to ADR-0026, ADR-0028, ADR-0029, ADR-0031, ADR-0032.
4. Before work on installation media: ADR-0012, ADR-0013, ADR-0020, ADR-0030.
5. Before the first release candidate: ADR-0010.

## 7. Matters without a decision record

The documents identify the following matters that need a decision and have no ADR at the date of this document. The matters 8 to 12 and 14 to 16 arose from the validation tasks of Phase 1, and matter 13 from the decision of the project owner on the budget (RSK-43). Each is decided by the project owner in the form of section 3, as a new ADR or as a revision of the ADR named.

| No. | Matter | Where it arises | Needed by |
|---|---|---|---|
| 1 | The procedure by which the project builds a corrected version of an official package as an exception: its key, its naming, and the return to the official package. The scope of the kulea package repository excludes such a package (ADR-0005). | ADR-0004, section 6, rule 4.4 | Before the first use, and not later than G3 |
| 2 | The service or program that schedules the pipeline, and the hosting of the source repository. | ADR-0019, KOS-OPS-02, section 2.6, BL-020 | G1 |
| 3 | Whether release candidates are signed with the keys of the series, as specified, or with a separate key for candidates (RSK-34). | KOS-OPS-01, section 7.4, ADR-0020 | G2 |
| 4 | The block of account identifiers 60100 to 60199 for accounts of the project, and its registration in the account registry of the build environment. | ADR-0021, section 6, rule 7 | G1 |
| 5 | Whether an email client stays in the default application set. The one candidate with updated stable packages is built without the sandbox of the application (KOS-SEC-02, section 5.3). | ADR-0030, FR-APP-001 | G2 |
| 6 | The periods and thresholds that the operations documents propose: descriptor review and renewal, retention of an ended series, the threshold for a missing application update, the periods for vulnerability reports, the retention of request logs. | KOS-OPS-01, KOS-OPS-05 | Before the first general release |
| 7 | The contribution terms: inbound license and sign-off. | KOS-OPS-06, section 9, ADR-0022 | Before the first external contribution |
| 8 | What the product does after a loss of power while packages are replaced, in a routine update and in step U6 of a release upgrade, and what it tells the user before these operations. The recovery after an interrupted upgrade is the subject of VT-006. | KOS-ARC-06, sections 5.6 and 10.5 | G1 |
| 9 | How the public keys of the project are put back when they are missing or changed, and what removes a changed key file of a series that has ended. | KOS-SEC-06, section 3.1 | G1 |
| 10 | How a daemon of the project is restarted after an update, and after the package steps of a release upgrade that is completed in a running system. | KOS-ARC-06, sections 4.5 and 5.4 | G1 |
| 11 | Whether the Installer can tell a changed package from a damaged one (FR-INS-013). | KOS-ARC-05, section 3.5 | G2 |
| 12 | What follows for the standard installer path from the space that the automatic layout of the baseline release gives `/usr/local`. | KOS-ARC-05, section 10.3; header of ADR-0012 | G2 |
| 13 | How hardware support is stated and tested while the project holds no physical computer. On 2026-12-30 the project owner decided that no computer is bought for Phase 1, and gave the direction for what follows. Each test that the virtual reference machine can present is run on it. What only a physical computer shows is named and is not counted as passed. Evidence from physical computers comes from records of third parties, reviewed under KOS-OPS-03. No general release is published while no such record exists. A new ADR takes the place of the rules of ADR-0003 on reference machines, and an RFC changes the pass criteria that name a Tier 1 reference machine and the criteria RRC-02, RRC-09, RRC-25, and RRC-30. | ADR-0003; KOS-REQ-03, section 6; KOS-PMG-05, section 4; RSK-43 | G1 |
| 14 | The completion of a release upgrade, as VT-008 left it: the rule by which step U9 passes; who starts the completion script when it failed before it scheduled itself, and who repeats the lines of the first start that an interruption loses; whether the reason of a pending step is recorded, and what the record of an unmerged file keeps; how a file that a base patch replaced is told from one that a user edited; whether packages that only an upgraded system holds are named or removed; where the product reads the reports of the upgrade; what the base conformance test requires of an upgraded system; which account permits the disabling of the root password. | KOS-ARC-06, sections 5.4 and 5.5; KOS-ARC-02, section 5; KOS-ARC-08, section 6.4 | G1 |
| 15 | Whether the graphical installation path is built with one program of the installer file tree replaced, as the prototype of VT-001 did, or with another way of running the script, of which none is known that works, or the outcome of ADR-0012, section 6, rule 12, is taken. The unmodified installation script does not complete in a changed root, and rule 12 names a change of the script, not of a program beside it. With the decision: the text of ADR-0012 (section 1, fact 7; section 6, rules 3 and 8; section 8, item 1), the check that the back end applies to a request for a device node, how the back end discards the memory filesystem while the volume of the installed system stays assembled, and whether it restores the host name and the keyboard encoding of the installation environment. | Header of ADR-0012; KOS-ARC-05, section 3.4, item 10 | G2 |
| 16 | Whether an installed disk starts on a real computer when `installboot(8)` has written no boot entry to the firmware. It writes none at the securelevel of a running system. And at which securelevel the installation environment runs. The second is examined with VT-002. The first needs a physical computer (matter 13). The rationale of FR-INS-007 says that the installation script records a boot entry; the requirement and its acceptance criterion hold in both cases. | KOS-ARC-05, sections 6.1 and 7.4; KOS-ARC-02, UI-09; FR-INS-007 | G2 |
| 17 | The assembly of an installation image, as VT-033 left it. Which letters the two filesystems of the image have in its disklabel: the test image used `a` and `d` and left `b` free. In which signing session the checksum list of the project content is signed: it covers the signed kulea packages, and the image holds it, so that it is signed after the package session and before the image is finished, between two parts of the assembly. The two sessions of KOS-OPS-01, section 7.2, have no place for it. How the work of the first part is kept and guarded until the second. What binds the files of an assembly, and of a finished image, to those of its acquisition: a file that OpenBSD signed verifies under the name of another, a package of another version as well as a signed list of the same base key with its own file sets, and the prototype compared names and took the name of a package from the name of its file. | KOS-ARC-05, section 2.1; KOS-OPS-01, sections 6.3 to 6.6, 7.1, and 7.2; KOS-SEC-06, section 4.5 | G2 |
