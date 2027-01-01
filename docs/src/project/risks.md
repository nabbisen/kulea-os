# Risk Register and Dependency Analysis

| Field | Value |
|---|---|
| Document ID | KOS-PMG-03 |
| Version | 1.0.5 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2027-01-01 |

## 1. Purpose

This document lists the risks to the kulea OS project and its releases (section 3), the external dependencies of the product and of the project (section 4), and the planning assumptions (section 5). Threats to an installed system are analyzed in [KOS-SEC-01](../security/threat-model.md). This register covers them only where they originate in the project's own infrastructure or affect a release.

Acceptance of a significant risk is reserved to the project owner (KOS-FND-01, section 6).

## 2. Method

### 2.1 Risk records

A risk is recorded as an event and its consequence. Each record states a likelihood, an impact, a response, and the role that owns the response.

Likelihood and impact are assessments by the architecture role at the date of this document. They are judgments, not measurements. They are reviewed when the evidence named in the record becomes available.

| Likelihood | Meaning |
|---|---|
| Low | An occurrence before the second release series is not expected. |
| Medium | An occurrence before the second release series is plausible. |
| High | An occurrence is expected, or the condition already exists. |

| Impact | Meaning |
|---|---|
| Low | Absorbed within a phase without a change of scope. |
| Medium | A requirement of priority P1 is delayed or is delivered with a stated limitation. |
| High | A release is delayed, or an objective of KOS-FND-02 is missed for a release. |
| Critical | Users are exposed to loss of data or to compromise of installed systems, or the project cannot continue in its planned form. |

| Response | Meaning |
|---|---|
| Avoid | The design removes the condition under which the risk occurs. |
| Reduce | Measures lower the likelihood or the impact. A residual risk remains and is stated. |
| Accept | The risk is carried knowingly. Acceptance of a risk with impact High or Critical is recorded as a decision of the project owner. |

### 2.2 Review

The register is reviewed at every decision gate (KOS-PMG-02, section 5.2), at every baseline adoption, and at every release readiness review. A risk is closed only with a recorded reason. Identifiers are not reused.

## 3. Risk register

### 3.1 Upstream and platform

| ID | Risk | Likelihood | Impact | Response | Owner |
|---|---|---|---|---|---|
| RSK-01 | An OpenBSD release changes an interface that kulea OS components use and that OpenBSD does not document as stable, such as the questions of the installation script or the output of an update tool. A component fails on the new baseline and the adoption is delayed. | High | High | Reduce. The interfaces are listed in the upstream interface inventory, each with a conformance test ([KOS-ARC-02](../architecture/openbsd-integration.md), section 7). The tests run against development snapshots before each OpenBSD release ([KOS-OPS-02](../operations/ci.md), section 5). Components read state through documented files where a documented file exists. The standard installer path remains available when the graphical Installer is affected (FR-INS-020). Residual: a change made shortly before a release leaves little time. | Architecture |
| RSK-02 | The release alignment objective is missed for an OpenBSD release. Systems on the previous series receive no application security updates until they upgrade (PC-4). | Medium | High | Reduce. The upgrade path has the shorter objective and takes precedence over installation media ([KOS-OPS-01](../operations/build-release.md), section 3). Adoption is rehearsed during development (KOS-PMG-01, section 2). The component inventory is bounded (RC-1). When the objective is missed, an advisory states the condition and the expected date ([KOS-OPS-05](../operations/maintenance-support.md)). | Project owner |
| RSK-03 | A security fix for a default application is published by its developers and is not available as an updated stable package for the baseline release within the period that the update policy sets. | Medium | High | Reduce. The policy for security-critical application updates defines monitoring, advisories with mitigations, and the exception procedure ([KOS-ARC-06](../architecture/packages-updates.md), section 8). The default application set is small (ADR-0030). Residual: the project does not control the time at which OpenBSD publishes a package update. | Architecture |
| RSK-04 | Software on which the default desktop profile depends is removed from the OpenBSD ports tree, or its developers end support for X11. | Low | High | Reduce. The state of each candidate desktop is recorded in [KOS-ARC-04](../architecture/desktop.md), section 2, and is reviewed at every baseline adoption. The distribution layer does not depend on the desktop profile beyond the profile interface contract (AR-7), so that a profile is replaceable. ADR-0010 keeps a Wayland profile under evaluation. | Architecture |
| RSK-05 | OpenBSD does not provide updated stable packages for an architecture or ends them for the baseline release earlier than planned. | Low | High | Accept for arm64, which is limited to Tier 3 for this reason (ADR-0003). Reduce for amd64 by monitoring the package mirrors (KOS-OPS-02, section 5). | Project owner |
| RSK-06 | Wireless networks that users need require a function that the baseline release does not provide, as listed in KOS-REQ-03, section 5. | High | Medium | Accept. The limits are published with every release (HW-013) and are shown by the network panel for a network that cannot be joined (FR-NET-007). The limits are re-verified at every baseline adoption. | Project owner |
| RSK-07 | Facts taken from the development source tree differ in the baseline release, and a design statement rests on a property that the release does not have. | Low | Medium | Reduce. VT-039 checked each such fact against the release, and the documents were corrected with version 0.3.0, and with version 0.6.0 for the addition to the task (KOS-REF-02). The check is repeated at each baseline adoption. | Architecture |

### 3.2 Technical feasibility

| ID | Risk | Likelihood | Impact | Response | Owner |
|---|---|---|---|---|---|
| RSK-10 | The unmodified installation script does not operate from a live environment as ADR-0012 proposes. | Medium | Medium | Reduce. VT-001 showed that the unmodified script does not complete in a changed root, and that it completes with one program of its file tree replaced (record of VT-001). Whether the design takes that over is matter 15 of KOS-PMG-02, section 7. VT-002 examines the installation environment before any Installer development. The standard installer path is specified as the alternative and is validated by VT-003. Consequence of the alternative: installation is not graphical in the first general release. | Architecture |
| RSK-11 | The Privileged Helper cannot authenticate an administrator or identify the local session user in the specified way. | Medium | High | Reduce. VT-012 showed a prototype that authenticates an administrator through BSD Authentication and identifies the local session user as specified, for the password style, and with the limit after an abnormal end of the display manager that the header of ADR-0008 records. The decision is taken at gate G1. ADR-0008 records the alternatives. | Architecture |
| RSK-12 | A GTK 4 program does not operate under the `unveil(2)` restriction that NFR-SEC-006 requires, or is not read by the screen reader. | Medium | Medium | Reduce. VT-017 showed a prototype that operates under `unveil(2)` and `pledge(2)` and is read by the screen reader, with the exceptions that the header of ADR-0007 records. The decision is taken at gate G1. ADR-0007 records the alternative toolkits. A change of NFR-SEC-006 requires a decision of the project owner. | Architecture |
| RSK-13 | The session is not locked on one of the suspend paths without additional session software (NFR-SEC-009). | Medium | Medium | Reduce. VT-013 tested the paths that the test rig can present, in both configurations: the session is locked on the paths that the design offers, and not before the suspend when the power button is configured for suspend, a path that the design does not offer (header of ADR-0009). The lid and the critical battery level stay for hardware qualification. The alternative adds packaged session software and its entries in the threat model. | Architecture |
| RSK-14 | The screen reader does not produce speech on the baseline release, or the sign-in screen cannot be operated with it. | Medium | Medium | Reduce. VT-018 decides. AX-006 is a SHOULD requirement. A release that does not meet it states so in the accessibility conformance statement (AX-016). The limit at the sign-in screen is a stated limitation (KOS-REQ-04, section 6). | Architecture |
| RSK-15 | The packaged input method software does not meet LN-005 for the additional language. | Medium | Medium | Reduce. VT-019 evaluates the candidates. LN-009 keeps a language out of a release until it is complete. | Architecture |
| RSK-16 | A routine update is interrupted while packages are being replaced, and the package set is left inconsistent. | Medium | Medium | Reduce. The update workflow is to have a defined outcome for interruption at each step and a documented repair procedure (NFR-REL-001, KOS-ARC-06, section 10). VT-007 showed that after a loss of power while packages are replaced, neither a new run nor the repair of the design restores the packages; what the product then does is not decided (KOS-ARC-06, section 10.5). VT-006 examines the interruption of installation and of the release upgrade. Residual: package updates are not transactional. | Development |
| RSK-17 | A release upgrade fails on a user's computer and the system does not start. | Low | Critical | Reduce. The upgrade checks its preconditions before it starts, advises a backup, and is rehearsed on every reference machine for every release (VT-008, SC-5). Recovery from installation media is specified (FR-BKP-008). | Architecture |
| RSK-18 | Verification tools that the assurance strategy uses do not run on OpenBSD, and evidence obtained in the Linux lane is taken to cover code that it does not cover. | High | Medium | Reduce. The condition exists and is designed for: the lanes and what each may claim are fixed in ADR-0019, the claim vocabulary in [KOS-SEC-04](../security/formal-methods.md), section 3. Code specific to OpenBSD is confined to the platform library and is verified by inspection and by tests on OpenBSD. | Architecture |
| RSK-19 | A dependency that is compiled into kulea OS components requires a newer Rust compiler than the baseline release provides, so that a corrected version of the dependency cannot be adopted. | Medium | Medium | Reduce. The dependency policy limits the number of dependencies and fixes the minimum supported compiler version to that of the baseline ([KOS-ARC-03](../architecture/languages-toolchain.md), section 7). Dependencies are vendored and reviewed ([KOS-SEC-06](../security/supply-chain.md), section 6). | Development |
| RSK-20 | The default configuration with the reference workload exceeds the resource bounds of NFR-PRF-001. | Medium | Medium | Reduce. VT-004 measures before the bounds are published. The default application set and session services are adjusted, or the project owner changes the bound. | Architecture |
| RSK-21 | The packaged software for removable media or for backup does not meet the requirements of FR-FIL or FR-BKP. | Medium | Medium | Reduce. VT-021 and VT-040 decide. ADR-0031 and ADR-0029 record the alternatives. | Architecture |
| RSK-22 | The packaged automounter attaches storage only for a session that is registered with ConsoleKit and unmounts through polkit, and the power variant of the default desktop profile that is chosen at gate G1 does not use these services. The two decisions then exclude each other. | Medium | Medium | Reduce. The variant and ADR-0031 are decided together, on the results of VT-013 and VT-021 (KOS-PMG-02, section 5.4). ADR-0031 records mounting through the Privileged Helper as the alternative. | Architecture |
| RSK-23 | The language packs of the default browser and of the default email client are not published as updated stable packages together with the applications, so that the interface language of an application changes or its language pack no longer loads after a routine update. On 2026-12-08 the updated stable packages for OpenBSD 8.0 contained the updated applications and no language pack (ADR-0030). | Medium | Medium | Reduce. VT-020 records the interface language after each update of a release cycle. LN-009 keeps a language out of a release until its requirements are met, and the release notes state a limitation that remains. | Architecture |

### 3.3 Security of project infrastructure

| ID | Risk | Likelihood | Impact | Response | Owner |
|---|---|---|---|---|---|
| RSK-30 | A signing key of the project is disclosed or misused. Packages or images signed with it are accepted by installed systems. | Low | Critical | Reduce. Keys are generated and used offline under a two-person procedure and are replaced for every release series ([KOS-SEC-06](../security/supply-chain.md), sections 3 and 4). Residual: `signify(1)` has no revocation mechanism, so the response to a compromise is a new release and an advisory (KOS-SEC-06, section 9). | Project owner |
| RSK-31 | A build host is compromised and a kulea package or an installation image contains code that is not in the reviewed sources. | Low | Critical | Reduce. Builds run on isolated hosts without network access from reviewed, vendored sources (ADR-0019, KOS-SEC-06, section 7). Reproducible package builds, which allow an independent check, are a requirement of priority P2 (NFR-MNT-008). | Architecture |
| RSK-32 | A defect in the Privileged Helper allows a session user to perform an operation outside the operation catalog. | Medium | Critical | Reduce. The helper has a fixed catalog, separates request parsing from execution, restricts both processes, and carries the highest assurance targets of the inventory ([KOS-SEC-03](../security/privilege-trust.md), KOS-ARC-01, section 6). A security review precedes the first release candidate (BL-075). | Architecture |
| RSK-33 | Published material states a security property, a verification result, or hardware support that the evidence does not carry. | Medium | High | Reduce. The editorial policy and the claim vocabulary apply to all published material ([KOS-REF-03](../reference/conventions.md), section 8). The release readiness review checks each published claim against its evidence ([KOS-PMG-05](release-readiness.md)). | Architecture |
| RSK-34 | A release candidate that was signed and then withdrawn stays verifiable with the keys of its series, because `signify(1)` has no revocation. A person on the network path offers its packages to a system that holds an older version, and the system accepts them. | Low | High | Reduce. The four controls of [KOS-OPS-01](../operations/build-release.md), section 7.4. Residual: the controls do not prevent the described event. The alternative is a separate key for candidates and a second signing on approval, which changes the rule that an approved candidate is published unchanged (KOS-PMG-05). The choice is a decision of the project owner with ADR-0020. | Project owner |

### 3.4 Sustainability

| ID | Risk | Likelihood | Impact | Response | Owner |
|---|---|---|---|---|---|
| RSK-40 | The team cannot sustain two baseline adoptions per year together with qualification, maintenance, and development. | High | High | Reduce. Scope is limited to one architecture for Tier 1 and Tier 2, one desktop profile, and one additional language in the first general release. Work that scales with the number of machines or packages is automated or declined (RC-1). The project owner controls every addition to scope. | Project owner |
| RSK-41 | Fewer than two people are available as key custodians, so that the two-person procedure of NFR-SEC-013 cannot be performed. The procedure is needed for every release and, for the renewal of the release descriptor, at least every 60 days while a series is current ([KOS-OPS-05](../operations/maintenance-support.md), section 2.5). | Medium | High | Reduce. The project owner appoints the custodians before gate G2. A general release is not signed outside the procedure. The renewal interval is confirmed after VT-025 has measured the time that a signing session takes. | Project owner |
| RSK-42 | Knowledge of a component rests with one person. | High | Medium | Reduce. Each component is implemented against a written specification, and specification and implementation change together (NFR-MNT-006). | Architecture |
| RSK-43 | Reference machines, build hosts, and hosting for the repository and the images are not funded or not available when needed. | Medium | High | Reduce. The needs are stated in [KOS-OPS-03](../operations/hardware-qualification.md) and [KOS-OPS-02](../operations/ci.md). No budget is decided. On 2026-12-30 the project owner decided that no computer is bought for Phase 1; the rows of its tasks that need a physical computer stay open at gate G1 (`ROADMAP.md`, section 4). The budget for build hosts and hosting is decided before the first development preview, which needs them. Without three reference machines no model is listed in Tier 1 (KOS-REQ-03, section 6); what follows from that is matter 13 of KOS-PMG-02, section 7. | Project owner |
| RSK-44 | Requests extend the scope with further desktops, architectures, a live system, or rebuilt applications. | High | Medium | Avoid. The non-goals are recorded (KOS-FND-02, section 4). A change requires a change of that document and an ADR. | Project owner |
| RSK-45 | Specification and implementation diverge during development. | Medium | Medium | Reduce. Changes to behavior are accepted only together with the change to the specification (NFR-MNT-006). Requirements trace to tests (NFR-MNT-007). | Development |

### 3.5 Legal

| ID | Risk | Likelihood | Impact | Response | Owner |
|---|---|---|---|---|---|
| RSK-50 | The license of a firmware file that a Tier 1 device needs does not permit the project to redistribute it on installation media. | Medium | Medium | Reduce. VT-036 reviews each file. Firmware that the project may not redistribute is obtained by the installed system with `fw_update(8)` (PC-9). The consequence for computers whose only network device needs such firmware is stated in the qualified hardware list. | Project owner |
| RSK-51 | The project name conflicts with an existing mark, or the use of the OpenBSD name or artwork in kulea OS material is not permitted. | Low | High | Reduce. VT-038 assesses both before any public release. The project uses no artwork of another project without recorded permission (NFR-LIC-006). | Project owner |
| RSK-52 | The obligations that the licenses of redistributed packages impose on the distributor of installation media are not met. | Medium | High | Reduce. The inventory, the notices, and the source-availability procedure are requirements for every release (NFR-LIC-002, NFR-LIC-004, NFR-LIC-005). VT-037 establishes the procedure. | Architecture |
| RSK-53 | A defect of the toolkit or of a packaged library exposes data of a user, and is not corrected in the baseline release that a general release uses. The first case: with GTK 4.22.5 a hidden password in a field is exposed to programs of the session (record of VT-017). | Medium | Medium | Reduce. The defect is reported to the maintainers (KOS-OPS-05, section 5.6). The row of the validation record is repeated at each adoption of a baseline release. What a component does until the correction is decided at gate G1. | Architecture |

## 4. External dependencies

Each entry states what the project relies on, who provides it, how the dependency is watched, and what the project does when it fails. "Not substitutable" means that the product as specified does not exist without the dependency.

### 4.1 OpenBSD

| ID | Dependency | Used for | Substitutable | Monitoring | When it fails |
|---|---|---|---|---|---|
| DEP-01 | OpenBSD releases: file sets, installer, boot loaders, system tools. | The base system of every kulea OS release (ADR-0001). | No | Development snapshots before each release (KOS-OPS-02, section 5). Release notes and the upgrade guide. | The release series waits for the OpenBSD release. There is no alternative baseline. |
| DEP-02 | Errata and binary patches for the two most recent releases. | Base system security maintenance (PC-1, PC-3). | No | Each erratum is tested when it is published (KOS-OPS-05, section 3). | An erratum that fails on kulea OS is treated as a release-blocking defect of the distribution layer. |
| DEP-03 | Release packages and updated stable packages for amd64. | All third-party software, including the desktop profile and the default applications (ADR-0004). | No | Mirror listings and package changes (KOS-OPS-02, section 5). | The policy of KOS-ARC-06, section 8 applies. |
| DEP-04 | OpenBSD mirrors and the firmware distribution host. | Download of sets, packages, patches, and firmware by installed systems. | In part: the mirror is selectable. | The update check reports a source that cannot be reached ([KOS-ARC-06](../architecture/packages-updates.md), section 10). | The Update Manager reports the failure and changes nothing. |
| DEP-05 | Hardware support of the baseline release. | The qualified hardware list (RC-6). | No | Qualification for every release ([KOS-OPS-03](../operations/hardware-qualification.md)). | The affected model changes tier (KOS-REQ-03, section 3.3). |
| DEP-06 | Xenocara in the base system. | The display path of the default desktop profile (PC-13). | In part: ADR-0010 evaluates a Wayland profile. | Baseline adoption review. | Review of ADR-0009. |

### 4.2 Packaged software

| ID | Dependency | Used for | Substitutable | Monitoring | When it fails |
|---|---|---|---|---|---|
| DEP-10 | Xfce and its session components in the OpenBSD packages. | The default desktop profile (ADR-0009). | Yes, at the cost of a new profile (KOS-ARC-04, section 9). | Upstream releases and the ports tree at each adoption. | Review of ADR-0009 with the candidates of KOS-ARC-04, section 2. |
| DEP-11 | GTK 4, its Rust bindings, and the other dependencies compiled into kulea OS components. | Every graphical component of the inventory (ADR-0007). | With a rewrite of the interface layer. | Dependency review at each update (KOS-SEC-06, section 6). | The pinned, vendored version stays in use until a reviewed update exists. |
| DEP-12 | The Rust toolchain in the OpenBSD ports tree. | Building every program of the inventory (ADR-0006). | No | Toolchain version at each adoption (KOS-ARC-03, section 10). | The adoption waits. The risk is recorded as RSK-19. |
| DEP-13 | The default applications: browser, email client, office suite, viewers. | UC-05 (ADR-0030). | Yes, per function. | Versions and updates over each release cycle (KOS-OPS-05, section 4). | Another candidate of ADR-0030 is selected at the next release. |
| DEP-14 | The accessibility stack: screen reader, accessibility bus, speech dispatcher, speech synthesizer. | AX-006 and the assistive functions of the session. | No packaged alternative is recorded. | VT-018, then the accessibility evaluation of every release. | The limitation is stated in the conformance statement. |
| DEP-15 | Input method framework, engines, and fonts for the additional language. | LN-005, LN-006. | Yes, among the packaged candidates (ADR-0025). | VT-019, then the localization checks of every release. | LN-009 applies. |
| DEP-16 | The backup engine package. | UC-10 (ADR-0029). | Yes, with a change of repository format. | VT-040, then the acceptance tests of every release. | Existing repositories remain restorable with the engine on another system. |
| DEP-17 | The packaged automounter for removable media. | FR-FIL (ADR-0031). | Yes: the helper operation OP-06. | VT-021. | The alternative of ADR-0031. |

### 4.3 Tools and infrastructure

| ID | Dependency | Used for | Substitutable | Monitoring | When it fails |
|---|---|---|---|---|---|
| DEP-20 | TLA+ tools and a Java runtime. | Models at assurance level AL3. | In part, among the model checkers evaluated in KOS-SEC-04, section 7. | VT-028. | Models stay checkable with the recorded tool version. |
| DEP-21 | The bounded model checker and the other verification tools of the Linux lane, with their pinned toolchains. | Assurance level AL4 and fuzzing. | In part. | VT-029, VT-030. | The affected evidence is not produced, and the release readiness record states it. |
| DEP-22 | A hypervisor and UEFI firmware for the virtual reference machine. | Automated graphical and installation tests (PC-14, HW-015). | Yes | VT-032 established the virtual reference machine with QEMU (KOS-OPS-03, section 3.1). | Tests move to another hypervisor or to reference machines. |
| DEP-23 | Reference machines. | Tier 1 qualification (KOS-REQ-03, section 6). | Yes, by selecting another model. | Qualification records. | A model that is no longer obtainable stays listed for the releases on which it was qualified. |
| DEP-24 | Hosting for the kulea package repository, the installation images, the documentation, and the source repositories. | Publication (KOS-OPS-01, section 8). | Yes | The documentation and its repository are hosted by a service that hosts repositories (KOS-OPS-02, section 3.2). No hosting has been selected for the package repository, the installation images, and the source repositories of the product (KOS-PMG-02, section 7, matter 2). | — |
| DEP-25 | The documentation build tool. | This documentation set and the user guide (VT-043). | Yes: the documents are Markdown. | — | — |

### 4.4 People

| ID | Dependency | Used for | Monitoring | When it fails |
|---|---|---|---|---|
| DEP-30 | The project owner. | Every decision reserved by KOS-FND-01, section 6. | — | Decisions wait. No role substitutes for the project owner. |
| DEP-31 | Two key custodians. | Signing of every release (NFR-SEC-013). | Custodian list in the key ceremony record. | No release is signed. Recorded as RSK-41. |
| DEP-32 | Reviewers independent of the author of a change. | Reviews required by KOS-OPS-04, section 4. | Review records. | The change is not merged. |

## 5. Planning assumptions

The roadmap and this register rest on the following assumptions. A change in one of them is a reason to review both documents.

1. OpenBSD continues to publish releases, errata, and updated stable packages in the way described in KOS-FND-04, section 3.
2. The project is carried by a small team whose size the project owner determines (RC-1). No estimate in this documentation set assumes a particular number of people.
3. The project owner provides the reference machines and the infrastructure that Phase 1 requires, or changes the scope of Phase 1.
4. The decisions of gate G0 are made before Phase 1 work starts.

## 6. Risks with the highest exposure

At the date of this document the assessments of section 3 place the following risks highest. They determine the order of the validation tasks in KOS-PMG-04, section 4.2.

1. RSK-40: sustaining the release cadence with a small team.
2. RSK-01: change of upstream interfaces between releases.
3. RSK-30, RSK-31, RSK-32: compromise of a signing key, of a build host, or of the Privileged Helper.
4. RSK-02 and RSK-03: delay of the kulea OS upgrade path, and delay of application security updates.
5. RSK-11 and RSK-10: feasibility of the Privileged Helper and of the installation design.
