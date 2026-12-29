# Hardware Support Requirements

| Field | Value |
|---|---|
| Document ID | KOS-REQ-03 |
| Version | 1.0.3 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document defines how kulea OS states hardware support: the support tiers and their qualification criteria, the platforms that are eligible for each tier, the reference machines, and the hardware requirements (`HW-NNN`) that a machine meets to be listed in a tier. The procedure that produces the evidence is defined in [KOS-OPS-03](../operations/hardware-qualification.md).

Two rules govern every statement about hardware.

1. Support is stated per model and per kulea OS release, on the basis of an executed qualification record (DP-10). That OpenBSD starts on a machine is a precondition for qualification and is not a support statement.
2. kulea OS supports only hardware that the baseline release supports. The project does not develop device drivers (RC-6).

No machine has been qualified at the date of this document. The tier assignments in section 4 state the highest tier for which a platform is eligible. They are not statements that any machine is supported.

## 2. Terms

| Term | Meaning |
|---|---|
| Platform | A combination of processor architecture and machine family, for example amd64 personal computers with UEFI firmware. |
| Model | One hardware configuration of one product, identified by manufacturer, product name, and the identifiers of its processor, graphics device, wireless adapter, and storage controller. |
| Reference machine | A model that the project holds and qualifies for every release. |
| Qualification record | The dated result of the qualification procedure of KOS-OPS-03 for one model and one release. |
| Qualified hardware list | The list of models with their tier, limitations, and qualification record, published with each release (HW-016). |

## 3. Support tiers

### 3.1 Definitions

| Tier | Name | Statement made to users |
|---|---|---|
| Tier 1 | Supported | Every function specified for the product was qualified on this model for this release series. A regression on this model blocks a release. |
| Tier 2 | Limited | Installation and the core functions were qualified on this model for this release series. The listed limitations apply. |
| Tier 3 | Experimental | The product was started on this model by the documented procedure. Functions may be missing, including software updates. No commitment is made. |
| Unsupported | — | The model or platform is not qualified, or is known not to meet the criteria of Tier 3. |

### 3.2 Qualification criteria

A model is assigned the highest tier whose criteria it meets in full.

| Criterion | Tier 1 | Tier 2 | Tier 3 |
|---|---|---|---|
| Hardware requirements | Every `HW` requirement with keyword MUST that applies to the model passes. | HW-001, HW-002, HW-003, HW-010, HW-011, and at least one of HW-005 and HW-007 pass. Every other failed or untested requirement is listed as a limitation. | HW-001 passes with the installation path documented for the platform, and a graphical session starts. |
| Acceptance tests | All acceptance test groups of KOS-REQ-05 pass on the model. | AT-INS, AT-FBS, AT-ACC, AT-SWM, and AT-UPD pass on the model. | None required. |
| Software updates for the architecture | OpenBSD provides base patches and updated binary packages for the architecture of the model. | As Tier 1. | Not required. The absence is stated on the qualified hardware list. |
| Installation path | The Installer. | The Installer. | The Installer or the standard installer path (FR-INS-020). |
| Evidence | A qualification record produced by the project on hardware that the project holds, on the release candidate proposed for approval. For a later release of the same release series, the record is renewed under KOS-PMG-05, section 4.12. | A qualification record for the release series, produced by the project or submitted by a third party and reviewed under KOS-OPS-03. | A qualification record or a documented procedure with its date and baseline release. |
| Effect of a failed requirement | The release is blocked until the failure is corrected or the model is moved to a lower tier with project-owner approval. | The failure is added to the limitations of the model, or the model is moved to a lower tier. | None. |
| Platform ceiling | The platform is eligible for Tier 1 (section 4). | The platform is eligible for Tier 2 or higher. | The platform is eligible for Tier 3 or higher. |

**Virtual machines.** A virtual machine whose display is the frame buffer of its firmware cannot meet HW-003. For a virtual machine, HW-003 is not applicable to Tier 2, and the entry on the qualified hardware list states the limitation that the session is rendered without hardware acceleration. The requirements for wireless networking, suspend, hibernation, and battery are likewise not applicable (section 4).

### 3.3 Changing a tier

1. The tier of a model is assigned by the qualification procedure and recorded on the qualified hardware list.
2. The highest tier for which a platform is eligible is an architectural decision (ADR-0003). A change requires a new or superseding ADR and project-owner approval.
3. A model whose qualification record is older than the current release series is removed from Tier 1 and Tier 2 until it is qualified again.

## 4. Platform eligibility

The table states the highest tier for which each proposed platform is eligible at the OpenBSD 8.0 baseline, with the facts that determine it. Eligibility is re-evaluated for each baseline release ([KOS-ARC-02](../architecture/openbsd-integration.md), section 8).

| Platform | Highest eligible tier | Determining facts at OpenBSD 8.0 | Source |
|---|---|---|---|
| amd64 computers with UEFI firmware and Intel or AMD integrated or discrete graphics | Tier 1 | Kernel mode setting drivers for Intel and AMD graphics are part of the kernel. OpenBSD provides base patches and updated binary packages for amd64. | [S-SRC-GENERIC-AMD64], [S-MAN-SYSPATCH], [S-MIR-STABLE-80] |
| amd64 computers whose only graphics device is an NVIDIA device | Tier 3 | The kernel has no driver for NVIDIA graphics devices, so the display has no kernel mode setting. The X sets contain the X driver `nv` for NVIDIA devices. Whether the X server uses it or the firmware frame buffer on such a computer, and with what acceleration, has not been observed (record of VT-039, section 10). | [S-SRC-TREE], [S-MAN-EFIFB] |
| amd64 virtual machines | Tier 2 | The requirements for wireless networking, suspend, hibernation, and battery do not apply to a virtual machine. `vmd(8)` guests have no graphical console (PC-14), so qualification uses hypervisors that provide one. | [S-OB-FAQ-VMM] |
| arm64 Apple Silicon computers (M1 and M2 families listed by OpenBSD) | Tier 3 | OpenBSD does not provide updated binary packages for arm64 (PC-4). The graphics driver provides kernel mode setting without a driver for the graphics processor. A UEFI environment installed by a separate installer is a prerequisite (PC-15). The source tree contains no driver for the internal camera or the fingerprint sensor. The wireless driver's manual states that its firmware is outdated and contains known vulnerabilities. | [S-MIR-STABLE-80], [S-MAN-APLDRM], [S-SRC-TREE], [S-OB-ARM64], [S-MAN-BWFM] |
| arm64 Raspberry Pi 4 Model B, Raspberry Pi 400, Compute Module 4 | Tier 3 | OpenBSD does not provide updated binary packages for arm64 (PC-4). The kernel configuration contains no graphics driver for these boards other than the firmware frame buffer, and no driver for onboard or HDMI audio. The onboard wireless adapter uses the driver whose manual states that its firmware is outdated and contains known vulnerabilities. | [S-MIR-STABLE-80], [S-SRC-GENERIC-ARM64], [S-MAN-SIMPLEFB], [S-MAN-BWFM] |
| arm64 Raspberry Pi 5 | Unsupported | The release notes of OpenBSD 7.8 announce support for this board "with console on serial port". The release notes of OpenBSD 7.9 and 8.0 do not mention the board. | [S-OB-78], [S-OB-79], [S-OB-80] |
| arm64 Raspberry Pi 3 | Unsupported | Not evaluated. The graphics and audio facts stated for Raspberry Pi 4 apply. | [S-SRC-GENERIC-ARM64] |
| Other arm64 machines and all other architectures | Unsupported | Outside the architectures selected in ADR-0003 (NG-13). | — |

Consequences:

1. amd64 is the only architecture on which a kulea OS release can meet objective O-4 (timely, verifiable updates) with OpenBSD's own package updates.
2. On arm64, the product is offered only as Tier 3, with the standard installer path and with the statement that packaged applications do not receive security updates between OpenBSD releases.
3. The niri profile requires kernel mode setting with hardware-accelerated rendering ([S-NIRI-WIKI]). It is therefore not available on platforms whose display is a firmware frame buffer.

Conditions under which arm64 platforms become eligible for a higher tier are recorded in ADR-0003.

## 5. Limits that apply to every platform

The following functions are not provided by the baseline release on any platform. They are stated as limitations on the qualified hardware list and in the user guide (FR-DOC-004). None of them is a defect of a particular model.

| Function | State at OpenBSD 8.0 | Source |
|---|---|---|
| Bluetooth | The base system contains no Bluetooth stack and no Bluetooth drivers. | [S-SRC-TREE], [S-OB-56] |
| UEFI Secure Boot | The boot loaders are not signed for Secure Boot, and the source tree contains no Secure Boot support. Secure Boot is turned off in the firmware settings before installation. | [S-SRC-TREE] |
| Trusted Platform Module | The driver saves the module state before suspend. It provides no interface for sealing keys or for measured boot. | [S-MAN-TPM] |
| Wireless networks that require WPA3 (SAE) only | The wireless stack does not implement SAE. Networks that also offer WPA2 are joined with WPA2. | [S-SRC-NET80211], [S-MAN-IFCONFIG] |
| Wireless networks with enterprise authentication (802.1X) | Not provided by the base system. A packaged supplicant is required. | [S-MAN-IFCONFIG], [S-PORTS-WPA-SUPPLICANT] |
| 802.11ax operation | Basic 802.11ax support was added to the wireless stack in OpenBSD 7.9. The driver for current Intel adapters states that it supports none of the 802.11ax capabilities of the adapters, which therefore operate in 802.11ac mode or lower. | [S-OB-79], [S-MAN-IWX] |
| USB4 and Thunderbolt device tunnelling | The host interface driver does not implement a connection manager. | [S-MAN-NHI] |
| Fingerprint readers | The base system contains no driver. The packages of OpenBSD 8.0 contain a library that drives fingerprint readers from user space and a sign-in method that uses it (`libfprint`, `fprintd`, `login_fingerprint`). Their operation has not been observed. kulea OS does not provide sign-in with a fingerprint: no requirement and no decision of the project uses these packages. | [S-SRC-TREE], [S-PORTS-TREE] |
| NTFS with write access and exFAT in the kernel | Not part of the kernel of the baseline release. Its amd64 kernel contains read-only NTFS code, and its arm64 kernel contains none. NTFS is accessed with a packaged FUSE driver. exFAT is not supported in the default configuration (FR-FIL-004, ADR-0031). | [S-SRC-KERNCONF], [S-PORTS-FUSE] |

## 6. Reference machines

1. The project holds a reference set of physical machines and one virtual reference machine. Tier 1 qualification is executed on each physical machine of the set for the release candidate proposed for approval (KOS-PMG-05, section 3). The automated acceptance suite is executed on the virtual reference machine for every release candidate (HW-015).
2. The reference set contains at least three physical models for the first general release, covering at least: one portable computer with Intel graphics and an Intel wireless adapter, one portable computer with AMD graphics, and one desktop computer with wired networking and an external display.
3. The virtual reference machine is a QEMU virtual machine with UEFI firmware whose configuration is fixed in KOS-OPS-03. It is the platform for automated tests. It is listed in Tier 2 under the rule for virtual machines in section 3.2.
4. The selection of the models is a project-owner decision recorded on the qualified hardware list. Selection criteria: the model is supported by the baseline release without packaged drivers, its firmware is redistributable or available through `fw_update(8)`, and the model is obtainable for at least the planned life of two kulea OS release series.

## 7. Hardware requirements

Each requirement is evaluated per model by the item of the qualification procedure named in its acceptance criterion. "Passes" means that the item passes on the model for the release under qualification.

### HW-001 Start and installation

- **Statement:** A qualified model MUST start the installation media from a USB storage device through its UEFI firmware and MUST start the installed system from its internal storage, with and without disk encryption.
- **Priority:** P1
- **Rationale:** UC-01. Starting and installing is the precondition of every other function.
- **Dependencies:** ADR-0003, ADR-0012, ADR-0013
- **Acceptance criterion:** Qualification item Q-BOOT passes: the media start, both installation variants complete, and each installed system starts to the sign-in screen ten times in succession.
- **Verification:** D, T

### HW-002 Processor and memory

- **Statement:** On a qualified model, the installed system MUST operate every processor core that the default policy of the baseline release enables, MUST load the processor microcode update that `fw_update(8)` provides for the model, MUST report the installed memory, and MUST sustain a 30-minute full processor load without an unplanned shutdown.
- **Priority:** P1
- **Rationale:** Processor, memory, and thermal behavior underlie all use cases. The baseline release does not schedule processes on some classes of processor core by default (`hw.blockcpu`), and that default is kept (NFR-SEC-010) ([S-MAN-SYSCTL2]).
- **Dependencies:** NFR-SEC-010
- **Acceptance criterion:** Qualification item Q-CPU passes.
- **Verification:** D, T

### HW-003 Graphics

- **Statement:** On a qualified model, a kernel mode setting driver MUST attach to the graphics device, the internal or primary display MUST operate at its native resolution, and the desktop session MUST use hardware-accelerated rendering.
- **Priority:** P1
- **Rationale:** UC-05. A session rendered in software on a firmware frame buffer does not control resolution, external displays, or brightness, and consumes processor time for drawing.
- **Dependencies:** ADR-0009, FR-DSK-006
- **Acceptance criterion:** Qualification item Q-GFX passes: the system message buffer shows the mode setting driver attached, the session reports the native resolution, and the renderer reported by the graphics library is not a software rasterizer.
- **Verification:** D, T

### HW-004 Display outputs and backlight

- **Statement:** On a qualified model, each external display connector MUST drive an external display in mirrored and in extended arrangement, connection and removal of a display MUST be detected while the session runs, the arrangement MUST be restored after resume, and the brightness of an internal display MUST be adjustable from the keyboard and from a control of the desktop session.
- **Priority:** P1
- **Rationale:** FR-DSK-006. Presenting on an external display and adjusting brightness are routine tasks.
- **Dependencies:** FR-DSK-006, HW-003
- **Acceptance criterion:** Qualification item Q-DISP passes for every connector type of the model.
- **Verification:** D

### HW-005 Wireless networking

- **Statement:** On a qualified model with a wireless adapter, the adapter MUST scan, MUST join a WPA2 network with a passphrase in the 2.4 GHz and the 5 GHz band, MUST hold the association during a 30-minute data transfer, and MUST rejoin the network within 30 seconds after resume.
- **Priority:** P1
- **Rationale:** UC-04. Wireless networking is the primary connection of a portable computer.
- **Dependencies:** ADR-0014, FR-NET-002, FR-NET-003, HW-014
- **Acceptance criterion:** Qualification item Q-WIFI passes against the reference access point configuration of KOS-OPS-03.
- **Verification:** D, T

### HW-006 Audio

- **Statement:** On a qualified model, audio playback MUST work through the internal speakers and through the headphone connector, volume and mute MUST be controllable from the keyboard and from the desktop, and the internal microphone MUST record when audio recording is enabled.
- **Priority:** P1
- **Rationale:** FR-DSK-005 and FR-SEC-004.
- **Dependencies:** ADR-0016, FR-DSK-005
- **Acceptance criterion:** Qualification item Q-AUDIO passes.
- **Verification:** D

### HW-007 Wired networking

- **Statement:** On a qualified model with an Ethernet port, the port MUST detect link, MUST obtain an address automatically, MUST negotiate the highest speed common to the port and the reference switch, and MUST complete the reference data transfer without error.
- **Priority:** P1
- **Rationale:** FR-NET-001.
- **Dependencies:** ADR-0014, FR-NET-001
- **Acceptance criterion:** Qualification item Q-ETH passes.
- **Verification:** D, T

### HW-008 Suspend, resume, and power

- **Statement:** A qualified portable model MUST complete 20 consecutive cycles of suspend and resume with display, keyboard, pointing device, audio, and network operating after each resume, MUST suspend when the lid is closed, MUST report battery charge and power source, and every qualified model MUST complete shutdown and restart from the session.
- **Priority:** P1
- **Rationale:** FR-DSK-003, FR-DSK-008, and FR-DSK-009. Unreliable resume causes loss of work, so it is qualified by repetition.
- **Dependencies:** ADR-0008, FR-DSK-008, FR-DSK-009, NFR-SEC-009
- **Acceptance criterion:** Qualification item Q-POWER passes, including the screen-lock check of NFR-SEC-009 on every resume.
- **Verification:** D, T

### HW-009 Hibernation

- **Statement:** A qualified portable model SHOULD complete five consecutive cycles of hibernation and resume, with and without disk encryption.
- **Priority:** P1
- **Rationale:** Hibernation preserves a session when the battery is exhausted (FR-DSK-009). It depends on firmware behavior that varies between models, and on arm64 it is first provided in OpenBSD 8.0 ([S-OB-80]).
- **Dependencies:** ADR-0013, FR-DSK-009
- **Acceptance criterion:** Qualification item Q-HIB passes, or the model is listed with the limitation that hibernation is not qualified.
- **Verification:** D

### HW-010 Storage

- **Statement:** On a qualified model, the internal storage device MUST be usable as the installation target with and without disk encryption, and MUST complete the reference write, synchronize, and read-back test without error.
- **Priority:** P1
- **Rationale:** UC-01 and NFR-REL-001.
- **Dependencies:** ADR-0013
- **Acceptance criterion:** Qualification item Q-STOR passes.
- **Verification:** D, T

### HW-011 USB and input devices

- **Statement:** On a qualified model, every USB port MUST operate a keyboard, a pointing device, and a storage device connected while the system runs, and the internal keyboard and pointing device MUST operate at the sign-in screen and in the session, including two-finger scrolling on a touchpad.
- **Priority:** P1
- **Rationale:** UC-05 and UC-09.
- **Dependencies:** ADR-0031, FR-FIL-002
- **Acceptance criterion:** Qualification item Q-USB passes for every port of the model.
- **Verification:** D

### HW-012 Camera

- **Statement:** On a qualified model with an internal camera, the camera SHOULD deliver video to the default browser when video recording is enabled.
- **Priority:** P1
- **Rationale:** Video calls in the browser are a common use of a portable computer. Camera support depends on the device class of the camera.
- **Dependencies:** ADR-0016, FR-SEC-004
- **Acceptance criterion:** Qualification item Q-CAM passes, or the model is listed with the limitation that the camera is not qualified.
- **Verification:** D

### HW-013 Statement of unavailable functions

- **Statement:** The qualified hardware list and the hardware summary of the Installer MUST state, for each model, the functions of section 5 that the model's hardware offers and the baseline release does not provide.
- **Priority:** P1
- **Rationale:** A person learns before installation that, for example, a Bluetooth device will not work (DP-10, FR-INS-003).
- **Dependencies:** FR-INS-003, FR-DOC-004
- **Acceptance criterion:** For each reference machine, the hardware summary lists each device of the section 5 classes that is present in the machine, and the qualified hardware list entry repeats them.
- **Verification:** T, I

### HW-014 Firmware

- **Statement:** For a qualified model, every firmware file that the qualified functions require MUST be either present on the installation media under NFR-LIC-003 or obtainable by `fw_update(8)`, and the qualification record MUST list each file with its source.
- **Priority:** P1
- **Rationale:** PC-9. A function that depends on firmware that cannot be obtained is not qualified.
- **Dependencies:** NFR-LIC-003, FR-INS-014, FR-FBS-003
- **Acceptance criterion:** The qualification record lists the firmware packages reported by `fw_update(8)` for the model, and an installation without network access followed by the firmware step of the Setup Assistant results in all listed firmware installed.
- **Verification:** T, I

### HW-015 Virtual reference machine

- **Statement:** Every release MUST install and pass the automated acceptance tests on the virtual reference machine defined in KOS-OPS-03.
- **Priority:** P1
- **Rationale:** Automated tests of graphical workflows require a platform with a graphical console that the continuous integration system controls (PC-14).
- **Dependencies:** ADR-0019, KOS-OPS-02
- **Acceptance criterion:** The automated acceptance suite passes on the virtual reference machine for the release candidate.
- **Verification:** T

### HW-016 Qualified hardware list

- **Statement:** Each release MUST be published with a qualified hardware list that states, for every listed model, its identification, its tier, its limitations, the date of its qualification record, and the baseline release.
- **Priority:** P1
- **Rationale:** Objective O-5.
- **Dependencies:** KOS-OPS-03, FR-DOC-004
- **Acceptance criterion:** The published list contains the required fields for every model, and every Tier 1 and Tier 2 entry refers to a qualification record of the current release series.
- **Verification:** I

### HW-017 Detection of devices without a driver

- **Statement:** The hardware summary of the Installer and the Hardware Report MUST list every device that the kernel reports as not configured.
- **Priority:** P1
- **Rationale:** A device without a driver is visible to the user before installation and in a problem report (FR-INS-003, FR-TRB-001).
- **Dependencies:** FR-INS-003, FR-TRB-001
- **Acceptance criterion:** On a test machine with a device known to have no driver, the summary and the report list that device with its bus identifiers.
- **Verification:** T

## 8. Qualification areas and requirements

The table maps the qualification areas that the project evaluates to the requirements and qualification items.

| Area | Requirement | Qualification item |
|---|---|---|
| Processor | HW-002 | Q-CPU |
| Graphics processor and acceleration | HW-003 | Q-GFX |
| Display output | HW-004 | Q-DISP |
| Wireless networking | HW-005 | Q-WIFI |
| Wired networking | HW-007 | Q-ETH |
| Audio | HW-006 | Q-AUDIO |
| Bluetooth | HW-013 (limitation statement) | Q-LIMITS |
| Storage | HW-001, HW-010 | Q-BOOT, Q-STOR |
| USB | HW-011 | Q-USB |
| Suspend and resume | HW-008, HW-009 | Q-POWER, Q-HIB |
| Power management | HW-002, HW-008 | Q-CPU, Q-POWER |
| Camera | HW-012 | Q-CAM |
| Firmware | HW-014 | Q-FW |

## 9. Summary

| Keyword | P1 | P2 | P3 | Total |
|---|---|---|---|---|
| MUST | 15 | 0 | 0 | 15 |
| SHOULD | 2 | 0 | 0 | 2 |
| Total | 17 | 0 | 0 | 17 |

<!-- source-links -->
[S-MAN-APLDRM]: ../reference/sources.md#s-man-apldrm
[S-MAN-BWFM]: ../reference/sources.md#s-man-bwfm
[S-MAN-EFIFB]: ../reference/sources.md#s-man-efifb
[S-MAN-IFCONFIG]: ../reference/sources.md#s-man-ifconfig
[S-MAN-IWX]: ../reference/sources.md#s-man-iwx
[S-MAN-NHI]: ../reference/sources.md#s-man-nhi
[S-MAN-SIMPLEFB]: ../reference/sources.md#s-man-simplefb
[S-MAN-SYSCTL2]: ../reference/sources.md#s-man-sysctl2
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MAN-TPM]: ../reference/sources.md#s-man-tpm
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-NIRI-WIKI]: ../reference/sources.md#s-niri-wiki
[S-OB-56]: ../reference/sources.md#s-ob-56
[S-OB-78]: ../reference/sources.md#s-ob-78
[S-OB-79]: ../reference/sources.md#s-ob-79
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-ARM64]: ../reference/sources.md#s-ob-arm64
[S-OB-FAQ-VMM]: ../reference/sources.md#s-ob-faq-vmm
[S-PORTS-FUSE]: ../reference/sources.md#s-ports-fuse
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-PORTS-WPA-SUPPLICANT]: ../reference/sources.md#s-ports-wpa-supplicant
[S-SRC-GENERIC-AMD64]: ../reference/sources.md#s-src-generic-amd64
[S-SRC-GENERIC-ARM64]: ../reference/sources.md#s-src-generic-arm64
[S-SRC-KERNCONF]: ../reference/sources.md#s-src-kernconf
[S-SRC-NET80211]: ../reference/sources.md#s-src-net80211
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
