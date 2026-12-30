# Supply Chain Security

| Field | Value |
|---|---|
| Document ID | KOS-SEC-06 |
| Version | 1.0.3 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-30 |

## 1. Purpose

This document specifies how software reaches a kulea OS system without unauthorized change: the chain of artifacts from their origin to the installed system, the trust anchors and the signing keys of the project, the procedure under which the keys are generated and used, the verification at installation, update, and upgrade, the review of compiled-in dependencies, the integrity of builds, the protection of the repository, the response to a compromise, the handling of firmware, and the limits of all of these.

It serves NFR-SEC-004, NFR-SEC-013, NFR-SEC-017, NFR-MNT-003, NFR-MNT-004, and NFR-MNT-008 ([KOS-REQ-02](../requirements/non-functional.md)), and FR-INS-012 to FR-INS-014 ([KOS-REQ-01](../requirements/functional.md)). It follows ADR-0004, which is Accepted, and the recommendations of ADR-0005, ADR-0020, and ADR-0021, which are Proposed ([KOS-PMG-02](../project/decisions.md)).

The update and upgrade mechanics are specified in [KOS-ARC-06](../architecture/packages-updates.md). The threat scenarios that this document answers are those of trust boundary TB-3 in [KOS-SEC-01](threat-model.md) and [KOS-SEC-03](privilege-trust.md), section 3.

Statements about OpenBSD tools are taken from their manual pages and sources in a development tree later than the 8.0 release; VT-039 checked them against the release, and [KOS-REF-02](../reference/sources.md) states the result for each source. Where a validation task has observed a tool, the text names the record of the task. No key of the project exists at the date of this document, and no part of the procedure has been performed. The procedure is rehearsed with test keys in VT-025 ([KOS-PMG-04](../project/backlog.md)).

## 2. Artifact chain

### 2.1 Artifacts

| Artifact | Origin | Signed by | Path to the installed system | Verified by |
|---|---|---|---|---|
| File sets of the base system | Built and signed by OpenBSD | `openbsd-NN-base` | Mirror to `sysupgrade(8)`. Mirror to the image assembly, then on the installation image to the installation script. | `sysupgrade(8)`. The installation script. The image assembly ([KOS-OPS-01](../operations/build-release.md), section 6). |
| Base patches | OpenBSD | `openbsd-NN-syspatch` | Mirror to `syspatch(8)` | `syspatch(8)` |
| System databases | OpenBSD | `openbsd-NN-base` | `ftp.openbsd.org` to `dbupdate(8)` | `dbupdate(8)` |
| Official packages, including the compiler that builds kulea components | Built and signed by OpenBSD | `openbsd-NN-pkg` | Mirror to `pkg_add(1)`. Mirror to the image assembly and to the build hosts. | `pkg_add(1)` |
| Firmware | Packaged and signed by OpenBSD | `openbsd-NN-fw` | `firmware.openbsd.org` to `fw_update(8)`, or on the installation image | `fw_update(8)` |
| Sources of third-party libraries compiled into kulea components | Their authors, through the crate registry | Not signed | Retrieved once, recorded with a checksum, and stored as a vendored archive (section 6) | The ports framework compares each archive with its recorded checksum before a build (section 7) |
| Sources of kulea components | The project's repositories, at the tag of the version | Not signed. Protected by review and by the records of the repository. | To the build hosts | Review ([KOS-OPS-04](../operations/quality-assurance.md)) |
| kulea packages | Built on the build hosts with the ports framework ([ADR-0021](../adr/0021-packaging-of-kulea-software.md)) | `kulea-NN-pkg`, in a signing session | kulea package repository, or on the installation image | `pkg_add(1)` |
| Installation image | Assembled by the media builder (KC-17) from the artifacts above | `kulea-NN-media`, over its checksum list | Download site to the user | The user, with `signify(1)`, before writing the image (section 5.1) |
| Release descriptor | Written for each release series | `kulea-NN-media` | kulea package repository to the Privileged Helper | `signify(1)`, started by the descriptor process of the Privileged Helper, which runs without root privilege (KOS-ARC-06, section 7.3) |

`NN` is the number of the baseline release without the dot.

### 2.2 Rules of the chain

1. The project signs only what it has built or assembled: kulea packages, installation images, and release descriptors.
2. Artifacts of OpenBSD reach the installed system with the signature of OpenBSD and are verified against the keys of OpenBSD at the point of installation. This also holds for the copies that the installation image carries.
3. No artifact is accepted because of the transport over which it arrived. HTTPS protects the privacy of requests and makes interference harder. It is not the basis of acceptance. The one exception is the first download of an image and of a public key by a person who has no trust anchor yet (section 11).
4. No private key of the project is present on a build host, on a repository server, or on any computer with a network connection (NFR-SEC-013).
5. No kulea OS component implements signature verification. Verification is performed by `signify(1)` under the tools of the base system (NFR-SEC-004).

## 3. Trust anchors and key hierarchy

### 3.1 Trust anchors on an installed system

The trust anchors are the public keys in `/etc/signify`.

1. The file sets of the base system install the keys of OpenBSD. In the examined tree the directory holds 36 public keys: the base, firmware, package, and base patch keys of each release from 7.3 to 8.1 ([S-SRC-SIGNIFY-KEYS]). OpenBSD ships the keys of the current release, of the next release, and of older releases ([S-MAN-SYSUPGRADE]).
2. kulea OS adds four public keys: the package key and the media key of the installed release series, and the package key and the media key of the following series (NFR-SEC-013). This is entry DEV-05 of the deviation register ([KOS-ARC-02](../architecture/openbsd-integration.md), section 6).
3. The keys are files of the default configuration package (KC-12), installed into `/etc/signify` through the sample mechanism of the package tools. A key file that is identical to the copy in the package is removed when a later version of the package no longer contains it, and a key file that already exists is left as it is ([S-MAN-PKG-CREATE], [S-SRC-PKG-SAMPLE]). A release upgrade therefore removes the keys of the previous series and adds the keys of the series after the next.
4. At installation, the site set of the installation image places the four keys in the new system before the first kulea package is installed, so that `pkg_add(1)` verifies every kulea package, including the default configuration package itself ([KOS-ARC-05](../architecture/install-boot-storage.md), sections 2.1 and 3.5). The default configuration package finds the keys in place and takes over their maintenance.

VT-009 observed the delivery and the change of the keys with test keys (record of VT-009, rows T-1 to T-3):

- The package creates a key file that is absent. It leaves one that exists, equal or different, and prints nothing in either case.
- The update to the package of the next series removes the unchanged key files of the previous series and adds those of the series after the next. A package signed with the key of the previous series is refused afterwards.
- A key file of the previous series that was changed, even in its comment line only, is kept. A package signed with that key is still accepted.
- The removal of the package removes all four key files and prints nothing, although files of the same content had been placed before the package was installed, as the site set places them. A package signed with a key of the project is refused afterwards.

Two rules follow from these results.

5. **Comparison.** After every package operation the helper compares the key files of the project in `/etc/signify` with the copies that the installed default configuration package holds: the files whose names begin with `kulea-` are exactly the key files of that package, each equal to its copy. A difference is reported as a failed verification, like a signer that is not expected (KOS-ARC-06, section 3.2, rule 5).
6. **Protection from removal.** The package of the Privileged Helper declares the default configuration package as a dependency, because the helper reads from it which key is expected. `pkg_delete(1)` then refuses to remove the default configuration package while the helper is installed (record of VT-009, row A-5, for a dependency). The default configuration package depends on no other kulea package, so that no cycle arises.

Not decided with this version: how the key files are put back when they are missing or changed, since the kulea package repository cannot supply them to a system that refuses its packages; and what removes a changed key file of a series that has ended. Both are matter 9 of [KOS-PMG-02](../project/decisions.md), section 7. In the rehearsal of VT-008 the update of the package removed the unchanged test key of the series before and added that of the series after the next, as item 3 describes (record of VT-008, row U-13).

### 3.2 Keys of the project

Each release series has two key pairs. A key is used for one series only ([ADR-0020](../adr/0020-release-signing-and-trust-anchors.md)).

| Key | Signs | Verified by | How the verifier selects the key |
|---|---|---|---|
| `kulea-NN-pkg` | kulea packages of the series | `pkg_add(1)` | Any key in `/etc/signify` whose name ends in `-pkg.pub` (section 3.3) |
| `kulea-NN-media` | The checksum list of each installation image of the series, the checksum list of the project content on each image (KOS-ARC-05, section 2.1), and the release descriptor of the series | The user, with `signify(1)`. The installation back end and the descriptor process of the Privileged Helper, by starting `signify(1)`. | Named explicitly by path |

1. **Names.** `NN` is the number of the baseline release of the series without the dot, as in the key names of OpenBSD. From series 1.0 onward each series has exactly one baseline release ([ADR-0026](../adr/0026-versioning-and-release-identification.md)), so the name identifies the series. The number has two or three digits and stays unambiguous when the MINOR number of the kulea OS version reaches two digits. The key that signs packages has a name that ends in `pkg`, which the package tools require ([S-OB-FAQ-PORTS]).
2. **Two keys, not one.** The package key is accepted by `pkg_add(1)` for the installation of software as root. The media key is not: `pkg_add(1)` checks the key type through the name of the key file ([S-MAN-SIGNIFY], [S-SRC-PKG-PATH]). The separation keeps a disclosure of the media key from becoming a way to install packages, and lets the two keys be used in sessions of different frequency.
3. **Preview keys.** A development preview is signed with preview keys. Preview keys are generated outside the procedure of section 4, have names that contain the word `preview`, and are never installed as trust anchors by a general release. A key of a release series never signs a preview ([KOS-PMG-05](../project/release-readiness.md), section 2.1). Keys used in tests and in VT-025 follow the same rule.
4. **Publication of public keys.** The public keys of a series are published on the project site over HTTPS, in the release notes and the user guide as text, and in the source repository of the default configuration. A public key is a text file of two lines ([S-SRC-SIGNIFY-KEYS]), which a person can compare between these copies. A system of the preceding series already holds them in `/etc/signify`.

### 3.3 What the package tools trust

`pkg_add(1)` verifies a package by starting `signify(1)` with the key type `pkg` and without naming a key. `signify(1)` then takes the key name from the signature and accepts any key file of that type in `/etc/signify` ([S-SRC-PKG-PATH], [S-SRC-SIGNIFY], [S-MAN-SIGNIFY]). Three facts follow.

1. Every package key in `/etc/signify` is trusted for every repository and for every package name. `pkg_add(1)` has no setting that binds a key to a repository. The manual page describes a definition `-D SIGNER` for a list of trusted signers, and no code of the examined tree reads it ([S-SRC-PKG-PATH]). VT-009 confirmed on the baseline release that the definition restricts nothing (record of VT-009, row S-3).
2. The kulea package key therefore has the authority of the OpenBSD package key on every system of its series. A person who holds the private key and can place a file in a repository that a system uses, or on the network path to it, can install software as root on that system.
3. The other tools are not widened by the keys of the project. `syspatch(8)`, `fw_update(8)`, and `dbupdate(8)` name the key of OpenBSD that they accept, and `sysupgrade(8)` accepts a checksum list only when its key name has the form `openbsd-NN-base.pub` ([S-SRC-SYSPATCH], [S-SRC-FW-UPDATE], [S-SRC-DBUPDATE], [S-SRC-SYSUPGRADE]). One path of `sysupgrade(8)` verifies a bundle of keys from `ftp.openbsd.org` with any key of the directory. The tool takes this path only when the base key of the target release is missing, which is not the case in an upgrade to the following release ([S-SRC-SYSUPGRADE], [S-MAN-SYSUPGRADE]).

The consequences for the design are:

1. **Key protection.** The private package key is protected as a credential that gives root access to every installed system of the series. This is the reason for the offline procedure of section 4 and for the limit of one series per key.
2. **Name scoping.** The Privileged Helper requests names that begin with `kulea-` with a package path in which the official repositories come first, and every other name with the official repositories only (KOS-ARC-06, section 6.3). For a name that is requested, the kulea package repository is therefore not consulted when the name is official. This does not hold for a dependency: when a package of a test repository in the second place of the path required a higher version under an official name, `pkg_add(1)` took it from that repository and replaced the official package without a message (record of VT-009, row R-4). The signer check of item 3 reports it.
3. **Signer check.** After each package operation the helper compares the recorded signer of every installed package with the key expected for its name and reports a mismatch (KOS-ARC-06, section 3.2). The check detects a package under an official name that was signed with a key of the project, and a package that was signed with the key of an earlier OpenBSD release.
4. **Scope of the repository.** The repository contains only packages named `kulea-*` ([ADR-0005](../adr/0005-kulea-package-repository-scope.md)). A package of the project under another name is therefore always an error or an attack, and the package conformance test treats it as a failure (NFR-CMP-004).

Controls 2 to 4 reduce the effect of mistakes and make misuse visible. They do not limit a holder of the private key (section 11).

### 3.4 Life of a key

| Phase | Time | State |
|---|---|---|
| Generation | Before the series that precedes it is published, so that that series can ship the public keys | Private keys on their own key volume, sealed and unused (section 4.5) |
| Use | From the first release candidate of the series until the end of its maintenance | Used in signing sessions only |
| Destruction | After the end of maintenance of the series ([KOS-OPS-05](../operations/maintenance-support.md), section 2) | The key volumes of the series are overwritten under the two-person procedure, and the destruction is recorded |

A system that has not been upgraded continues to trust the public keys of its series. The destruction of the private keys removes the possibility of a later disclosure.

## 4. Key ceremony

### 4.1 Principle

Every generation, use, backup, and destruction of a private key of a release series takes place on equipment without a network connection, in the presence of two appointed persons, neither of whom is able to use a key alone. Each event is recorded, and the record is signed by both (NFR-SEC-013).

The two-person rule is implemented by separating possession from knowledge. The manual of `signify(1)` describes no function for shared or threshold signing ([S-MAN-SIGNIFY]).

### 4.2 Roles

| Role | Holds | Does not hold |
|---|---|---|
| Key custodian | The key volumes of the series | The passphrases of the key volumes |
| Passphrase custodian | The passphrases of the key volumes | A key volume, outside a session |
| Project owner | The appointment of the custodians, the ceremony records, and the decision on every exception | No additional access through this role |

1. The project owner appoints the two custodians in writing before the first ceremony. The project owner can be one of them.
2. The two custodians are different persons for a given series.
3. A recovery copy of each passphrase is kept in a sealed, tamper-evident envelope at a place to which the key custodian has no access. It is opened only by decision of the project owner, in the presence of two persons, and the opening is recorded.
4. No person has access both to a key volume and to its passphrase or to the recovery copy of that passphrase.

### 4.3 Equipment

| Item | Specification |
|---|---|
| Signing machine | A computer that is used for no other purpose. It has no network connection: its network interfaces are removed or disabled, and it is never connected after its installation. It runs the current OpenBSD release, installed anew before each key generation from file sets that both custodians verified against the checksum list signed by OpenBSD. Between sessions it is stored in a sealed container, and the seal is checked and recorded at each session. |
| Key volume | A removable storage device that holds one encrypted volume of the base system's disk encryption, unlocked with a passphrase ([S-OB-FAQ-DISK]). One key volume and one backup key volume exist for each series. The volumes of different series have different passphrases. |
| Transfer media | Removable storage devices that carry the artifacts to be signed to the signing machine and the signed artifacts back. They are mounted on the signing machine without permission to execute files ([S-MAN-MOUNT]). |
| Ceremony record | A written form, completed during the session and signed by both custodians. |

The private keys are generated without a `signify(1)` passphrase, as in the procedure that OpenBSD documents for package keys ([S-OB-FAQ-PORTS]), because `pkg_sign(1)` uses the key once for every package. The protection of the keys at rest is the encryption of the key volume.

### 4.4 Key generation

Keys are generated for one series at a time. The first ceremony generates the keys of the first series and of the series that follows it. Each later ceremony generates the keys of the series after the next, before the next series is published.

1. Both custodians check the seal of the signing machine and its installation record.
2. Two new storage devices are prepared as key volumes. The passphrase custodian chooses the passphrase and enters it without the key custodian observing it.
3. The key pairs `kulea-NN-pkg` and `kulea-NN-media` are generated with `signify -G` on the key volume ([S-MAN-SIGNIFY]).
4. A test file is signed with each private key and verified with the corresponding public key.
5. The content of the key volume is copied to the backup key volume, and the copy is compared.
6. The public keys are copied to a transfer medium. Both custodians write the text of each public key into the ceremony record.
7. The key volumes are detached. The key custodian takes both. The backup volume is sealed and is stored at a second place.
8. The record is completed and signed.

The public keys enter the source repository of the default configuration through a reviewed change, in which the reviewer compares the key text with the ceremony record.

### 4.5 Signing session

A signing session takes place for every build of a series that is to be published, including every release candidate, because the artifacts of an approved candidate are published unchanged (ADR-0026).

| Step | Action |
|---|---|
| 1 | Both custodians are present. They check the seal of the signing machine and name the version to be signed. |
| 2 | The transfer medium with the unsigned packages, the installation image, or the release descriptor is attached. |
| 3 | The signing machine computes the SHA-256 checksum of every artifact. One custodian reads the checksums from the signing machine, and the other compares them with the build record, which reaches the session on a path other than the transfer medium (KOS-OPS-01, section 4). A difference ends the session. |
| 4 | A release descriptor is read in full by both custodians. It is a text of at most 4096 bytes (KOS-ARC-06, section 7). |
| 5 | The key custodian attaches the key volume of the series, and the passphrase custodian unlocks it. |
| 6 | Packages are signed with `pkg_sign(1)` and the package key ([S-MAN-PKG-SIGN]). The checksum list of an image, the checksum list of the project content on it, and the release descriptor are signed with `signify -S` and the media key, with the signed content embedded ([S-MAN-SIGNIFY]). |
| 7 | Every signature is verified on the signing machine with the public key. |
| 8 | The key volume is detached before the transfer medium with the signed artifacts leaves the session. |
| 9 | The record is completed: date, persons, version, the checksum of every signed artifact, the keys used, and every irregularity. Both custodians sign it. |

Where two independent builds of a package set exist and agree (section 7), step 3 compares the checksums of both builds.

### 4.6 Records and review

1. The ceremony records are part of the release records. The record of a signing session is the evidence for criterion RRC-18 of the release readiness review (KOS-PMG-05, section 4.4), which cannot be waived.
2. The project owner reviews the records of each series.
3. A session that cannot follow the procedure is ended, and nothing is signed. The procedure has no form for one person. A change of the procedure is a change of this document and is decided by the project owner.

### 4.7 Preconditions

The procedure needs two persons who can meet at the signing machine for every published build. The appointment of the custodians, the purchase of the equipment, and the choice of the storage places are decisions of the project owner and precede backlog item BL-078. The rehearsal VT-025 measures the time that a session takes and tests the procedure, the rotation to the next series, and a simulated compromise with test keys.

## 5. Verification at installation, update, and upgrade

### 5.1 Verification of the installation image by the user

Every installation image is published with the file `SHA256`, which contains its SHA-256 checksum, and with the file `SHA256.sig`, the same list signed with the media key of the series (NFR-SEC-017). The form is the one that OpenBSD uses for its release files ([S-OB-FAQ-INSTALL]).

1. **On OpenBSD or kulea OS.** The image is verified with `signify -C`, the public media key, and the signed list, in the manner documented for OpenBSD images ([S-MAN-SIGNIFY], [S-OB-FAQ-INSTALL]). On a kulea OS system of the preceding series the public key is already present in `/etc/signify`.
2. **On another operating system.** A portable version of `signify` exists for Linux-based systems and is packaged by several distributions ([S-SIGNIFY-PORTABLE]). The instructions name it for at least one such system.
3. **Without `signify`.** A person who has no implementation of `signify` compares the SHA-256 checksum of the image with the checksum on the download page. This comparison detects a damaged download. Against a deliberate replacement it is as strong as the HTTPS connection to the project site and the integrity of that site.
4. **Instructions.** The download page and the user guide give the commands for each case, state what each case does and does not show, and present the verification as a step that precedes the writing of the image.

The instructions are tried on OpenBSD and on one other operating system by a person who did not take part in the release (KOS-PMG-05, criterion RRC-22). The choice of the operating systems that the instructions name is made after a trial with a test image, which is part of VT-025.

### 5.2 Verification during installation

The official installation images of OpenBSD contain no signed checksum list for the file sets on them, and OpenBSD documents that such an image is verified as a whole before use ([S-SRC-IMG-AMD64], [S-OB-FAQ-INSTALL]). The kulea OS image is also verified as a whole (section 5.1). In addition, the artifacts on it are verified again when they are installed.

| Artifact on the image | Verification at installation | Requirement |
|---|---|---|
| File sets | The image carries the checksum list signed by OpenBSD. The installation script verifies the list with the base key and compares every set with it. | FR-INS-012 |
| Official packages | `pkg_add(1)` verifies each package against a package key of OpenBSD. | FR-INS-013 |
| kulea packages | `pkg_add(1)` verifies each package against the package key of the series. | FR-INS-013 |
| Firmware | `fw_update(8)` installs from the directory on the image and verifies the files against the list signed with the firmware key of OpenBSD ([S-MAN-FW-UPDATE], [S-SRC-FW-UPDATE]). | FR-INS-014 |
| Site set and the other content of the project outside packages | In the graphical path, the installation back end verifies the checksum list of the project content with the media key and compares every file with it before the installation starts (KOS-ARC-05, section 3.3). In the path through the standard installer, this content is covered by the signature of the image only. | NFR-SEC-017 |
| Installation environment | Not verified again. It is covered by the signature of the image. | NFR-SEC-017 |

The trust anchors of the installation environment are part of the image. Their authenticity is therefore the authenticity of the image. The installation procedure is specified in KOS-ARC-05.

### 5.3 Verification at update and upgrade

The verification of base patches, system databases, packages, firmware, and file sets by the tools of the base system is specified in KOS-ARC-06, section 3. Two points concern the chain as a whole.

1. `sysupgrade(8)` verifies the file sets when it downloads them. The upgrade environment installs them from the local directory at the next start without a second signature check ([S-SRC-SYSUPGRADE]). Between the two, the sets are files in a directory that only root can write.
2. A release upgrade changes the trust anchors: the base system of the new release brings the keys of OpenBSD for that release, and the default configuration package of the new series changes the keys of the project (section 3.1).

## 6. Dependency review

### 6.1 Scope

The review covers every third-party library that is compiled into a kulea OS component: each crate in the lock file of a component, direct or transitive, and each library of the base system or of an official package that a component links (NFR-MNT-004). Libraries of the base system and of official packages are recorded with their versions and are not reviewed line by line, because OpenBSD maintains them. The criteria below apply to vendored sources.

Programs that take part in a build without being compiled into a component, such as the compiler and the build tools, are official packages of the baseline release (NFR-MNT-003).

### 6.2 Admission criteria

A dependency is admitted when it meets every criterion. A criterion that is not met needs an exception that the project owner approves and that the reviewed list records.

| Criterion | What is examined | Admitted when |
|---|---|---|
| Need | The function that the dependency provides, and the alternatives: the standard library of the language, a library of the base system or of an official package that the component already uses, and code of the project. | The dependency policy of [KOS-ARC-03](../architecture/languages-toolchain.md), section 7, permits a dependency for this function, and the alternatives are recorded with the reason for not using them. |
| License | The license of every file in the vendored archive. | The license is on the approved list of [KOS-OPS-06](../operations/licensing.md), section 4, and the notices that it requires are recorded. |
| Maintenance state | The source repository, the identifiable maintainers, the date of the last release, the handling of reported defects, and the advisories published against earlier versions. | The source is public, the dependency has a release within the 24 months before the review or its maintainers declare it complete, and past advisories were answered with corrected releases. |
| `unsafe` usage | Every use of `unsafe` in the source, and every binding to code in another language. | Each use is read and its purpose is recorded. A dependency that contains or binds code in another language is admitted only when that code is linked from the base system or from an official package. The cargo module of the ports framework removes bundled copies from a number of crates for this purpose ([S-PORTS-CARGO-MODULE], [S-MAN-CARGO-MODULE]). |
| Code that runs during the build | Build scripts and procedural macros. | Each is read. It needs no network access and writes only to the build directory. |
| Transitive count | The crates that the dependency adds to the lock file. | Every added crate passes this review, and the number of crates of the component after the addition is recorded with the reason for the increase. |
| Platform | Build and tests on the baseline release with the baseline compiler. | The dependency builds without network access through the cargo module of the ports framework, and its own tests pass on OpenBSD. |
| Advisory check | The advisory database for Rust crates, queried with the packaged `cargo-audit` ([S-PORTS-VERIFICATION], [S-RUST-SUPPLY-TOOLS]). | No advisory applies to the version, or the advisory is assessed as not applicable and the assessment is recorded. |
| Vendoring | The source archive of the exact version. | The archive is stored in the project's archive store, and its checksum is recorded in the checksum file of the port and in the reviewed list. |

### 6.3 Reviewed list

The reviewed list is a file under version control. For each dependency it records the name, the version, the checksum, the license, the origin, whether the dependency is direct or which dependency brings it in, the components that use it, the purpose, the result for each criterion, the reviewer, and the date.

1. The development role proposes a dependency with the information for each criterion. The architecture role reviews and decides. An exception is decided by the project owner ([KOS-FND-01](../foundation/charter.md), section 6).
2. The build generates the list of dependencies from the lock files and compares it with the reviewed list. A dependency or a version that the reviewed list does not contain fails the build (NFR-MNT-004).
3. The reviewed list of a release is part of its release records and of the license inventory (KOS-OPS-06).

### 6.4 Updating a dependency

1. A new version is a new entry. The review reads the published changes and the difference between the two source archives for the criteria `unsafe` usage and code that runs during the build, repeats the license and advisory checks, and records the new checksum.
2. An update that corrects a vulnerability which affects a kulea OS component is reviewed with priority, and the corrected component is released with an advisory (NFR-SEC-014, KOS-OPS-05, section 5).
3. A dependency that no component uses is removed from the lock files, the ports, and the archive store of later releases.
4. A dependency whose maintenance ends, or against which an advisory without a corrected release exists, is reviewed again. The result is one of: keep with a recorded assessment, replace, or take the needed code into the project.

### 6.5 Recurring advisory check

The advisory check runs against the lock files of every maintained series: at every release build, and on the schedule of the baseline tracking jobs ([KOS-OPS-02](../operations/ci.md), section 5). `cargo-audit` compares the lock files with the RustSec advisory database ([S-RUST-SUPPLY-TOOLS]). Obtaining the current state of that database needs network access. The check therefore runs on a host with network access and never as part of a package build. Its result and the revision of the database are recorded (criterion RRC-17 of KOS-PMG-05).

The advisory check finds published advisories. It does not find defects that nobody has reported, and it does not replace the reading of source that section 6.2 requires.

## 7. Build integrity

### 7.1 Inputs

A release build has four inputs, each identified in the build record (KOS-OPS-01, section 4).

1. The sources of the kulea OS components at the tag of the version (ADR-0026).
2. The ports directory of the project (KC-18) at the same tag, with the checksum files of its ports.
3. The vendored archives of the reviewed list.
4. The baseline release with its base patches, and the official packages that the build needs, among them the Rust compiler of the baseline release ([S-PORTS-RUST]).

### 7.2 Isolation and offline build

1. **Build host.** A build host is a dedicated installation of the baseline release, installed from verified file sets, on which the official packages were installed with `pkg_add(1)`. It holds no private key and no credential for publication.
2. **Checksums.** The ports framework compares every source archive with the checksum recorded in the port before it uses the archive ([S-MAN-PORTS7]).
3. **No network.** The build runs with outbound network access blocked (NFR-MNT-003). The cargo module configures the build tool for offline operation and replaces the crate registry with the directory of vendored archives ([S-PORTS-CARGO-MODULE], [S-MAN-CARGO-MODULE]).
4. **Privilege separation.** The ports framework builds as a dedicated unprivileged account and retrieves as another when its privilege separation is enabled ([S-MAN-PORTS7]). Build scripts and procedural macros of dependencies therefore run without root privilege. The privilege separation alone does not cut them off from the network: the packet filter rule of the baseline release for the build account covers its TCP and UDP sockets only, and VT-032 sent data of that account to another host through set-user-ID programs and the local mail service. A host that builds therefore uses the rule set and the mount option of KOS-OPS-02, section 6.2, rule 4.
5. **Clean environment.** Release builds run in a build chroot that is prepared with the ports infrastructure, and are driven by its bulk build tool, which removes packages that are no longer needed between builds ([S-PORTS-INFRA]). VT-009 built a test port with official dependencies in this way. In that run a package that was installed for one port was still present when a later port was built, and the later port found a program that it does not declare (record of VT-009, row B-4). That a port sees its declared dependencies only is therefore not established. Which setting of the tool or which preparation of the chroot achieves it was not examined.
6. **No signing.** The ports framework contains no signing step ([S-PORTS-INFRA]). The build produces unsigned packages. The framework writes no list of their checksums (record of VT-009, row B-3); the release build computes the checksums for the build record (KOS-OPS-01, section 4.4), and the signing session compares the checksums that it computes with that record (section 4.5, step 3). Signing takes place in that session.

### 7.3 Reproducibility

Identical output from two builds is an objective with priority P2 (NFR-MNT-008). It is not established: no two builds of a package have been compared. VT-011 compares two builds of a test package on separately installed hosts and records the cause of every difference.

Until two builds agree, a release is built once, and the signing session compares the artifacts with the record of that one build. This detects a change after the build. It does not detect a build host that produced a wrong package. When VT-011 shows that builds agree, release builds are made on two separately installed hosts and signed only when their checksums are equal.

### 7.4 Image assembly

The media builder assembles an image from file sets that it verified against the checksum list signed by OpenBSD, from official packages with verified signatures, from the firmware files with the list signed by OpenBSD, and from the signed kulea packages of the build (KOS-OPS-01, section 6, criterion RRC-21 of KOS-PMG-05). The assembly is recorded, and the image goes to a signing session.

## 8. Repository and mirror security

### 8.1 Properties of the kulea package repository

1. The repository is a set of static files: signed packages, the directory listing, and the signed release descriptor (KOS-ARC-06, section 6). It runs no program on behalf of a request.
2. A repository server holds no private key. A person who controls the server cannot create a package or a descriptor that an installed system accepts.
3. The server receives the requests of installed systems and nothing else. A request shows the network address, the time, the release, the architecture, and the names of the files requested (KOS-ARC-06, section 4.3). The project keeps request logs only as long as the operation of the service needs them and publishes the period ([KOS-OPS-01](../operations/build-release.md), section 8, NFR-PRV-002).
4. Because integrity does not depend on the server, the repository can be served by hosts that the project does not operate.

### 8.2 What a controlled server or network path can do

| Action | Effect | Countermeasure |
|---|---|---|
| Modify a package or the descriptor | Rejected by signature verification | `signify(1)` under `pkg_add(1)`, and for the descriptor under the descriptor process of the helper |
| Serve an older signed package | An installed package is not replaced: `pkg_add(1)` does not replace a package with an older version unless that is requested, and the helper never requests it ([S-MAN-PKG-ADD]). For a name that is not installed yet, the older version is installed, without a message (KOS-ARC-06, section 6.2; record of VT-009, row R-6). | Tool behavior |
| Serve an older signed descriptor | Rejected when the system has accepted a newer one. | Sequence number of the descriptor (KOS-ARC-06, section 7.3) |
| Withhold updates, or serve a state that was current earlier | The system learns of no update. | The review date of the descriptor, after which the Update Manager states that the maintenance status is not known. For the official packages, the signature date of the `quirks` package that `pkg_add(1)` displays ([S-MAN-PACKAGES7]). |
| Observe requests | Learns which systems ask for which files. | HTTPS between system and server. Retention limit for logs. |
| Deny service | No updates from this source. | Operational: restore the service. The OpenBSD sources are not affected. |

### 8.3 Publication

1. A build is published as a unit. The packages of a build are complete in the repository before the listing shows them, so that a system never sees a part of a build ([KOS-OPS-01](../operations/build-release.md), section 8).
2. After publication, a host that took no part in the build downloads the published files and verifies them with the public keys and the checksums of the signing record.
3. The credentials for publication are held as specified in [KOS-OPS-02](../operations/ci.md), section 6. They allow the actions of section 8.2 and nothing more.
4. The repository holds the current build of each maintained series, and the last build of an ended series for 12 months after its end of maintenance ([KOS-OPS-05](../operations/maintenance-support.md), section 2.4). Earlier builds are kept in the release records.

### 8.4 OpenBSD mirrors

1. The mirror of `/etc/installurl` supplies base patches, packages, and file sets. It is not trusted for integrity: every artifact is verified against a key of OpenBSD.
2. A mirror can withhold updates. The default mirror is the content delivery address of OpenBSD ([S-SRC-INSTALL-SUB]). Operation OP-18 accepts only entries of the mirror list that OpenBSD publishes (KOS-SEC-03, section 4.3).
3. `fw_update(8)` and `dbupdate(8)` use fixed hosts of OpenBSD (KOS-ARC-06, section 2.1).

## 9. Compromise response

### 9.1 Basis

`signify(1)` provides no mechanism for revoking a key and no expiry date for a key. Its manual describes neither ([S-MAN-SIGNIFY]). An installed system trusts a public key for as long as its file is in `/etc/signify`. A key is therefore withdrawn from installed systems only by an update that removes the file, and from the public by an advisory. A system that installs no update is not reached.

Every response is decided by the project owner and recorded. Every response includes an advisory (KOS-OPS-05, section 5).

### 9.2 Disclosure or suspected misuse of a package key

The key volume of the following series is stored unused and has its own passphrase (section 4.3). Its public keys are already trust anchors of the installed systems. It is the means of recovery.

1. Signing with the affected key stops.
2. The key volume of the following series is taken into use under the two-person procedure.
3. A new build of the affected series is published. All its kulea packages are signed with the package key of the following series. Its default configuration package no longer contains the affected public key, records the replacement as the package key of the series, and adds the public keys of a newly generated pair for the series after the next.
4. Installed systems receive this build as a routine update. `pkg_add(1)` accepts it, because the signing key is a trust anchor. The update removes the affected key from `/etc/signify` when the key file is unchanged. A changed key file stays, and the comparison of section 3.1, rule 5, reports it.
5. The advisory states the period of exposure, the command that removes the key by hand, and the way to list the recorded signer of every installed package, so that an administrator can look for packages that were signed with the affected key.
6. New installation images of the series are published, so that new installations do not trust the affected key.

A system that was attacked with the affected key before the update cannot be assumed to be restored by the update. The advisory states this and names reinstallation as the remedy for such a system.

### 9.3 Disclosure or suspected misuse of a media key

A holder of the media key can sign an installation image, the checksum list of the project content on it, and a release descriptor. A forged descriptor cannot cause a privileged action (KOS-ARC-06, section 7.3). A forged image is a complete compromise of a system that is installed from it.

The response follows section 9.2 with the media key of the following series: new images and a new descriptor are signed with it, the default configuration package records the replacement and removes the affected key, and the advisory names the checksums of the genuine images.

### 9.4 Other events

| Event | Assessment | Response |
|---|---|---|
| A key volume is lost, and its passphrase is not known to be disclosed | The keys are protected by the encryption of the volume. | The backup volume is used. The loss is recorded and reported to the project owner, who decides whether to respond as in section 9.2. |
| A build host is found to be compromised | Packages of the affected builds can contain changes that the signature covers. The keys are not affected, because no build host holds one. | The affected versions are withdrawn. Corrected builds with higher versions are published from a newly installed host. The advisory names the affected versions. |
| The repository server is found to be compromised | Section 8.2. | The server is installed anew. The published files are compared with the signing records. An advisory is published when older states were served. |
| A custodian is no longer available | The remaining custodian cannot use a key. | The project owner appoints a new custodian. For the passphrase custodian, the recovery copy is opened under section 4.2, and the passphrases are changed. |
| A key or the infrastructure of OpenBSD is reported as compromised | Outside the control of the project. | The project follows the instructions of OpenBSD, publishes an advisory for kulea OS users, and withholds releases until the baseline is confirmed. |

### 9.5 Rehearsal

The simulated compromise of VT-025 performs section 9.2 with test keys and a test repository: the switch to the following key, the removal of the affected key by a package update, and the result on a system that had installed a package signed with the affected key.

## 10. Firmware

1. **Source.** Firmware that is not part of the file sets is packaged by OpenBSD and published on `firmware.openbsd.org`, signed with the firmware key of the release. `fw_update(8)` installs the firmware that the hardware of the computer needs and registers it in the package database ([S-MAN-FW-UPDATE], [S-SRC-FW-UPDATE], [S-MIR-FIRMWARE]). The firmware ports include the microcode of AMD and Intel processors ([S-PORTS-FIRMWARE]).
2. **Verification.** `fw_update(8)` names the firmware key of OpenBSD in its code and accepts no other key. It verifies the signed checksum list and compares every file with it. The download uses HTTP, so integrity rests on the signature alone, and the requests are readable on the network path ([S-SRC-FW-UPDATE]).
3. **Installation media.** The image carries the firmware files as OpenBSD publishes them, with the checksum list signed by OpenBSD, for the firmware whose license permits redistribution (KOS-OPS-06, section 6). They are installed with `fw_update(8)` from the image, so the same verification applies without a network (FR-INS-014).
4. **No firmware of the project.** The project publishes no firmware, has no firmware key, and distributes no firmware that OpenBSD does not provide.
5. **Updates.** Firmware updates arrive through the firmware step of the routine update and take effect at the next start (KOS-ARC-06, section 4).
6. **Limit.** Firmware is code without published source that runs inside devices or, in the case of microcode, inside the processor. Its signature shows that it is the file that OpenBSD published. It shows nothing about its content. Neither OpenBSD nor the project reviews it.

## 11. Limits

1. **Trust in OpenBSD's build and signing infrastructure.** The base system, the official packages, the firmware packages, and the compiler that builds kulea components are built and signed by OpenBSD. kulea OS verifies that they are the files that OpenBSD published. It cannot verify how they were built. A compromise of that infrastructure or of a key of OpenBSD is outside the control of the project.
2. **Packages receive less review than the base system.** OpenBSD states that the ports collection does not go through the security audit of the base system ([S-OB-FAQ-PKG], [S-MAN-PACKAGES7]). A valid signature on an official package says who published it.
3. **First download.** A person who installs kulea OS for the first time has no trust anchor. The authenticity of the first image and of the first public key rests on the HTTPS connection to the project site, on the integrity of that site, and on the comparison of the published copies of the key (section 3.2).
4. **Verification of the image is an act of the user.** Nothing forces it. A person who writes an unverified image has no assurance about the installed system, because the trust anchors themselves come from the image (section 5.2).
5. **The package key is not limited by any tool.** `pkg_add(1)` has no restriction of a key to a repository or to a set of names (section 3.3). The protection of the private key and the destruction of old keys are the controls. Name scoping and the signer check reduce mistakes and make misuse visible.
6. **No revocation.** A disclosed key stays trusted on every system that does not install the update that removes it (section 9.1).
7. **Two persons, not a quorum.** The procedure of section 4 protects against a single person and against the loss of a single device. It does not protect against two custodians who act together, and it depends on the integrity of the signing machine.
8. **A single build is trusted until builds are shown to agree.** A build host that produces a wrong package is not detected by the signing session (section 7.3).
9. **Dependency review is a reading by people.** It reduces the chance that a harmful or abandoned dependency is admitted. It does not show that a dependency is free of defects.
10. **Withheld updates are detected late.** A system that is shown an older state of a mirror or of the repository learns of it through the dates of sections 8.2 and 8.4, and not at once.
11. **Statements of assurance.** Signatures, the offline procedure, and the review are measures that reduce defined risks. They are not evidence that an installed system is secure, and the project does not present them as such ([KOS-SEC-04](formal-methods.md), section 3).

<!-- source-links -->
[S-MAN-CARGO-MODULE]: ../reference/sources.md#s-man-cargo-module
[S-MAN-FW-UPDATE]: ../reference/sources.md#s-man-fw-update
[S-MAN-MOUNT]: ../reference/sources.md#s-man-mount
[S-MAN-PACKAGES7]: ../reference/sources.md#s-man-packages7
[S-MAN-PKG-ADD]: ../reference/sources.md#s-man-pkg-add
[S-MAN-PKG-CREATE]: ../reference/sources.md#s-man-pkg-create
[S-MAN-PKG-SIGN]: ../reference/sources.md#s-man-pkg-sign
[S-MAN-PORTS7]: ../reference/sources.md#s-man-ports7
[S-MAN-SIGNIFY]: ../reference/sources.md#s-man-signify
[S-MAN-SYSUPGRADE]: ../reference/sources.md#s-man-sysupgrade
[S-MIR-FIRMWARE]: ../reference/sources.md#s-mir-firmware
[S-OB-FAQ-DISK]: ../reference/sources.md#s-ob-faq-disk
[S-OB-FAQ-INSTALL]: ../reference/sources.md#s-ob-faq-install
[S-OB-FAQ-PKG]: ../reference/sources.md#s-ob-faq-pkg
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-PORTS-CARGO-MODULE]: ../reference/sources.md#s-ports-cargo-module
[S-PORTS-FIRMWARE]: ../reference/sources.md#s-ports-firmware
[S-PORTS-INFRA]: ../reference/sources.md#s-ports-infra
[S-PORTS-RUST]: ../reference/sources.md#s-ports-rust
[S-PORTS-VERIFICATION]: ../reference/sources.md#s-ports-verification
[S-RUST-SUPPLY-TOOLS]: ../reference/sources.md#s-rust-supply-tools
[S-SIGNIFY-PORTABLE]: ../reference/sources.md#s-signify-portable
[S-SRC-DBUPDATE]: ../reference/sources.md#s-src-dbupdate
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-IMG-AMD64]: ../reference/sources.md#s-src-img-amd64
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-PKG-PATH]: ../reference/sources.md#s-src-pkg-path
[S-SRC-PKG-SAMPLE]: ../reference/sources.md#s-src-pkg-sample
[S-SRC-SIGNIFY]: ../reference/sources.md#s-src-signify
[S-SRC-SIGNIFY-KEYS]: ../reference/sources.md#s-src-signify-keys
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
[S-SRC-SYSUPGRADE]: ../reference/sources.md#s-src-sysupgrade
