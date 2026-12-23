# kulea OS RFCs

An RFC plans one unit of work of the kulea OS project. The lifecycle of RFCs, their folders, and their numbering follow [RFC 000 — RFC lifecycle policy](./done/000-rfc-lifecycle-policy.md), in its 5-folder variant: the folder of an RFC is its state.

| Folder | State |
|---|---|
| `proposed/` | Open for review. Work does not start. |
| `accepted/` | Review complete. Work may start. |
| `done/` | Implemented. |
| `archive/` | Withdrawn or superseded. |

## Accepted

| ID | Title | Covers | Handoffs |
|----|-------|--------|----------|
| 005 | [Updates, release upgrade, package repository, and offline packages](./accepted/005-updates-upgrade-repository-offline-packages.md) | VT-007, VT-008, VT-009, VT-010 | [handoffs](./handoffs/005-updates-upgrade-repository-offline-packages/README.md) |

## Proposed

None.

## Implemented

| ID | Title |
|----|-------|
| 000 | [RFC lifecycle policy](./done/000-rfc-lifecycle-policy.md) |
| 001 | [Validation environment, release facts, and base conformance](./done/001-validation-environment-and-baseline-facts.md), VT-032, VT-039, VT-027, BL-012, with its [handoffs](./handoffs/001-validation-environment-and-baseline-facts/README.md) |
| 002 | [Classification of the installed objects that no file set contains](./done/002-objects-outside-the-file-sets.md), VT-044, with its [handoffs](./handoffs/002-objects-outside-the-file-sets/README.md) |
| 003 | [Desktop profile, session, toolkit, and privilege](./done/003-desktop-session-toolkit-and-privilege.md), VT-015, VT-013, VT-014, VT-017, VT-012, and the item of VT-032 on `vmd(8)`, with its [handoffs](./handoffs/003-desktop-session-toolkit-and-privilege/README.md) |
| 004 | [Publication of the documentation and its consistency checks](./done/004-documentation-publication.md), BL-004 |

## Archive

None.

## Conventions of this project

RFC 000 leaves the content of an RFC to each project. These are the conventions of kulea OS.

1. **The documentation in `docs/src` is the specification.** An RFC does not replace it. An RFC that changes the specification names the documents and statements it changes, and they are updated as part of its work.
2. **An RFC makes no architectural decision.** A choice between alternatives with architectural effect is an Architecture Decision Record, decided under [KOS-PMG-02](../docs/src/project/decisions.md).
3. **An RFC is required** for every backlog item and validation task of [KOS-PMG-04](../docs/src/project/backlog.md), and for every change to an approved document that changes a requirement, a decision, or a specified interface. An editorial correction needs no RFC and is entered in [`CHANGELOG.md`](../CHANGELOG.md).
4. **Authority** follows [KOS-FND-01](../docs/src/foundation/charter.md), section 6. Decisions on goals, major scope, compatibility, the acceptance of security risk, and release timing are reserved to the project owner.
5. **Results of validation tasks** are recorded under `validation/`, in the form that RFC 001 defines in its section 5.1.
6. **Handoffs** are kept in `handoffs/NNN-slug/`, as RFC 000 provides. One Handoff covers one unit of an RFC that is carried out and reviewed on its own. It is identified as `H-NNN-NN`: the number of the RFC and a sequence number.

## Planned work

The work below follows from the roadmap, [KOS-PMG-01](../docs/src/project/roadmap.md), and has no RFC yet. Its target windows are in [`ROADMAP.md`](../ROADMAP.md), section 4. A number is assigned when an RFC is created. The order is the order of KOS-PMG-04, section 4.

| Phase | Theme | Covers |
|---|---|---|
| 1 | Updates, release upgrade, package repository, and offline packages | VT-007, VT-008, VT-009, VT-010 |
| 1 | Installation and storage | VT-001, VT-002, VT-003, VT-033, VT-004, VT-005 |
| 1 | Network, firewall, removable media, and backup | VT-023, VT-024, VT-021, VT-040 |
| 1 | Accessibility, localization, and applications | VT-018, VT-019, VT-020 |
| 1 | Verification tools and toolchain | VT-028, VT-029, VT-031 |
| 1 | Reference machines, name and marks | VT-034, VT-038 |
| 1 | Validation report and decisions at gate G1 | BL-010, BL-011 |
| 0 | Public contribution policy and code of conduct | BL-005 |

The item of Phase 0 does not block Phase 1. BL-005 is needed before the first contribution from outside the project team.
