# Summary

[Introduction](index.md)

# A. Project foundation

- [Project Overview and Charter](foundation/charter.md)
- [Product Vision, Objectives, and Non-Goals](foundation/vision.md)
- [Intended Users and Use Cases](foundation/users.md)
- [Design Principles and Constraints](foundation/principles.md)

# B. Requirements

- [Functional Requirements](requirements/functional.md)
- [Non-Functional Requirements](requirements/non-functional.md)
- [Hardware Support Requirements](requirements/hardware.md)
- [Accessibility and Localization Requirements](requirements/accessibility-localization.md)
- [Acceptance Criteria](requirements/acceptance.md)

# C. Technical architecture

- [Overall System Architecture](architecture/system.md)
- [OpenBSD Integration](architecture/openbsd-integration.md)
- [Programming Languages and Toolchain](architecture/languages-toolchain.md)
- [Desktop Environment Strategy](architecture/desktop.md)
- [Installation, Boot, and Storage](architecture/install-boot-storage.md)
- [Package Management and Updates](architecture/packages-updates.md)
- [Network and System Services](architecture/network-services.md)
- [Configuration Management and System Information](architecture/configuration.md)

# D. Security and assurance

- [Threat Model](security/threat-model.md)
- [Security Architecture](security/security-architecture.md)
- [Privilege and Trust Model](security/privilege-trust.md)
- [Formal Methods Strategy](security/formal-methods.md)
- [Verification and Testing Strategy](security/verification-testing.md)
- [Supply Chain Security](security/supply-chain.md)

# E. Project operations

- [Build and Release Engineering](operations/build-release.md)
- [Continuous Integration and Delivery Strategy](operations/ci.md)
- [Hardware Qualification](operations/hardware-qualification.md)
- [Quality Assurance](operations/quality-assurance.md)
- [Maintenance and Support Policy](operations/maintenance-support.md)
- [Licensing and Third-Party Software Policy](operations/licensing.md)

# F. Project management

- [Development Roadmap and Milestones](project/roadmap.md)
- [Technical Decision Register](project/decisions.md)
  - [ADR-0001: Distribution model: integration layer on an unmodified OpenBSD release](adr/0001-distribution-model.md)
  - [ADR-0002: OpenBSD baseline selection and release alignment](adr/0002-baseline-and-release-alignment.md)
  - [ADR-0003: Target architectures and hardware support tiers](adr/0003-architectures-and-hardware-tiers.md)
  - [ADR-0004: Package sources and application update strategy](adr/0004-package-sources-and-application-updates.md)
  - [ADR-0005: kulea package repository scope](adr/0005-kulea-package-repository-scope.md)
  - [ADR-0006: Programming language policy](adr/0006-programming-language-policy.md)
  - [ADR-0007: GUI toolkit for distribution applications](adr/0007-gui-toolkit.md)
  - [ADR-0008: Privilege elevation model for graphical administration](adr/0008-privilege-elevation-model.md)
  - [ADR-0009: Default desktop profile: Xfce on X11](adr/0009-default-desktop-profile-xfce.md)
  - [ADR-0010: Alternative desktop profile: niri on Wayland](adr/0010-alternative-desktop-profile-niri.md)
  - [ADR-0011: Display manager and session selection](adr/0011-display-manager-and-sessions.md)
  - [ADR-0012: Installation architecture](adr/0012-installation-architecture.md)
  - [ADR-0013: Storage layout and full-disk encryption defaults](adr/0013-storage-layout-and-disk-encryption.md)
  - [ADR-0014: Network configuration architecture](adr/0014-network-configuration.md)
  - [ADR-0015: Default service set and host firewall policy](adr/0015-default-services-and-firewall.md)
  - [ADR-0016: Audio and media capture defaults](adr/0016-audio-and-capture-defaults.md)
  - [ADR-0017: Configuration management model](adr/0017-configuration-management.md)
  - [ADR-0018: Formal methods and assurance levels](adr/0018-formal-methods-and-assurance-levels.md)
  - [ADR-0019: Build, CI, and verification environments](adr/0019-build-ci-and-verification-environments.md)
  - [ADR-0020: Release signing, key management, and trust anchors](adr/0020-release-signing-and-trust-anchors.md)
  - [ADR-0021: Packaging of kulea-authored software](adr/0021-packaging-of-kulea-software.md)
  - [ADR-0022: Licensing of kulea-authored work and third-party redistribution](adr/0022-licensing.md)
  - [ADR-0023: Live environment and workspace portability scope](adr/0023-live-environment-and-workspace-portability.md)
  - [ADR-0024: Accessibility baseline](adr/0024-accessibility-baseline.md)
  - [ADR-0025: Localization and input methods](adr/0025-localization-and-input-methods.md)
  - [ADR-0026: Versioning and release identification](adr/0026-versioning-and-release-identification.md)
  - [ADR-0027: Privacy and telemetry](adr/0027-privacy-and-telemetry.md)
  - [ADR-0028: Administrative account model](adr/0028-administrative-account-model.md)
  - [ADR-0029: Backup engine and repository format](adr/0029-backup-engine.md)
  - [ADR-0030: Default application set](adr/0030-default-application-set.md)
  - [ADR-0031: Removable media handling](adr/0031-removable-media-handling.md)
  - [ADR-0032: Update check and installation defaults](adr/0032-update-check-and-installation-defaults.md)
- [Risk Register and Dependency Analysis](project/risks.md)
- [Development Backlog](project/backlog.md)
- [Release Readiness Criteria](project/release-readiness.md)

# Reference

- [Glossary](reference/glossary.md)
- [Source Register](reference/sources.md)
- [Documentation Conventions and Editorial Policy](reference/conventions.md)
