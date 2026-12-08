# Release Readiness Criteria

| Field | Value |
|---|---|
| Document ID | KOS-PMG-05 |
| Version | 1.0.0 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-08 |

## 1. Purpose

This document defines the conditions under which a kulea OS release is published: the release readiness criteria (section 4), the review that evaluates them (section 3), the waiver procedure (section 5), and the record that documents the result (section 6). Success criterion SC-1 of the charter is measured against this document.

At the date of this document no release exists and no criterion has been evaluated.

## 2. Release types

| Type | Meaning | Readiness review |
|---|---|---|
| Development preview | A release for evaluation by contributors, without a support commitment (KOS-FND-02, section 6). | None. The conditions of section 2.1 apply. |
| Release candidate | A candidate for a general release, built and signed by the release procedure of [KOS-OPS-01](../operations/build-release.md). | Evaluated against all criteria. An approved candidate is published unchanged as the general release. |
| General release, first of a release series | The first release on a baseline release. It is published in two steps: the upgrade path for installed systems, then the installation media (KOS-OPS-01, section 3). | One review for each step, with the criteria marked for it in section 4. |
| General release, later in a release series | A release that changes only kulea OS components within a release series (ADR-0026). | One review, with the scope of section 4.12. |

### 2.1 Conditions for a development preview

1. The preview is labeled as a development preview in its name, in its installed system information, and in its release notes.
2. The release notes list the functions that are absent and the requirements that are known not to be met.
3. The preview is not signed with a key of a release series ([KOS-SEC-06](../security/supply-chain.md)), and no general release trusts a key that signed a preview.
4. The preview makes no statement of hardware support, security properties, or verification beyond the evidence that exists for it.

## 3. Release readiness review

1. **Timing.** The review takes place for each release candidate, after the release candidate cycle of [KOS-OPS-04](../operations/quality-assurance.md), section 10, has produced the evidence.
2. **Evidence.** Evidence for a criterion is obtained on the artifacts that are to be published and on the baseline release itself. Results obtained on development snapshots of OpenBSD, on earlier candidates, or on development previews prepare a release. They are not evidence for it.
3. **Participants.** The architecture role prepares the release readiness record and gives a release recommendation. The development role provides the verification evidence. The project owner decides.
4. **Outcome.** The project owner approves the release, approves it with waivers (section 5), or returns the candidate. Approval is recorded with its date in the release readiness record.
5. **No partial approval of statements.** A statement in the release notes, the qualified hardware list, the conformance statement, or any other published material that the evidence does not support is corrected or removed before publication. It is not waived.
6. **Artifacts that OpenBSD has not published.** A step of an acceptance item that needs a pending base patch, system database update, package update, or firmware update is recorded as not applicable when OpenBSD has published no such item for the baseline release on the day of the test (KOS-REQ-05, section 2.7). The criterion is evaluated with the remaining steps. The step is executed when the first item is published, within the period that KOS-OPS-05, section 3, sets for the test of a base patch, and its result is added to the release readiness record. A failure found then is handled as a defect of the published release.

## 4. Criteria

Each criterion names the evidence that shows it is met and the requirements or documents from which it derives. The column "Step" states where the criterion applies to the first release of a series: **U** for the publication of the upgrade path, **M** for the publication of the installation media. The first general release of the product has no upgrade path, and both sets of criteria apply to its single publication.

### 4.1 Requirements and acceptance

| ID | Criterion | Evidence | Derived from | Step |
|---|---|---|---|---|
| RRC-01 | Every requirement of priority P1, and every other requirement that the release includes, is verified by the methods that its record names. | Verification results for every item of the traceability matrix ([KOS-REQ-05](../requirements/acceptance.md), section 6). | NFR-MNT-007 | U, M |
| RRC-02 | The acceptance tests pass on the virtual reference machine and on every Tier 1 reference machine. For step U, the tests of the installation group are excluded. | Acceptance test records per machine. | NFR-USA-001, HW-015 | U, M |
| RRC-03 | No defect of a severity class that blocks a release is open. Known defects of lower severity are listed in the release notes. | Defect list at the date of the review (KOS-OPS-04, section 5). | KOS-OPS-04 | U, M |
| RRC-04 | Every requirement of the release that is not met has an approved waiver, and the resulting limitation is stated in the release notes. | Waiver records (section 5). | KOS-REF-03, section 5.3 | U, M |

### 4.2 Compatibility with the baseline release

| ID | Criterion | Evidence | Derived from | Step |
|---|---|---|---|---|
| RRC-05 | The baseline release is the most recent OpenBSD release on the day of approval, or the project owner has recorded the decision described in KOS-PMG-01, section 4.5. | Release readiness record. | ADR-0002, PC-4 | U, M |
| RRC-06 | The baseline conformance suite passes on the baseline release, and the platform constraints and the upstream interface inventory are updated for it. | Suite result. Updated [KOS-FND-04](../foundation/principles.md), section 3, and [KOS-ARC-02](../architecture/openbsd-integration.md), section 7. | NFR-MNT-002 | U, M |
| RRC-07 | The base conformance test reports no difference outside the permitted classes, and the deviation register is current. | Test result. Deviation register (KOS-ARC-02, section 6). | NFR-CMP-001, SC-4 | U, M |
| RRC-08 | Every base patch that OpenBSD has published for the baseline release up to the day of the review installs and reverts on a kulea OS system. | Erratum test records ([KOS-OPS-05](../operations/maintenance-support.md), section 3). | NFR-CMP-002 | U, M |
| RRC-09 | The release upgrade from the last release of the preceding release series completes on the virtual reference machine without and with disk encryption and on every Tier 1 reference machine, and the upgraded systems pass the acceptance tests with the user data of the test intact. | Upgrade rehearsal records. | NFR-CMP-003, SC-5 | U |
| RRC-10 | The package conformance test passes: official packages are installed as published, and the kulea package repository contains only kulea packages. | Test result. | NFR-CMP-004, ADR-0005 | U, M |
| RRC-11 | The files that the release installs, other than official OpenBSD content, map completely to the component inventory. | Inventory check. | NFR-MNT-001 | U, M |

For the first general release of the product, RRC-09 is evaluated on a system that was installed from the preceding OpenBSD release with the distribution layer of a release candidate or development preview, and upgraded to the baseline release.

### 4.3 Security

| ID | Criterion | Evidence | Derived from | Step |
|---|---|---|---|---|
| RRC-12 | The threat model has been reviewed for the release, and every change of a trust boundary, of the operation catalog, or of the default service set is reflected in it. | Review record ([KOS-SEC-01](../security/threat-model.md), section 7). | O-3 | U, M |
| RRC-13 | The socket inventory test and the protection inventory test pass on a newly installed system. | Test results. | NFR-SEC-001, NFR-SEC-010 | U, M |
| RRC-14 | The network connections observed over 24 hours on a newly installed system equal the list in the user guide. | Capture analysis. | NFR-PRV-001, NFR-PRV-002 | U, M |
| RRC-15 | The components that run with root privilege have been reviewed for the changes of this release, and every finding is corrected or accepted by the project owner. | Security review record. | NFR-SEC-005, NFR-SEC-012 | U, M |
| RRC-16 | No vulnerability known to the project in a kulea OS component is uncorrected in the release. Each known vulnerability in the baseline release or in a default application for which no correction is available is described in an advisory with its mitigation. | Vulnerability list. Advisories. | NFR-SEC-014, [KOS-ARC-06](../architecture/packages-updates.md), section 8 | U, M |
| RRC-17 | The list of dependencies compiled into kulea OS components equals the reviewed list, and the advisory check of the dependencies is recorded. | Dependency review record (KOS-SEC-06, section 6). | NFR-MNT-004 | U, M |

### 4.4 Signing and build integrity

| ID | Criterion | Evidence | Derived from | Step |
|---|---|---|---|---|
| RRC-18 | The packages, the release descriptor, and the installation image are signed with the keys of the release series under the two-person procedure. | Key ceremony record (KOS-SEC-06, section 4). | NFR-SEC-013 | U, M |
| RRC-19 | The trust anchors that the release installs contain the public keys of this release series and of the following one. | Inspection of an installed system. | NFR-SEC-013 | U, M |
| RRC-20 | The deliverables were built on the baseline release, on isolated hosts, without network access, from the tagged sources and the recorded vendored dependencies. | Build record (KOS-OPS-01, section 4). | NFR-MNT-003 | U, M |
| RRC-21 | The installation image was assembled from official file sets that were verified against the checksum file signed by OpenBSD, from official packages with valid signatures, and from the kulea packages of this release. | Assembly record (KOS-OPS-01, section 6). | FR-INS-012, FR-INS-013 | M |
| RRC-22 | A person who did not take part in the release has verified the published image by following the published verification instructions, on OpenBSD and on one other operating system. | Verification record. | NFR-SEC-017 | M |

### 4.5 Assurance evidence

| ID | Criterion | Evidence | Derived from | Step |
|---|---|---|---|---|
| RRC-23 | Each component has the evidence that its assurance target requires, produced for the specification and the source revision of the release. | Evidence list per component ([KOS-SEC-04](../security/formal-methods.md), section 9, KOS-ARC-01, section 6). | SC-6, O-8 | U, M |
| RRC-24 | Every statement about security, verification, or hardware support in the material published with the release names the evidence that supports it and uses the claim vocabulary. | Review of the release notes, the user guide, and the project site (KOS-SEC-04, section 3, KOS-REF-03, section 8). | DP-10 | U, M |

### 4.6 Hardware

| ID | Criterion | Evidence | Derived from | Step |
|---|---|---|---|---|
| RRC-25 | A qualification record on this release exists for every model that the qualified hardware list places in Tier 1 or Tier 2, and at least three reference machines are qualified for Tier 1. | Qualification records ([KOS-OPS-03](../operations/hardware-qualification.md)). | HW-016, KOS-REQ-03, section 6 | U, M |
| RRC-26 | The qualified hardware list and the statement of unavailable functions are complete for publication. | The list. | HW-013, HW-016, FR-DOC-004 | U, M |

### 4.7 Accessibility and localization

| ID | Criterion | Evidence | Derived from | Step |
|---|---|---|---|---|
| RRC-27 | The accessibility evaluation is complete, and the conformance statement lists a result for every item, including every requirement that is not met. | Conformance statement (KOS-OPS-04, section 8). | AX-016 | U, M |
| RRC-28 | Every language that the release offers passes the catalog check and has been reviewed. A language that does not pass is not offered. | Catalog check result. Review records. | LN-009 | U, M |

### 4.8 Reliability, performance, and usability

| ID | Criterion | Evidence | Derived from | Step |
|---|---|---|---|---|
| RRC-29 | The fault-injection tests of the workflows that the release contains pass. | Fault-injection records ([KOS-SEC-05](../security/verification-testing.md), section 6). | NFR-REL-001 | U, M |
| RRC-30 | The minimum disk and memory sizes have been established by measurement on the release. The performance indicators have been measured on every Tier 1 reference machine and are within the approved budgets. | Measurement records (KOS-OPS-04, section 6). | NFR-PRF-001, NFR-PRF-002, NFR-PRF-004 | U, M |
| RRC-31 | The installation image is within the size limit and installs without network access. | Image size. Offline installation test. | NFR-PRF-003, FR-INS-011 | M |
| RRC-32 | Each use case has been performed on the candidate by at least three people who did not develop the workflow, and every finding that prevented completion of a main flow is resolved or waived. | Walkthrough records (KOS-OPS-04, section 7). | NFR-USA-004 | M |

For step U, RRC-32 applies to the use cases whose workflows changed since the preceding release series.

### 4.9 Documentation

| ID | Criterion | Evidence | Derived from | Step |
|---|---|---|---|---|
| RRC-33 | The user guide describes the release as built, for every use case, and names for each tool the mechanism it operates. | Review of the guide against the candidate. | FR-DOC-001, FR-DOC-002 | U, M |
| RRC-34 | The release notes state the baseline release, the changes in behavior, the known limitations, the upgrade procedure, and the end of maintenance of the preceding release series. | The release notes. | FR-DOC-003, FR-UPD-016 | U, M |
| RRC-35 | Every ADR on which the release depends has the status Accepted, and the documentation set carries the versions that describe the release. | Decision register ([KOS-PMG-02](decisions.md), section 5). | RC-2 | U, M |

### 4.10 Licensing

| ID | Criterion | Evidence | Derived from | Step |
|---|---|---|---|---|
| RRC-36 | The inventory of the installation media is complete and equals the contents of the image. The notices are present. The sources that licenses require are retained, and the retrieval test on the sample has passed. | Inventory comparison. Retrieval test record ([KOS-OPS-06](../operations/licensing.md), section 5). | NFR-LIC-002, NFR-LIC-004, NFR-LIC-005 | M |
| RRC-37 | Every firmware file on the installation media has an entry in the firmware license review that permits redistribution, and every use of a name, logo, or artwork of another project is covered by a recorded basis. | Firmware license review. Record of permissions (KOS-OPS-06, sections 6 and 8). | NFR-LIC-003, NFR-LIC-006 | M |

### 4.11 Maintenance

| ID | Criterion | Evidence | Derived from | Step |
|---|---|---|---|---|
| RRC-38 | The vulnerability contact is published, and the erratum tests, the package monitoring, and the advisory procedure are in operation for the release series. | Operation records (KOS-OPS-05). | NFR-SEC-014 | U, M |
| RRC-39 | The release descriptor of the release series is signed and published, and the descriptor of the preceding series announces its end of maintenance. | The descriptors (KOS-ARC-06, section 7). | FR-UPD-008, FR-UPD-016 | U |

### 4.12 Later releases within a release series

A release that changes only kulea OS components within a release series is evaluated as follows.

1. RRC-03, RRC-04, RRC-07, RRC-08, RRC-10, RRC-11, RRC-13, RRC-15 to RRC-20, RRC-24, RRC-34, and RRC-35 apply in full.
2. RRC-01, RRC-02, RRC-23, and RRC-29 apply to the requirements, tests, and workflows that the change affects, and the complete automated acceptance suite passes on the virtual reference machine and on one Tier 1 reference machine.
3. RRC-12, RRC-14, RRC-25 to RRC-28, RRC-30, and RRC-33 are evaluated again when the change affects their subject. The release readiness record states for each of them whether it was evaluated again and why.
4. When the release publishes new installation media, the criteria marked M apply to the media.

A release that corrects a vulnerability follows the same criteria. The project owner may approve it with waivers under section 5 when a delay exposes users to more risk than the open criterion.

## 5. Waivers

1. A waiver is a decision of the project owner to publish a release although a criterion or a requirement is not met.
2. A waiver request states the criterion or requirement, the reason it is not met, the consequence for users, the mitigation, the limitation text for the release notes, and the release by which the condition is to be met.
3. An approved waiver is recorded in the release readiness record and is valid for one release.
4. The following criteria are not waived: RRC-18 (signing under the key procedure), RRC-24 (statements match evidence), RRC-36 and RRC-37 (license obligations). A release that does not meet one of them is not published.
5. A waiver never permits a published statement that the evidence does not support. The statement is corrected or removed (section 3).

## 6. Release readiness record

For every release candidate the record contains:

1. the identification of the candidate: version, baseline release, source revisions, and checksums of the artifacts;
2. for each criterion: the result (met, not met, waived, or not applicable with the reason), the reference to the evidence, the date, and the person who evaluated it;
3. the waivers with their approvals;
4. the measured values that requirements direct into the record (NFR-PRF-001, NFR-PRF-002, NFR-PRF-004, NFR-MNT-002, NFR-USA-004);
5. the release recommendation of the architecture role;
6. the decision of the project owner with its date.

The record is part of the release records (DLV-6) and is retained for the life of the project.

## 7. Relation to the success criteria

| Success criterion | Criteria that measure it |
|---|---|
| SC-1 | All of section 4, with section 5. |
| SC-2 | RRC-25, RRC-26. |
| SC-3 | RRC-05, with the publication dates recorded under KOS-OPS-01, section 3. |
| SC-4 | RRC-07. |
| SC-5 | RRC-09. |
| SC-6 | RRC-23. |
