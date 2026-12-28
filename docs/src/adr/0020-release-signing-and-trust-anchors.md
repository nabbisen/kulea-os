# ADR-0020: Release signing, key management, and trust anchors

| Field | Value |
|---|---|
| Decision ID | ADR-0020 |
| Title | Release signing, key management, and trust anchors |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G2 |
| Result of VT-009 | 2026-12-27, on OpenBSD 8.0 in guests of the test rig, with test keys (record of VT-009). Section 8, item 2: shown in every part (rows S-1, S-2). Section 8, item 3: shown for the delivery and for the change of the series (T-1, T-2), with three limits. A key file that exists and differs is kept without a message. A changed key file of the previous series is kept and stays trusted. The removal of the package removes all four key files (T-3). The rules that follow are in KOS-SEC-06, section 3.1; how the keys are put back is not decided |

## 1. Context

kulea OS publishes three kinds of artifacts of its own: packages, installation images, and the release descriptor. Installed systems and users must be able to tell these from forgeries. This decision fixes the signature system, the keys, the way the private keys are held and used, and the public keys that an installed system trusts.

The following facts bear on the choice.

1. OpenBSD signs its release files, packages, firmware, and base patches with `signify(1)`, with separate keys for each purpose and each release. Its releases ship the keys of the current release, of the next release, and of older releases ([S-MAN-SYSUPGRADE]). In the examined tree, `/etc/signify` holds 36 public keys: four for each release from 7.3 to 8.1 ([S-SRC-SIGNIFY-KEYS]).
2. `signify(1)` keeps a private key in a file, optionally protected by a passphrase. Its manual describes no revocation of a key, no expiry, and no shared signing. It selects a key by the name in the signature and can restrict the selection to a key type, which is the last part of the key file name ([S-MAN-SIGNIFY]).
3. `pkg_add(1)` accepts a package that is signed by any key of the type `pkg` in `/etc/signify`, for every repository and every package name ([S-SRC-PKG-PATH]). The other update tools of the base system name the key of OpenBSD that they accept ([KOS-SEC-06](../security/supply-chain.md), section 3.3).
4. Neither the release build of OpenBSD nor the ports framework contains a signing step. Packages are signed after the build with `pkg_sign(1)` ([S-MAN-RELEASE8], [S-PORTS-INFRA], [S-MAN-PKG-SIGN], [S-OB-FAQ-PORTS]).
5. The official installation images of OpenBSD carry no signed checksum list for the file sets on them. OpenBSD documents the verification of an image as a whole, with `signify(1)` and the signed checksum list of the release directory, before the image is used ([S-SRC-IMG-AMD64], [S-OB-FAQ-INSTALL]).
6. A portable version of `signify` for Linux-based systems exists and is packaged by several distributions ([S-SIGNIFY-PORTABLE]).
7. The project's initial drafts state that all media and packages are signed with project keys and that the public keys are published. They describe no key hierarchy, no procedure for holding the keys, and no response to a disclosure.
8. A signed release candidate is published unchanged when it is approved ([ADR-0026](0026-versioning-and-release-identification.md)). A development preview is never signed with a key of a release series ([KOS-PMG-05](../project/release-readiness.md), section 2.1).
9. The project has a small team (RC-1 in [KOS-FND-04](../foundation/principles.md)).

## 2. Requirements involved

| Item | Relevance |
|---|---|
| NFR-SEC-013 | Private keys are generated and stored on equipment without a network connection and are used for one release series. The public key of the next series is distributed in the preceding release. |
| NFR-SEC-017 | Every installation image is published with a `signify(1)` signature made with the media key of its series and with its SHA-256 checksum, and the verification is described for OpenBSD and for one other operating system. |
| NFR-SEC-004 | Installed software is verified with `signify(1)` against the trust anchors of the system. |
| FR-INS-012, FR-INS-013 | File sets and packages are verified during installation. |
| FR-UPD-008, FR-UPD-016 | The release descriptor, which carries the upgrade offer and the end of maintenance, is signed. |
| NFR-CMP-001 | The public keys of the project in `/etc/signify` are a recorded deviation (DEV-05). |
| RRC-18, RRC-19, RRC-22 | Release readiness criteria on signing, trust anchors, and image verification. RRC-18 cannot be waived. |
| RSK-30 | Disclosure or misuse of a signing key ([KOS-PMG-03](../project/risks.md)). |
| DP-2, DP-3, DP-6, DP-8 | Reuse the signature system of the base system, keep the number of keys small, limit the authority of each key, and stay recoverable after a failure. |

## 3. Alternatives considered

**A. `signify(1)` keys per release series, held offline under a two-person procedure.** Each series has a package key and a media key. The private keys are generated and used on a computer without a network connection. Possession of the encrypted key volume and knowledge of its passphrase are held by two different persons, who are both present at every use. Each series ships the public keys of the following series.

**B. Keys per release series, held offline by one person.** As alternative A, with a single custodian who holds the key volume and knows the passphrase.

**C. One long-lived key pair.** One `signify(1)` key pair signs the packages and images of every series for several years.

**D. Online signing.** The private keys are available to the build infrastructure, which signs each build automatically.

**E. A second signature format for images.** Images are signed with `signify(1)` and, in addition or instead, with a signature format that is more widely installed on other operating systems.

## 4. Technical and security evaluation

| Criterion | A | B | C | D | E |
|---|---|---|---|---|---|
| Exposure of the private keys to network attacks | None: no network connection | None | Depends on how the key is held | Continuous | As the alternative it is combined with, for each of two key systems |
| Effect of one dishonest or coerced person | No signature without the second person | Full use of the keys | Depends on how the key is held | Whoever controls the build infrastructure signs | Unchanged |
| Effect of one stolen device | None: the volume is encrypted and the passphrase is held elsewhere | None while the passphrase is not obtained | Depends on how the key is held | Keys are on networked hosts | Unchanged |
| Period for which a disclosed key is useful to an attacker | Systems of one series that have not installed the removal | The same | Every system, for the life of the key | One series or all, as configured | Unchanged |
| Recovery from a disclosure without a revocation mechanism | The unused keys of the following series are already trusted and sign the build that removes the disclosed key | The same | No second trusted key exists | A standby key on the same infrastructure is exposed together with the active key | Two recoveries |
| Work for every published build | A meeting of two persons at the signing machine | A session of one person | Depends on how the key is held | None | Two signatures |
| Parts to maintain | Two keys per series, one procedure | Two keys per series, one procedure | One key | Keys and their protection on networked hosts | Two key systems, two procedures, two sets of instructions |
| Verification by the tools of the base system | Yes | Yes | Yes | Yes | The second format is not used by any tool of the base system |

**One key per purpose.** The package key is accepted by `pkg_add(1)` for the installation of software as root (fact 3). A key that signs images and descriptors does not need that authority, and `signify(1)` distinguishes the two by the key type in the name (fact 2). Two keys keep a disclosure of the media key from becoming a way to install packages.

**One series per key.** Without revocation, the only bound on the usefulness of a disclosed key is the set of systems that still trust it. Keys per series bound that set to one series, and the upgrade to the next series removes the old public keys ([KOS-SEC-06](../security/supply-chain.md), section 3.1). Alternative C has no such bound and no second trusted key for recovery.

**Offline use.** The package key has the authority of root on every system of its series. A key held on build infrastructure (alternative D) is exposed to every defect of that infrastructure and of every dependency that runs during a build. The offline arrangement removes that exposure at the price of a manual session for every published build.

**Two persons.** Alternative B protects against network attacks and against the theft of the device as well as alternative A. It does not protect against the single custodian, whether through intent, coercion, or error, and it leaves the project unable to sign when that person is unavailable. Alternative A adds this protection and needs a second person at every session. For a small team this is the significant cost of the decision. The procedure does not protect against two custodians who act together.

**Signature format.** `signify(1)` is the format that every tool of the base system verifies, and a portable version exists for Linux-based systems (fact 6). A second format (alternative E) would double the key management for the benefit of users who have neither. Those users compare the SHA-256 checksum from the download page, which rests on the HTTPS connection to the project site (KOS-SEC-06, section 5.1). Alternative E can be added later without a change to installed systems, because it concerns images only.

**Image signature.** The image is signed as a whole through its checksum list, as OpenBSD documents for its own images (fact 5). The OpenBSD file sets, packages, and firmware on the image keep the signatures of OpenBSD and are verified again at installation (KOS-SEC-06, section 5.2).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-2 Reuse before authoring | The signature system, the package signing tool, and the key directory of the base system are used. The project writes no cryptographic code. |
| DP-3 Fewer parts | Two keys per series and one procedure. No certificate hierarchy and no second format. |
| DP-6 Least privilege | Each key signs one kind of artifact for one series. No networked host holds a key. |
| DP-8 Fail safe, stay recoverable | The keys of the following series are trusted in advance and stored separately, so that a disclosed key can be replaced through an ordinary update. A session that cannot follow the procedure signs nothing. |
| DP-10 Evidence before claims | The documentation states the limits: no revocation, no restriction of the package key by any tool, and the dependence of the first download on HTTPS. |
| RC-1 Small team | The two-person rule is the main cost. It is stated in section 7 for the decision of the project owner. |

## 5. Maintenance implications

For each release series the project performs one key generation ceremony, one signing session for every published build and every release candidate, and the destruction of the keys after the end of maintenance. Each of these needs both custodians at the signing machine and produces a signed record (KOS-SEC-06, section 4). The signing machine is installed anew before each key generation. The key volumes, their backups, and the recovery copies of the passphrases are stored at separate places.

The release alignment objective (ADR-0002) contains two publications per OpenBSD release, the upgrade path within 7 days and the installation media within 21 days. Each needs at least one signing session, and a security correction of a kulea component needs one more. The availability of the two custodians is therefore part of release planning ([KOS-OPS-01](../operations/build-release.md), section 7).

## 6. Selected approach

**Recommendation:** `signify(1)` keys per release series, generated and used offline under a two-person procedure, with the next series' public keys shipped in the current series.

The approach is alternative A. Its rules are:

1. **Keys.** Each release series has two key pairs: `kulea-NN-pkg` and `kulea-NN-media`. `NN` is the number of the baseline release of the series without the dot, as in the key names of OpenBSD. From series 1.0 onward a series has exactly one baseline release (ADR-0026), so the name identifies the series and stays unambiguous for every MINOR number.
2. **Use.** The package key signs the kulea packages of the series. The media key signs the checksum list of each installation image of the series, the checksum list of the project content on each image ([KOS-ARC-05](../architecture/install-boot-storage.md), section 2.1), and the release descriptor of the series. No key signs anything else, and no key is used for another series.
3. **Offline.** Private keys are generated, stored, and used only on the signing machine and the encrypted key volumes specified in KOS-SEC-06, section 4.3. Each series has its own key volume with its own passphrase.
4. **Two persons.** A key custodian holds the key volumes, and a passphrase custodian holds the passphrases. Both are present at every generation, use, backup, and destruction of a key, and both sign the record. The project owner appoints them.
5. **Trust anchors.** A release of series N installs the public keys of series N and of the following series into `/etc/signify`: at installation through the site set of the image, and afterward through the default configuration package, which maintains them. The release upgrade removes the keys of the previous series (KOS-SEC-06, section 3.1).
6. **Life of a key.** The keys of a series are generated before the preceding series is published and are destroyed after the end of maintenance of their series.
7. **Images.** Every installation image is published with its SHA-256 checksum and with the checksum list signed with the media key. The download page and the user guide describe the verification on OpenBSD and on at least one other operating system (NFR-SEC-017).
8. **Previews and tests.** Development previews and tests use keys of their own, which no general release trusts. A key of a release series signs no preview.
9. **Disclosure.** The response to a disclosed key is a new build signed with the key of the following series, which removes the disclosed public key, and an advisory (KOS-SEC-06, section 9).

## 7. Consequences

1. No general release is signed unless two appointed custodians meet at the signing machine. The appointment of the custodians and the purchase of the equipment precede the first key ceremony (BL-078) and are decisions of the project owner.
2. Every published build, including a security correction of a kulea component, waits for a signing session. The time from a finished build to its publication is bounded by the availability of the custodians.
3. A disclosed key remains trusted on every system that does not install the update that removes it. The project states this in its advisories and cannot change it.
4. The public keys of the project in `/etc/signify` are a deviation from a default OpenBSD installation (DEV-05), and the package key among them is accepted by `pkg_add(1)` for any package.
5. A person who downloads kulea OS for the first time relies on the HTTPS connection to the project site for the image and for the public key. A person on a system without an implementation of `signify` verifies the checksum only.
6. The image is verified as a whole by the user. The installed system cannot verify the image from which it was installed.
7. A second signature format for images is not provided. The question is reopened when the trial of the verification instructions shows that the named operating systems are not sufficient for the intended users.
8. The private keys of a series cannot be recovered when both key volumes of the series, or the passphrase and its recovery copy, are lost. The series is then continued with the keys of the following series, as in the response to a disclosure.

## 8. Verification requirements

1. VT-025 MUST be completed before the first key ceremony and before decision gate G2: two persons perform, with test keys on offline equipment, the key generation, the signing of packages, of an image checksum list, and of a release descriptor, the rotation to the next series, and the simulated disclosure of a package key, and a written record exists.
2. VT-009 MUST show on the baseline release that `pkg_add(1)` accepts a package signed with the package key of the installed series and one signed with the key of the following series, rejects an unsigned package and a package signed with a key outside `/etc/signify`, and rejects a package signed with a media key.
3. VT-009 MUST show that the default configuration package installs the four public keys, leaves key files that the site set placed unchanged, and that its update to the next series removes the keys of the previous series and adds the keys of the series after the next.
4. The key ceremony record of each release series MUST show generation and use on offline equipment under the two-person procedure, and the keys of two consecutive series MUST differ (NFR-SEC-013).
5. For each release candidate, an inspection MUST confirm that every package, the release descriptor, and the checksum list of the image carry the signatures of the series keys, and that the installed trust anchors are those of rule 5 (RRC-18, RRC-19).
6. For each release candidate, a person who did not take part in the release MUST verify the published image by the published instructions on OpenBSD and on one other operating system, and an image altered by one byte MUST fail on both (NFR-SEC-017, RRC-22).
7. An inspection of every development preview MUST confirm that it is signed with preview keys only and that no general release contains a preview key.
8. The verification instructions SHOULD be tried with a test image on each operating system that they name before the first release candidate.

## 9. Supporting references

- [S-MAN-SIGNIFY], [S-MAN-PKG-SIGN], [S-MAN-SYSUPGRADE], [S-MAN-RELEASE8], [S-SRC-SIGNIFY-KEYS], [S-SRC-PKG-PATH], [S-SRC-IMG-AMD64], [S-PORTS-INFRA], [S-OB-FAQ-PORTS], [S-OB-FAQ-INSTALL], [S-SIGNIFY-PORTABLE]
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry)
- [KOS-SEC-06](../security/supply-chain.md), sections 3, 4, 5, 9, and 11
- [KOS-ARC-06](../architecture/packages-updates.md), sections 3 and 7
- [KOS-PMG-05](../project/release-readiness.md), sections 2.1 and 4.4
- [KOS-PMG-03](../project/risks.md) (RSK-30)
- ADR-0005 (repository scope), ADR-0012 (installation architecture), ADR-0021 (packaging), ADR-0026 (versioning)

<!-- source-links -->
[S-MAN-PKG-SIGN]: ../reference/sources.md#s-man-pkg-sign
[S-MAN-RELEASE8]: ../reference/sources.md#s-man-release8
[S-MAN-SIGNIFY]: ../reference/sources.md#s-man-signify
[S-MAN-SYSUPGRADE]: ../reference/sources.md#s-man-sysupgrade
[S-OB-FAQ-INSTALL]: ../reference/sources.md#s-ob-faq-install
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-PORTS-INFRA]: ../reference/sources.md#s-ports-infra
[S-SIGNIFY-PORTABLE]: ../reference/sources.md#s-signify-portable
[S-SRC-IMG-AMD64]: ../reference/sources.md#s-src-img-amd64
[S-SRC-PKG-PATH]: ../reference/sources.md#s-src-pkg-path
[S-SRC-SIGNIFY-KEYS]: ../reference/sources.md#s-src-signify-keys
