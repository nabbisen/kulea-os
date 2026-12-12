# ADR-0003: Target architectures and hardware support tiers

| Field | Value |
|---|---|
| Decision ID | ADR-0003 |
| Title | Target architectures and hardware support tiers |
| Status | Accepted |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Verified |
| Decision gate | G0 |
| Decision date | 2026-12-08 |
| Conditions | None. VT-034 and VT-035 follow the decision (section 8). |
| Result of VT-039 | 2026-12-12: the kernel of OpenBSD 8.0 has no driver for NVIDIA graphics devices, as fact 5 states. The X sets contain the X driver `nv` for NVIDIA devices, so the last sentence of fact 5 is not shown for such a computer: whether its display operates on the firmware frame buffer has not been observed. The limit to Tier 3 rests on the absence of kernel mode setting and is not affected (record of VT-039, section 10). |

## 1. Context

kulea OS states hardware support per model and per release, in the tiers defined in [KOS-REQ-03](../requirements/hardware.md), section 3. Two questions need a decision before hardware work is planned: for which processor architectures the project builds, tests, and publishes the product, and which tier a platform of each architecture can reach. The answers fix the number of build targets of every release, the reference machines that the project holds, and the statement that the project makes to the owner of a given computer.

OpenBSD 8.0 lists 13 platforms as officially supported ([S-OB-PLAT]). Current desktop and portable computers belong to two of them, amd64 and arm64. The original project drafts name amd64 computers, Apple computers with M1 and M2 processors, and Raspberry Pi boards as targets.

The following facts bear on the choice. They describe OpenBSD 8.0 as published and the source trees examined on 2026-12-05. No kulea OS component exists and no qualification run has been executed at the date of this document.

1. **Meaning of platform support in OpenBSD.** The platform list defines official support as follows: "the release install media is known to work, that the architecture can self-compile itself, and that most of the basic tools exist on the architecture" ([S-OB-PLAT]). This is a statement about the base system of an architecture. It is not a statement about the graphics, audio, wireless, or power functions of a particular machine.
2. **Base patches.** Binary patches for the base system, applied with `syspatch(8)`, are published for amd64, arm64, and i386 ([S-MAN-SYSPATCH], [S-OB-80-ERRATA], [S-MIR-SYSPATCH-80]).
3. **Updated packages.** Updated binary packages for a release are published for amd64 and i386 only ([S-OB-FAQ-SYSMGMT]). The directory of updated packages for OpenBSD 8.0 contains the subdirectories `amd64` and `i386`, and a request for an `aarch64` subdirectory is answered with an error. The same holds for OpenBSD 7.9 ([S-MIR-STABLE-80], [S-MIR-STABLE-79]). On 2026-12-05, less than seven weeks after the release, the amd64 directory held 386 packages apart from debug packages, among them updated versions of the two Firefox packages, of Chromium, and of Thunderbird. The release package index lists `firefox-esr-153.4.0` for both architectures, and the updated packages for amd64 contain `firefox-esr-153.8.0` ([S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64], [S-MIR-STABLE-80]). On arm64 the release package remains the only binary package of that browser until the next OpenBSD release.
4. **Release packages and toolchain.** The release package indexes contain 13,060 entries for amd64 and 12,907 for arm64, and the candidate default applications are present in both ([S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64]). The Rust toolchain is packaged for aarch64, amd64, riscv64, and sparc64, and not for i386 ([S-PORTS-ARCH-DEFINES]). The Firefox and Thunderbird ports build only for amd64, aarch64, and riscv64, and the LibreOffice port only for amd64 and aarch64 ([S-PORTS-BROWSERS], [S-PORTS-MAIL], [S-PORTS-OFFICE]).
5. **Graphics on amd64.** The amd64 kernel configuration enables kernel mode setting drivers for Intel, AMD, and ATI Radeon graphics devices and no other mode setting driver ([S-SRC-GENERIC-AMD64]). The source tree contains no driver for NVIDIA graphics devices ([S-SRC-TREE]). A display without such a driver operates on the frame buffer that the firmware provides ([S-MAN-EFIFB]).
6. **Apple Silicon computers.** The arm64 platform page lists models with processors of the M1 and M2 families and no later family. It states: "Apple systems need to have a UEFI environment installed before OpenBSD can be booted", and it names a separate installer of another project as the means ([S-OB-ARM64]). The installation script keeps the existing EFI System Partition on Apple hardware and takes the firmware of the wireless adapter from that partition ([S-SRC-INSTALL-MD-ARM64], [S-OB-71]). The graphics driver "provides kernel mode setting (KMS) functionality", and the source tree contains no driver for the graphics processor ([S-MAN-APLDRM], [S-SRC-TREE]). The source tree contains no driver for the internal camera or the fingerprint sensor ([S-SRC-TREE]).
7. **Raspberry Pi boards.** The arm64 platform page lists Raspberry Pi 3, 3 Model B+, 4, 400, Compute Module 4, and 5. It states that the boards require closed, redistributable files on the system disk to start, and that some models, for example the Raspberry Pi 400, are started with a UEFI firmware other than the boot loader on the installation media ([S-OB-ARM64]). The Raspberry Pi section of the arm64 kernel configuration contains no graphics driver and no audio driver, so that the display is the frame buffer set up by the firmware ([S-SRC-GENERIC-ARM64], [S-MAN-SIMPLEFB]). Support for the Raspberry Pi 5 was added in OpenBSD 7.8 "with console on serial port" ([S-OB-78]).
8. **Wireless adapters on both arm64 platform families.** Apple Silicon computers and Raspberry Pi boards use `bwfm(4)` for the onboard wireless adapter ([S-OB-71], [S-OB-70]). The release notes name the Raspberry Pi 3 Model B+, and the adapter of each Raspberry Pi 4 model is identified by VT-035. The manual of the driver states: "The firmware is outdated and contains known vulnerabilities." ([S-MAN-BWFM]).
9. **Installer differences.** The installation script asks whether the display manager is to be started only on architectures that set a variable for it. The amd64 installer sets it and the arm64 installer does not ([S-SRC-INSTALL-SUB], [S-SRC-INSTALL-MD-AMD64], [S-SRC-INSTALL-MD-ARM64]). Guided disk encryption is offered by the installer of both architectures ([S-OB-73], [S-OB-74]).

The table summarizes the properties that a general-purpose desktop release needs from an architecture.

| Property at OpenBSD 8.0 | amd64 | arm64 | i386 | Other platforms |
|---|---|---|---|---|
| Binary patches for the base system | Yes | Yes | Yes | No |
| Updated binary packages | Yes | No | Yes | No |
| Packaged Rust toolchain | Yes | Yes | No | riscv64 and sparc64 only |
| Candidate default browser, email client, and office suite as packages | Yes | Yes | No | Browser and email client on riscv64 |

amd64 is the only architecture for which all four properties hold.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| O-4, FR-UPD-004, FR-UPD-005 | Application updates are delivered through the Update Manager from OpenBSD's updated packages. An architecture without them cannot meet the objective. |
| O-5, DP-10 | Hardware support is stated per model on the basis of executed qualification. A platform is not stated as supported because OpenBSD starts on it. |
| [KOS-REQ-03](../requirements/hardware.md), sections 3 and 4 | The tier criteria name the availability of base patches and updated packages for the architecture as a criterion of Tier 1 and Tier 2. The platform ceiling of each tier is set by this decision. |
| HW-001, HW-003, HW-004, HW-006 | Start and installation, mode setting with accelerated rendering, display outputs, and audio are requirements of the higher tiers that the arm64 platform families do not meet at this baseline. |
| HW-015, HW-016 | Every release passes the automated tests on the virtual reference machine and is published with a qualified hardware list. |
| FR-INS-020 | The standard installer path is the installation path of Tier 3 platforms. |
| NG-4, NG-13 | The project does not rebuild or independently update packaged applications, and it does not support architectures other than those selected here. |
| RC-1, RC-6 | The project is planned for a small team, and it does not develop device drivers. |
| SC-3, DP-13 | A release for each OpenBSD release is published within the release alignment objective ([KOS-OPS-01](../operations/build-release.md), section 3). Each additional architecture adds a build, a qualification run, and a set of artifacts to that period. |
| PC-1, PC-4, PC-15 | The platform constraints that record facts 2, 3, and 6 of section 1. |

## 3. Alternatives considered

**A. amd64 for Tier 1 and Tier 2, arm64 limited to Tier 3.** The project builds, qualifies, and publishes every release for amd64. Apple Silicon computers of the M1 and M2 families and the Raspberry Pi 4 family are eligible for Tier 3 only: a documented installation by the standard installer path, a list of the functions that operate, a statement of what is missing, and no commitment. The decision records the conditions under which an arm64 platform becomes eligible for a higher tier.

**B. amd64 and arm64 Apple Silicon as equal first-class targets.** Both architectures are eligible for Tier 1 and Tier 2. Every release is built, qualified, and published for both, and the reference set contains Apple Silicon computers. This is the direction of the original drafts, which name amd64 computers and Apple computers with M1 and M2 processors as primary targets together with Raspberry Pi boards. One draft assigns Apple Silicon computers and the Raspberry Pi 4 to a second tier and the Raspberry Pi 5 to an experimental tier.

**C. amd64 only, with no statement about arm64.** The project builds and qualifies for amd64 and publishes nothing about other architectures. Every arm64 machine is Unsupported.

**D. arm64 as a supported target with application updates built by the project.** As alternative B, with the missing updated packages supplied by the project: the project builds updated versions of the affected applications for arm64 from the stable branch of the ports tree and publishes them in its own repository.

Doing nothing is not an alternative. Without a decision, the build targets, the reference machines, and the content of the qualified hardware list are undefined.

## 4. Technical and security evaluation

| Criterion | A | B | C | D |
|---|---|---|---|---|
| Application updates on every Tier 1 and Tier 2 platform (O-4) | Met. amd64 receives OpenBSD's updated packages. | Not met on arm64 (fact 3). | Met. | Met only by building packages in the project. |
| Graphics requirement HW-003 on every Tier 1 and Tier 2 platform | Met on amd64 with Intel and AMD graphics (fact 5), subject to qualification per model. | Not met on Apple Silicon computers and on Raspberry Pi boards (facts 6 and 7). | As A. | As B. |
| Installation with the product's media alone | Met on amd64. | Not met on Apple Silicon computers (fact 6). | Met. | As B. |
| Conformance with the distribution model (NG-4, ADR-0004) | Yes. | Yes. | Yes. | No. |
| Architectures to build, sign, and qualify per release | One with a commitment. | Two. | One. | Two, and a continuous package build service. |
| Statement to owners of arm64 computers (DP-10) | A verified Tier 3 statement with the missing functions. | A support statement that the evidence does not carry. | None. | As B for hardware. |

**Alternative A.** On amd64 every property of the table in section 1 holds. Whether a given model reaches Tier 1 is decided by its qualification record, not by this decision. Two limits within amd64 are part of the eligibility table of [KOS-REQ-03](../requirements/hardware.md), section 4: a computer whose only graphics device is an NVIDIA device is eligible for Tier 3, and virtual machines are eligible for Tier 2. A third limit follows from HW-001, which requires a start through UEFI firmware: a computer that starts only through legacy BIOS firmware does not meet the requirement of any tier.

On arm64 the Tier 3 statement of KOS-REQ-03, section 3.1, describes the verified situation: the product was started by the documented procedure, functions may be missing, including software updates, and no commitment is made. The security consequence is stated to the user and is not removed: on an arm64 computer the browser and the email client keep the versions of the OpenBSD release until the next OpenBSD release, while fixes for them are published for amd64 in the meantime (fact 3). Patches for the base system are available on arm64 (fact 2). The wireless firmware statement of fact 8 applies in addition.

**Alternative B.** Three criteria of Tier 1 and Tier 2 fail on arm64 at this baseline, each on verified facts.

1. The criterion "software updates for the architecture" fails (fact 3). A general-purpose desktop whose browser receives no security fixes for up to six months contradicts objective O-4 and the application update policy of ADR-0004.
2. HW-003 fails. On Apple Silicon computers no driver for the graphics processor exists, so that hardware-accelerated rendering is not available. On Raspberry Pi boards the display is a firmware frame buffer without mode setting, which also excludes the display functions of HW-004. On Raspberry Pi boards HW-006 fails for onboard and HDMI audio.
3. The installation path fails. An Apple Silicon computer does not start the installation media until a UEFI environment has been installed by a separate installer, and the existing EFI System Partition has to be kept, which differs from the whole-disk installation that the Installer performs (ADR-0013). The graphical Installer is not offered on arm64 (ADR-0012).

Alternative B also doubles the build, signing, and qualification work of every release (section 5). Deliverables are not cross-compiled (ADR-0019), so that a native arm64 build host and an automated test platform for arm64 are required in addition to the reference machines.

**Alternative C.** For amd64 it is identical to alternative A. It differs in what is said about arm64. OpenBSD lists the arm64 machines, and the original drafts named them, so the question of their status is asked. Alternative A answers it with one feasibility record (VT-035) and a documented procedure. Alternative C saves that work and leaves the conditions for a later re-evaluation unrecorded.

**Alternative D.** The stable branch of the ports tree carries the fixes in source form for every architecture ([S-OB-FAQ-PORTS]). Building them makes the project the publisher of browser, email client, and library packages for arm64. These packages are signed with the kulea package key, which the package tools of an installed system trust with the same authority as the OpenBSD package key (ADR-0005, ADR-0020). The project then answers for the correctness and timeliness of software that it does not develop, on an architecture for which it holds no Tier 1 evidence. This contradicts non-goal NG-4 and the package source decision of ADR-0004, and it does not remove the graphics and installation gaps.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | The tier ceiling follows what the baseline release provides for an architecture: patches, updated packages, and drivers. The project adds no driver and no package build to raise a tier. |
| DP-2 Reuse before authoring | Application updates are taken from OpenBSD's updated packages. The project does not author a package build service to supply them for a second architecture. |
| DP-3 Fewer parts | One architecture carries the release commitment. The second architecture adds no release criterion, no build target with a commitment, and no reference machine. |
| DP-5 Safe defaults, explicit changes | A platform on which application security updates are not delivered is not offered with a support statement. The limitation is stated on the qualified hardware list and in the installation procedure before a person installs. |
| DP-10 Evidence before claims | No arm64 model is described as supported. The Tier 3 statement lists what was observed and what is missing. A higher tier requires the conditions of section 6 and a qualification record. |
| DP-13 Sustainable pace with upstream | The work of a baseline adoption is one build, one qualification run on the reference set, and one set of signed artifacts. |

## 5. Maintenance implications

**Alternative A.** Each release is built, signed, and qualified for amd64: the automated suite on the virtual reference machine and the qualification procedure on at least three reference machines ([KOS-OPS-03](../operations/hardware-qualification.md)). For arm64 the recurring work is one review at each baseline adoption: whether OpenBSD publishes updated packages for arm64, and whether the gaps of section 6 have changed in the kernel configuration and the manual pages ([KOS-ARC-02](../architecture/openbsd-integration.md), section 8). Building kulea packages for arm64 is not a release criterion. An arm64 model is listed at Tier 3 only for a release for which such packages were built natively and a record or documented procedure exists.

**Alternative B.** Every release adds a second native build, a second signing run, a second automated test platform, further reference machines, and a second qualification run within the same release alignment period. The upgrade rehearsal (NFR-CMP-003) is repeated per architecture. The installation design gains a second storage path for computers whose EFI System Partition is kept.

**Alternative C.** As alternative A without the arm64 review. Requests about arm64 are answered without a recorded basis.

**Alternative D.** In addition to the work of alternative B, the project operates a package build for arm64 that follows every change of the stable ports branch that affects a default application. The volume is indicated by the 386 updated packages that OpenBSD published for amd64 in the first seven weeks of OpenBSD 8.0 (fact 3). The duty does not end while the release series is maintained.

## 6. Selected approach

**Decision:** amd64 is the only architecture eligible for Tier 1 and Tier 2. arm64 on Apple Silicon and Raspberry Pi 4 is limited to Tier 3 until OpenBSD provides updated packages for arm64 and the listed hardware gaps are closed.

The rules of the decision are:

1. **Architecture with a release commitment.** Every kulea OS release is built, signed, qualified, and published for amd64. The release readiness criteria of [KOS-PMG-05](../project/release-readiness.md) apply to the amd64 artifacts.
2. **Platform ceilings.** The highest tier for which a platform is eligible is the one stated in [KOS-REQ-03](../requirements/hardware.md), section 4. That table is part of this decision. A change of a ceiling requires a superseding ADR and the approval of the project owner.
3. **arm64.** The Apple Silicon computers of the M1 and M2 families that OpenBSD lists, and the Raspberry Pi 4 Model B, Raspberry Pi 400, and Compute Module 4, are eligible for Tier 3. Installation uses the standard installer path (FR-INS-020). Every arm64 entry of the qualified hardware list states that packaged applications receive no updates between OpenBSD releases, names the installation prerequisite, and lists the functions that do not operate.
4. **No release criterion for arm64.** No arm64 artifact and no arm64 qualification record is a condition for a release. Work on arm64 before the first general release is limited to the feasibility snapshot VT-035.
5. **Other architectures.** i386, riscv64, and every other OpenBSD platform are Unsupported (NG-13). i386 receives updated packages and lacks the packaged Rust toolchain and the candidate default applications (section 1, fact 4).
6. **Raspberry Pi boards are qualified per model.** Raspberry Pi 4 Model B, Raspberry Pi 400, and Compute Module 4 are three models in the sense of KOS-REQ-03, section 2. A record for one of them is not evidence for another. The model identification of a board records the board revision, the memory size, the version of the boot firmware, the boot medium, and, for the Compute Module 4, the carrier board. A board that is started with a UEFI firmware other than the boot loader on the installation media is recorded with that firmware as its installation prerequisite. Raspberry Pi 5 and Raspberry Pi 3 are Unsupported at this baseline.

**Gaps at OpenBSD 8.0.** The table lists the facts that keep the arm64 platform families at Tier 3. It is reviewed at each baseline adoption.

| Gap | Apple Silicon (M1 and M2 families) | Raspberry Pi 4 family | Affected criterion |
|---|---|---|---|
| Updated binary packages | Not published for arm64. | Not published for arm64. | Tier 1 and Tier 2 criterion on software updates, O-4 |
| Graphics | Mode setting driver without a driver for the graphics processor. | Firmware frame buffer without a mode setting driver. | HW-003, HW-004 |
| Audio | A driver is part of the kernel configuration. Its function per model is not qualified. | No driver for onboard or HDMI audio. | HW-006 |
| Wireless firmware | The driver manual states that the firmware is outdated and contains known vulnerabilities. | The same driver and statement. | HW-005, HW-014 |
| Camera | No driver for the internal camera. | Not applicable. | HW-012 |
| Start and installation | A UEFI environment from a separate installer is a prerequisite, and the existing EFI System Partition is kept. | Boot files on the system disk. Some models need another UEFI firmware. | HW-001, ADR-0013 |
| Graphical Installer | Not offered on arm64. | Not offered on arm64. | Tier 1 and Tier 2 criterion on the installation path |

**Conditions for a higher tier.** An arm64 platform becomes eligible for Tier 2 when all of the following hold for a baseline release and a superseding ADR records them.

1. OpenBSD publishes updated binary packages for arm64 for that release, and the default applications received updates through them during the preceding release cycle.
2. At least one model of the platform that the project holds passes the hardware requirements of Tier 2 (KOS-REQ-03, section 3.2), including a mode setting driver with hardware-accelerated rendering (HW-003).
3. The Installer operates on the platform, and the acceptance test groups that Tier 2 names pass on that model. A prerequisite outside kulea OS that remains is documented and is part of qualification item Q-BOOT.
4. The project operates a native arm64 build host and an automated test platform for arm64 that corresponds to the virtual reference machine (HW-015, ADR-0019), and the release procedure completes for both architectures within the release alignment objective.
5. The project owner approves the superseding ADR, which names the added reference machines and the added release criteria.

A platform becomes eligible for Tier 1 when, in addition, a model that the project holds passes every hardware requirement with the keyword MUST that applies to it and all acceptance test groups, and the manual of its wireless driver no longer carries the statement of fact 8, or the project owner accepts that statement as a published limitation of the model.

## 7. Consequences

1. The first general release is an amd64 release. Build hosts, signing procedure, test rig, and reference machines are planned for one architecture.
2. The owner of an Apple Silicon computer or of a Raspberry Pi 4 finds a verified statement: the platform is experimental, application security updates are not delivered between OpenBSD releases, and the listed functions are missing.
3. The direction of the original drafts for arm64 is not followed at this baseline. The conditions of section 6 state what would change the assessment, and each of them is observable in a primary source or by qualification.
4. An amd64 computer whose only graphics device is an NVIDIA device is listed no higher than Tier 3, and an amd64 computer that starts only through legacy BIOS firmware is Unsupported. The architecture is a necessary condition for a tier and not a sufficient one.
5. The alternative desktop profile of ADR-0010 needs mode setting with accelerated rendering ([S-NIRI-WIKI]) and is therefore not available on the arm64 platform families at this baseline.
6. The risk that OpenBSD ends or delays updated packages for amd64 remains and is recorded as RSK-05 in [KOS-PMG-03](../project/risks.md). This decision depends on ADR-0004 for that reason.
7. Tier 3 entries for arm64 require kulea packages built natively for arm64. Whether they are built for a release is decided by the project owner for that release on the basis of VT-035 and the available build hosts.

## 8. Verification requirements

1. For every release, an inspection of the qualified hardware list MUST confirm that no model of an architecture other than amd64 is listed in Tier 1 or Tier 2, and that every listed tier is within the ceiling of the model's platform (HW-016).
2. Every arm64 entry of the qualified hardware list MUST carry the three statements of section 6, rule 3. The inspection of item 1 covers them.
3. The baseline review of each adopted OpenBSD release MUST record whether updated binary packages are published for arm64 and the state of each gap of the table in section 6, with the sources examined.
4. The facts of section 1 that were taken from the development source tree MUST be confirmed against the OpenBSD 8.0 release branch (VT-039).
5. VT-034 selects three amd64 models and produces their first qualification records against the baseline release. It shows whether the Tier 1 criteria are attainable on amd64 hardware as specified.
6. VT-035 produces the feasibility snapshot for one Apple Silicon model and one Raspberry Pi 4. Its list of operating functions is the basis of the Tier 3 statements for arm64.

VT-034 and VT-035 follow the decision. Their results do not change the platform ceilings. A result that contradicts a fact of section 1 is a reason to reopen this ADR.

## 9. Supporting references

- [S-OB-PLAT], [S-OB-ARM64], [S-OB-80-ERRATA], [S-OB-78], [S-OB-74], [S-OB-73], [S-OB-71], [S-OB-70], [S-OB-FAQ-SYSMGMT], [S-OB-FAQ-PORTS]
- [S-MAN-SYSPATCH], [S-MAN-APLDRM], [S-MAN-SIMPLEFB], [S-MAN-EFIFB], [S-MAN-BWFM]
- [S-SRC-TREE], [S-SRC-GENERIC-AMD64], [S-SRC-GENERIC-ARM64], [S-SRC-INSTALL-SUB], [S-SRC-INSTALL-MD-AMD64], [S-SRC-INSTALL-MD-ARM64]
- [S-PORTS-ARCH-DEFINES], [S-PORTS-BROWSERS], [S-PORTS-MAIL], [S-PORTS-OFFICE], [S-NIRI-WIKI]
- [S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64], [S-MIR-STABLE-80], [S-MIR-STABLE-79], [S-MIR-SYSPATCH-80]
- [KOS-REQ-03](../requirements/hardware.md), sections 3, 4, and 6; [KOS-OPS-03](../operations/hardware-qualification.md)
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry); [KOS-PMG-04](../project/backlog.md) (VT-034, VT-035, VT-039)
- [KOS-FND-02](../foundation/vision.md) (O-4, O-5, NG-4, NG-13); [KOS-FND-04](../foundation/principles.md), section 3 (PC-1, PC-4, PC-15)
- ADR-0004 (package sources), ADR-0010 (alternative desktop profile), ADR-0012 (installation architecture), ADR-0013 (storage), ADR-0019 (verification toolchain), ADR-0020 (signing keys)

<!-- source-links -->
[S-MAN-APLDRM]: ../reference/sources.md#s-man-apldrm
[S-MAN-BWFM]: ../reference/sources.md#s-man-bwfm
[S-MAN-EFIFB]: ../reference/sources.md#s-man-efifb
[S-MAN-SIMPLEFB]: ../reference/sources.md#s-man-simplefb
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MIR-80-PKG-AARCH64]: ../reference/sources.md#s-mir-80-pkg-aarch64
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-STABLE-79]: ../reference/sources.md#s-mir-stable-79
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-MIR-SYSPATCH-80]: ../reference/sources.md#s-mir-syspatch-80
[S-NIRI-WIKI]: ../reference/sources.md#s-niri-wiki
[S-OB-70]: ../reference/sources.md#s-ob-70
[S-OB-71]: ../reference/sources.md#s-ob-71
[S-OB-73]: ../reference/sources.md#s-ob-73
[S-OB-74]: ../reference/sources.md#s-ob-74
[S-OB-78]: ../reference/sources.md#s-ob-78
[S-OB-80-ERRATA]: ../reference/sources.md#s-ob-80-errata
[S-OB-ARM64]: ../reference/sources.md#s-ob-arm64
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-OB-FAQ-SYSMGMT]: ../reference/sources.md#s-ob-faq-sysmgmt
[S-OB-PLAT]: ../reference/sources.md#s-ob-plat
[S-PORTS-ARCH-DEFINES]: ../reference/sources.md#s-ports-arch-defines
[S-PORTS-BROWSERS]: ../reference/sources.md#s-ports-browsers
[S-PORTS-MAIL]: ../reference/sources.md#s-ports-mail
[S-PORTS-OFFICE]: ../reference/sources.md#s-ports-office
[S-SRC-GENERIC-AMD64]: ../reference/sources.md#s-src-generic-amd64
[S-SRC-GENERIC-ARM64]: ../reference/sources.md#s-src-generic-arm64
[S-SRC-INSTALL-MD-AMD64]: ../reference/sources.md#s-src-install-md-amd64
[S-SRC-INSTALL-MD-ARM64]: ../reference/sources.md#s-src-install-md-arm64
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
