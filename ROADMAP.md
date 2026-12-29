# Roadmap

Authorized by the project owner on 2026-12-15.

This file is the schedule of the kulea OS project: where the project is, what comes next, and how its states are versioned. It is kept short.

| What | Where |
|---|---|
| The phases, the evidence that ends each, and the milestones M0 to M9 | [KOS-PMG-01](docs/src/project/roadmap.md) |
| The items of work | [KOS-PMG-04](docs/src/project/backlog.md) |
| The work in progress and the work planned next | [`rfcs/`](rfcs/README.md) |
| What changed | [`CHANGELOG.md`](CHANGELOG.md) |

A target window is a plan and no commitment. A phase ends when its evidence exists, not when a date is reached (KOS-PMG-01, section 2, rule 2). The architecture role keeps this file; the project owner authorizes every change of a target window, of a release unit, and of the release cycle.

## 1. Where the project is

As of 2026-12-29: **Phase 1, feasibility validation.** No software has been released.

| Measure | State |
|---|---|
| Validation tasks of priority A, which gate G1 needs | 12 of 31 complete (VT-032, VT-039, VT-027, VT-044, VT-015, VT-013, VT-014, VT-017, VT-012, VT-007, VT-009, VT-010). Of VT-007 the results of five rows are withheld for now (KOS-OPS-05, section 5.6) |
| RFCs | 001 to 004 done. RFC 005, for the third theme of section 4, is accepted and in work |
| Decisions | 8 accepted at gate G0; 24 proposed, of which gate G1 decides most |

## 2. Versions and release units

The project has one version, of the form `MAJOR.MINOR.PATCH`. Major version 0 is the development before the first general release, as in Semantic Versioning. A version identifies one published state of the project: the documents, the validation records and, later, the software.

| Part | Increases when |
|---|---|
| MAJOR | The project owner decides. It is 0 during development. `1.0.0` is the first candidate of the first general release |
| MINOR | A version is published that adds or changes content: results of validation tasks entered in the documents, decisions, a milestone. `0.9.0` is followed by `0.10.0` |
| PATCH | A published version is corrected and nothing is added: an error, a broken reference |

The release unit of the present phase is one reviewed unit of work whose result changes the documents. Each such unit is one MINOR version.

| Version | Content | Date |
|---|---|---|
| 0.1.0 | Proposed documentation baseline | 2026-12-08 |
| 0.2.0 | Milestone M0: documentation baseline approved, decisions of gate G0 | 2026-12-08 |
| 0.3.0 to 0.8.0 | Results of VT-039, VT-027, VT-044, VT-032 and VT-015 entered in the documents | 2026-12-09 to 2026-12-15 |
| 0.9.0 | This schedule and the version scheme | 2026-12-15 |
| 0.10.0 | Results of VT-013 entered in the documents | 2026-12-19 |
| 0.11.0 | The documentation is published as a book, and its consistency checks are in the repository (RFC 004) | 2026-12-19 |
| 0.12.0 | Results of VT-014 entered in the documents | 2026-12-21 |
| 0.13.0 | Results of VT-017 entered in the documents | 2026-12-23 |
| 0.14.0 | Results of VT-012 entered in the documents | 2026-12-23 |
| 0.15.0 | Results of the first part of VT-007 entered in the documents | 2026-12-26 |
| 0.16.0 | Results of the second part of VT-007 entered in the documents | 2026-12-27 |
| 0.17.0 | Results of VT-009 entered in the documents | 2026-12-28 |
| 0.18.0 | Results of VT-010 entered in the documents | 2026-12-29 |
| 0.19.0 | The next version: the results of VT-008, the last task of RFC 005 | — |

The versions 0.2.0 to 0.8.0 were first published under the numbers 1.0.0 to 1.0.6. [`CHANGELOG.md`](CHANGELOG.md) names both numbers for each.

A milestone has no number in advance. This table records the version with which each milestone is reached.

Until the first development preview (milestone M3) no version can be installed. The first preview takes the next MINOR number. From then on a version is also a set of signed files, and the numbers follow ADR-0026, which is proposed and is decided at gate G1: each later build on the same OpenBSD release raises PATCH, and the adoption of an OpenBSD release by the previews raises MINOR.

## 3. Release cycle

| Period | Cycle |
|---|---|
| Phase 1 | A version after each reviewed validation task whose result changes a document. The project owner approves the text before it is published |
| Phases 2 to 4 | A version after each reviewed unit of work, as before, until the first development preview (milestone M3). From then on a version for each published build (section 2). Each OpenBSD release that appears is adopted by the development line (KOS-PMG-01, section 2, rule 4) |
| From the first general release | One release series for each OpenBSD release, with the upgrade path within 7 days and the installation media within 21 days of the OpenBSD release (ADR-0002) |

The external clock is the OpenBSD release cycle of about six months. OpenBSD 7.9 was released on 2026-05-19 and OpenBSD 8.0, the baseline, on 2026-10-20. The next release is expected in the second quarter of 2027. That is an assumption from the earlier dates: OpenBSD announces no date in advance.

## 4. Schedule of Phase 1

The order is that of KOS-PMG-04, section 4.2. One theme is one RFC.

| Theme | Validation tasks | State | Target window |
|---|---|---|---|
| Environment, release facts, base conformance | VT-032, VT-039, VT-027, VT-044 | Done (RFC 001, RFC 002) | — |
| Desktop profile, session, toolkit, privilege | VT-015, VT-013, VT-014, VT-017, VT-012 | Done (RFC 003) | — |
| Updates, release upgrade, package repository, offline packages | VT-007, VT-008, VT-009, VT-010 | In work (RFC 005). VT-007, VT-009, and VT-010 are recorded; VT-008 is the last. They leave questions of design open: what the product does after a loss of power while packages are replaced (KOS-ARC-06, section 10.5); how the public keys of the project are put back when they are missing or changed (KOS-SEC-06, section 3.1); and how a daemon of the project is restarted after an update (KOS-ARC-06, section 4.5). They are decided when VT-008 has shown the same steps in the release upgrade, and before gate G1 | January 2027 |
| Installation and storage | VT-001, VT-002, VT-003, VT-033, VT-004, VT-005 | Planned | January to February 2027 |
| Network, firewall, removable media, backup | VT-023, VT-024, VT-021, VT-040 | Planned | February 2027 |
| Accessibility, localization, applications | VT-018, VT-019, VT-020 | Planned | February 2027 |
| Verification tools and toolchain | VT-028, VT-029, VT-031 | Planned | February 2027 |
| Reference machines; name and marks | VT-034, VT-038 | Planned | February 2027; VT-034 needs physical computers (item 4 below) |
| Validation report and decisions of gate G1 | BL-010, BL-011 | Planned | March 2027 |

What the windows rest on:

1. The pace of the first week of Phase 1, in which five tasks were completed. One week is a small basis, and the tasks ahead include prototypes that are larger than the tasks behind. The windows are estimates of low confidence.
2. One test rig, on which one heavy run at a time is allowed. The themes are therefore carried out one after another.
3. Every Handoff, review and change of a document passes through the project owner. The windows assume the availability of the first week.
4. Rows that a virtual machine cannot show (suspend on real firmware, lid, battery, backlight, camera, internal audio) and VT-034 need physical computers. Without them, these rows stay open at gate G1 and the decisions that depend on them carry a condition.

The windows are reviewed when an RFC is done. A change is proposed to the project owner.

## 5. After gate G1

No target window is set yet for M2 to M7. KOS-PMG-01, section 2, rule 1, ties the dates to the results of Phase 1, and no implementation work has been done from which a pace could be taken. The windows are proposed together with the decisions of gate G1.

Two bounds are known now.

1. **The first general release cannot come before the OpenBSD release that follows 8.0**, expected in the second quarter of 2027. The release upgrade is rehearsed from one release series of kulea OS to the next, which needs two consecutive OpenBSD releases (KOS-PMG-01, section 7, item 7), and a general release is built on the most recent OpenBSD release. This is a lower bound and no estimate: Phases 2 to 4 hold all of the implementation.
2. **The first adoption of an OpenBSD release by the development line** (milestone M5) falls in the same quarter, in Phase 2 on the present windows.

## 6. What can move the schedule

| Cause | Effect |
|---|---|
| A validation task with a negative result | The alternative that the ADR names applies. KOS-PMG-01, section 4.2, lists the effects on the later phases |
| No physical computer for the rows of section 4, item 4 | Conditions on decisions of gate G1, and the rows move to Phase 4 |
| The date and the content of the next OpenBSD release | The adoption (M5) moves with it |
