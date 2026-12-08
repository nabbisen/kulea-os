# Product Vision, Objectives, and Non-Goals

| Field | Value |
|---|---|
| Document ID | KOS-FND-02 |
| Version | 1.0.0 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-08 |

## 1. Purpose

This document states what the product is intended to be, the objectives against which it is measured, and the work the project deliberately does not undertake. Requirements in the KOS-REQ documents derive from the objectives in section 3. A proposal that falls under a non-goal in section 4 requires a change to this document before it is considered.

## 2. Product vision

kulea OS is a desktop operating system for everyday computing: web browsing, office documents, email, media, file management, and basic software development. Installation, updates, and routine settings are carried out through graphical workflows. Below the desktop, the system is a standard OpenBSD installation.

Five characteristics define the product.

| Characteristic | Meaning |
|---|---|
| Complete | After installation and first-boot setup, the desktop, the default applications, and the update mechanism are ready for use without further configuration. |
| Predictable | Each routine task has one documented graphical workflow. Defaults are documented. The product does not change behavior between releases without a release note. |
| Transparent | Each graphical tool documents the OpenBSD mechanism it operates. Configuration is stored in the files that OpenBSD documents. Standard OpenBSD administration remains valid on a kulea OS system. |
| Conservative | The product is built on OpenBSD releases, not on development snapshots. Software is installed and updated only from signed sources. |
| Restrained | The default service set, the default application set, and the set of components authored by the project are each kept as small as the objectives allow. |

## 3. Objectives

| ID | Objective | Measure | Detailed in |
|---|---|---|---|
| O-1 | **Usable desktop after installation.** On Tier 1 hardware, the use cases UC-01 to UC-11 are completed through graphical workflows, without a command-line session. | Use-case acceptance tests pass on every Tier 1 reference machine. | KOS-FND-03, KOS-REQ-05 |
| O-2 | **Upstream compatibility.** The OpenBSD base system is installed unmodified, and OpenBSD's patch and upgrade mechanisms operate on a kulea OS system as they do on OpenBSD. | The compatibility requirements NFR-CMP-001 to NFR-CMP-006 are met for every release. | KOS-REQ-02, KOS-ARC-02 |
| O-3 | **Secure defaults with stated limits.** The default configuration exposes no network service to other hosts, offers full-disk encryption during installation, and applies the confinement that packaged applications provide. Each control is documented with its limits. | The security requirements NFR-SEC are met, and the threat model is reviewed for every release. | KOS-REQ-02, KOS-SEC-01, KOS-SEC-02 |
| O-4 | **Timely, verifiable updates.** Base system patches, application updates, and firmware updates are delivered through one graphical workflow and are verified before installation. | The update requirements FR-UPD are met, and the release alignment objective is achieved. | KOS-ARC-06, KOS-OPS-01 |
| O-5 | **Qualified hardware.** Hardware support is stated per model on the basis of executed qualification, in defined tiers. | A qualified hardware list is published with every release. | KOS-REQ-03, KOS-OPS-03 |
| O-6 | **Accessible and localized workflows.** The workflows of the product are operable with the assistive functions specified for the product and are available in the supported languages. | The requirements AX and LN are met. | KOS-REQ-04 |
| O-7 | **Sustainable maintenance.** The project maintains a bounded set of components and reaches release alignment with each OpenBSD release. | The component inventory stays within the limits of KOS-ARC-01, section 6, and success criterion SC-3 is met for two consecutive OpenBSD releases. | KOS-ARC-01, KOS-OPS-05 |
| O-8 | **Evidence-based assurance.** Security-critical workflows have written specifications, and each published claim about them names the verification method that supports it. | The assurance evidence required by KOS-SEC-04 exists for every release. | KOS-SEC-04, KOS-SEC-05 |

## 4. Non-goals

The project does not undertake the following. Each entry names the document or decision that records the reasoning.

| ID | Non-goal | Recorded in |
|---|---|---|
| NG-1 | Forking, patching, or rebuilding the OpenBSD kernel, base userland, or Xenocara. | ADR-0001 |
| NG-2 | Developing a desktop environment, window manager, compositor, desktop shell, or GUI toolkit. | ADR-0009, ADR-0010 |
| NG-3 | Developing a package manager, package format, service manager, or configuration database. | ADR-0004, ADR-0017 |
| NG-4 | Rebuilding or independently updating third-party applications that OpenBSD packages. | ADR-0004 |
| NG-5 | Delivering OpenBSD development snapshots to users, or operating as a rolling release. | ADR-0002 |
| NG-6 | Publishing separate editions of the operating system for different desktops or audiences. | ADR-0009, KOS-ARC-04 |
| NG-7 | Qualifying the product for server, appliance, or embedded roles. | KOS-FND-03 |
| NG-8 | Qualifying the product for gaming, GPU computing, or professional media production. | KOS-REQ-03 |
| NG-9 | Distributing proprietary drivers or software whose license prohibits redistribution. | ADR-0022 |
| NG-10 | Running software built for other operating systems. | KOS-ARC-02 |
| NG-11 | Operating an application store or a third-party software distribution channel. | ADR-0005 |
| NG-12 | Collecting telemetry or usage data from installed systems. | ADR-0027 |
| NG-13 | Supporting architectures other than those selected in ADR-0003. | ADR-0003 |
| NG-14 | Providing a general-purpose live desktop with persistent storage in the first general release. | ADR-0023 |
| NG-15 | Central fleet management, directory-service integration, or remote administration tooling. | KOS-FND-03 |

A non-goal constrains the project's own work. It does not restrict what a user does with an installed system: a kulea OS installation is an OpenBSD installation, and the user is free to administer it as one.

## 5. Product boundary

The table states which party provides each part of an installed system.

| Part of the system | Provided by | Role of the kulea OS project |
|---|---|---|
| Kernel, base userland, Xenocara, installer program, patch and upgrade tools | OpenBSD | Selects the release. Installs it unmodified. |
| Desktop environment, applications, libraries, fonts, input methods | Upstream projects, packaged by OpenBSD | Selects the default set. Provides default configuration. |
| Device firmware | Hardware vendors, distributed by OpenBSD where redistribution is permitted | Bundles redistributable firmware on installation media. |
| Default system and session configuration | kulea OS | Authors and maintains. |
| Installer front end, Setup Assistant, Update Manager, Settings, Backup, Hardware Report, Privileged Helper | kulea OS | Authors and maintains. |
| Installation media, kulea package repository, signing keys | kulea OS | Builds, signs, and publishes. |
| Qualified hardware list, documentation, advisories | kulea OS | Produces and publishes. |

The component architecture is defined in [KOS-ARC-01](../architecture/system.md).

## 6. Release terms

| Term | Meaning |
|---|---|
| Development preview | A release for evaluation by contributors. It carries no support commitment. |
| General release | A release approved by the project owner for general use, with the support commitment of [KOS-OPS-05](../operations/maintenance-support.md). |
| First general release | The first general release of the product. Requirements with priority P1 are its criteria. |

Version numbers and the timing of major versions are decided by the project owner (ADR-0026).
