# kulea OS Documentation

kulea OS is a general-purpose desktop operating system distribution built on OpenBSD. An installation consists of an unmodified OpenBSD release, packages from the OpenBSD package collection, and a distribution layer that the kulea OS project maintains.

This book is the documentation baseline of the project. It specifies the product, its architecture, its security design, and the way the project operates. It addresses the people who decide on, design, build, and review kulea OS. Documentation for the users of the product is a deliverable of the project (the user guide, FR-DOC-001) and does not exist yet.

## Status

| Item | State |
|---|---|
| Documentation baseline | Version 0.18.0 of the project. The project owner approved the baseline on 2026-12-08, as version 0.2.0. The versions 0.3.0 to 0.8.0 record the results of the validation tasks VT-039, VT-027, VT-044, VT-032, and VT-015. Version 0.9.0 adds the schedule of the project and its version scheme. Version 0.10.0 records the results of validation task VT-013. Version 0.11.0 publishes this book and puts the consistency checks into the repository. Version 0.12.0 records the results of validation task VT-014. Version 0.13.0 records the results of validation task VT-017. Version 0.14.0 records the results of validation task VT-012. Version 0.15.0 records the results of the first part of validation task VT-007. Version 0.16.0 records those of its second part. Version 0.17.0 records the results of validation task VT-009. Version 0.18.0 records those of VT-010. The published book is built from the trunk of the repository: it shows the newest state of the documents, which can be later than the last version. `ROADMAP.md` at the top of the repository defines the versions, and `CHANGELOG.md` lists the changes of each. |
| Date | 2026-12-12 |
| Baseline OpenBSD release | OpenBSD 8.0 |
| Architecture decisions | 32 Architecture Decision Records: 8 Accepted, 24 Proposed |
| Software | No kulea OS software has been released |

Statements in the present tense describe the specified system. They do not state that a behavior has been implemented, tested, or released ([KOS-REF-03](reference/conventions.md), section 6). A decision takes effect only when the project owner accepts its Architecture Decision Record ([KOS-PMG-02](project/decisions.md)).

## Organization

| Part | Content |
|---|---|
| A. Project foundation | What the project is, what it delivers, for whom, and under which principles and constraints. |
| B. Requirements | Functional, non-functional, hardware, accessibility, and localization requirements, and the acceptance tests that verify them. |
| C. Technical architecture | The layers and components of the system and the design of each area. |
| D. Security and assurance | Threat model, security controls, privilege design, formal methods, verification, and supply chain. |
| E. Project operations | Build and release, continuous integration, hardware qualification, quality assurance, maintenance, and licensing. |
| F. Project management | Roadmap, decision register with the Architecture Decision Records, risks, backlog, and release readiness criteria. |
| Reference | Glossary, source register, and documentation conventions. |

## Reading paths

| Purpose | Documents, in order |
|---|---|
| Deciding on the project | [Charter](foundation/charter.md), [vision](foundation/vision.md), [decision register](project/decisions.md), [roadmap](project/roadmap.md), [risks](project/risks.md) |
| Understanding the design | [Principles and constraints](foundation/principles.md), [system architecture](architecture/system.md), then the architecture document of the area |
| Implementing a component | The requirement records of the area, the architecture document that specifies the component, [formal methods](security/formal-methods.md), [verification and testing](security/verification-testing.md) |
| Reviewing security | [Threat model](security/threat-model.md), [security architecture](security/security-architecture.md), [privilege and trust boundaries](security/privilege-trust.md), [supply chain](security/supply-chain.md) |
| Preparing a release | [Build and release](operations/build-release.md), [hardware qualification](operations/hardware-qualification.md), [release readiness criteria](project/release-readiness.md) |

## Classes of statement

The documentation distinguishes requirements, decisions, design descriptions, guidance, and recommendations. Each class has one notation and one home, defined in [KOS-REF-03](reference/conventions.md), section 3. Requirements use the keywords MUST, SHOULD, and MAY and are found only in the requirement documents. Facts about third-party software carry a reference of the form `[S-NAME]` to the [source register](reference/sources.md).

## Document map

<!-- document-map:begin -->

| Identifier | Document |
|---|---|
| **A. Project foundation** | |
| KOS-FND-01 | [Project Overview and Charter](foundation/charter.md) |
| KOS-FND-02 | [Product Vision, Objectives, and Non-Goals](foundation/vision.md) |
| KOS-FND-03 | [Intended Users and Use Cases](foundation/users.md) |
| KOS-FND-04 | [Design Principles and Constraints](foundation/principles.md) |
| **B. Requirements** | |
| KOS-REQ-01 | [Functional Requirements](requirements/functional.md) |
| KOS-REQ-02 | [Non-Functional Requirements](requirements/non-functional.md) |
| KOS-REQ-03 | [Hardware Support Requirements](requirements/hardware.md) |
| KOS-REQ-04 | [Accessibility and Localization Requirements](requirements/accessibility-localization.md) |
| KOS-REQ-05 | [Acceptance Criteria](requirements/acceptance.md) |
| **C. Technical architecture** | |
| KOS-ARC-01 | [Overall System Architecture](architecture/system.md) |
| KOS-ARC-02 | [OpenBSD Integration](architecture/openbsd-integration.md) |
| KOS-ARC-03 | [Programming Languages and Toolchain](architecture/languages-toolchain.md) |
| KOS-ARC-04 | [Desktop Environment Strategy](architecture/desktop.md) |
| KOS-ARC-05 | [Installation, Boot, and Storage](architecture/install-boot-storage.md) |
| KOS-ARC-06 | [Package Management and Updates](architecture/packages-updates.md) |
| KOS-ARC-07 | [Network and System Services](architecture/network-services.md) |
| KOS-ARC-08 | [Configuration Management and System Information](architecture/configuration.md) |
| **D. Security and assurance** | |
| KOS-SEC-01 | [Threat Model](security/threat-model.md) |
| KOS-SEC-02 | [Security Architecture](security/security-architecture.md) |
| KOS-SEC-03 | [Privilege and Trust Model](security/privilege-trust.md) |
| KOS-SEC-04 | [Formal Methods Strategy](security/formal-methods.md) |
| KOS-SEC-05 | [Verification and Testing Strategy](security/verification-testing.md) |
| KOS-SEC-06 | [Supply Chain Security](security/supply-chain.md) |
| **E. Project operations** | |
| KOS-OPS-01 | [Build and Release Engineering](operations/build-release.md) |
| KOS-OPS-02 | [Continuous Integration and Delivery Strategy](operations/ci.md) |
| KOS-OPS-03 | [Hardware Qualification](operations/hardware-qualification.md) |
| KOS-OPS-04 | [Quality Assurance](operations/quality-assurance.md) |
| KOS-OPS-05 | [Maintenance and Support Policy](operations/maintenance-support.md) |
| KOS-OPS-06 | [Licensing and Third-Party Software Policy](operations/licensing.md) |
| **F. Project management** | |
| KOS-PMG-01 | [Development Roadmap and Milestones](project/roadmap.md) |
| KOS-PMG-02 | [Technical Decision Register](project/decisions.md) |
| ADR-0001 | [Distribution model: integration layer on an unmodified OpenBSD release](adr/0001-distribution-model.md) |
| ADR-0002 | [OpenBSD baseline selection and release alignment](adr/0002-baseline-and-release-alignment.md) |
| ADR-0003 | [Target architectures and hardware support tiers](adr/0003-architectures-and-hardware-tiers.md) |
| ADR-0004 | [Package sources and application update strategy](adr/0004-package-sources-and-application-updates.md) |
| ADR-0005 | [kulea package repository scope](adr/0005-kulea-package-repository-scope.md) |
| ADR-0006 | [Programming language policy](adr/0006-programming-language-policy.md) |
| ADR-0007 | [GUI toolkit for distribution applications](adr/0007-gui-toolkit.md) |
| ADR-0008 | [Privilege elevation model for graphical administration](adr/0008-privilege-elevation-model.md) |
| ADR-0009 | [Default desktop profile: Xfce on X11](adr/0009-default-desktop-profile-xfce.md) |
| ADR-0010 | [Alternative desktop profile: niri on Wayland](adr/0010-alternative-desktop-profile-niri.md) |
| ADR-0011 | [Display manager and session selection](adr/0011-display-manager-and-sessions.md) |
| ADR-0012 | [Installation architecture](adr/0012-installation-architecture.md) |
| ADR-0013 | [Storage layout and full-disk encryption defaults](adr/0013-storage-layout-and-disk-encryption.md) |
| ADR-0014 | [Network configuration architecture](adr/0014-network-configuration.md) |
| ADR-0015 | [Default service set and host firewall policy](adr/0015-default-services-and-firewall.md) |
| ADR-0016 | [Audio and media capture defaults](adr/0016-audio-and-capture-defaults.md) |
| ADR-0017 | [Configuration management model](adr/0017-configuration-management.md) |
| ADR-0018 | [Formal methods and assurance levels](adr/0018-formal-methods-and-assurance-levels.md) |
| ADR-0019 | [Build, CI, and verification environments](adr/0019-build-ci-and-verification-environments.md) |
| ADR-0020 | [Release signing, key management, and trust anchors](adr/0020-release-signing-and-trust-anchors.md) |
| ADR-0021 | [Packaging of kulea-authored software](adr/0021-packaging-of-kulea-software.md) |
| ADR-0022 | [Licensing of kulea-authored work and third-party redistribution](adr/0022-licensing.md) |
| ADR-0023 | [Live environment and workspace portability scope](adr/0023-live-environment-and-workspace-portability.md) |
| ADR-0024 | [Accessibility baseline](adr/0024-accessibility-baseline.md) |
| ADR-0025 | [Localization and input methods](adr/0025-localization-and-input-methods.md) |
| ADR-0026 | [Versioning and release identification](adr/0026-versioning-and-release-identification.md) |
| ADR-0027 | [Privacy and telemetry](adr/0027-privacy-and-telemetry.md) |
| ADR-0028 | [Administrative account model](adr/0028-administrative-account-model.md) |
| ADR-0029 | [Backup engine and repository format](adr/0029-backup-engine.md) |
| ADR-0030 | [Default application set](adr/0030-default-application-set.md) |
| ADR-0031 | [Removable media handling](adr/0031-removable-media-handling.md) |
| ADR-0032 | [Update check and installation defaults](adr/0032-update-check-and-installation-defaults.md) |
| KOS-PMG-03 | [Risk Register and Dependency Analysis](project/risks.md) |
| KOS-PMG-04 | [Development Backlog](project/backlog.md) |
| KOS-PMG-05 | [Release Readiness Criteria](project/release-readiness.md) |
| **Reference** | |
| KOS-REF-01 | [Glossary](reference/glossary.md) |
| KOS-REF-02 | [Source Register](reference/sources.md) |
| KOS-REF-03 | [Documentation Conventions and Editorial Policy](reference/conventions.md) |

<!-- document-map:end -->
