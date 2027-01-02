# Build and Release Engineering

| Field | Value |
|---|---|
| Document ID | KOS-OPS-01 |
| Version | 1.0.7 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2027-01-02 |

## 1. Purpose

This document specifies how a kulea OS release is built, assembled, signed, and published: the release types, the release alignment objective and its measurement, the build environment, the packaging of kulea components, the assembly of the installation image, the signing steps, the publication, the release procedure, and the release notes and inventories. It is the specification of the Media builder (KC-17) and of the ports directory (KC-18) of the component inventory ([KOS-ARC-01](../architecture/system.md), section 6).

Related subjects are specified elsewhere and are referenced, not repeated: the key procedure and the integrity of the build in [KOS-SEC-06](../security/supply-chain.md), the pipeline in [KOS-OPS-02](ci.md), the release candidate cycle in [KOS-OPS-04](quality-assurance.md), section 10, the criteria for a release in [KOS-PMG-05](../project/release-readiness.md), maintenance after a release in [KOS-OPS-05](maintenance-support.md), and the licensing obligations of a release in [KOS-OPS-06](licensing.md).

No release infrastructure exists. No package of the product has been built, no image has been assembled, and no key of a release series has been generated; validation tasks built test packages and signed them with test keys. The document describes the specified procedure. The table names, for each part, the validation task that establishes the behavior of the baseline release on which it depends, and the state of the task. The sections state the results of the tasks that are complete.

| Part of the procedure | Validation task | State |
|---|---|---|
| Build hosts, isolation, and build through the ports framework | VT-032, VT-031 | VT-032 is complete (sections 4.2 and 5.2). VT-031 is open |
| kulea package repository and the behavior of the package tools with it | VT-009 | Complete (section 5.2; KOS-ARC-06, section 6) |
| Image assembly without building OpenBSD | VT-033, with VT-002 for the installation environment | VT-033 is complete, with a test image that holds no installation environment (section 6). VT-002 is open |
| Offline package set of the image | VT-010 | Complete, with a working set that is no decision (section 6.4) |
| Key procedure and signing sessions | VT-025 | Open |
| Upgrade rehearsal | VT-008 | Complete for the procedure, from OpenBSD 7.9 to 8.0. The base conformance test does not pass on the upgraded systems (KOS-ARC-02, section 5) |
| Source archive of an image | VT-037 | Open |
| Comparison of two builds | VT-011 | Open |

## 2. Release types

The release types are those of KOS-PMG-05, section 2. The version of every build follows [ADR-0026](../adr/0026-versioning-and-release-identification.md): three numbers `MAJOR.MINOR.PATCH`, without a prefix and without a suffix. The tag of a build in the source repository is the version string, for example `1.0.0`.

| Type | Version | Signed with | Evaluation | Published at |
|---|---|---|---|---|
| Development preview | `0.MINOR.PATCH` | Preview keys (KOS-SEC-06, section 3.2) | No readiness review. The conditions of KOS-PMG-05, section 2.1, apply. | Preview location (section 8) |
| Release candidate | The version that the build has as a general release | Keys of the release series | Release candidate cycle (KOS-OPS-04, section 10) and readiness review | Candidate location |
| General release, first of a release series | `MAJOR.MINOR.PATCH` of the approved candidate | Keys of the release series | One review for each of the two publication steps (section 3) | kulea package repository and download location |
| General release, later in a release series | `MAJOR.MINOR.PATCH` of the approved candidate, with a higher `PATCH` number than the preceding release | Keys of the release series | One review with the scope of KOS-PMG-05, section 4.12 | kulea package repository, and the download location when the release includes an image |

The following rules apply to every type.

1. **Artifacts of a release.** A release consists of the package set, which is the complete set of kulea packages of one version for one architecture, and, where the release includes installation media, of one installation image for that architecture. The release descriptor belongs to the release series and is issued separately ([KOS-ARC-06](../architecture/packages-updates.md), section 7).
2. **One version, one content.** Each build that is signed has its own version. The package set of a version is built once, and at most one image is assembled for a version and an architecture. A new image is a new version.
3. **Candidates are published unchanged.** The artifacts of an approved candidate become the general release without a rebuild and without a new signature. A candidate that is not approved is withdrawn, and its version is not used again.
4. **Content of a later release.** A later release in a series changes kulea packages only. The file sets on an image are always those of the baseline release as OpenBSD published them. Base patches are not applied to an image, and a system installed from it obtains them through its first routine update.
5. **Architectures.** Every release is built for amd64. Artifacts for arm64 are built only when the project owner decides so for a release, and no arm64 artifact is a condition for a release (ADR-0003).
6. **Development previews.** A preview is built by the procedure of sections 4 to 6 and is not signed with a key of a release series. Its packages, its image, and its descriptor are published in the preview location only. No upgrade path leads from a preview to a general release, because a general release trusts no preview key.

## 3. Release alignment objective

### 3.1 Objective

For every OpenBSD release that is published after the first general release, the project publishes:

1. the **upgrade path** from the current release series to the series on the new OpenBSD release within **7 days**, and
2. the **installation media** of the new series within **21 days**.

Both periods are counted from the day on which OpenBSD publishes the release. The values are those of [ADR-0002](../adr/0002-baseline-and-release-alignment.md). During the development previews the two intervals are measured and reported without commitment, and the project owner confirms or changes the values on that evidence before the first general release.

The reason for the objective is a property of the baseline: OpenBSD provides updated packages only for its most recent release (PC-4), so the applications of an installed system receive no security updates from the day of a new OpenBSD release until the system is upgraded. OpenBSD publishes a release about every six months (PC-16). The upgrade path has the shorter period for this reason, and it has precedence over the installation media whenever both compete for the same people or machines. The installation media additionally need the hardware qualification on the Tier 1 reference machines ([KOS-OPS-03](hardware-qualification.md)) and the license review and source archive of the image (KOS-OPS-06, section 5).

### 3.2 Two publication steps

The first release of a series is published in two steps. Each step has its own readiness review with the criteria that KOS-PMG-05, section 4, marks for it.

| | Step U: upgrade path | Step M: installation media |
|---|---|---|
| Artifacts | The package set of the new series. The first issue of the release descriptor of the new series. The issue of the descriptor of the current series that names the new series. | One installation image of the new series with its signed checksum list, its inventory, and its source archive. |
| Built from | A release candidate of the new series, built on the released OpenBSD artifacts | The version of the new series that is the current general release on the day of assembly, or a new candidate when the image needs a correction of a kulea package |
| Effect | The Update Manager of a system of the current series offers the upgrade (KOS-ARC-06, section 5.1). The current series becomes the previous series (KOS-OPS-05, section 2). | New installations use the new series. |
| Period | 7 days | 21 days |

Step U never waits for step M. Between the two steps a new installation uses the media of the previous series and is upgraded afterward, and the download page says so. The first general release of the product has no upgrade path. It is published once, and the criteria of both steps apply to that publication.

### 3.3 Measured events

| Event | Definition |
|---|---|
| Day 0 | The date on which OpenBSD published the release, as stated on the release page of OpenBSD. For OpenBSD 8.0 it is 2026-10-20 ([S-OB-80]). |
| Upgrade path published | The day on which the descriptor issue of the current series that names the new series is available in the kulea package repository, after the package set and the descriptor of the new series have been published and verified there (section 8.3). |
| Installation media published | The day on which the image of the new series, its signed checksum list, and the verification instructions are available at the download location. |

An interval is the number of calendar days from day 0 to the event, both taken in Coordinated Universal Time. The objective is met for an OpenBSD release when the first interval is at most 7 and the second is at most 21.

### 3.4 Record and evaluation

The publication record of each release series states the OpenBSD release, day 0, the two publication days, the two intervals, and, for a missed value, the reason. It is part of the release records (section 10.5) and is repeated in the release notes of the series. Success criterion SC-3 of the charter is evaluated on these records together with criterion RRC-05 (KOS-PMG-05, section 7).

When a value is not met, the project publishes a notice on the day on which the period expires, with the reason and the expected date, and repeats it weekly until the publication (ADR-0002). The notice is published as an advisory under KOS-OPS-05, section 5.

### 3.5 Preparation before day 0

A period of 7 days is met only when the adoption work is done before the OpenBSD release exists. The preparation uses development snapshots of OpenBSD.

1. The baseline tracking jobs run the baseline conformance suite, the package build, and the upgrade rehearsal against development snapshots, at least weekly during the six weeks before an expected release (KOS-OPS-02, section 5). Step 1 of the baseline adoption procedure defines the review of their results ([KOS-ARC-02](../architecture/openbsd-integration.md), section 5).
2. The keys of the new series exist before the current series is published, and the current series carries their public parts (KOS-SEC-06, section 3.4).
3. The custodians of the keys are scheduled for the signing sessions of the adoption before the expected release date.
4. The release notes of the new series are drafted from the changes that OpenBSD announces for the coming release.

Three rules keep the preparation apart from a release.

1. A result obtained on a snapshot prepares a release. It is not evidence for a criterion (KOS-PMG-05, section 3).
2. Nothing that was built on a snapshot is signed with a key of a release series or published as a release or as an update. Snapshots are never delivered to users (NG-5).
3. File sets are taken from the release directory of the baseline release only, and the release build stops when the version string of the kernel of the build host, or of a kernel placed on an image, carries a suffix after the release number. `pkg_add(1)` reads the same string and selects the snapshot directories of a mirror when the suffix is `-current` or `-beta` ([S-SRC-PKG-ADD]). A signature check alone does not make this distinction: on 2026-12-08 the checksum list of the snapshot directory for amd64 was signed with the base key of OpenBSD 8.0 and named its file sets as the release does ([S-MIR-SNAPSHOTS]). VT-033 observed the same with the signed list and the installation kernel of that directory as they were on 2027-01-01: beside that list the kernel passed the signature check with the base key of OpenBSD 8.0, and the rule on the version string refused it (record of VT-033, row R-6).

### 3.6 Sequence after day 0

| Order | Activity | Defined in |
|---|---|---|
| 1 | Identify and verify the OpenBSD release, review its published changes, re-verify the platform constraints, run the upstream interface tests, and review the deviation register. | KOS-ARC-02, section 5, steps 2 to 6 |
| 2 | Build the first candidate of the new series on the released artifacts, and sign it. | Section 9, parts A to C |
| 3 | Rehearse the upgrade from the current series to the candidate, without and with disk encryption, and run the stages of the release candidate cycle that produce the evidence for the criteria of step U. | KOS-OPS-04, section 10; VT-008 |
| 4 | Readiness review and approval for step U, then publication of the upgrade path. | KOS-PMG-05; section 8 |
| 5 | Assemble the image, qualify it on the Tier 1 reference machines, complete the license review and the source archive. | Section 6; KOS-OPS-03; KOS-OPS-06 |
| 6 | Readiness review and approval for step M, then publication of the installation media. | KOS-PMG-05; section 8 |

**Guidance:** The duration of each activity is recorded for every adoption (KOS-OPS-04, section 10.3). The plan of the next adoption uses the recorded durations, and an activity that took longer than its share of the period is the first candidate for automation.

## 4. Build environment

### 4.1 Principles

Every deliverable is built natively on the baseline release that it targets, from the tagged sources and the recorded vendored dependencies, without network access, on a host that holds no signing key ([ADR-0019](../adr/0019-build-ci-and-verification-environments.md), NFR-MNT-003, KOS-SEC-06, section 7). Nothing is compiled for OpenBSD on another operating system, and nothing built in the pipeline is published.

### 4.2 Release build host

| Property | Specification |
|---|---|
| System | A dedicated installation of the baseline release for the architecture of the build, installed from file sets that were verified against the checksum list signed by OpenBSD. The installation includes the file sets `xbase` and `xshare`: the ports framework refuses to build without files of both (record of VT-032, section 6.24). Every base patch published at the time of the build is installed with `syspatch(8)`. |
| Tools of the base system | The base system provides the C compiler, the linker, `make(1)`, and the package tools. For OpenBSD 8.0 the compiler is LLVM/Clang 22.1.6 ([S-OB-80]). |
| Official packages | The Rust toolchain of the baseline release, which is Rust 1.98.1 for OpenBSD 8.0 ([S-PORTS-RUST], [S-MIR-80-PKG-AMD64]), and the libraries that the ports of the project name as dependencies. They are installed with `pkg_add(1)`, which verifies their signatures ([S-MAN-PKG-ADD]). The project builds no dependency from the ports tree. |
| Ports framework | The ports tree archive of the baseline release, verified against the signed checksum list of the release directory ([S-MIR-80-TOP]). The ports directory of the project is added through `PORTSDIR_PATH` ([S-MAN-PORTS7]). `/etc/mk.conf` sets `SITE_OPENBSD` to an empty value or to the location of the distribution files of the project. Without this setting the framework tries mirrors on the internet when a site fails (record of VT-032). |
| Accounts | Privilege separation of the ports framework is enabled. The framework then retrieves as the account `_pfetch` and builds as the account `_pbuild` ([S-MAN-PORTS7]). VT-032 observed this on OpenBSD 8.0 with the setting `PORTS_PRIVSEP=Yes`, with rules of `doas.conf(5)` that let the user of the build act as the two accounts, and after one run of `make fix-permissions` by root (record of VT-032). |
| Network | None during a build. The packet filter rules that the baseline release installs block outgoing TCP and UDP traffic of the account `_pbuild` ([S-SRC-PF-CONF]) and nothing else of that account. The host therefore uses the rule set and the mount option of KOS-OPS-02, section 6.2, rule 4. In addition, the host has no route to another network while a build runs. Before each build, a connection attempt and an echo request are made as the build account and have to fail, and the results are written to the build record. |
| Secrets | No private key and no credential for publication (KOS-SEC-06, section 2.2). |
| Use | Release builds of tagged revisions only. No job for a proposed change runs on a release build host (KOS-OPS-02, section 6). |
| Life | The host is installed anew for each release series. Its installation record names the person, the date, and the checksums of the file sets. |

Whether a `vmd(8)` guest is adequate as a release build host is not established. VT-032 observed a `vmd(8)` guest of OpenBSD 8.0 inside a guest of the test rig: it was installed without manual input, started and stopped by a program, cut off by the packet filter of its host from everything but one service, and it built a test port under the accounts and the packet filter rule of this section (record of VT-032, section 6.24). No build time was measured, and no physical OpenBSD host was used. A plan for such a host takes four observations of these runs into account:

1. A kernel that `vmd(8)` started directly found one processor in a guest with two. The guest found both when it started with the BIOS image of `vmd(8)`. The image is a firmware package that `fw_update(8)` retrieves from the firmware server of OpenBSD. It is not a file of the release, so the plan states where the package comes from and how it is verified.
2. The `datasize` limit of the login class `vmd` did not limit the memory of a guest. Whether the daemon ran with the limit of the class was not shown.
3. `fw_update(8)` ended with status 0 when it refused a package with a wrong checksum. A program reads its output or looks for the installed file.
4. A disk state from which guests start is a `qcow2` image. A raw image is not accepted as the base of a derived image.

A build for arm64 takes place on an arm64 host with the same properties and only by the decision of section 2, rule 5.

### 4.3 Inputs

A release build has the four inputs of KOS-SEC-06, section 7.1: the sources at the tag, the ports directory at the same tag, the vendored archives of the reviewed dependency list, and the baseline release with its patches and packages. The fetch account places the sources and the archives on the host before the build. The ports framework compares every archive with the SHA-256 checksum recorded in the port before it uses the archive ([S-MAN-PORTS7]). An archive that is not in the reviewed list, or whose checksum differs, stops the build (NFR-MNT-004).

### 4.4 Build record

The build record is the evidence for criterion RRC-20. It is written by the build and completed by the person who ran it.

| Content | Source |
|---|---|
| Version, tag, and commit identifier of the sources | Repository |
| Baseline release, kernel version string, and the list of installed base patches | `sysctl(8)`, `syspatch -l` ([S-MAN-SYSPATCH]) |
| Names and versions of the installed official packages | `pkg_info(1)` |
| Checksum of the ports tree archive and of every vendored archive | Release directory, `distinfo` files of the ports |
| Result of the connection attempt of the build account | Section 4.2 |
| Results of the checks of section 9, parts A and B | Release build |
| Name and SHA-256 checksum of every unsigned package | Build output |
| Start and end time, the complete build log, and the persons involved | Build host |

The list of package checksums reaches the signing session on two paths: on the transfer medium with the packages, and separately through the release records, from which the second custodian reads it (KOS-SEC-06, section 4.5, step 3).

## 5. Packaging

### 5.1 Ports directory

kulea components are packaged with the ports framework of the baseline release (ADR-0021). The ports directory (KC-18) is the directory `ports` of the source repository ([KOS-ARC-03](../architecture/languages-toolchain.md), section 9). It contains one port for each kulea package.

| Element of a port | Rule |
|---|---|
| Name | The package name begins with `kulea-` (KOS-ARC-06, section 6.1). |
| Version | The version of every kulea package of a build is the kulea OS version of that build (KOS-ARC-06, section 6.2). |
| Sources | The distribution files are the source archive of the repository at the tag and the vendored crate archives. The checksum of each is recorded in the `distinfo` file. |
| Build | Ports of Rust programs use the cargo module of the ports tree, which builds offline from the vendored archives (KOS-ARC-03, section 3.3). |
| Dependencies | Libraries of the base system and of official packages are declared as library dependencies and are linked dynamically. LGPL libraries are used in this form only (KOS-OPS-06, section 4.4). |
| License marker | The port states the license of the package and permits the distribution of package and distribution files, in the form that the ports framework defines ([S-MAN-PORTS7]). |
| Packing list | Every installed file is listed. The package installs its license text, its notice file, and its third-party notice file (KOS-OPS-06, section 2.3). |

The packages into which the components are divided, and their names, are decided in ADR-0021.

### 5.2 Build of the packages

1. The framework verifies the checksums of the distribution files, builds each port as the build account, runs the tests of the port, installs the result into a staging directory, and creates the package from it with `pkg_create(1)` ([S-MAN-PORTS7]). VT-032 observed these steps for a test port on OpenBSD 8.0 (record of VT-032).
2. Release builds use the bulk build tool and the build chroot of the ports infrastructure. The intent is that a port sees its declared dependencies only (KOS-SEC-06, section 7.2); the third point of the list below states that this is not established. Dependencies are taken from official packages. The framework has a setting that makes it retrieve missing dependency packages from the package path before it builds them ([S-MAN-PORTS7]). VT-032 built and packaged a test port without dependencies with these tools on OpenBSD 8.0 (record of VT-032), and VT-009 built a test port with dependencies, from a project ports directory (record of VT-009, rows B-1 to B-4). The two tasks established the following for the configuration of the tools.
   - The build directory needs a file system of its own that permits device files, has the option `wxallowed`, and can be reached by the accounts `_dpb`, `_pbuild`, and `_pfetch`. The automatic layout of the baseline release has no such file system.
   - The bulk build tool ends with status 0 also when a port fails. The release procedure therefore reads its report and its logs, and checks that every package exists.
   - That a port sees its declared dependencies only did not hold in the run of VT-009: a package that an earlier build of the run had installed was still present, and a later port found a program that it does not declare (row B-4). Which setting achieves the separation was not examined.
   - The bulk build tool turns off the setting by which the framework retrieves missing dependency packages. The official packages of the dependencies are therefore verified and placed in the package directory of the chroot before the build (row B-4).
   - The project ports directory is named in `PORTSDIR_PATH` beside the ports tree and holds its ports under a category directory (row B-1). The account registry of the ports tree needs one line for each account of the project; without it, or with another identifier, packaging fails (row B-2).
3. The framework writes the packages to its package directory ([S-PORTS-INFRA]). In VT-009 it wrote no list of their checksums (row B-3); the release build computes the checksums for the build record (section 4.4). The packages are unsigned. The ports framework contains no signing step ([S-PORTS-INFRA]), and signing takes place in a signing session (section 7). The framework installs the packages that it has built with the setting `TRUSTED_PKG_PATH`, which waives the signature check of `pkg_add(1)`. A test that installs a package as a user does therefore uses the signed package of the signing session (record of VT-032). In VT-009 the package directory held package files and links only after `make package`; `pkg_sign(1)` signed the packages as an unprivileged user (record of VT-009, row B-3).

### 5.3 Checks on the built packages

| Check | Fails when | Requirement |
|---|---|---|
| Port structure | `portcheck(1)` reports a problem (KOS-ARC-03, section 6.2), or the library dependency check of the framework reports a library that the port does not declare ([S-MAN-PORTS7]). Every package build sets `CHECK_LIB_DEPENDS=Yes`, with which the build of the package ends with an error on such a library. The target `port-lib-depends-check` reports the library and ends with status 0 (record of VT-032). | NFR-MNT-005 |
| Package conformance | A package name does not begin with `kulea-`, or a name of a packing list occurs in the package index of the baseline release, or a path of a packing list occurs in the database of the official package `pkglocatedb` (KOS-ARC-06, section 6.4). | NFR-CMP-004 |
| Version | A package version differs from the version of the build. | ADR-0026 |
| Component inventory | A file of a packing list belongs to no entry of the component inventory. | NFR-MNT-001 |
| Dependency list | The crate list of a port differs from the lock file, or a crate is absent from the reviewed list. | NFR-MNT-004 |
| Notices | A package lacks its license text or its third-party notice file, or the notice file differs from the reviewed dependency list. | NFR-LIC-004, NFR-LIC-007 |

## 6. Installation image assembly

### 6.1 Basis

OpenBSD creates its installation images as a step of its release build from source. The makefiles of that step create a disk image with `vnconfig(8)`, `fdisk(8)`, `newfs(8)`, `mount(8)`, and `installboot(8)`, and therefore run as root ([S-MAN-RELEASE8], [S-SRC-IMG-AMD64]). The release build writes a checksum file and creates no signature ([S-SRC-ETC-MAKEFILE]).

kulea OS does not build OpenBSD (ADR-0001). The Media builder assembles the image from artifacts that OpenBSD published and signed, from the signed kulea packages of the version, and from the project content of the repository. It compiles nothing. VT-033 assembled a test image in this way, on an installation of OpenBSD 8.0 without a package, and started it through UEFI and through legacy BIOS firmware in the test rig (record of VT-033). The test image held a working set of packages, test packages signed with test keys, and test content, and no installation environment. The installation environment on the image is established by VT-002.

The content and the arrangement of the media are specified in [KOS-ARC-05](../architecture/install-boot-storage.md), section 2, and in ADR-0012. This section specifies the assembly.

### 6.2 Media builder

The Media builder (KC-17) is a program of the project that is not installed on user systems. It reads a media specification, which is a data file of the repository that names the baseline release, the architecture, the file sets, the package names, the firmware packages, and the sizes of the partitions. It runs the tools of the base system and contains no code for signature verification, in accordance with NFR-SEC-004.

The builder works in two stages on different hosts.

| Stage | Host | Network | Privilege |
|---|---|---|---|
| Acquisition | A host of the baseline release | Access to the OpenBSD mirror and the firmware server | Unprivileged account |
| Assembly | The assembly machine: an installation of the baseline release that is created for one assembly and discarded afterward | None | Root, because the image tools require it (section 6.1) |

### 6.3 Inputs and their verification

Every input is verified in the assembly stage, on the assembly machine, whatever was verified during acquisition.

| Input | Origin | Verification | Requirement |
|---|---|---|---|
| File sets, kernels, the installation kernel `bsd.rd`, and the boot programs of the baseline release | Release directory of the OpenBSD mirror | `signify -C` with the base key of the baseline release and the file `SHA256.sig` of the release directory ([S-MAN-SIGNIFY]). The signed file is placed on the image unchanged. | FR-INS-012, ADR-0002 |
| Official packages of the media specification with their dependencies | Release package directory and updated stable package directory of the mirror | Each package is verified with `signify(1)` in its mode for signed archives, restricted to package keys ([S-MAN-SIGNIFY]). The signer of each package is the package key of OpenBSD for the baseline release. | FR-INS-013, NFR-CMP-004 |
| Firmware packages that the firmware license review admits | Firmware server of OpenBSD | `signify -C` with the firmware key of the baseline release and the signed list of the firmware directory, which is placed on the image unchanged ([S-MAN-FW-UPDATE], [S-SRC-FW-UPDATE]). | FR-INS-014, NFR-LIC-003 |
| kulea packages of the version | Signing session | Verification with the public package key of the series, and comparison of each checksum with the ceremony record. | FR-INS-013 |
| Site set, start configuration of the installation environment, release notes, notice document | Repository at the tag | Generated by the builder from the tagged sources. | NFR-MNT-001 |
| Public keys of the project for this series and the following one | Repository at the tag | The text of each key equals the text in the ceremony record. | NFR-SEC-013 |

The public keys of OpenBSD that these verifications use are those in `/etc/signify` of the assembly machine, which was itself installed from verified file sets. A failed verification stops the assembly. No option of the builder continues after a failure.

In the prototype of VT-033 an assembly has two parts, with the signing of the checksum list of the project content between them (section 6.5), and the inputs lie unwatched in that time. The first part verifies every input. The second part verifies the signed list, compares the media specification with the copy that the list covers, and verifies the inputs again before it reads the file sets, the official packages, and the firmware from them. The kulea packages that it places on the image are the copies of its work directory, which the signed list covers. A package and a specification that were changed between the two parts each stopped the second part before an image file existed (record of VT-033, section 6.6).

### 6.4 Selection of package versions

The media specification names packages without versions. `pkg_add(1)` selects the versions in the acquisition stage under the package path of the baseline release, so that the image carries, for each name, the updated stable package where OpenBSD has published one and the release package otherwise. `pkg_add(1)` copies every package that it retrieves into a cache directory when one is set, also in the mode that installs nothing ([S-MAN-PKG-ADD]). The builder records the date of the acquisition and the listing of both directories.

The package set of the image is closed: the default installation succeeds from the image alone, without a network (FR-INS-013). VT-010 established the following with a working set of packages (record of VT-010). The size of the set is stated in [KOS-ARC-05](../architecture/install-boot-storage.md), section 2.1.

1. The closure is a matter of versions and not of names. A set that held the updated package of one name beside the release package of another name, which requires the first in its own version, was installed only in part (row I-1, case `i1-mixture`). The versions are therefore selected by `pkg_add(1)` in one acquisition, as stated above, and the builder checks every dependency of the set with the version matching of `pkg_add(1)`.
2. The signed list and the files of the updated packages are taken in the same acquisition. Within days, files of that directory were replaced under the same name or removed, and they no longer matched a signed list that had been taken earlier (rows I-1 and I-6).
3. The set holds the package `quirks` and the package that it needs. No name of the profile or of the application set gives them, and `pkg_add(1)` installs both before the names of a request (row I-2).
4. The builder installs the set from its directories on a system without a network and compares the installed packages with the set. This installation is the test of the closure. The exit status of `pkg_add(1)` is not: without `quirks` it was 0 (rows I-1 and I-2).
5. A closure that is computed beforehand from the database of the official package `sqlports` reads the table of the dependencies. A view of that database loses the dependencies that name a port by a path other than its canonical one (row C-1).

VT-033 adds a limit, which was read from its prototype and not tried. The verifications of section 6.3 accept every file that OpenBSD signed: a package of another version verifies as the selected one does, and so does another signed list of the same base key with its own file sets, against which only the rule on the version string of the kernels stands. The prototype took the name of a package from the name of its file. What binds the files of an assembly to those of its acquisition is not specified (matter 17 of KOS-PMG-02, section 7).

### 6.5 Assembly steps

1. Create the image file and its partitions and filesystems with the tools of the base system, as the media specification states.
2. Build the installation environment: extract the verified file sets, install the packages that the environment needs with `pkg_add(1)`, install the kulea packages of the Installer and of the installation back end, and apply the start configuration.
3. Copy the release directory: the file sets, the kernels, `bsd.rd`, the file `SHA256.sig`, and the site set.
4. Copy the package directory with the official packages and the kulea packages, and the firmware directory with its signed list.
5. Copy the release file with the version, the release notes, and the notice document.
6. Install the boot programs with `installboot(8)`.
7. Detach the image and run the checks of section 6.6 on the finished file.
8. Generate the inventory of the image (section 10.3), compute the SHA-256 checksum of the image, and complete the assembly record.

The invocations of step 2 are a result of VT-002. For steps 1 and 6 the prototype of VT-033 ran the following for its test image (record of VT-033, rows A-1 and A-2). `NAME` is the image file, `COUNT`, `SECTORS`, and the 960 sectors of the EFI system partition follow from the sizes of the media specification, `LINES` are the two lines of the disklabel for the partitions `a` and `d` (KOS-ARC-05, section 2.1), `ESP` is the mounted EFI system partition, and `ENV` the mounted environment filesystem.

```sh
dd if=/dev/zero of=NAME.part bs=512k count=COUNT
vnconfig -v NAME.part
fdisk -yi -l SECTORS -b 960 -f mbr vnd0
disklabel -R vnd0 LINES
newfs -t msdos /dev/rvnd0i
newfs -O 1 -m 0 -o space -i 524288 /dev/rvnd0a
newfs -O 1 -m 0 -o space -i 524288 /dev/rvnd0d

tar -xzf base80.tgz ./usr/mdec/mbr ./usr/mdec/biosboot ./usr/mdec/boot \
    ./usr/mdec/BOOTX64.EFI ./usr/mdec/BOOTIA32.EFI
cp BOOTX64.EFI BOOTIA32.EFI ESP/efi/boot/
installboot -v -r ENV vnd0 biosboot boot
```

The boot programs are those of the verified base file set. `installboot(8)` installs the boot programs for legacy BIOS firmware. On a disk with an MBR it writes nothing to the EFI system partition, by its source and by what the run showed, so that the two files for UEFI firmware are copied there, as the release build of OpenBSD copies them ([S-SRC-IMG-AMD64]). The file carries the suffix `.part` until the checks of section 6.6 have passed, and receives the name of the image only then.

VT-033 found a step that the list above does not have. The checksum list of the project content (section 7.1) is made when the project content exists. It is signed with the media key on another machine, because the assembly machine holds no private key (section 7.3, rule 1), and it is placed on the image before step 7. The prototype therefore runs in two parts with that signing between them. It keeps its work directory from the first part to the second, because the list belongs to one assembly: the site set is packed anew each time. Where this step and its signing stand in the procedure is matter 17 of KOS-PMG-02, section 7.

### 6.6 Checks on the assembled image

The builder reads the finished image again and stops when one of the following does not hold.

1. Every file of the release directory on the image verifies against the signed checksum list with the base key of the baseline release.
2. The version string of each kernel on the image names the baseline release and carries no suffix (section 3.5).
3. Every package on the image verifies, and its signer is the key expected for its name: the package key of OpenBSD for a name that does not begin with `kulea-`, and the package key of the series for a name that does.
4. Every firmware file verifies against the signed list on the image.
5. The trust anchors on the image are the keys of OpenBSD from the base file set and the four public keys of the project for this series and the following one (criterion RRC-19).
6. Every file of the installation environment originates from a verified file set, from a verified package, or from the project content of step 2, and every file of the last group is listed with its reason in the assembly record.
7. The version in the release file, the name of the image, and the versions of the kulea packages agree (ADR-0026).
8. The inventory generated from the image equals the list of inputs, and every license statement maps to a license class (KOS-OPS-06, section 5.2).
9. The size of the image does not exceed 7,000 MiB (NFR-PRF-003).

The prototype of VT-033 made these checks on its test image, as far as that image has their subject (record of VT-033, section 6.4). Checks 1, 3, 4, 5, 6, 8, and 9 each stopped on a copy of the image that was changed for the check, and check 7 on an image that was assembled with a release file of another version. The rule of check 2 refused the installation kernel of a snapshot directory as a file (section 3.5); no finished image held such a kernel. The version string is read without starting the kernel, with `what(1)`, after `gzip -dc` for a compressed kernel. For check 5 the prototype looked for keys in the site set and in the kulea packages. A reading outside the prototype looked through the file sets, the packages, the firmware archive, the RAM disk of the installation kernel, and the files of the image for the names under which keys are kept: besides the four test keys it found the keys of OpenBSD in the base file set and the base key in the RAM disk, each equal to the key of that name on the assembly machine (row K-5). A key inside a file of another name was not looked for. Of check 6 the test image has little subject: it holds no installation environment. The installation kernel and the files of the boot loader were compared with the verified files that they come from, and the start configuration with the text that the prototype writes. Of check 8 the prototype made one part: it compared the names of the list of inputs with the names of the regular files on the image, and not their sizes and checksums. The test image holds no inventory and no license text. A file that was missing, changed, or added stopped the prototype. Two limits were read from its source and not tried: a file that OpenBSD signed passes under the name of another, on a finished image as among the inputs, and a symbolic link, a directory, or a special file that is added to the image is not seen (record of VT-033, section 8).

### 6.7 Assembly record

The assembly record is the evidence for criterion RRC-21. It contains the version, the media specification with its revision, the date of the acquisition, the name, version, checksum, and signer of every input, the result of each verification of section 6.3 and of each check of section 6.6, the list of files of check 6, the size and the SHA-256 checksum of the image, the installation record of the assembly machine, and the persons involved.

## 7. Signing

### 7.1 What is signed

The project signs what it has built or assembled, with the keys and under the two-person procedure of KOS-SEC-06, sections 3 and 4 ([ADR-0020](../adr/0020-release-signing-and-trust-anchors.md)). `NN` is the number of the baseline release without the dot.

| Artifact | Key | Form | Verified by |
|---|---|---|---|
| kulea packages | `kulea-NN-pkg` | `pkg_sign(1)` with the signer type `signify2`, which writes signed copies of the packages to an output directory ([S-MAN-PKG-SIGN], [S-OB-FAQ-PORTS]) | `pkg_add(1)` |
| Checksum list of an installation image | `kulea-NN-media` | The file `SHA256`, written by `sha256(1)`, signed with `signify -S` with embedded content as the file `SHA256.sig` ([S-MAN-SIGNIFY]) | The user, with `signify -C` (KOS-SEC-06, section 5.1) |
| Release descriptor | `kulea-NN-media` | `signify -S` with embedded content | `signify(1)`, started by the Update Manager |

The checksum list of an image names the image file and the files that are published with it: the inventory, the manifest of the source archive, the release notes, and the notice document. One signature therefore covers the image and its accompanying records.

KOS-SEC-06, section 4.5, and KOS-ARC-05, section 2.1, name a fourth signed artifact: the checksum list of the project content on an image, signed with the media key. Its place in the assembly steps and in the signing sessions is not specified in this document yet. VT-033 found that the list is signed between two parts of an assembly, before the image exists (section 6.5), while the image session of section 7.2 follows the assembly. This is matter 17 of KOS-PMG-02, section 7.

### 7.2 Signing sessions of a release

| Session | Content | Precedes |
|---|---|---|
| Package session | The unsigned packages of the build. Any descriptor issue that the release needs. | Image assembly, and the candidate publication of the packages |
| Image session | The checksum list of the image | The candidate publication of the image |

Each session follows KOS-SEC-06, section 4.5: both custodians are present, the checksums of the artifacts are compared with the build record or the assembly record on a second path, every signature is verified on the signing machine, and the session is recorded. The two sessions of a release can take place in one meeting of the custodians when the assembly is completed in between.

| Event | Keys used |
|---|---|
| Step U for a new series on baseline release `NN`, following the series on `MM` | `kulea-NN-pkg` for the packages. `kulea-NN-media` for the first descriptor of the new series. `kulea-MM-media` for the descriptor of the current series that names the new one. |
| Step M | `kulea-NN-media` |
| Later release in a series | `kulea-NN-pkg`, and `kulea-NN-media` when the release includes an image or a descriptor issue |

### 7.3 Rules

1. No signature is made outside a signing session, and no private key is present on a build host, on the assembly machine, or on a publication host (NFR-SEC-013).
2. A signature is made only over an artifact whose checksum equals the checksum in the build record or the assembly record.
3. After each session the signed artifacts are entered in the list of signed versions with the checksums of the ceremony record (section 10.2). The release build refuses to build packages for a version that the list already contains, and the Media builder refuses to assemble an image for a version and an architecture for which the list already contains an image.
4. Nothing is signed twice under one version with different content.
5. A key of a release series signs no development preview, and a preview key signs nothing of a release series.

### 7.4 Consequence of signing candidates

Because an approved candidate is published unchanged, every candidate is signed with the keys of its series. `signify(1)` has no means to revoke a signature or a key ([S-MAN-SIGNIFY]). A candidate that is withdrawn therefore remains verifiable with the public keys of its series, and `pkg_add(1)` accepts its packages when they are offered to a system that holds an older version. A valid signature shows that the project built and signed an artifact. It does not show that the artifact is a general release.

The controls are the following.

1. The list of versions states the status of every signed version, and the download page and the release notes name the versions that are general releases (section 10.2).
2. The artifacts of a withdrawn candidate are removed from the servers of the project.
3. Every later build of the series has a higher version, and `pkg_add(1)` does not replace a package with an older version in the way the helper uses it (KOS-SEC-06, section 8.2).
4. A withdrawn candidate that contains a security defect is handled as a vulnerability of the series: the corrected version is released, and an advisory is published (KOS-OPS-05, section 5).

These controls do not prevent a person who controls the path between a system and the repository from offering the packages of a withdrawn candidate to a system that has not yet received a later version.

## 8. Publication

### 8.1 Locations

| Location | Content | Read by |
|---|---|---|
| kulea package repository | One directory for each baseline release and architecture, with the current package set of the series and its release descriptor (KOS-ARC-06, section 6.2) | `pkg_add(1)` and the Update Manager of installed systems |
| Download location | For each maintained series: the current image, the files `SHA256` and `SHA256.sig`, the inventory, and the release notes. The source archive of each published image with its manifest, which stays there after the image is withdrawn for the period of KOS-OPS-06, section 5.4. | People who install kulea OS, and recipients of an image |
| Project site | Release notes, the list of versions, the public keys, the verification instructions, the qualified hardware list, the conformance statement, advisories | Everyone |
| Candidate location | The artifacts of the current release candidate, in the same arrangement, at an address that no general release is configured to use | Project test systems and testers |
| Preview location | Development previews | Contributors |

All locations serve static files over HTTPS. The server of the kulea package repository also returns a directory listing, from which `pkg_add(1)` takes the list of packages (KOS-ARC-06, section 6.2). No location holds a private key. The integrity of every artifact rests on its signature and not on the server, so a location can be served by hosts that the project does not operate (KOS-SEC-06, section 8.1).

### 8.2 Publication of a candidate

After the signing sessions the artifacts of a candidate are placed in the candidate location. A host that took no part in the build downloads them and verifies the signatures with the public keys and the checksums with the ceremony record. A person who did not take part in the release then verifies the image by following the published instructions on OpenBSD and on one other operating system, and confirms that an image altered by one byte fails the verification on both (NFR-SEC-017, criterion RRC-22).

### 8.3 Publication of a general release

Publication starts when the release readiness record contains the approval of the project owner. Its steps are the following.

1. Copy the artifacts of the approved candidate to their locations without any change. The checksum of every copied file equals the checksum in the ceremony record.
2. Publish the package set as a unit. The complete set is uploaded under a new directory name, and the directory that the package path names is switched to it in one step, so that a system never sees a part of a build (KOS-SEC-06, section 8.3).
3. From a host that took no part in the build, download the published files and verify them as in section 8.2. The host also retrieves the directory listing of the package repository and checks that every file that it names is present: in VT-009 `pkg_add(1)` passed over a listed file that was missing and installed an older one without a message (KOS-ARC-06, section 6.2).
4. Publish the descriptors. In step U the first descriptor of the new series is published with the package set, and the descriptor of the current series that names the new series is published last. Its availability is the publication of the upgrade path (section 3.3).
5. Publish the release notes, the list of versions with the new status, and, for an image, the download page with the verification instructions, the inventory, and the source archive.
6. Announce the release on the project site, with the advisories that it closes.
7. Write the publication record with the dates of section 3.3, and remove the candidate from the candidate location.

The descriptor issue that names the new series carries the planned day of the publication as its date of issue, and the upgrade path is published on that day (KOS-OPS-05, section 2.3).

Nothing is published to users by an automated job. Every publication is performed by a person after the approval (KOS-OPS-02, section 3).

### 8.4 Download page

The download page of an image states the version with its baseline release in the form "kulea OS 1.0.0 (OpenBSD 8.0)", the status of the version, the SHA-256 checksum, the text of the public media key, and the commands that verify the image before it is written to a storage device, for each case of KOS-SEC-06, section 5.1. It links the release notes, the qualified hardware list, the inventory, and the source archive. Between step U and step M of a new series it states that the offered image belongs to the previous series and that the installed system is to be upgraded after installation.

### 8.5 Retention and request logs

1. The kulea package repository holds the current package set of each maintained series. Earlier package sets are kept in the release records. The retention of a series after its end of maintenance is specified in KOS-OPS-05, section 2.4.
2. The download location offers the current image of each maintained series. The source archive of an image is kept as KOS-OPS-06, section 5.4, specifies.
3. The servers of the repository and of the download location record the network address, the time, and the requested file of each request. These logs are kept for at most 14 days and are then deleted. Counts that contain no network address are kept without a limit. The period is stated in the user guide with the list of network connections (NFR-PRV-002).
4. The credentials that allow publication are held as KOS-OPS-02, section 6, specifies.

## 9. Release procedure checklist

The checklist applies to every release candidate. Each step has a result that is entered in the release records. A step that fails stops the procedure. When anything has been signed by then, the version is withdrawn, and the next candidate has the next `PATCH` number.

The development role performs parts A, B, D, and F. The key custodians perform parts C and E. The architecture role prepares the release readiness record and performs part G together with the development role. The project owner decides in part H.

**Part A: Preparation**

| Step | Action | Result |
|---|---|---|
| A1 | Confirm the baseline: it is the most recent OpenBSD release, or the release that the project owner has decided under [KOS-PMG-01](../project/roadmap.md), section 4.5 (criterion RRC-05). | Baseline entry of the readiness record |
| A2 | Confirm the entry conditions of the release candidate cycle for the first candidate of a release (KOS-OPS-04, section 10.1). For a later candidate, confirm that it differs from the earlier one only by the permitted changes (KOS-OPS-04, section 10.3). | Change list |
| A3 | Assign the version: the next `PATCH` number of the series that is not in the list of signed versions. Enter it in the release file, the ports, and the release notes by a reviewed change. | Merged change |
| A4 | Confirm that the pipeline passed every gate for the commit of that change (KOS-OPS-02, section 3), and create the tag, which is the version string. | Tag, pipeline record |
| A5 | Confirm that the keys of the series exist and that the custodians are available for the sessions. | Entry in the release records |

**Part B: Build**

| Step | Action | Result |
|---|---|---|
| B1 | Prepare the release build host and place the inputs on it (sections 4.2 and 4.3). | Start of the build record |
| B2 | Run the checks before the build. The build stops when the version in the tag, the release file, the ports, and the release notes do not agree; when the series and the baseline release do not agree with the release descriptor; when the version is in the list of signed versions; when a commit since the preceding tag lacks a sign-off (KOS-OPS-06, section 9); when the license checks fail (KOS-OPS-06, sections 2.4 and 4.7); when the dependency list differs from the reviewed list; or when the kernel version string carries a suffix. | Check results |
| B3 | Confirm that the advisory check of the lock file, run on a host with network access, reports no advisory without a recorded decision (KOS-SEC-06, section 6.5; criterion RRC-17). | Advisory check record |
| B4 | Build the packages with the network blocked (section 5.2). | Unsigned packages, build log |
| B5 | Run the checks on the built packages (section 5.3). | Check results |
| B6 | Complete the build record and send the checksum list on the second path (section 4.4). When builds have been shown to be reproducible, repeat B1 to B5 on a second host and compare the checksums (section 11). | Build record |

**Part C: Package session**

| Step | Action | Result |
|---|---|---|
| C1 | Sign the packages, and the descriptor issues that the release needs, in a signing session (section 7.2). | Signed artifacts, ceremony record |
| C2 | Enter the version in the list of signed versions with the status "release candidate". | Updated list |

**Part D: Image assembly** (releases that include an image)

| Step | Action | Result |
|---|---|---|
| D1 | Acquire the inputs of the media specification and record the date (section 6.4). | Input list |
| D2 | Create the assembly machine and assemble the image without a network (sections 6.3 and 6.5). | Image |
| D3 | Run the checks on the image, generate the inventory, and complete the assembly record (sections 6.6 and 6.7). | Assembly record, inventory |
| D4 | Build the source archive of the image and its manifest (KOS-OPS-06, section 5.4). | Source archive, manifest |

**Part E: Image session** (releases that include an image)

| Step | Action | Result |
|---|---|---|
| E1 | Sign the checksum list of the image in a signing session (section 7.2). | `SHA256.sig`, ceremony record |

**Part F: Candidate publication**

| Step | Action | Result |
|---|---|---|
| F1 | Place the artifacts in the candidate location and verify them from an independent host (section 8.2). | Verification record |
| F2 | Have a person who did not take part in the release verify the image by the published instructions (section 8.2). | Record for RRC-22 |

**Part G: Evaluation**

| Step | Action | Result |
|---|---|---|
| G1 | Run stages 2 to 8 of the release candidate cycle that apply to the release type and step (KOS-OPS-04, section 10.2). | Cycle records |
| G2 | Complete the license review of the release and the retrieval test of the source archive (KOS-OPS-06, sections 5.5 and 5.6). | Evidence for RRC-36 and RRC-37 |
| G3 | Confirm that the erratum tests, the package monitoring, and the advisory procedure are in operation for the series, and that every base patch published so far has passed its test (KOS-OPS-05). | Evidence for RRC-08 and RRC-38 |
| G4 | Complete the release notes (section 10.1) and compare every statement in them, in the qualified hardware list, and in the conformance statement with the evidence. | Final release notes |
| G5 | Prepare the release readiness record with the result of every criterion and the release recommendation (KOS-PMG-05, section 6). | Readiness record |

**Part H: Decision**

| Step | Action | Result |
|---|---|---|
| H1 | Release readiness review (KOS-PMG-05, section 3). | Review entry |
| H2 | Decision of the project owner: approval, approval with waivers, or return of the candidate. The decision is recorded with its date. | Decision in the readiness record |

After an approval the release is published by the steps of section 8.3, and the status of the version becomes "general release". After a return the version is marked "withdrawn" with the reason, its artifacts are removed from the candidate location, and the procedure starts again at part A.

A release that corrects a vulnerability follows the same checklist. The project owner can approve it with waivers of criteria (KOS-PMG-05, section 4.12). No step of parts B, C, E, and F is omitted for any release.

## 10. Release notes and inventory

### 10.1 Release notes

Every release is published with release notes (FR-DOC-003, criterion RRC-34). They are a document of the repository, reviewed like every other change, installed with the documentation of the release, and available at the location that the release descriptor names, so that they can be read from the Update Manager before an upgrade.

| Part | Content |
|---|---|
| Identification | Version, release series, baseline release in the form "kulea OS 1.0.0 (OpenBSD 8.0)", architecture, date of publication, and release type. A development preview is named as one. |
| Versions of the series | The list of section 10.2 for the series. |
| Changes in behavior | Every change that a user or an administrator can observe since the preceding release, including changed defaults. |
| Changes of the baseline | For the first release of a series: the changes of the OpenBSD release that affect a kulea OS system, with references to the release page and the upgrade guide of OpenBSD. |
| Security corrections | Each vulnerability corrected in a kulea OS component, with the reference to its advisory (NFR-SEC-014). |
| Known limitations | Requirements that are not met, with their waivers. Known defects. Functions that are absent. The limits that follow from the baseline release. |
| Upgrade procedure | The steps, the required free space, the number of restarts, the backup advice, and every manual step. |
| Maintenance | The end of maintenance of the preceding series, and the publication record of section 3.4. |
| Verification | The public keys of the series as text and the reference to the verification instructions. |
| Licensing | The locations of the inventory, the notice document, and the source archive. |

A statement that the evidence does not support is corrected or removed before publication. It is not waived (KOS-PMG-05, section 3).

### 10.2 List of versions

The list of versions records every version that was signed. It is a file of the repository, it is the list that the release build consults (section 7.3), and it is published on the project site and in the release notes.

| Field | Content |
|---|---|
| Version | `MAJOR.MINOR.PATCH` |
| Baseline release | OpenBSD release of the series |
| Signed | Date of each signing session, with the reference to the ceremony record |
| Artifacts | The package set, and the image for each architecture when one was signed |
| Status of each artifact | Release candidate, general release, or withdrawn |
| Decision | Date of the approval or of the withdrawal, and the reason for a withdrawal |

The version numbers of the general releases of a series are not always consecutive, because withdrawn versions are not used again.

### 10.3 Inventories

| Inventory | Content | Produced by |
|---|---|---|
| Package inventory of a version | For each kulea package: name, version, source revision, and the SHA-256 checksum of the signed package | Release build and ceremony record |
| Dependency list of a version | For each third-party crate compiled into a component: name, version, license, checksum, and the reference to its review (NFR-MNT-004) | Release build, from the lock file. It equals the reviewed list of KOS-SEC-06, section 6.3. |
| Software inventory of an image | For each file set, official package, firmware package, and kulea package on the image: name, version, license, license class, origin, and SHA-256 checksum (NFR-LIC-002) | Media builder, from the content of the image (KOS-OPS-06, section 5.2) |

No inventory is written by hand. The Media builder compares the software inventory with the inputs of the assembly (section 6.6, check 8).

### 10.4 Notice document

The notice document of an image is generated with the inventory. It is placed at the top level of the image and is installed with the default configuration package (KOS-OPS-06, section 5.3).

### 10.5 Release records

The release records (DLV-6) of a version are the build record, the assembly record, the ceremony records, the pipeline record of the tagged commit, the records of the release candidate cycle, the release readiness record, the release notes, the inventories, the manifest of the source archive, the verification records of section 8, and the publication record. They are kept for the life of the project. The signed artifacts of every version, including withdrawn ones, are kept with them.

## 11. Reproducibility

NFR-MNT-008 states the objective, with priority P2: two builds of a kulea package from the same source revision in the documented build environment produce packages with identical contents. The objective is not established. No two builds of a package have been compared.

1. **What is compared.** The comparison covers unsigned packages: their packing lists and the checksums of their files. Signed packages are not compared, because the package tools record the date of signing in a signed package ([S-SRC-PKG-ADD]).
2. **Known obstacles.** The properties of the toolchain that bear on identical output are recorded in KOS-ARC-03, sections 3.3 and 3.4: the Cargo option that removes build paths from compiled output is not available in the stable toolchain, and the cargo module of the ports tree runs the build without the option that enforces the lock file. The second is covered by the dependency list check of section 5.3.
3. **Validation.** VT-011 builds a test package on two separately installed hosts, compares the results, and records the cause of every difference.
4. **Until builds agree.** A release is built once. The signing session compares the packages with the record of that one build, which detects a change after the build and does not detect a build host that produced a wrong package (KOS-SEC-06, section 7.3). This residual risk is entry RSK-31 of the risk register ([KOS-PMG-03](../project/risks.md)).
5. **When builds agree.** Release builds are made on two separately installed release build hosts, and the packages are signed only when the checksums of both builds are equal. Step B6 of the checklist then includes the comparison.
6. **Images.** An identical image from two assemblies is not an objective. The content of an image depends on the date of the acquisition and on the creation of its filesystems. The control for an image is the comparison of its content with verified inputs (section 6.6) and the inventory that is generated from the image itself.

Until the objective is met, no published statement describes kulea OS packages as reproducible.

<!-- source-links -->
[S-MAN-FW-UPDATE]: ../reference/sources.md#s-man-fw-update
[S-MAN-PKG-ADD]: ../reference/sources.md#s-man-pkg-add
[S-MAN-PKG-SIGN]: ../reference/sources.md#s-man-pkg-sign
[S-MAN-PORTS7]: ../reference/sources.md#s-man-ports7
[S-MAN-RELEASE8]: ../reference/sources.md#s-man-release8
[S-MAN-SIGNIFY]: ../reference/sources.md#s-man-signify
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-80-TOP]: ../reference/sources.md#s-mir-80-top
[S-MIR-SNAPSHOTS]: ../reference/sources.md#s-mir-snapshots
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-PORTS-INFRA]: ../reference/sources.md#s-ports-infra
[S-PORTS-RUST]: ../reference/sources.md#s-ports-rust
[S-SRC-ETC-MAKEFILE]: ../reference/sources.md#s-src-etc-makefile
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-IMG-AMD64]: ../reference/sources.md#s-src-img-amd64
[S-SRC-PF-CONF]: ../reference/sources.md#s-src-pf-conf
[S-SRC-PKG-ADD]: ../reference/sources.md#s-src-pkg-add
