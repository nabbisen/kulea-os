# ADR-0021: Packaging of kulea-authored software

| Field | Value |
|---|---|
| Decision ID | ADR-0021 |
| Title | Packaging of kulea-authored software |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |
| Result of VT-009 | 2026-12-27, on OpenBSD 8.0 in guests of the test rig, with test ports (record of VT-009). Section 8, item 1: the port builds from a project ports directory that `PORTSDIR_PATH` names beside the ports tree; packaging fails without the line of the account registry and with another identifier (rows B-1, B-2). `pkg_add(1)` refuses the package when the account or the group exists with another identifier. When the identifier belongs to another account, it installs the package without the account and ends with status 0 (A-2). Section 8, item 2: shown (A-1, A-3, A-4). An update keeps a changed sample file and replaces an unchanged one. Neither an update nor a removal stops or restarts the daemon. A removal with `-c` removes the account and a changed configuration file. Section 7, item 5: the update of a package of 5.0 MB whose content had not changed retrieved 0.9 million bytes and wrote no file (A-6). The bulk build did not keep a port from a package that it does not declare (B-4) |

## 1. Context

The project authors programs, a default configuration, desktop profile definitions, artwork, and a user guide ([KOS-ARC-01](../architecture/system.md), section 6). This decision fixes the form in which they reach an installed system and the method by which that form is built. It also fixes the conventions that follow from the form: names, versions, service accounts, service scripts, and configuration files.

The following facts bear on the choice. They are taken from manual pages and from the sources of a development tree. VT-039 checked the facts that were read from the manual pages and the trees against the release, and [KOS-REF-02](../reference/sources.md) states the result for each of these sources. The corrections that followed were made with version 0.3.0.

1. **Package format.** An OpenBSD package is created by `pkg_create(1)` from a packing list. `pkg_add(1)` and `pkg_delete(1)` install, update, and remove packages and record them in the package database. Annotations of the packing list create accounts (`@newuser`, `@newgroup`), install service scripts (`@rcscript`), and install configuration files from samples (`@sample`) ([S-MAN-PKG-CREATE]).
2. **Ports framework.** The ports framework builds a package from a port in fixed stages: retrieval of the distribution files, comparison of their SHA-256 checksums with the `distinfo` file of the port, build, installation into a staging directory, and packaging. It can build under an unprivileged build account and retrieve under a separate account. It has a target that derives the packing list from the staged installation and a target that verifies the declared library dependencies. `portcheck(1)` validates the structure of a port ([S-MAN-PORTS7], [S-MAN-PORTCHECK]).
3. **Local ports.** The framework looks up ports along `PORTSDIR_PATH`, which defaults to the ports tree followed by its directory `mystuff`. The manual describes that directory as the "Extra directory used to store local ports before committing them." A file `Makefile.inc` in the parent directory of a port is a "Common Makefile fragment for a set of ports, included automatically." ([S-MAN-PORTS7], [S-SRC-PKG-CREATE]).
4. **Rust programs.** The cargo module of the ports tree "Automates download and compilation of dependencies of a Rust project using cargo(1)." It treats every crate as a distribution file with a recorded checksum, builds from a vendor directory without access to the crate registry, and sets the build profile ([S-MAN-CARGO-MODULE], [KOS-ARC-03](../architecture/languages-toolchain.md), section 3.3). In the ports tree of the release, 125 port Makefiles select this module ([S-PORTS-TREE]).
5. **Accounts.** The porting guide states: "OpenBSD has a separate namespace for users and groups created by ports." The namespace is the file `infrastructure/db/user.list` of the ports tree, called the account registry in this document. Its rules are that names begin with an underscore, that identifiers are fixed, and that a user and its group share one identifier. In the ports tree of the release it has 370 entries with identifiers from 500 to 905 ([S-OB-FAQ-PORTS], [S-PORTS-USER-LIST]). The framework passes this file to `pkg_create(1)` for every package, and `pkg_create(1)` then reports an error for an account that the file does not list or lists with another identifier ([S-SRC-PKG-CREATE]). At installation, `pkg_add(1)` creates the account with `useradd(8)`, takes no action when the account exists, and reports a mismatch when an identifier that the packing list marks as required differs ([S-MAN-PKG-CREATE], [S-SRC-PKG-ADD]). The accounts of the base system use the identifiers 0 to 121 and 32767. `useradd(8)` assigns identifiers from 1000 to 60000 when none is given, and accepts any unused identifier that is given ([S-SRC-ETC], [S-SRC-USER]).
6. **Service scripts.** A service script is a `ksh(1)` script that includes the routines of `rc.subr(8)`. The package tools install a service script and report it. They do not enable or start the service ([S-MAN-RCSUBR], [S-SRC-PKG-RCSCRIPT]).
7. **Configuration files.** A file installed through `@sample` is copied to its place when no file exists there, is left untouched when one exists, and is removed with the package only when it is unchanged ([S-MAN-PKG-CREATE], [S-SRC-PKG-SAMPLE]).
8. **Removal.** `pkg_delete(1)` removes the accounts and the extra configuration files of a package only when its clean-up option is given ([S-MAN-PKG-DELETE]).
9. **Signing.** The framework contains no signing step. Packages are signed afterward with `pkg_sign(1)` ([S-PORTS-INFRA], [S-MAN-PKG-SIGN]).
10. **Site sets.** The installer of OpenBSD extracts a site set, an archive rooted at `/`, over the installed system and runs the script `install.site` ([S-MAN-INSTALL-SITE]). Files from a site set are not recorded in the package database.
11. **Names and versions.** A package name has the form `stem-version`. The version begins at the first digit that follows a dash, and versions are compared part by part, numerically where the parts are numbers ([S-MAN-PACKAGES-SPECS]).
12. The project's initial drafts name the project's own programs and do not state how they are packaged.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-UPD-001, FR-SWM-005 | Updated kulea packages are a category of the update check, and the kulea package repository is one of the two package sources. |
| FR-SWM-003, FR-APP-007 | A package that the desktop profile or a kulea OS component requires cannot be removed through the software tool. A default application can. |
| FR-DOC-005 | Every command and every configuration file that a kulea package installs has a manual page. |
| NFR-CMP-004 | No kulea package has the name of an official package or installs a file at a path of an official package. |
| NFR-CMP-005 | The files of kulea packages are in the locations assigned to the project, and the removal of every kulea package leaves a working OpenBSD installation. |
| NFR-MNT-003 | Every component builds on the baseline release with its compilers and tools, without network access during the build. |
| NFR-MNT-004, NFR-LIC-007 | Every compiled-in dependency is recorded with version, license, and checksum, and is available as a vendored source archive. |
| NFR-MNT-008 | Two builds from the same source revision produce packages with identical contents. |
| NFR-REL-004 | The installation scripts of kulea packages are idempotent. |
| NFR-SEC-004 | Every package is verified with `signify(1)` before it is installed. |
| DP-1, DP-2, DP-3, DP-7 | Use the upstream system as released, reuse before authoring, keep the number of parts small, and keep the configuration transparent. |

## 3. Alternatives considered

**A. Packages built with the ports framework from a project ports directory.** Every kulea package is an OpenBSD package built from a port. The ports of the project are kept in a ports directory of the project repository (KC-18) and are made visible to the ports framework of the baseline release through `PORTSDIR_PATH`. Rust programs use the cargo module with vendored crates.

**B. Packages created directly with `pkg_create(1)`.** A build script of the project compiles the programs with Cargo, stages the files, writes the packing lists, and calls `pkg_create(1)`. The ports framework is not used.

**C. Installation from a site set only.** The files of the project are delivered in the site set of the installation media and are installed by the installer. No kulea package exists.

## 4. Technical and security evaluation

| Criterion | A | B | C |
|---|---|---|---|
| Record of the installed files | Package database | Package database | None |
| Update between OpenBSD releases | `pkg_add -u` from the kulea package repository | The same | None. A correction needs a new installation image or a script of the project. |
| Removal | `pkg_delete(1)`, with its dependency check | The same | None |
| Verification at installation and update | `signify(1)` through `pkg_add(1)`, against the package key | The same | At installation only, as part of the media content ([KOS-ARC-05](../architecture/install-boot-storage.md), section 2.1) |
| Verification of build inputs | The framework compares every distribution file with its recorded checksum before the build. | To be written by the project | To be written by the project |
| Build without network access and under an unprivileged account | Provided by the framework and the cargo module | To be written by the project | To be written by the project |
| Packing list and library dependencies | Derived from the staged installation and checked by targets of the framework | Written by hand or by tools of the project, without an independent check | Not applicable |
| Build route of Rust programs | The route of the cargo module, shared with the ports of fact 4 | A route that only this project uses | A route that only this project uses |
| Build settings of Rust programs | Set by the cargo module (TC-6, TC-7) | Chosen by the project | Chosen by the project |
| Accounts | Created by the package. The check against the account registry applies (fact 5). | Created by the package. No check against the account registry. | Created by a script |
| Packaging code that the project maintains | One Makefile and one packing list for each package, in the form that `portcheck(1)` validates | A build system for staging, substitution, dependency declaration, and package creation | The assembly of the archive and the site script |
| Re-verification at each baseline adoption | The revisions of the framework and of the cargo module (KOS-ARC-03, section 10), and the entries of the account registry | The options and annotations of `pkg_create(1)`, and the build system of the project against the new toolchain | The handling of site sets by the installer |

**Alternative C** provides no update of the project's software between OpenBSD releases and no record of its files. It does not meet FR-UPD-001, and the removal property of NFR-CMP-005 cannot be tested without a list of the installed files. The site set keeps the narrow purpose that ADR-0001 gives it: it carries the trust anchors and the script that installs the packages.

**Alternative B** produces the same package format as alternative A. The difference lies in the steps before `pkg_create(1)` is called. Under alternative A the framework verifies the inputs, separates the build account from the retrieval account, stages the files, derives the packing list, and checks the declared dependencies. Under alternative B the project writes and maintains an equivalent for each of these steps, used by this project only. Alternative B has one technical advantage: the project could choose the Cargo profile, including overflow checks and termination at a panic, which the cargo module sets otherwise (TC-6, TC-7). The coding rules CR-1 and CR-3 make the components correct under the settings of the module (KOS-ARC-03, section 3.5), and VT-031 establishes whether a port can change the settings. The advantage does not outweigh a build system of the project's own.

**Alternative A** has two costs.

1. The cargo module determines the build profile. This is accepted with the coding rules named above.
2. The check of fact 5 requires that every account created by a kulea package is listed in the account registry of the ports tree that the build uses. Three ways satisfy or avoid the check:
   - The build environment adds one line for each account of the project to its copy of the account registry. The change exists only in the build environment and is not part of any package or installed system. With the line present, the check verifies that the packing list uses the registered name and identifier, and it reports an identifier that the file lists twice.
   - OpenBSD registers the accounts in its file. This is outside the control of the project. The porting guide describes the registration as part of committing a port to the tree ([S-OB-FAQ-PORTS]).
   - The account is created outside the packing list, by the site script at installation and by the completion script of a release upgrade. This adds two code paths that the package database does not record.

   The first way is selected. It is the only change that the project makes to a file of the ports tree, and it is a change of the build environment under rule 7 of section 6.

**Identifiers.** The porting guide directs a port to "choose the lowest free id" of the account registry. An account of the project does not follow this direction, because the next port that OpenBSD adds would receive the same identifier, and the two packages would then conflict on an installed system. The accounts of the project use a block that lies outside the identifiers of the base system, outside the range in use by the account registry, and outside the default range of `useradd(8)` (fact 5).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | The package tools and the ports framework of the baseline release are used. The single local change is an added line in the account registry of the build environment, recorded in section 6. |
| DP-2 Reuse before authoring | The project authors no build system and no package format. |
| DP-3 Fewer parts | One build route for every package, one version for every package of a build, one category directory of ports. |
| DP-7 Transparent configuration | Every file of the project on an installed system belongs to a package that `pkg_info(1)` reports, and configuration files follow the sample convention of OpenBSD packages. |
| DP-8 Fail safe, stay recoverable | An account that exists with another identifier is reported when `pkg_add(1)` validates the packing list, and the package is not installed. |
| DP-10 Evidence before claims | The behavior of the framework with a project ports directory and with the added line of the account registry is read from the sources. It is observed in VT-009 before the decision is taken. |
| DP-13 Sustainable pace with upstream | Each baseline adoption rebuilds every package with the framework of the new release and reviews the changes of the framework and of the cargo module. |

## 5. Maintenance implications

For each baseline adoption the project reviews the changes of the ports framework and of the cargo module (KOS-ARC-03, section 10), re-applies and checks the lines of the account registry, compares the package names and file paths with the new package index (ADR-0005), regenerates the crate lists, and rebuilds every package. For each published build it builds every package, has them signed in a signing session, and publishes them ([KOS-SEC-06](../security/supply-chain.md), section 4, and [KOS-OPS-01](../operations/build-release.md)).

The packaging code consists of a Makefile, a checksum file, a description, and a packing list for each package, and one shared Makefile fragment. Its size grows with the number of packages and not with the size of the programs.

A dependency update changes the lock file, the crate list, and the `distinfo` file of each affected port in one reviewed change (KOS-ARC-03, section 7).

## 6. Selected approach

**Recommendation:** OpenBSD packages built with the ports framework from a project ports directory, with vendored dependencies.

The approach is alternative A. Its rules are:

1. **Form.** Every file that the project installs on a system belongs to a kulea package. The exceptions are the content of the site set (ADR-0001) and files that a component creates at run time. The Installer and the installation back end, which exist only on the installation media, are built as packages by the same method, and the media builder installs them into the installation environment.
2. **Ports directory.** The directory `ports/` of the project repository (KC-18) contains one port for each kulea package under one category directory. The build environment makes it visible to the ports framework of the baseline release through `PORTSDIR_PATH`. The framework and the modules of the ports tree are used as released, with the one exception of rule 7.
3. **Names.** A package name is `kulea-` followed by a name of lower-case letters, digits, and dashes in which no part begins with a digit (fact 11). The packages and the components they contain are listed in the release inventory (KOS-OPS-01, section 10).
4. **Versions.** Every kulea package of a kulea OS build carries the version of that build, `MAJOR.MINOR.PATCH` ([ADR-0026](0026-versioning-and-release-identification.md)). The version is defined once, in the shared Makefile fragment of the category directory. The patch level and epoch markers of the package tools are not used, because every build has a new version.
5. **Sources.** The source of the project enters a port as a distribution file: an archive generated from the repository at the revision of the build, without the ports directory, with its checksum in `distinfo`. The crates enter as the distribution files that the cargo module names from the committed lock file. All distribution files are placed in the build environment before the build, and the build runs without network access under the unprivileged build account of the framework (NFR-MNT-003).
6. **Rust programs.** Every Rust program is built through the cargo module. The constraints TC-4 to TC-8 of KOS-ARC-03 apply to every component.
7. **Accounts.** An account of the project has a name that begins with `_kulea`, a group of the same name, and one fixed identifier for both from the block 60100 to 60199. It is created by the `@newuser` and `@newgroup` annotations of the package whose program uses it, in the form that makes `pkg_add(1)` refuse the installation when the account exists with another identifier. The build environment registers each account by one added line in the account registry of its ports tree. The first account is `_kuleahelper` with the identifier 60100 ([KOS-SEC-03](../security/privilege-trust.md), section 5). An identifier is never reused. A further account requires a change of KOS-SEC-03.
8. **Service scripts.** A daemon of the project has a service script written for `rc.subr(8)` and installed with `@rcscript`. The package does not enable the service. The default configuration (KC-12) enables it ([KOS-ARC-08](../architecture/configuration.md), section 6).
9. **Configuration files.** A configuration file that an administrator or a tool changes after installation is delivered as a sample and installed with `@sample`. A file that is not meant to be changed is an ordinary file of the package and is replaced at every update. The paths follow ADR-0005, rule 3.
10. **Dependencies.** A kulea package declares each official package that it needs at run time, and its library dependencies pass the check of the framework. `pkg_delete(1)` then refuses to remove a package that a kulea package needs (FR-SWM-003). No kulea package depends on a default application that FR-APP-007 makes removable.
11. **Manual pages.** Every command and every configuration file of a kulea package has a manual page in the same package (FR-DOC-005).
12. **Commands in packing lists.** A packing list runs a command at installation or removal only where no annotation provides the function. Such a command is idempotent, takes no input, and opens no network connection (NFR-REL-004).
13. **Signing.** The build produces unsigned packages. They are signed with `pkg_sign(1)` in a signing session ([ADR-0020](0020-release-signing-and-trust-anchors.md)). Test builds are signed with test keys.

## 7. Consequences

1. kulea packages are built only on an OpenBSD host of the baseline release with its ports tree ([ADR-0019](0019-build-ci-and-verification-environments.md)).
2. The shipped programs are compiled with the profile of the cargo module: integer overflow wraps, and a panic unwinds (TC-6, TC-7).
3. The ports tree of the build environment differs from the tree of OpenBSD by the account registry lines of rule 7. The build procedure applies them, and the release record states them. When VT-009 shows that the build cannot be made to work in this way, the account is created by the site script and the upgrade completion script instead, and this decision is amended.
4. An identifier of the block can be in use on a system whose administrator assigned it by hand. `useradd(8)` then refuses to create the account. The behavior of `pkg_add(1)` in this case is recorded by VT-009, and the user guide describes how the administrator resolves the conflict.
5. Every published build updates every kulea package on an installed system, including packages whose content did not change. The amount of data for one update is measured in VT-009.
6. A removal of kulea packages without the clean-up option leaves the service account and the changed configuration files on the system (fact 8). The removal procedure and the entries that it keeps are specified in KOS-ARC-08, section 9.
7. A default application is installed as a package of its own and not as a dependency of a kulea package, so that its removal is permanent (FR-APP-007).
8. Software of the project that a system needs before packages can be installed is limited to the site script.

## 8. Verification requirements

1. VT-009 MUST build a test port from a project ports directory with the ports framework of the baseline release. The port contains an account, a service script, and a sample file. The record states the result of the check against the account registry with and without the added line, and the behavior of `pkg_add(1)` when the account exists with another identifier and when the identifier is in use by another account.
2. VT-009 MUST install the test package, update it to a higher version through `pkg_add -u`, and remove it with and without the clean-up option, and MUST record the state of the account, of the service script, and of an unchanged and a changed sample file after each step.
3. VT-031 MUST record the effective compiler settings of a package built through the cargo module and the result of a build with outbound network access blocked, from distribution files placed beforehand.
4. VT-011 SHOULD compare two builds of a test package on separately installed hosts and state the cause of every difference (NFR-MNT-008).
5. The build MUST fail when `portcheck(1)` reports an error, when the crate list of a port differs from the lock file, when a distribution file is missing or differs from its checksum, when the library dependency check fails, or when regenerating a packing list from the staged installation changes it.
6. A test MUST install every kulea package on a system that has only official packages, remove them by the procedure of KOS-ARC-08, section 9, and compare the system with its state before the installation, with and without the clean-up option of `pkg_delete(1)` (NFR-CMP-005).
7. For each release candidate, an inspection MUST confirm that every kulea package carries the version of the build and that the installed files of the project map completely to the packing lists.
8. At each baseline adoption, the comparison of the account names and identifiers of the project with the account registry of the new ports tree and with the accounts of the new base system MUST be recorded.

## 9. Supporting references

- [S-MAN-PKG-CREATE], [S-MAN-PKG-DELETE], [S-MAN-PKG-SIGN], [S-MAN-PORTS7], [S-MAN-PORTCHECK], [S-MAN-CARGO-MODULE], [S-MAN-PACKAGES-SPECS], [S-MAN-RCSUBR], [S-MAN-INSTALL-SITE], [S-SRC-PKG-ADD], [S-SRC-PKG-CREATE], [S-SRC-PKG-SAMPLE], [S-SRC-PKG-RCSCRIPT], [S-SRC-ETC], [S-SRC-USER], [S-PORTS-INFRA], [S-PORTS-TREE], [S-PORTS-USER-LIST], [S-OB-FAQ-PORTS]
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry)
- [KOS-ARC-03](../architecture/languages-toolchain.md), sections 3.3, 3.4, 7, 9, and 10
- [KOS-ARC-06](../architecture/packages-updates.md), sections 6 and 9
- [KOS-SEC-06](../security/supply-chain.md), sections 6 and 7
- ADR-0001 (distribution model), ADR-0005 (repository scope), ADR-0006 (language policy), ADR-0019 (build environments), ADR-0020 (signing), ADR-0026 (versioning)

<!-- source-links -->
[S-MAN-CARGO-MODULE]: ../reference/sources.md#s-man-cargo-module
[S-MAN-INSTALL-SITE]: ../reference/sources.md#s-man-install-site
[S-MAN-PACKAGES-SPECS]: ../reference/sources.md#s-man-packages-specs
[S-MAN-PKG-CREATE]: ../reference/sources.md#s-man-pkg-create
[S-MAN-PKG-DELETE]: ../reference/sources.md#s-man-pkg-delete
[S-MAN-PKG-SIGN]: ../reference/sources.md#s-man-pkg-sign
[S-MAN-PORTCHECK]: ../reference/sources.md#s-man-portcheck
[S-MAN-PORTS7]: ../reference/sources.md#s-man-ports7
[S-MAN-RCSUBR]: ../reference/sources.md#s-man-rcsubr
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-PORTS-INFRA]: ../reference/sources.md#s-ports-infra
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-PORTS-USER-LIST]: ../reference/sources.md#s-ports-user-list
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-PKG-ADD]: ../reference/sources.md#s-src-pkg-add
[S-SRC-PKG-CREATE]: ../reference/sources.md#s-src-pkg-create
[S-SRC-PKG-RCSCRIPT]: ../reference/sources.md#s-src-pkg-rcscript
[S-SRC-PKG-SAMPLE]: ../reference/sources.md#s-src-pkg-sample
[S-SRC-USER]: ../reference/sources.md#s-src-user
