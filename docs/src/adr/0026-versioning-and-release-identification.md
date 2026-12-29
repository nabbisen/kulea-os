# ADR-0026: Versioning and release identification

| Field | Value |
|---|---|
| Decision ID | ADR-0026 |
| Title | Versioning and release identification |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Policy |
| Decision gate | G1 |
| Result of VT-027 and VT-044 | 2026-12-10 and 2026-12-11, on a standard installation of OpenBSD 8.0 (records of VT-027 and VT-044). Section 8, item 4: the base conformance test exists and consists of the comparison of VT-027 and the judgment of VT-044 (KOS-ARC-02, section 3.2). It has not been run on a kulea OS system, so the item is not shown yet. |

## 1. Context

A kulea OS release is the combination of one OpenBSD release, the baseline release, and one state of the distribution layer. The identification of a release is used by people (release notes, the About view, problem reports), by programs (the Update Manager, the release descriptor of [KOS-ARC-06](../architecture/packages-updates.md), section 7), and by the release procedure (tags, file names, signing keys). One scheme has to serve all three.

The following facts bear on the choice.

1. OpenBSD publishes a release approximately every six months and numbers its releases with two components, for example 8.0 ([S-OB-GOALS], [S-OB-FAQ-FLAVORS], [S-OB-80]). The file sets of a release carry the release number in their names, for example `base80.tgz` ([S-MIR-80-AMD64]).
2. The tools of the baseline release determine the OpenBSD version of the running system from kernel strings. `pkg_add(1)` expands the release directory of the package path from the kernel version string, and `fw_update(8)` reads the version from the saved kernel boot messages ([S-SRC-PKG-ADD], [S-SRC-FW-UPDATE]). Both match a string of the form "OpenBSD 8.0". A product version written into these strings would no longer match what the tools expect. The kulea OS version is therefore held outside the base system.
3. The package tools define the form of a package name as `stem-version[-flavors]`. A version starts with a digit and contains no hyphen. The suffixes `rc`, `alpha`, `beta`, and `pre` order a version before the plain version, and the patch-level markers `p0`, `p1`, and so on are reserved for packaging revisions ([S-MAN-PACKAGES-SPECS]).
4. Semantic Versioning 2.0.0 defines a normal version as `X.Y.Z` with non-negative integers without leading zeroes, states that a released version is not modified afterward, states that `v1.2.3` is not a semantic version, and reserves major version zero for initial development. It defines the meaning of the three numbers relative to a declared public programming interface, and it writes pre-release versions with a hyphen ([S-SEMVER]).
5. A release upgrade moves an installed system from one baseline release to the next with `sysupgrade(8)`, is supported only between consecutive OpenBSD releases, and is a different operation from a routine update (PC-2, [S-OB-80-UPGRADE]). Application security updates from OpenBSD end for a baseline release when the next OpenBSD release is published (PC-4).
6. Release artifacts are signed with `signify(1)`, whose manual describes neither a revocation of keys nor an expiry of signatures ([S-MAN-SIGNIFY]). An artifact that was signed once with a key of a release series remains verifiable for as long as that key is trusted.
7. A release candidate that the project owner approves is published unchanged as the general release ([KOS-PMG-05](../project/release-readiness.md), section 2).
8. The original project drafts propose no versioning scheme.

The scheme must make the baseline release visible, must distinguish a change of baseline from a change within a baseline, must give every signed build its own identification, and must not suggest that a kulea OS release is an OpenBSD release.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-UPD-008, FR-UPD-015 | The Update Manager offers the upgrade to the release series that follows the installed one and to no other. The identification of a series and the order of series must be unambiguous. |
| FR-UPD-016 | The end of maintenance is stated per release series. |
| FR-DOC-003 | Release notes state the baseline release. |
| FR-TRB-001 | The Hardware Report contains the installed release and the patch level. |
| NFR-LIC-006 | The names of other projects are used only to identify their software. |
| NFR-CMP-001 | Files of the base system are not changed to carry a product version. |
| NFR-SEC-013 | Signing keys are valid for one release series. The series identifier names them. |
| SC-3, DP-13 | One release series follows each OpenBSD release within the release alignment objective ([KOS-OPS-01](../operations/build-release.md), section 3). |
| DP-4, DP-10 | A person can tell from the identification of a release what it contains, and the identification makes no claim beyond that. |

## 3. Alternatives considered

**A. `MAJOR.MINOR.PATCH` with one MINOR per baseline release.** Three integers without a prefix. MINOR increases by one when a new baseline release is adopted. PATCH increases for each kulea OS build that is signed for the same baseline. MAJOR changes only by decision of the project owner. Major version zero identifies the development before the first general release. The baseline release is displayed next to every version, as in "kulea OS 1.0.0 (OpenBSD 8.0)".

**B. Mirroring the OpenBSD version number.** The kulea OS version is the OpenBSD release number followed by a project revision, for example 8.0.1 for the first release on OpenBSD 8.0 and 8.0.2 for the next one.

**C. Date-based versions.** The version is the year and month of publication followed by a counter, for example 2027.05.0.

**D. Three-part versions whose numbers follow feature changes only.** The form of alternative A, with MINOR increased for added functions and PATCH for corrections, independent of the baseline release. The relation between a version and its baseline release is recorded only in the release descriptor and the release notes.

## 4. Technical and security evaluation

| Criterion | A | B | C | D |
|---|---|---|---|---|
| Baseline release visible to the user | Yes, by the displayed pair | Yes, in the number itself | Only if displayed in addition | Only if displayed in addition |
| A change of baseline is distinguishable from a change within a baseline | Yes: MINOR changes | Yes: the first two numbers change | No | No |
| Order of release series computable from versions alone | Yes: MAJOR, then MINOR | Yes | No: a correction to the previous series can carry a later date than the first release of the next series | No |
| Product milestones expressible (previews, first general release) | Yes: MAJOR 0 and MAJOR 1 | No: the first general release carries whatever number OpenBSD has reached | No | Yes |
| Independence from the numbering of another project | Yes | No: the scheme depends on OpenBSD's numbering keeping its form | Yes | Yes |
| Risk that a kulea OS release is taken for an OpenBSD release or its patch level | Low: different number, OpenBSD named only as the baseline | Present: "8.0.2" reads as a revision of OpenBSD 8.0 | Low | Low |
| Valid as a package version | Yes | Yes | Yes | Yes |

Alternative B places the name-related requirement at risk. A number that begins with the OpenBSD release number reads as a version of OpenBSD, which NFR-LIC-006 and the statement of independence in [KOS-FND-01](../foundation/charter.md), section 7, are meant to prevent. It also cannot mark the first general release.

Alternative C shows the age of a release and nothing about its baseline. Because the previous release series is still corrected for a short period after the next series is published ([KOS-OPS-05](../operations/maintenance-support.md), section 2), dates do not order the series.

Alternative D keeps the familiar meaning of the three numbers and loses the property that matters most for this product: that the kind of change, routine update or release upgrade, is readable from the version.

Alternative A assigns the meaning of the numbers to the structure of the product. It uses the syntax of Semantic Versioning for normal versions and its rule that a released version is not modified. It does not adopt the compatibility semantics, which are defined for programming interfaces, or the pre-release syntax, whose hyphen is not permitted in a package version ([S-SEMVER], [S-MAN-PACKAGES-SPECS]). A kulea OS version is therefore usable unchanged as the version of a kulea package.

**Identification of signed builds.** Because signatures cannot be withdrawn (section 1, item 6), two different artifacts that carry the same version and are both signed with a key of the release series are indistinguishable to every verification that the product performs. This rules out a candidate suffix that is removed on approval and a second build under a version that was already signed. Under alternative A each signed build receives its own PATCH number, and the status of a version (release candidate, general release, withdrawn) is a published record and not part of the version. An approved candidate is then published without any change, as [KOS-PMG-05](../project/release-readiness.md) specifies, and a withdrawn candidate is an older version that the next release replaces through a routine update.

The scheme has no further security function. The Update Manager decides which series follows the installed one from the release descriptor, which is signed ([KOS-SEC-06](../security/supply-chain.md)), and an unambiguous order of series removes one source of error in that decision. The version string itself is not trusted input for any privileged decision.

The kulea OS version does not describe the patch state of an installed system. Base patches and updated packages from OpenBSD are installed by routine updates without a new kulea OS release. The state of a system is the kulea OS version together with the base patch level and the package versions, which the Hardware Report records (FR-TRB-001).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | The version is stored in a file of a kulea package. The kernel version string and the files of the base system are unchanged, so `pkg_add(1)` and `fw_update(8)` keep resolving the OpenBSD version. |
| DP-3 Fewer parts | One scheme serves tags, file names, the release descriptor, and the interface. No code names, no suffixes, and no second numbering are introduced. |
| DP-4 One clear workflow for each task | A change of MINOR or MAJOR corresponds to the Upgrade workflow. A change of PATCH corresponds to the Update workflow. |
| DP-10 Evidence before claims | The version states the baseline and the sequence of builds. It carries no compatibility claim, and the status of a version is taken from the release records. |
| DP-13 Sustainable pace with upstream | Adopting a baseline release requires one mechanical change: MINOR is increased and PATCH is reset. |

## 5. Maintenance implications

Alternative A adds no recurring work beyond increasing one number per signed build and keeping the version identical in the tag, the release file, the image name, and the release notes. That agreement is checked by the release build ([KOS-OPS-01](../operations/build-release.md), section 9). The list of versions with their status is maintained as part of the release records. Alternative B adds a dependency on OpenBSD's numbering at every adoption. Alternatives C and D move the relation between version and baseline into a lookup table that every tool and every reader must consult.

## 6. Selected approach

**Recommendation:** Versions of the form `MAJOR.MINOR.PATCH` without a prefix, one MINOR per baseline release, and the baseline release shown with every version.

The rules of the scheme are:

1. **Form.** A version is `MAJOR.MINOR.PATCH`: three non-negative decimal integers without leading zeroes, separated by dots, with no prefix and no suffix. The letter "v" is not written before a version in any artifact, tag, or text.
2. **MINOR.** MINOR increases by one for each baseline release that the project adopts, and PATCH is reset to zero. All versions with the same MAJOR and MINOR form one release series and share one baseline release. The pair `MAJOR.MINOR` is the identifier of the series.
3. **PATCH.** PATCH increases by one for each build of the series that is signed for publication. Such a build changes kulea packages, the default configuration, or the installation media, and does not change the baseline release.
4. **One version, one content.** A version identifies one set of signed artifacts. No artifact is published or signed a second time with different content under a version that was already signed.
5. **Release candidates.** A release candidate carries the version that it has as a general release. When the project owner approves the candidate, its artifacts are published unchanged, and the version becomes a general release. When the candidate is not approved, the version is withdrawn and is not used again, and the next candidate carries the next PATCH number. The versions of the general releases of a series are therefore not always consecutive. The status of every version is recorded in the release records and stated in the release notes of the series ([KOS-OPS-01](../operations/build-release.md), section 10).
6. **MAJOR.** MAJOR changes only by decision of the project owner, and MINOR and PATCH are then reset to zero. MAJOR 0 identifies the development before the first general release. Until the first development preview, a version of MAJOR 0 identifies a published state of the project without software: MINOR increases by one for each version that adds or changes content, and PATCH for a correction of a published version (`ROADMAP.md` at the top of the repository, section 2). The first development preview takes the next MINOR number. From then on the versions of MAJOR 0 identify development previews, which follow rules 2 to 4 and carry no maintenance commitment. The series 1.0 is the series of the first general release, and 1.0.0 is its first release candidate. The series 1.0 is built on the baseline release that is current at that time, which can be the baseline of the last development previews. Every later change of MAJOR takes effect together with a change of baseline release, so that from 1.0.0 onward each series identifier corresponds to exactly one baseline release.
7. **Display.** Wherever a kulea OS version is shown to a person, the baseline release is shown with it in the form "kulea OS 1.0.0 (OpenBSD 8.0)". This applies to the installation media, the Installer, the About view of Settings, the Update Manager, the Hardware Report, the release notes, and the project site. A development preview is shown with the words "development preview" after the version.
8. **Storage.** The version of an installed system is recorded in a release file that the default configuration package (KC-12) installs in a location assigned to the project ([KOS-ARC-08](../architecture/configuration.md)). No file of the base system and no kernel string carries the kulea OS version.
9. **Artifacts.** The tag of a version in the source repositories is the version string itself. The installation image is named `kulea-os-<version>-<architecture>.img`. The release descriptor identifies its series by `MAJOR.MINOR` and names the baseline release.
10. **Packages.** A kulea OS version identifies exactly one set of kulea package versions, which the release inventory lists ([KOS-OPS-01](../operations/build-release.md), section 10). The version numbers of individual kulea packages are governed by ADR-0021.

## 7. Consequences

1. A person reading "1.3.2 (OpenBSD 8.3)" learns that the system belongs to the series 1.3, which is built on OpenBSD 8.3, and that it is the third signed build of that series. Moving to 1.4.0 is an upgrade. Moving to 1.3.3 is an update.
2. The numbers carry no compatibility promise. Changes in behavior are stated in the release notes (FR-DOC-003), not inferred from the version.
3. The version does not state the base patch level. Documentation and support guidance ask for the Hardware Report, which contains both.
4. The first general release of the product is the first approved version of the series 1.0. It is 1.0.0 when the first candidate is approved, and a later PATCH number otherwise. Communication about the product names the series ("kulea OS 1.0") where the PATCH number is not yet known.
5. An installed system cannot determine from its own content whether its version was approved. A system installed from a withdrawn candidate receives the following general release as a routine update, because every changed kulea package of that release carries a higher package version.
6. Development previews use `0.MINOR.PATCH`, so the adoption of a new OpenBSD release by the previews is already visible as a change of MINOR. The versions of MAJOR 0 before the first preview identify states of the documents and of the validation records, and no file that can be installed carries one of them. Previews are signed with keys that no general release trusts ([KOS-PMG-05](../project/release-readiness.md), section 2.1), and the release descriptor of a series of previews never names a series of general releases as the following series (KOS-ARC-06, section 7).
7. Tools that parse kulea OS versions use the grammar of this ADR. Pre-release identifiers and build metadata of Semantic Versioning are not accepted.
8. The names of the signing keys of a release series contain the number of its baseline release, in the form that OpenBSD uses for its own keys, and not the series identifier (ADR-0020, [KOS-SEC-06](../security/supply-chain.md), section 3.2). A series has exactly one baseline release, so the name identifies the series.
9. MAJOR has no technical trigger. Its use is a communication decision of the project owner.

## 8. Verification requirements

1. The release build MUST fail when the version in the tag, the release file, the image name, and the release notes are not identical, when the series identifier in the release descriptor differs from the `MAJOR.MINOR` of the version, or when the baseline release in the release descriptor differs from the release of the file sets on the image.
2. The release build MUST fail when the version of the build is already present in the list of signed versions of the release records.
3. The parser of versions and series identifiers MUST accept exactly the grammar of section 6, rule 1, and MUST order series by MAJOR and then MINOR as integers. Property-based tests MUST cover the ordering, including values of 10 and above.
4. The base conformance test (VT-027 and VT-044) MUST show that the kernel version string and the files of the base system on an installed kulea OS system are those of the baseline release.
5. An inspection for each release MUST confirm that every place listed in section 6, rule 7, shows the baseline release with the version.

No validation task is required before this decision.

## 9. Supporting references

- [S-SEMVER], [S-MAN-PACKAGES-SPECS], [S-MAN-SIGNIFY], [S-SRC-PKG-ADD], [S-SRC-FW-UPDATE], [S-OB-GOALS], [S-OB-FAQ-FLAVORS], [S-MIR-80-AMD64], [S-OB-80], [S-OB-80-UPGRADE]
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry)
- [KOS-PMG-05](../project/release-readiness.md), section 2 (release types)
- [KOS-REF-01](../reference/glossary.md) (release series, baseline release, release descriptor)
- ADR-0002 (baseline and release alignment), ADR-0020 (signing keys per release series), ADR-0021 (packaging)
- [KOS-OPS-01](../operations/build-release.md), sections 2, 9, and 10; [KOS-OPS-05](../operations/maintenance-support.md), section 2

<!-- source-links -->
[S-MAN-PACKAGES-SPECS]: ../reference/sources.md#s-man-packages-specs
[S-MAN-SIGNIFY]: ../reference/sources.md#s-man-signify
[S-MIR-80-AMD64]: ../reference/sources.md#s-mir-80-amd64
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-80-UPGRADE]: ../reference/sources.md#s-ob-80-upgrade
[S-OB-FAQ-FLAVORS]: ../reference/sources.md#s-ob-faq-flavors
[S-OB-GOALS]: ../reference/sources.md#s-ob-goals
[S-SEMVER]: ../reference/sources.md#s-semver
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-PKG-ADD]: ../reference/sources.md#s-src-pkg-add
