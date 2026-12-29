# ADR-0005: kulea package repository scope

| Field | Value |
|---|---|
| Decision ID | ADR-0005 |
| Title | kulea package repository scope |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Verified |
| Decision gate | G1 |
| Result of VT-009 | 2026-12-27, on OpenBSD 8.0 in guests of the test rig, with a signed test repository (record of VT-009). Section 8, item 1: established. The first repository of the path that has a name supplies it (rows R-1, R-3). A `kulea-*` package takes its official dependencies from the official repository (R-2). A name that both contain follows the order of the path for a request by name; a dependency on a higher version takes the package from the second repository and replaces the official one without a message (R-3, R-4). A package signed with the key of the following series is accepted (S-1). `-D SIGNER` restricts nothing (S-3). A listing with links to the files suffices (R-6). A file that exists stops the installation with status 1 (R-7). `pkg_add(1)` ends with status 0 when a name is not found (R-5). The report of section 7, item 6, is a decision of the project owner |

## 1. Context

The software that the project authors reaches installed systems as packages (ADR-0021) and has to be updated between OpenBSD releases. The project therefore needs a place from which `pkg_add(1)` obtains these packages. This decision states what that place may contain. The answer determines what the project's package key is used for, and with it the damage that a mistake or a disclosure of that key can cause.

The following facts bear on the choice.

1. `pkg_add(1)` verifies a package by starting `signify(1)` with the key type `pkg` and without naming a key. Every key file in `/etc/signify` whose name ends in `-pkg.pub` is therefore trusted for every repository and every package name. There is no setting that binds a key to a repository. The manual page describes a definition `-D SIGNER` for a list of trusted signers, and no code of the examined tree reads it ([S-SRC-PKG-PATH], [S-SRC-PKG-ADD], [S-MAN-SIGNIFY]).
2. The package path is an ordered list of repositories. The OpenBSD FAQ documents the use of several repositories through `PKG_PATH` ([S-OB-FAQ-PKG]). `pkg_add(1)` takes a package that is requested by name from the first repository of the path that has a match and does not consult the later ones for that name ([S-SRC-PKG-PATH]). For a dependency that needs a higher version it takes the package from a later repository (record of VT-009, row R-4).
3. Before it installs a package, `pkg_add(1)` reports a file of the package that already exists on the system as a problem ([S-SRC-PKG-VSTAT]).
4. `pkg_add(1)` records the key that signed a package in the installed packing list ([S-MAN-PKG-CREATE]).
5. The project's initial drafts proposed a repository that also carries rebuilt applications (ADR-0004, alternative B), with a project key in `/etc/signify` that the drafts describe as pinned to that repository, and whose disclosure they describe as affecting the packages of that repository only. Fact 1 contradicts both descriptions.
6. The components that the project authors are listed in the component inventory ([KOS-ARC-01](../architecture/system.md), section 6): the applications of the distribution layer, the Privileged Helper, the default configuration, the desktop profile packages, artwork, and the user guide.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-SWM-005 | The software tool uses the OpenBSD package repository and the kulea package repository, and has no control for adding a source. |
| FR-SWM-004, NFR-SEC-004 | Every package is verified against a trust anchor before it is installed. |
| NFR-CMP-004 | Official packages are installed as published. No kulea package has the name of an official package or installs a file at a path of an official package. |
| NFR-CMP-005 | The distribution layer is separable from the base system and the official packages. |
| NFR-SEC-013 | The package key is protected and valid for one release series. |
| FR-UPD-001 | Updated kulea packages are one category of the unified update check. |
| NFR-MNT-001 | Every component that a release includes is listed in the component inventory. |
| DP-3, DP-6 | Fewer parts. Least privilege, applied to the authority of a signing key. |

## 3. Alternatives considered

**A. Packages authored by the project only.** The repository contains the packages of the project's own components, each named `kulea-*`, each signed with the package key of its release series, and nothing else.

**B. Project packages and rebuilt or newer third-party packages.** The repository also carries applications that the project builds from the ports tree, under their official names, in place of the official packages. This is the overlay of the initial drafts.

**C. Project packages and third-party software that OpenBSD does not package.** The repository also carries ports that the project maintains for software absent from the OpenBSD ports tree, under the names of that software.

**D. No repository of the project.** The project's software is delivered only on the installation media and with release upgrades, or is contributed to the OpenBSD ports tree and installed as official packages.

## 4. Technical and security evaluation

| Criterion | A | B | C | D |
|---|---|---|---|---|
| What the project's package key signs in normal operation | Software written and reviewed by the project | Also browser-sized third-party builds | Also third-party software | No such key exists in the second form of D |
| Names of the project's packages on a system | Only `kulea-*` | Official names | Further names | None |
| Detection of a project-signed package under an official name | Always an error, by rule and by test | Not an error: the overlay consists of such packages | An error | Not applicable |
| NFR-CMP-004 | Met | Not met | Met when names and paths do not collide, which has to be checked against every updated official package | Met |
| Security responsibility of the project | Its own code and its reviewed dependencies | Everything it rebuilds | Everything it adds | Its own code |
| Updates of project components between OpenBSD releases | Yes | Yes | Yes | No in the first form. In the second form, only what OpenBSD accepts for its stable branch. |
| Recurring work | Builds and signing sessions for the project's packages | As ADR-0004, alternative B | A port, its updates, and its security monitoring for each added program | Reinstallation media for every correction, or dependence on the schedule of OpenBSD |

**The authority of the key is the same in every alternative.** Because of fact 1, a holder of the private package key who controls a repository or the network path can install a package under any name on a system of the series. The scope of the repository does not change this. It changes three other things. First, the amount and kind of material that passes through the signing sessions, and with it the chance that a wrong binary is signed. Second, the meaning of an observation: under alternative A, a package under an official name that carries the project's signature is never legitimate, so the signer check of [KOS-ARC-06](../architecture/packages-updates.md), section 3.2, and the package conformance test can treat it as a failure without exceptions. Third, the consequence of a publication mistake: with the package path of fact 2 ordered so that the official repositories come first, a file placed in the kulea repository under an official name is not selected for a request by name; in VT-009 it was selected when a package of that repository depended on a higher version under that name and the file had the package path of the official port, and with another package path the request failed as a conflict (record of VT-009, row R-4). The signer check of KOS-ARC-06, section 3.2, rule 5, is the control that reports the first case.

**Alternative B** is evaluated in ADR-0004. Its effect here is that the repository would hold packages whose names equal official names, so the order of the package path would have to put the project's repository first for those names, and the project's key would decide what a browser is on every installed system.

**Alternative C** looks small and grows with every request. Each added port brings its dependencies, its security updates, and a name that OpenBSD can later introduce itself with different content. The proper place for a new port is the OpenBSD ports tree ([KOS-ARC-03](../architecture/languages-toolchain.md), section 5).

**Alternative D** in its first form cannot deliver a security correction of the Privileged Helper without a new installation image or a release upgrade. In its second form it asks OpenBSD to maintain the configuration and the tools of another project in its stable branch, whose documented purpose is security backports and major fixes ([S-OB-FAQ-SYSMGMT]). Neither form meets FR-UPD-001.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | Official packages are neither replaced nor shadowed. |
| DP-3 Fewer parts | One repository with one kind of content and one naming rule. |
| DP-6 Least privilege | The package key is used for the smallest set of artifacts that the product needs: the project's own packages. |
| DP-7 Transparent configuration | The owner of every installed package follows from its name: `kulea-*` is the project, everything else is OpenBSD. |
| DP-10 Evidence before claims | The documentation states that the key is not bound to the repository by any tool, and does not describe it as pinned. |
| DP-13 Sustainable pace with upstream | The repository does not grow with the number of applications. |

## 5. Maintenance implications

Alternative A requires, for each maintained release series: the build of the project's packages, a signing session for each published build ([KOS-SEC-06](../security/supply-chain.md), section 4), the publication, and the package conformance test. At each baseline adoption the names and file paths of the project's packages are compared with the new package index of OpenBSD ([KOS-ARC-02](../architecture/openbsd-integration.md), section 5). The repository needs a static file service and no application server.

Alternatives B and C add the work described in ADR-0004 and a growing set of ports. Alternative D removes the repository and replaces it with new installation media for every correction.

## 6. Selected approach

**Recommendation:** The kulea repository contains only packages authored by the project, named `kulea-*` and signed with the project's package key.

The approach is alternative A. Its rules are:

1. **Content.** The repository contains the packages of the components that the project authors, and the release descriptor of each series. Third-party code is present only as a dependency that is compiled into such a package after the dependency review of KOS-SEC-06, section 6.
2. **Names.** Every package name begins with `kulea-`. No package of the project has another name.
3. **Files.** A kulea package installs files only in the locations that [KOS-ARC-08](../architecture/configuration.md), section 3, assigns to the project, and through the sample mechanism at the paths that the deviation register lists. It installs no file at a path of an official package.
4. **Signature.** Every package is signed with the package key of its release series in a signing session (ADR-0020).
5. **Dependencies.** A kulea package may depend on official packages. The dependency is declared in the package, and `pkg_add(1)` obtains the official package from the official repositories.
6. **Requests.** The Privileged Helper requests a name that begins with `kulea-` with a package path that consists of the official repositories followed by the kulea package repository, and every other name with a package path that consists of the official repositories only. It derives the path from the validated name and accepts no path from a request. After each operation it compares the recorded signer of each package with the key expected for its name (KOS-ARC-06, sections 3.2 and 6.3).
7. **Address.** The address of the repository is fixed by the default configuration package. The software tool offers no control for it and none for adding a source (FR-SWM-005).
8. **Exceptions.** A package of the project under an official name exists only under the exception of ADR-0004, section 6, rule 4, item 4, which the project owner decides case by case.

## 7. Consequences

1. Everything on an installed system that is not named `kulea-*` is software that OpenBSD published. A support request, a license inventory, and the conformance test can rely on this.
2. The project cannot deliver a third-party program or a corrected third-party package through its repository. Missing software is contributed to OpenBSD or left out of the product.
3. The private package key remains a credential with the authority of root on installed systems of its series. Name scoping, path order, and the signer check limit mistakes and make misuse visible. They do not limit a holder of the key (KOS-SEC-06, section 11).
4. The desktop profile is delivered as kulea packages that depend on official packages. The official packages are installed unmodified from the official repositories.
5. The description of the project key as pinned to a repository, which the initial drafts use, is not carried into the documentation.
6. A discrepancy between the manual page of `pkg_add(1)` and its code regarding `-D SIGNER` was found during this evaluation. After VT-009 has confirmed it on the baseline release, it is reported to OpenBSD.

## 8. Verification requirements

1. VT-009 MUST establish, with a signed test repository on the baseline release: the behavior of `pkg_add(1)` with two repositories in the package path, the selection of the repository for a name that both contain, the installation of a `kulea-*` package whose dependencies are official packages, the acceptance of a package signed with the key of the following series, the behavior of `-D SIGNER`, the form of the directory listing that an HTTPS repository must provide, and the report for a file that already exists.
2. The package conformance test MUST fail when a package of the project has a name that does not begin with `kulea-`, when a name or a packing-list path of a kulea package occurs in the package index of the baseline release, or when an installed package carries a signer other than the one expected for its name.
3. The build MUST fail when the packing list of a kulea package contains a path outside the locations assigned to the project and the paths listed in the deviation register.
4. The request grammar of the Privileged Helper MUST NOT contain a field for a repository address or a package path, and an inspection MUST confirm that the software tool has no control for adding a source.
5. At each baseline adoption, the comparison of the project's package names and paths with the new package index MUST be recorded.
6. The repository SHOULD be checked after every publication by downloading and verifying its content from a host that took no part in the build.

## 9. Supporting references

- [S-SRC-PKG-PATH], [S-SRC-PKG-ADD], [S-SRC-PKG-VSTAT], [S-MAN-PKG-ADD], [S-MAN-PKG-CREATE], [S-MAN-SIGNIFY], [S-OB-FAQ-PKG], [S-OB-FAQ-SYSMGMT]
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry)
- [KOS-ARC-06](../architecture/packages-updates.md), sections 3 and 6
- [KOS-SEC-06](../security/supply-chain.md), sections 3, 8, and 11
- ADR-0001 (distribution model), ADR-0004 (package sources), ADR-0020 (signing keys), ADR-0021 (packaging)

<!-- source-links -->
[S-MAN-PKG-ADD]: ../reference/sources.md#s-man-pkg-add
[S-MAN-PKG-CREATE]: ../reference/sources.md#s-man-pkg-create
[S-MAN-SIGNIFY]: ../reference/sources.md#s-man-signify
[S-OB-FAQ-PKG]: ../reference/sources.md#s-ob-faq-pkg
[S-OB-FAQ-SYSMGMT]: ../reference/sources.md#s-ob-faq-sysmgmt
[S-SRC-PKG-ADD]: ../reference/sources.md#s-src-pkg-add
[S-SRC-PKG-PATH]: ../reference/sources.md#s-src-pkg-path
[S-SRC-PKG-VSTAT]: ../reference/sources.md#s-src-pkg-vstat
