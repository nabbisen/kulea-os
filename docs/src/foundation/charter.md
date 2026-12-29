# Project Overview and Charter

| Field | Value |
|---|---|
| Document ID | KOS-FND-01 |
| Version | 1.0.1 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This charter states what the kulea OS project is, what it delivers, who decides, and how the project relates to the software it builds on. It is the entry point to the documentation set and the reference against which scope changes are judged.

## 2. Project summary

kulea OS is a general-purpose desktop operating system distribution built on OpenBSD.

A kulea OS installation consists of an unmodified OpenBSD release, software packages from the OpenBSD package collection, and a distribution layer that the kulea OS project maintains. The distribution layer provides a configured graphical desktop, guided installation and first-boot setup, graphical tools for routine system tasks, a curated default application set, and documentation.

The project does not develop or maintain an operating system kernel, a base userland, a desktop environment, or a package manager. Those functions are provided by OpenBSD and by the upstream projects whose software OpenBSD packages. The distribution model is recorded in ADR-0001.

## 3. Mission

Provide a desktop operating system on which everyday computing tasks are performed through predictable graphical workflows, while the underlying system remains a standard OpenBSD installation that is administered, patched, and upgraded with OpenBSD's own mechanisms.

## 4. Scope

### 4.1 In scope

1. A distribution layer for the OpenBSD releases selected under ADR-0002.
2. Installation media and a guided installation workflow.
3. A first-boot setup workflow.
4. A default desktop profile and its configuration.
5. A curated default application set drawn from OpenBSD packages.
6. Graphical tools for software updates, routine system settings, and backup of user data.
7. A signed package repository for software that the kulea OS project authors.
8. A hardware qualification program and a published list of qualified hardware.
9. User, administrator, and contributor documentation.
10. Release engineering, security advisory handling, and a maintenance policy.

### 4.2 Out of scope

The non-goals of the project are listed in [KOS-FND-02](vision.md), section 4. In summary, the project does not fork or patch the OpenBSD base system, does not create a desktop environment, window manager, compositor, service manager, configuration framework, or package manager, and does not rebuild third-party applications that OpenBSD already packages.

## 5. Deliverables

| ID | Deliverable | Description |
|---|---|---|
| DLV-1 | Installation media | Signed bootable images for each supported architecture. |
| DLV-2 | kulea packages | Signed packages that contain the distribution configuration and the applications authored by the project. |
| DLV-3 | Package repository | The signed repository from which kulea packages are installed and updated. |
| DLV-4 | Qualified hardware list | The published result of hardware qualification for each release. |
| DLV-5 | Documentation | This documentation set and the user documentation shipped with the product. |
| DLV-6 | Release records | For each release: release notes, the release readiness record, verification evidence, and the software inventory. |
| DLV-7 | Security advisories | Notices of security issues in the distribution layer and of upstream issues that require user action. |

## 6. Roles and authority

| Role | Responsibility | Authority |
|---|---|---|
| Project owner | Direction, priorities, scope, milestones, release approval, acceptance of significant risk. | Final authority on all project decisions. |
| Architecture | Requirements, architecture, security design, verification strategy, review of delivered work, release recommendations. | Decides task decomposition, review criteria, and design detail within approved scope. |
| Development | Implementation, testing, verification evidence, review requests. | Decides local implementation detail within an approved design. |

Decisions that change project goals, major scope, compatibility commitments, security risk acceptance, or release timing are reserved to the project owner. The decision process is defined in [KOS-PMG-02](../project/decisions.md).

## 7. Relationship to upstream projects

1. kulea OS is an independent project. It is not affiliated with, sponsored by, or endorsed by the OpenBSD project or by any project whose software it distributes.
2. kulea OS distributes OpenBSD release files without modification. Components keep the licenses and notices of their authors ([KOS-OPS-06](../operations/licensing.md)).
3. Defects found in upstream software are reported to the upstream project through that project's own channels. Where the project contributes a correction upstream, the contribution follows the upstream project's language, style, and licensing practice ([KOS-ARC-03](../architecture/languages-toolchain.md), section 5).
4. The project does not carry private patches to the OpenBSD base system. The conditions under which software is packaged by the project are defined in [KOS-ARC-06](../architecture/packages-updates.md).

## 8. Success criteria

The project measures success by criteria that can be evaluated from project records. Each criterion is detailed in the document cited.

| ID | Criterion | Defined in |
|---|---|---|
| SC-1 | Every general release meets all release readiness criteria or carries waivers approved by the project owner. | KOS-PMG-05 |
| SC-2 | Every general release is accompanied by a qualified hardware list produced by the qualification procedure. | KOS-OPS-03 |
| SC-3 | A kulea OS release for each new OpenBSD release is published within the release alignment objective. | KOS-OPS-01, section 3 |
| SC-4 | The files of the installed OpenBSD base system are identical to the contents of the official file sets of the baseline release, except for files changed by OpenBSD's own mechanisms and files listed in the deviation register. | NFR-CMP-001 |
| SC-5 | An in-place upgrade between two consecutive kulea OS releases completes on every Tier 1 reference machine without loss of user data. | KOS-PMG-05 |
| SC-6 | Each security-critical workflow has a written specification and the verification evidence required by its assurance level. | KOS-SEC-04 |

The project does not collect usage data from installed systems (ADR-0027). Adoption figures are therefore not a success criterion.

## 9. Constraints

1. The project is planned for a small team. Every component the project authors is a permanent maintenance obligation, and the architecture limits the number of such components.
2. The project follows the OpenBSD release cycle. Planning assumptions about that cycle are stated in [KOS-ARC-02](../architecture/openbsd-integration.md).
3. Platform constraints that shape the design are listed with their sources in [KOS-FND-04](principles.md), section 3.

## 10. Implementation status

No kulea OS software has been released. This documentation set is the specification baseline, which the project owner approved on 2026-12-08. Statements in the present tense describe the specified system ([KOS-REF-03](../reference/conventions.md), section 6).

## 11. Document map

| Part | Documents |
|---|---|
| A. Project foundation | KOS-FND-01 to KOS-FND-04 |
| B. Requirements | KOS-REQ-01 to KOS-REQ-05 |
| C. Technical architecture | KOS-ARC-01 to KOS-ARC-08 |
| D. Security and assurance | KOS-SEC-01 to KOS-SEC-06 |
| E. Project operations | KOS-OPS-01 to KOS-OPS-06 |
| F. Project management | KOS-PMG-01 to KOS-PMG-05, ADR-0001 to ADR-0032 |
| Reference | KOS-REF-01 to KOS-REF-03 |
