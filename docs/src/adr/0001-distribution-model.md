# ADR-0001: Distribution model: integration layer on an unmodified OpenBSD release

| Field | Value |
|---|---|
| Decision ID | ADR-0001 |
| Title | Distribution model: integration layer on an unmodified OpenBSD release |
| Status | Accepted |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Verified |
| Decision gate | G0 |
| Decision date | 2026-12-08 |
| Conditions | None. VT-027 verifies the decided approach after the decision (section 8). |
| Result of VT-027 | 2026-12-10: the procedure and the initial classification exist. On a standard installation of OpenBSD 8.0, every difference from the file sets has a rule, after the first start and after all base patches. The procedure does not yet judge objects that no file set contains (VT-044). It has not been run on a kulea OS system. |
| Result of VT-044 | 2026-12-11: the judgment of the objects that no file set contains exists. On a standard installation of OpenBSD 8.0, every such object is assigned to a mechanism of the release with its source, or to an installed base patch, after the first start and after all base patches. After all base patches one object is an exception: `/etc/installurl`, which the procedure of VT-027 wrote and which is registered as a deviation of the test system. A program, a file, or a device node that is added to a directory of the base system fails the test. The content of some objects is not checked (record of VT-044, section 8). The test has not been run on a kulea OS system. |
| Result of VT-008 | 2026-12-30, from OpenBSD 7.9 to OpenBSD 8.0 in guests of the test rig (record of VT-008, rows U-11, E-2, U-12, and E-3). Section 8, item 4: the upgrade with the unmodified `sysupgrade(8)` and the official file sets completed on a system of the previous release that carried the deviations and test packages of the project, without and with disk encryption. The base conformance test did not pass on the upgraded systems (KOS-ARC-02, section 5). |

## 1. Context

kulea OS is a desktop operating system distribution based on OpenBSD ([KOS-FND-01](../foundation/charter.md)). The distribution model defines what the project takes from OpenBSD, in which form, and what it adds. Every other architecture decision depends on it: ADR-0002, ADR-0004, ADR-0005, and ADR-0017 refer to this decision ([KOS-PMG-02](../project/decisions.md), section 5.4).

The following verified facts bear on the choice.

1. `syspatch(8)` installs the binary patches that OpenBSD publishes for the errata of a release. Its manual states that it is "designed to work solely on official OpenBSD releases". It verifies patches with the key `openbsd-NN-syspatch.pub` and takes them from the mirror named in `/etc/installurl` ([S-MAN-SYSPATCH], [S-SRC-SYSPATCH]). Binary patches for release 8.0 exist for amd64, arm64, and i386 ([S-MIR-SYSPATCH-80]). This is platform constraint PC-1.
2. OpenBSD published 31 errata for release 8.0 between 2026-10-20 and 2026-12-03, four of them dated on the day of the release ([S-OB-80-ERRATA]).
3. `sysupgrade(8)` installs only file sets whose checksum list is signed with the OpenBSD base key of the target release, and OpenBSD supports an upgrade from one release to the release that immediately follows ([S-SRC-SYSUPGRADE], [S-MAN-SYSUPGRADE], [S-OB-80-UPGRADE]). This is PC-2.
4. The stable branch of a release consists of the release and its errata patches. On amd64, arm64, and i386 its corrections are available as binary updates through `syspatch(8)`. Otherwise the branch is followed by building from source ([S-OB-STABLE]).
5. Official packages are built by OpenBSD for a release. Security fixes for packaged software reach only the most recent release, as updated packages for amd64 and i386, and a development ports tree is not supported on a release ([S-OB-FAQ-SYSMGMT], [S-OB-FAQ-PORTS], [S-MIR-STABLE-80], [S-MIR-STABLE-79]). These are PC-4 and PC-5.
6. The OpenBSD installer provides documented customization interfaces: the response file, the site set, the scripts `install.site` and `upgrade.site`, and `rc.firsttime` ([S-MAN-AUTOINSTALL], [S-MAN-INSTALL-SITE]). The site set is extracted after all other sets, so that its files overwrite files of the other sets ([S-SRC-INSTALL-SUB]). This is PC-6.
7. `sysmerge(8)` upgrades a configuration file automatically only when the file has no local change. After a release upgrade it runs in batch mode and saves differing files for later processing by the administrator ([S-MAN-SYSMERGE]).
8. A release build from source, as `release(8)` describes it, requires root privilege on an OpenBSD host and produces file sets with a checksum list and without a signature ([S-MAN-RELEASE8], [S-SRC-ETC-MAKEFILE]).
9. An unmodified installation is not bit-identical to the file sets. The kernel is relinked at installation and at every start, and selected libraries are relinked at every start ([S-SRC-INSTALL-SUB], [S-SRC-RC], [S-SRC-REORDER-KERNEL]). A statement that the base system is unmodified therefore needs a defined comparison procedure.
10. The original project drafts select a layered model without a fork. They describe the project's configuration as an overlay of files in `/etc`, name the baseline "8.0-STABLE", and list the release build from source among the build tools.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| O-2, SC-3 | The base system is unmodified, and the patch and upgrade mechanisms of OpenBSD operate on a kulea OS system. |
| NFR-CMP-001 | Files installed from the official file sets are identical to the sets, except for changes by mechanisms of the baseline release and entries of the deviation register. |
| NFR-CMP-002, NFR-CMP-003 | Every base patch installs and reverts with `syspatch(8)`. The release upgrade uses the unmodified `sysupgrade(8)` with official file sets. |
| NFR-CMP-004, NFR-CMP-005, NFR-CMP-006 | Official packages are installed as published. The distribution layer is separable. Standard administration keeps working. |
| FR-INS-012, FR-UPD-011 | The Installer and the Update Manager install official file sets verified against the OpenBSD base key. |
| NFR-SEC-010 | Protections that the baseline release enables by default are preserved. |
| NFR-MNT-002 | The platform constraints and upstream interfaces are re-verified for every baseline release. |
| NG-1, NG-3, NG-4 | No fork, no rebuilt base, no package manager of the project, no rebuilt third-party packages. |
| DP-1, DP-2, DP-13, RC-1 | Build on the upstream system as released, reuse before authoring, keep pace with upstream, plan for a small team. |

## 3. Alternatives considered

**A. Integration layer on the unmodified release.** The official file sets of the baseline release are installed unmodified. Third-party software comes from the official packages. The project adds kulea packages, a default configuration, and installation media. The default configuration uses the separate files that the baseline release provides for local settings, and every remaining change to a file or directory of the base system is an entry of a deviation register.

**B. Unmodified file sets with a configuration overlay.** The official file sets are installed, and a site set overwrites shipped files with project versions wherever a default is to change, for example the display manager configuration, the login class database, or the service defaults. This is the reading of the original project drafts in which the overlay replaces files in `/etc`.

**C. Base system rebuilt by the project.** The project builds the release from the OpenBSD source, unmodified or with configuration changes, and distributes its own file sets under its own signature. The original project drafts list the release build among their tools without stating whether rebuilt sets are distributed.

**D. Source fork.** The project maintains a modified copy of the OpenBSD source, with changes to the kernel, the base userland, or Xenocara, and builds releases, patches, and packages from it.

## 4. Technical and security evaluation

| Criterion | A. Integration layer | B. Configuration overlay | C. Rebuilt base | D. Source fork |
|---|---|---|---|---|
| Base patches through `syspatch(8)` | Operate as on OpenBSD (fact 1). | Operate. The tool installs the files of a patch over the installed ones, so an overwritten file that a patch contains loses the project's change ([S-SRC-SYSPATCH]). | Outside the stated design of the tool (fact 1). The project needs a patch process of its own for every erratum (fact 2). | Not applicable to modified code. The project produces every patch. |
| Release upgrade through `sysupgrade(8)` | Operates as on OpenBSD (fact 3). | Operates for the sets. Every overwritten configuration file is a pending merge on every installed system at every upgrade (fact 7). Overwritten files of the `base` set are replaced by the upgrade. | The tool rejects sets that are not signed with the OpenBSD base key (fact 3). The project needs an upgrade tool or a changed one. | As C. |
| Official packages | Usable as published (fact 5). | Usable. | Usable while the rebuilt base stays binary-compatible with the release, which the project would have to demonstrate for every build. | Usable only while the fork keeps the interfaces of the release. Otherwise the project rebuilds the package collection. |
| Verification chain | Sets, patches, and packages are verified with OpenBSD keys. The project signs its packages and media only. | As A, with unsigned overlay content carried by the site set. | Users trust project keys for the whole base system. | As C. |
| Recurring work per OpenBSD release | Rebuild of kulea packages, review of the deviation register, conformance suite. | As A, plus a merge of every overwritten file against the new shipped version. | As A, plus a release build per architecture, a patch build per erratum, and the infrastructure for both (fact 8). | As C, plus merging the upstream changes of six months into the fork. |
| Distance from a standard OpenBSD installation | Limited to the registered deviations and the added packages. | Grows with every overwritten file. | Every binary differs from the official one. | Arbitrary. |
| Verifiability of the claim "unmodified base" | A comparison with the official sets, with a defined list of exceptions (fact 9). | The same comparison, with a longer exception list. | Not applicable. | Not applicable. |

Security consequences:

1. Under A and B, a correction published by OpenBSD for the base system reaches a kulea OS system by the mechanism and with the signature that OpenBSD uses, without a build step of the project in between. Under C and D, every correction passes through the project's build and signing infrastructure, and its delay depends on the project's capacity.
2. Under C and D, the project's signing key authenticates the kernel and the base userland. A compromise of that key or of the build host affects the whole system. Under A and B, the project's keys authenticate kulea packages and installation media. The package key still has full authority over an installed system, because `pkg_add(1)` accepts a package signed with any package key in `/etc/signify` ([S-SRC-PKG-ADD]). This residual exposure is treated in ADR-0020.
3. Under B, a shipped file that carries a security-relevant default, for example a login class or a display manager script, stops following the changes that OpenBSD makes to it. Each overwritten file needs review at every release.
4. No alternative lets the project claim more for the base system than OpenBSD provides. Unmodified use of OpenBSD does not by itself make a kulea OS system secure. The properties of the default configuration and of project-authored components are specified and verified separately ([KOS-SEC-02](../security/security-architecture.md)).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | A satisfies the principle. Every departure is an entry of the deviation register with a justification that names the documented interface considered ([KOS-ARC-02](../architecture/openbsd-integration.md), section 6). B departs from it for every overwritten file. C and D replace what OpenBSD ships. |
| DP-2 Reuse before authoring | A reuses the installer, the patch tool, the upgrade tool, and the package tools. C and D require project-authored replacements or changed copies of the patch and upgrade process. |
| DP-3 Fewer parts | A adds no build of the base system, no patch builder, and no second signing chain for the base system. |
| DP-7 Transparent configuration | Under A, a project default lives in the file that the manual names for local settings, where an administrator expects it. Under B, the shipped file itself differs from its documentation. |
| DP-8 Fail safe, stay recoverable | Under A, the recovery procedures of OpenBSD apply to a kulea OS system: its installation kernel, its upgrade mode, and its file sets repair the base system. |
| DP-10 Evidence before claims | The claim that the base system is unmodified is supported by the base conformance test (VT-027), which states its exception classes. |
| DP-13 Sustainable pace with upstream | A has the smallest recurring work per OpenBSD release, which bounds the time during which the previous release series is without application security updates (PC-4). |

## 5. Maintenance implications

Alternative A commits the project to the following recurring work for every OpenBSD release: the baseline adoption procedure of KOS-ARC-02, section 5, which consists of the re-verification of the platform constraints, the conformance tests of the upstream interface inventory, the review of the nine deviation register entries, the rebuild of the kulea packages, and the rehearsals of upgrade and installation. The work does not grow with the size of the base system or with the number of errata.

Alternative B adds a merge for every overwritten file at every release and a review of every base patch for overwritten files. Alternative C adds, per supported architecture, one release build per baseline and one patch build per erratum, 31 in the first six weeks of release 8.0 (fact 2), with the build hosts, the signing procedure, and the distribution for them. Alternative D adds the continuous merge of upstream development and makes the project the maintainer of an operating system. C and D exceed the capacity that RC-1 assumes.

Alternative A also has a cost: a default that the project wants and that OpenBSD offers no separate file for is either accepted as shipped or entered as a deviation, and a defect in the base system is reported upstream and worked around in the distribution layer until a release or erratum corrects it.

## 6. Selected approach

**Decision:** Install the official OpenBSD file sets unmodified and add kulea OS as packages, default configuration, and installation media. No fork, no rebuilt base system, no private base patches.

The approach is alternative A, with these rules:

1. **Base system.** The file sets of the baseline release are installed as OpenBSD publishes them, by the OpenBSD installation script, after verification against the checksum list signed with the OpenBSD base key. The default set selection of the installer is used (KOS-ARC-02, section 3).
2. **Third-party software.** Third-party software is installed from the official packages of the baseline release and its updated stable packages (ADR-0004).
3. **Distribution layer.** The project's own software and default configuration are delivered as kulea packages from the kulea package repository (ADR-0005, ADR-0021). The site set of the installation media carries only what is needed before packages can be installed: the kulea trust anchors and the script that installs packages and applies the default configuration ([KOS-ARC-05](../architecture/install-boot-storage.md), section 2).
4. **Configuration.** Project defaults are placed in the separate files that the baseline release provides for local settings. A change to a shipped file, or a file added where a base program reads it, requires an entry in the deviation register with a justification, an owning ADR, and a verifying test (ADR-0017).
5. **Updates and upgrades.** Base patches are installed with `syspatch(8)`, release upgrades are performed with `sysupgrade(8)`, and firmware is installed with `fw_update(8)`, each unmodified and each operated by the Update Manager (KOS-ARC-06).
6. **Upstream interfaces.** Every dependency on an OpenBSD interface that is not documented as stable is listed in the upstream interface inventory with a conformance test (KOS-ARC-02, section 7).
7. **Exclusions.** The project builds no kernel, no file set, and no base patch, and it ships no private patch to OpenBSD code. A correction for OpenBSD is contributed upstream and reaches kulea OS with a baseline release or an erratum.

The baseline named "8.0-STABLE" in the original project drafts corresponds, under this decision, to release 8.0 with its base patches installed through `syspatch(8)` (fact 4). The release build from source is not used.

## 7. Consequences

1. A kulea OS system is an OpenBSD installation of the baseline release with additional packages and a recorded set of configuration differences. Removing the kulea packages leaves a working OpenBSD installation (NFR-CMP-005).
2. The maintenance period of the base system, the set of supported hardware, and the versions of third-party applications are bounded by what OpenBSD provides for the baseline release (PC-3, PC-4, RC-6). The project cannot extend them under this model.
3. The time at which OpenBSD publishes a release drives the project's schedule (ADR-0002).
4. Functions that would need a change to the base system are out of reach of the project. They are requested upstream or declined. Examples are a graphical boot loader menu and a boot path with firmware-verified signatures.
5. The project needs no build infrastructure for the base system. Its build hosts run the baseline release and build kulea packages and installation media only (ADR-0019).
6. The integrity of the base system on an installed system rests on OpenBSD's signing keys and distribution, and that of the distribution layer on the project's keys (ADR-0020).
7. The default configuration is constrained by the interfaces of [KOS-ARC-02](../architecture/openbsd-integration.md), section 4. The deviation register starts with nine entries.

## 8. Verification requirements

1. The base conformance test MUST compare every file installed from the official file sets on an installed kulea OS system with the contents of those sets and MUST classify every difference as a change by a mechanism of the baseline release, as output of the installer, or as an entry of the deviation register. A difference outside these classes MUST fail the test. Validation task VT-027 establishes the procedure and the initial classification.
2. The test of requirement 1 MUST pass for both installation paths and after a release upgrade, for every release.
3. For every release, `syspatch(8)` MUST install and revert every base patch published for the baseline release at the time of the test on an installed kulea OS system (NFR-CMP-002).
4. For every baseline adoption, an upgrade with the unmodified `sysupgrade(8)` and official file sets MUST complete on a system of the previous release series, without and with disk encryption (NFR-CMP-003, VT-008).
5. The release build of the project MUST fail when the installation media contain a file set whose checksum is absent from the checksum list signed by OpenBSD.
6. A test MUST show that a system from which every kulea package has been removed starts, signs a user in, and is administered with the tools of the baseline release (NFR-CMP-005).

No validation task has to be completed before this decision. VT-027 is required before the first development preview.

## 9. Supporting references

- [S-MAN-SYSPATCH], [S-SRC-SYSPATCH], [S-MIR-SYSPATCH-80], [S-OB-80-ERRATA], [S-SRC-SYSUPGRADE], [S-MAN-SYSUPGRADE], [S-OB-80-UPGRADE], [S-OB-STABLE], [S-OB-FAQ-SYSMGMT], [S-OB-FAQ-PORTS], [S-MIR-STABLE-80], [S-MIR-STABLE-79], [S-MAN-AUTOINSTALL], [S-MAN-INSTALL-SITE], [S-SRC-INSTALL-SUB], [S-MAN-SYSMERGE], [S-MAN-RELEASE8], [S-SRC-ETC-MAKEFILE], [S-SRC-RC], [S-SRC-REORDER-KERNEL], [S-SRC-PKG-ADD]
- [KOS-PMG-02](../project/decisions.md), section 5.3 (register entry) and section 5.4 (dependent decisions)
- [KOS-FND-04](../foundation/principles.md), section 3 (PC-1 to PC-6)
- [KOS-ARC-02](../architecture/openbsd-integration.md), sections 2 to 8
- [KOS-PMG-04](../project/backlog.md), section 3 (VT-027, VT-008)
- ADR-0002, ADR-0004, ADR-0005, ADR-0017, ADR-0020

<!-- source-links -->
[S-MAN-AUTOINSTALL]: ../reference/sources.md#s-man-autoinstall
[S-MAN-INSTALL-SITE]: ../reference/sources.md#s-man-install-site
[S-MAN-RELEASE8]: ../reference/sources.md#s-man-release8
[S-MAN-SYSMERGE]: ../reference/sources.md#s-man-sysmerge
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MAN-SYSUPGRADE]: ../reference/sources.md#s-man-sysupgrade
[S-MIR-STABLE-79]: ../reference/sources.md#s-mir-stable-79
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-MIR-SYSPATCH-80]: ../reference/sources.md#s-mir-syspatch-80
[S-OB-80-ERRATA]: ../reference/sources.md#s-ob-80-errata
[S-OB-80-UPGRADE]: ../reference/sources.md#s-ob-80-upgrade
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-OB-FAQ-SYSMGMT]: ../reference/sources.md#s-ob-faq-sysmgmt
[S-OB-STABLE]: ../reference/sources.md#s-ob-stable
[S-SRC-ETC-MAKEFILE]: ../reference/sources.md#s-src-etc-makefile
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-PKG-ADD]: ../reference/sources.md#s-src-pkg-add
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-REORDER-KERNEL]: ../reference/sources.md#s-src-reorder-kernel
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
[S-SRC-SYSUPGRADE]: ../reference/sources.md#s-src-sysupgrade
