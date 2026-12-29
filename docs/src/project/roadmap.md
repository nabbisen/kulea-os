# Development Roadmap and Milestones

| Field | Value |
|---|---|
| Document ID | KOS-PMG-01 |
| Version | 1.0.2 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document sets the order of work from the documentation baseline to the first general release and into maintenance. It defines the phases, the evidence that ends each phase, and the milestones. The items of work are listed in [KOS-PMG-04](backlog.md). The decisions that each gate requires are listed in [KOS-PMG-02](decisions.md), section 5.

The project owner decides the roadmap, the milestones, the content of each release, and the timing of major versions (RC-2), and approved this document with the documentation baseline. The schedule and the position of the project are kept in `ROADMAP.md` at the top of the repository.

## 2. Planning rules

1. **Order and evidence, not dates.** The roadmap fixes the order of phases and the evidence that ends each phase. It contains no calendar dates. The schedule is kept in `ROADMAP.md` at the top of the repository: the target windows, the release units, and the release cycle, each authorized by the project owner. A target window is a plan and ends no phase (rule 2). Target windows for the phases after Phase 1 are set when the validation results and the size of the team are known.
2. **A phase ends on evidence.** A phase is complete when its exit evidence exists and the decisions of its gate are made. Elapsed time does not end a phase.
3. **The external clock is the OpenBSD release cycle.** OpenBSD publishes a release approximately every six months (PC-16). Application security updates for a release end when the next release is published (PC-4). The roadmap is therefore planned around release adoptions, not around a fixed feature schedule.
4. **Development follows the newest OpenBSD release.** From Phase 2, every OpenBSD release that is published during development is adopted by the development line under the baseline adoption procedure ([KOS-ARC-02](../architecture/openbsd-integration.md), section 5). The time each adoption takes is recorded. These adoptions are the rehearsals for the release alignment objective ([KOS-OPS-01](../operations/build-release.md), section 3).
5. **Prototypes are discarded.** Phase 1 produces evidence. Code written in Phase 1 is not carried into the product (KOS-PMG-04, section 2).
6. **Specification precedes implementation.** A component is implemented after its specification is approved and, for workflows at assurance level AL3, after its model has been checked (DP-9, [KOS-SEC-04](../security/formal-methods.md)).
7. **Scope moves, criteria do not.** When a phase cannot meet its exit evidence, the project owner decides between more time, a reduction of scope by moving requirements to a later priority, and a waiver. The acceptance criteria of the remaining requirements are not weakened.

## 3. Phases

| Phase | Name | Result | Gate at the end |
|---|---|---|---|
| 0 | Foundation | Approved documentation baseline. | G0 |
| 1 | Feasibility validation | Evidence for the decisions that depend on behavior not yet observed. | G1 |
| 2 | Distribution layer | Development preview: kulea packages installed on a standard OpenBSD installation. | G2 (may be taken earlier) |
| 3 | Installation media and Installer | Development preview: installation media with both installation paths. | — |
| 4 | Hardening and qualification | Release candidates that meet the release readiness criteria. | G3 at the start of the release candidate cycle |
| 5 | First general release | Published general release. | Release approval |
| 6 | Sustaining | A release series for each OpenBSD release, within the release alignment objective. | Per release |

## 4. Phase descriptions

### 4.1 Phase 0 — Foundation

**Objective.** Establish an approved specification baseline and the decisions that do not depend on validation.

**Work.** Review of this documentation set by the project owner. Decisions on the ADRs with gate G0: the distribution model (ADR-0001), baseline and release alignment (ADR-0002), architectures and tiers (ADR-0003), package sources (ADR-0004), the default desktop profile (ADR-0009), licensing (ADR-0022), the scope of the live environment (ADR-0023), and privacy (ADR-0027). Establishment of the change process that the project rules name (BL-003).

**Exit evidence.** The documents of the baseline carry the status Approved or are returned with recorded changes. Each G0 decision is recorded as Accepted, Accepted with a condition, or Rejected.

**Not part of this phase.** Any implementation.

### 4.2 Phase 1 — Feasibility validation

**Objective.** Replace each assumption on which the design depends with an observation on the baseline release.

**Work.** The validation tasks of priority A (KOS-PMG-04, section 3), in the order given in KOS-PMG-04, section 4.2. The first tasks establish the test environment (VT-032), re-verify the facts taken from the development source tree against the release (VT-039), and establish the base conformance comparison (VT-027), because later tasks depend on them.

**Exit evidence.** A validation report with the result of every priority A task. For each ADR with the evidence class "Validation pending" and gate G1: the ADR updated with the observed facts, and the decision of the project owner. Requirements whose statements depend on a measured value (NFR-PRF-001, the storage layout of ADR-0013) are updated with the measured values.

**Outcomes that change the plan.** The ADRs name the alternative that applies when a validation fails. The outcomes with the largest effect on later phases are:

| Validation | If the result is negative | Effect |
|---|---|---|
| VT-001, VT-002 | The graphical Installer is not built for the first general release. The standard installer path (VT-003) is the installation path. | Phase 3 becomes smaller. FR-INS requirements that depend on the graphical Installer are re-prioritized by the project owner. |
| VT-012 | The Privileged Helper design is revised, or the alternative of ADR-0008 is selected. | Phase 2 starts later. |
| VT-017 | Another toolkit of ADR-0007 is evaluated. | Phase 2 starts later. |
| VT-013 | ConsoleKit2 and polkit are added for session power actions. | Larger default package set. Entries in the threat model. |
| VT-018 | The screen reader requirement AX-006 is not met in the first general release and the conformance statement records it. | Stated limitation. |
| VT-019 | Japanese is offered later than the first general release, or with a stated limitation. | Decision of the project owner under LN-009. |

VT-012, VT-017, and VT-013 are complete. VT-012 and VT-017 did not give the negative result of the table; the headers of ADR-0008 and ADR-0007 record what they showed and what they did not. VT-013 examined the session with and without ConsoleKit2 and polkit; the choice between the two is made at gate G1 (header of ADR-0009).

**Not part of this phase.** Product code, packages intended for users, release infrastructure.

### 4.3 Phase 2 — Distribution layer

**Objective.** Deliver the distribution layer as kulea packages that are installed on a standard OpenBSD installation of the baseline release.

**Work.** Backlog items BL-020 to BL-038. The order follows the dependencies of the components: the libraries and the Privileged Helper first, then the default configuration and the Xfce profile, then the graphical tools one module at a time, each with its operations of the operation catalog.

**Exit evidence.**

1. Every component of the inventory except KC-01, KC-02, and KC-17 is packaged, and its tests pass at its assurance target ([KOS-ARC-01](../architecture/system.md), section 6).
2. The models for WF-04, WF-05, WF-07, WF-08, WF-09, and WF-10 are checked for their stated configurations and the results are recorded.
3. The base, package, protection, and socket conformance suites pass on a system configured by the packages.
4. The automated acceptance tests for the use cases UC-02 to UC-11 pass on the virtual reference machine, for the functions implemented.
5. A development preview is published to contributors, with its limitations stated.

**Not part of this phase.** Installation media. General releases.

### 4.4 Phase 3 — Installation media and Installer

**Objective.** Deliver installation media that install the default configuration by the graphical Installer and by the standard installer path.

**Work.** Decisions at gate G2 (ADR-0012, ADR-0013, ADR-0020, ADR-0030), which the project owner may take as soon as the Phase 1 results exist. Backlog items BL-051 to BL-058.

**Exit evidence.**

1. An installation image is assembled from official file sets, official packages, and kulea packages, and is signed with test keys.
2. The models for WF-01, WF-02, and WF-03 are checked and the results are recorded.
3. Installation by both paths passes the acceptance tests of the group AT-INS on the virtual reference machine and on one reference machine.
4. The fault-injection tests for installation pass (NFR-REL-001).
5. A development preview of the installation media is published to contributors.

### 4.5 Phase 4 — Hardening and qualification

**Objective.** Bring the product to the release readiness criteria.

**Work.** Backlog items BL-070 to BL-079: the release upgrade workflow and its rehearsal, the remaining validation tasks of priority B, hardware qualification of the reference machines, the accessibility evaluation, completion of the translations, security review, performance measurement, usability walkthroughs, the key ceremony for the first release series, and the release candidate cycle ([KOS-OPS-04](../operations/quality-assurance.md), section 10).

**Exit evidence.** A release candidate for which every release readiness criterion of [KOS-PMG-05](release-readiness.md) is met or carries a waiver approved by the project owner.

**Condition on the baseline.** A release candidate is built on the most recent OpenBSD release. When OpenBSD publishes a release during the release candidate cycle, the project owner decides whether the candidate moves to the new baseline before the general release or whether the general release is published on the earlier baseline and followed by the upgrade within the release alignment objective. A general release is not published on a baseline for which OpenBSD no longer provides updated packages (PC-4).

### 4.6 Phase 5 — First general release

**Objective.** Publish the first general release and start maintenance.

**Work.** Backlog items BL-090 to BL-092.

**Exit evidence.** The release readiness record is approved by the project owner. The image, the kulea package repository, the release notes, the qualified hardware list, the accessibility conformance statement, and the software inventory are published. The maintenance procedures of [KOS-OPS-05](../operations/maintenance-support.md) are in operation.

### 4.7 Phase 6 — Sustaining

**Objective.** Keep the product aligned with OpenBSD and extend it in the order the project owner approves.

**Work.** The baseline adoption cycle for each OpenBSD release (BL-100). Requirements of priority P2 (BL-101). The niri profile as an experimental profile, if ADR-0010 is accepted (BL-102). Evaluation of the requirements of priority P3 (BL-103).

**Measure.** Success criterion SC-3 for each OpenBSD release. Objective O-7 is met when SC-3 has been met for two consecutive OpenBSD releases.

## 5. Milestones

| ID | Milestone | Phase | Evidence |
|---|---|---|---|
| M0 | Documentation baseline approved | 0 | Approved documents. G0 decisions recorded. |
| M1 | Feasibility established | 1 | Validation report. G1 decisions recorded. |
| M2 | Privileged Helper and first Settings module operate on a standard OpenBSD installation | 2 | Tests of BL-024 and BL-029 pass. Model of WF-08 checked. |
| M3 | Development preview of the distribution layer | 2 | Exit evidence of Phase 2. |
| M4 | Development preview of the installation media | 3 | Exit evidence of Phase 3. |
| M5 | First baseline adoption completed by the development line | 2 to 4 | Adoption record with the elapsed time, under planning rule 4. |
| M6 | First release candidate | 4 | G3 decisions recorded. Candidate published for testing. |
| M7 | First general release | 5 | Approved release readiness record. |
| M8 | First release series published within the release alignment objective after the first general release | 6 | SC-3 met once. |
| M9 | Second consecutive release series within the objective | 6 | O-7 measure met. |

## 6. Scope of the first general release

The first general release contains the requirements of priority P1. At the date of this document the requirement documents define 247 requirements:

| Document | P1 | P2 | P3 | Total |
|---|---|---|---|---|
| KOS-REQ-01 Functional | 121 | 6 | 6 | 133 |
| KOS-REQ-02 Non-functional | 62 | 1 | 0 | 63 |
| KOS-REQ-03 Hardware | 17 | 0 | 0 | 17 |
| KOS-REQ-04 Accessibility and localization | 28 | 4 | 2 | 34 |
| Total | 228 | 11 | 8 | 247 |

In summary, under the proposed decisions the first general release provides:

- one architecture for Tier 1 and Tier 2, amd64 (ADR-0003);
- one desktop profile, Xfce on X11 (ADR-0009);
- English and one additional language (ADR-0025);
- installation with disk encryption preselected, by the graphical Installer or by the standard installer path (ADR-0012, ADR-0013);
- routine updates and release upgrade through the Update Manager (ADR-0004, ADR-0032);
- the Settings modules, Backup, and the Hardware Report that the use cases UC-03 to UC-11 require.

It does not provide a persistent live desktop (NG-14), a second desktop profile (ADR-0010), automatic installation of updates (FR-UPD-019), or printing configuration (FR-DSK-013, priority P2).

The requirements of priority P2 and P3 are listed in their documents. Their order after the first general release is decided by the project owner.

## 7. Critical path

The following chain determines the earliest first general release. Work outside the chain proceeds in parallel.

1. G0 decisions.
2. Test environment (VT-032), then the Xfce profile, toolkit, and Privileged Helper validations (VT-015, VT-017, VT-012).
3. G1 decisions.
4. Core library, platform library, and Privileged Helper (BL-022 to BL-024).
5. Settings modules and Update Manager (BL-029, BL-031, BL-032).
6. Installation back end and Installer (BL-052, BL-055), which depend on the G2 decisions and on the installation validations (VT-001 to VT-005).
7. Release upgrade workflow and its rehearsal (BL-070), which requires two consecutive OpenBSD releases.
8. Hardware qualification, accessibility evaluation, and the release candidate cycle (BL-072, BL-073, BL-079).

The installation validations (VT-001 to VT-005, VT-033) do not depend on the Phase 2 work. Running them in Phase 1 allows the G2 decisions to be taken before Phase 3 starts.

## 8. What the roadmap depends on

The external dependencies and the risks that affect the roadmap are recorded in [KOS-PMG-03](risks.md). Three conditions are outside the control of the project:

1. The date and content of each OpenBSD release.
2. The continued availability, in the official packages, of the software that the default desktop profile and the default application set use.
3. The availability of updated stable packages for amd64 during the life of each release.

Each is monitored under [KOS-OPS-02](../operations/ci.md), section 5, and [KOS-OPS-05](../operations/maintenance-support.md).
