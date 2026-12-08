# Design Principles and Constraints

| Field | Value |
|---|---|
| Document ID | KOS-FND-04 |
| Version | 1.0.0 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-08 |

## 1. Purpose

This document states the principles that guide design decisions in the kulea OS project and the constraints within which the design operates. Principles are used to choose between alternatives and to review designs. Constraints are facts about the platform and the project that a design must respect. Requirements are stated in the KOS-REQ documents, not here.

## 2. Design principles

Each principle is followed by the review question that tests a design against it.

### DP-1 Build on the upstream system as released

The OpenBSD base system is installed and kept unmodified. Functions that OpenBSD provides are used through their documented interfaces: the installer and its customization hooks, `syspatch(8)`, `sysupgrade(8)`, `sysmerge(8)`, `pkg_add(1)`, `fw_update(8)`, `rcctl(8)`, and the configuration files described in the manual.

*Review question: does the design change, replace, or bypass anything that OpenBSD ships? If so, which documented interface was considered and why is it insufficient?*

### DP-2 Reuse before authoring

A function is implemented by the project only when no maintained upstream component provides it. Each component the project authors has a named purpose, a written specification, and a place in the component inventory ([KOS-ARC-01](../architecture/system.md), section 6).

*Review question: which existing component was evaluated for this function, and what does the new component cost to maintain across OpenBSD releases?*

### DP-3 Fewer parts

Among designs that meet the requirements, the design with fewer components, fewer running processes, fewer configuration sources, and fewer privileged code paths is preferred. A default application, a default service, or a setting is added only when a requirement calls for it.

*Review question: what can be removed from this design without failing a requirement?*

### DP-4 One clear workflow for each task

Each routine task has one graphical workflow, with one place in the interface. Interface text names the thing being changed and the consequence of the change. The interface does not offer a choice that the user has no basis to make. Where a choice has a safe default, the default is preselected and stated.

*Review question: can the person performing the task tell, at each step, what will happen next and how to go back?*

### DP-5 Safe defaults, explicit changes

The default configuration is the protective one. A change that reduces protection, erases data, or cannot be undone requires an explicit action that is distinct from routine confirmation, and the interface states the consequence before the action is taken.

*Review question: what is the worst outcome of accepting every default and every prompt in this workflow?*

### DP-6 Least privilege

Each process runs with the privileges its function requires and no more. Graphical applications run as the signed-in user. Operations that require elevated privilege are performed by a small, separate component that accepts a fixed set of validated requests ([KOS-SEC-03](../security/privilege-trust.md)). Components the project authors restrict themselves with `pledge(2)` and `unveil(2)`.

*Review question: which code runs with elevated privilege, what input does it accept, and who can supply that input?*

### DP-7 Transparent configuration

System state is held in the files and databases that OpenBSD documents. Graphical tools read that state from the system on every start and do not keep a separate copy that can diverge. A change made with a text editor or a command-line tool is reflected by the graphical tools, and a change made by a graphical tool is visible in the documented files.

*Review question: if the graphical tool is removed, does the system keep working, and can an administrator see and change everything the tool configured?*

### DP-8 Fail safe, stay recoverable

A workflow that changes the system is designed as a sequence of defined states with a defined outcome for failure in each state. A step is not reported as successful unless it completed and was checked. Interruption by power loss, a full disk, or a lost network connection leaves the system either in its previous state or in a state from which a documented procedure recovers.

*Review question: for each step, what state is the system in if power is lost immediately after it?*

### DP-9 Specify before implementing

Work proceeds from requirement to external design, internal design, implementation, and test. A component is implemented against a written specification, and its tests are derived from that specification. Security-critical workflows are specified as state machines with stated invariants before code is written ([KOS-SEC-04](../security/formal-methods.md)).

*Review question: which specification does this implementation satisfy, and which test demonstrates each specified behavior?*

### DP-10 Evidence before claims

A statement that hardware is supported, that a property holds, or that a feature works is published only with the evidence that supports it: a qualification record, a test result, a model-checking result, or a proof. The statement names the kind of evidence.

*Review question: what evidence supports each claim in this document, and what does that evidence not cover?*

### DP-11 Accessibility and localization from the start

Text presented to users is translatable. Workflows are operable from the keyboard. Components the project authors expose their interface to assistive technology through the platform accessibility interface. These properties are designed in and are verified for every release ([KOS-REQ-04](../requirements/accessibility-localization.md)).

*Review question: can this workflow be completed without a pointing device, at an enlarged text size, and in a language other than English?*

### DP-12 Privacy by default

Components the project authors transmit data only to perform the function the user requested, to the hosts documented for that function. They collect no usage data. Diagnostic information leaves the computer only when the user saves or sends it.

*Review question: which network connections does this component open, to which hosts, and carrying what data?*

### DP-13 Sustainable pace with upstream

The project tracks every OpenBSD release. Design choices that lengthen the time needed to adopt a new OpenBSD release are treated as costs, because the previous release stops receiving application security updates when the new release is published (section 3, PC-4).

*Review question: what work does this design add to each release adoption, and can that work be automated?*

## 3. Platform constraints

The following facts about the baseline platform shape the architecture. Each is a verified property of OpenBSD 8.0 or of the OpenBSD project's published policy, with its source. Constraints are re-verified for each baseline release ([KOS-ARC-02](../architecture/openbsd-integration.md), section 8).

| ID | Constraint | Consequence for kulea OS | Source |
|---|---|---|---|
| PC-1 | `syspatch(8)` applies binary patches only to official OpenBSD releases and is provided for amd64, arm64, and i386. | The base system is installed from unmodified official file sets, so that binary patches apply. | [S-MAN-SYSPATCH], [S-OB-80-ERRATA] |
| PC-2 | `sysupgrade(8)` installs only file sets whose checksum file is signed with the OpenBSD base key of the target release. Upgrades are supported from one release to the release immediately following. | Release upgrades use official file sets. Skipping a release is not supported. | [S-SRC-SYSUPGRADE], [S-OB-80-UPGRADE] |
| PC-3 | Security and reliability fixes for the base system are issued for the two most recent releases. | A kulea OS release has a base-system maintenance period bounded by OpenBSD's. | [S-OB-FAQ-FLAVORS], [S-OB-FAQ-SYSMGMT] |
| PC-4 | Security fixes for packaged software are backported only to the most recent release. Updated binary packages are provided for amd64 and i386. | Application security updates end for a release when the next OpenBSD release is published. On arm64 no updated binary packages are provided by OpenBSD. | [S-OB-FAQ-SYSMGMT], [S-OB-FAQ-PORTS], [S-MIR-STABLE-80], [S-MIR-STABLE-79] |
| PC-5 | A -current ports tree is not supported on a release or -stable base system. | Application versions newer than those of the release branch are not built on the release base. | [S-OB-FAQ-PORTS] |
| PC-6 | The OpenBSD installer runs from a RAM disk kernel and is customized through response files, site sets, `install.site`, and `rc.firsttime`. | The installation workflow is built on these interfaces. | [S-OB-FAQ-INSTALL], [S-MAN-AUTOINSTALL], [S-MAN-INSTALL-SITE] |
| PC-7 | The installer verifies file sets against a checksum file signed with the OpenBSD base key. Official installation images carry no such signature for their bundled sets, and the image itself is to be verified before use. | Installation media are signed as a whole and verified by the user before writing. The trust design is in KOS-SEC-06. | [S-SRC-INSTALL-SUB], [S-OB-FAQ-INSTALL] |
| PC-8 | In an unattended installation the disk encryption passphrase is supplied to the installer as plain text in the response file. | A response file that contains a passphrase exists only in memory and is never written to persistent storage. | [S-OB-75], [S-SRC-INSTALL-SUB] |
| PC-9 | Some device firmware is not distributed with OpenBSD for licensing reasons and is fetched by `fw_update(8)`. Firmware added to installation media is installed to the target disk and does not enable the device during installation. | Installation is completable without network access. Devices that need such firmware become usable after the first start of the installed system. | [S-OB-FAQ-INSTALL] |
| PC-10 | `doas(1)` requires a terminal for password authentication. | Graphical tools cannot obtain privilege by prompting through `doas`. A separate privilege design is required (ADR-0008). | [S-SRC-DOAS] |
| PC-11 | Full-disk encryption is provided by the `softraid(4)` CRYPTO discipline and is bootable on amd64 and arm64, among other platforms. Stacking of softraid disciplines is not supported. | Disk encryption is offered on both candidate architectures. Encryption and mirroring are not combined through stacking. | [S-OB-FAQ-DISK] |
| PC-12 | Audio recording and video recording are disabled by default and are enabled through the `kern.audio.record` and `kern.video.record` system controls. | Capture is a system-wide administrative setting. The product exposes it in Settings and keeps the default. | [S-OB-FAQ-MEDIA] |
| PC-13 | The X Window System is part of the base system as Xenocara. Wayland is provided through ports. | An X11 desktop depends only on base-system graphics. A Wayland desktop adds a dependency on packaged components. | [S-OB-80], [S-OB-79-CHANGES] |
| PC-14 | `vmd(8)` guests have no VGA device and require a serial console. | Graphical sessions are not testable in `vmd(8)` guests. Automated graphical tests need another hypervisor or physical machines. | [S-OB-FAQ-VMM] |
| PC-15 | Apple Silicon computers require a UEFI environment installed by a separate installer before OpenBSD starts, and the OpenBSD arm64 platform page lists M1 and M2 models. | Installation on these computers has a prerequisite outside kulea OS, and the supported model range is bounded by OpenBSD's. | [S-OB-ARM64] |
| PC-16 | OpenBSD publishes a release approximately every six months. | The project plans two release adoptions per year. | [S-OB-GOALS], [S-OB-FAQ-FLAVORS] |
| PC-17 | Code under the Apache License 2.0 is not accepted into OpenBSD. The ISC license is preferred for new code. | Contributions intended for OpenBSD are licensed under the ISC license, separately from kulea OS components (ADR-0022). | [S-OB-POLICY] |

Constraints that depend on evidence from the ports tree, the Rust toolchain, and desktop upstreams are listed in the architecture documents that use them: [KOS-ARC-03](../architecture/languages-toolchain.md), [KOS-ARC-04](../architecture/desktop.md), and [KOS-ARC-06](../architecture/packages-updates.md).

## 4. Project constraints

| ID | Constraint | Consequence |
|---|---|---|
| RC-1 | The project is planned for a small team. | The component inventory is bounded (DP-2, DP-3). Work that scales with the number of supported machines or packages is automated or declined. |
| RC-2 | The project owner holds final authority over scope, roadmap, and releases. | Decisions are recorded as ADRs and take effect on approval ([KOS-PMG-02](../project/decisions.md)). |
| RC-3 | Project documentation and source code comments are written in English. | Localized user documentation is derived from the English original. |
| RC-4 | Components the project authors are licensed under the Apache License 2.0 (ADR-0022). | Third-party code is admitted only under a compatible license ([KOS-OPS-06](../operations/licensing.md)). |
| RC-5 | The project does not operate infrastructure that receives data from installed systems (DP-12). | Quality information comes from qualification, testing, and reports that users choose to submit. |
| RC-6 | Hardware support is limited to what the baseline OpenBSD release supports. The project does not develop device drivers. | The qualified hardware list is a subset of OpenBSD's hardware support. Unsupported devices are reported upstream, not worked around. |

## 5. Applying the principles

1. Every design document and every ADR is reviewed against the review questions of section 2. The review result is recorded with the review.
2. When two principles conflict, the conflict is stated in the ADR for the decision, with the reasoning for the resolution. DP-1 and DP-5 take precedence over convenience of implementation.
3. A departure from a principle requires an ADR. A departure from DP-1 that modifies a file shipped by OpenBSD is additionally entered in the deviation register ([KOS-ARC-02](../architecture/openbsd-integration.md), section 6).
4. A design that conflicts with a platform constraint is not approved. If the constraint has changed in a newer OpenBSD release, the constraint table is updated first, with its source.

<!-- source-links -->
[S-MAN-AUTOINSTALL]: ../reference/sources.md#s-man-autoinstall
[S-MAN-INSTALL-SITE]: ../reference/sources.md#s-man-install-site
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MIR-STABLE-79]: ../reference/sources.md#s-mir-stable-79
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-OB-75]: ../reference/sources.md#s-ob-75
[S-OB-79-CHANGES]: ../reference/sources.md#s-ob-79-changes
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-80-ERRATA]: ../reference/sources.md#s-ob-80-errata
[S-OB-80-UPGRADE]: ../reference/sources.md#s-ob-80-upgrade
[S-OB-ARM64]: ../reference/sources.md#s-ob-arm64
[S-OB-FAQ-DISK]: ../reference/sources.md#s-ob-faq-disk
[S-OB-FAQ-FLAVORS]: ../reference/sources.md#s-ob-faq-flavors
[S-OB-FAQ-INSTALL]: ../reference/sources.md#s-ob-faq-install
[S-OB-FAQ-MEDIA]: ../reference/sources.md#s-ob-faq-media
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-OB-FAQ-SYSMGMT]: ../reference/sources.md#s-ob-faq-sysmgmt
[S-OB-FAQ-VMM]: ../reference/sources.md#s-ob-faq-vmm
[S-OB-GOALS]: ../reference/sources.md#s-ob-goals
[S-OB-POLICY]: ../reference/sources.md#s-ob-policy
[S-SRC-DOAS]: ../reference/sources.md#s-src-doas
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-SYSUPGRADE]: ../reference/sources.md#s-src-sysupgrade
