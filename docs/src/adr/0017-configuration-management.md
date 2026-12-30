# ADR-0017: Configuration management model

| Field | Value |
|---|---|
| Decision ID | ADR-0017 |
| Title | Configuration management model |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Verified |
| Decision gate | G1 |
| Result of VT-008 | 2026-12-30, in the upgrade from OpenBSD 7.9 to 8.0 in guests of the test rig, with test content in the place of the defaults of the product (record of VT-008, rows M-1 to M-3). Section 6, item 6: the reference of `/etc/pf.conf` is the same file in both releases, so the pending state did not arise in this upgrade, with entry DEV-09 or without it. In a constructed case, in which the reference copy on the system was replaced by one with a changed `/etc/pf.conf`, the file was pending at every run without the entry, also after the apply script had replaced it, and was not named with it. By its letter the item withdraws the entry when the state does not arise on the baseline release; the constructed case shows that the state arises with a changed reference, as a change by OpenBSD gives one. The entry stays in the register, and gate G1 decides it with this ADR. The other entries behaved as KOS-ARC-02, section 6.3, states after the correction of its row DEV-05 in version 0.20.0 of the project. |
| Result of VT-027 and VT-044 | 2026-12-10 and 2026-12-11, on a standard installation of OpenBSD 8.0 (records of VT-027 and VT-044). Section 8: the base conformance test exists. Every file that differs from the file sets has a rule, and every object that no file set contains is assigned to a mechanism of the release or to an installed base patch, after the first start and after all base patches, except `/etc/installurl`, a registered deviation of the test system (KOS-ARC-02, section 3.2). The test has not been run on a kulea OS system. |

## 1. Context

kulea OS sets defaults that differ from those of the baseline release, and its graphical tools change system settings for people who do not edit files. Both raise the same question: where the configuration of an installed system is stored, and what happens to it when OpenBSD, the project, or an administrator changes it. This ADR selects the model. [KOS-ARC-08](../architecture/configuration.md) elaborates it.

The following facts were verified in the manual pages and the source tree of the baseline release. The tree that was read is newer than the 8.0 release. VT-039 checked the facts that were read from the manual pages and the trees against the release, and [KOS-REF-02](../reference/sources.md) states the result for each of these sources. No fact of this section needed a correction.

1. **Configuration is text files.** The base system is configured by files in `/etc` that its manual pages document. It has no configuration database and no generator for these files. `rcctl(8)` edits the service settings in `/etc/rc.conf.local` ([S-MAN-RCCTL], [S-MAN-RC-CONF]).
2. **Some settings have a separate local file.** `/etc/rc.conf.local` overrides the defaults of `/etc/rc.conf` and belongs to no file set ([S-MAN-RC-CONF]). A class file in `/etc/login.conf.d` takes precedence over the same class in `/etc/login.conf` ([S-MAN-LOGIN-CONF]). `xenodm(1)` reads the configuration file that its option names ([S-MAN-XENODM]). The baseline release installs no `/etc/doas.conf` and no `/etc/sysctl.conf` and ships examples of both ([S-SRC-ETC], [S-SRC-ETC-DIST]).
3. **The packet filter has no such file.** The start script loads the ruleset from the fixed path `/etc/pf.conf`, which is a file of the configuration set ([S-SRC-RC], [S-SRC-ETC-DIST]).
4. **Configuration merge.** After a release upgrade, `sysmerge(8)` compares the installed files with the reference files of the new release. It examines only files of the reference sets. A file whose reference did not change since the previous release is not compared, whatever its installed content. When the reference changed, an installed file without local changes is replaced, an installed file whose revision identifier line equals that of the new reference is skipped, and any other file is offered for merging. In batch mode, which the upgrade schedules for the first start, such a file is reported as unhandled and stays in the comparison of every later run until an administrator disposes of it in an interactive run. The tool never processes the account databases, and it leaves out the files named in `/etc/sysmerge.ignore` ([S-MAN-SYSMERGE], [S-SRC-SYSMERGE-RUN]).
5. **Package tools.** A package places a configuration file through the sample mechanism: the file is copied when no file exists at the target, an existing file is not changed, and at removal a file is deleted only when it is unchanged ([S-MAN-PKG-CREATE], [S-SRC-PKG-SAMPLE]). The package tools do not enable or start services ([S-SRC-PKG-RCSCRIPT]).
6. **Hooks of the installation.** The script `install.site` runs at the end of the installation inside the installed system ([S-MAN-INSTALL-SITE]). `rc.firsttime` runs once at the first start, after the interfaces are configured, after `/etc/pf.conf` is loaded, and after the daemons of the base system are started ([S-SRC-RC]).
7. **Base patches and upgrades replace the files of the base sets.** `syspatch(8)` supports only systems whose base files are those of the release ([S-MAN-SYSPATCH], PC-1).

The original architecture draft describes the configuration of the product as a minimal overlay of files in `/etc` on an OpenBSD base and names `/etc/rc.conf.local`, `/etc/doas.conf`, `/etc/pf.conf`, and the interface files as its carriers. It does not state how the overlay is delivered, how it behaves in a release upgrade, or how edits of an administrator are treated.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| AR-3 | System state is stored only in the files and databases that OpenBSD documents, and components keep no copy that can diverge. |
| NFR-CMP-001 | Files of the file sets are unmodified, except through mechanisms of the baseline release and entries of the deviation register. |
| NFR-CMP-004, NFR-CMP-005 | kulea packages replace no file of the base system or of an official package, reside in assigned locations, and are removable with a working OpenBSD installation as the result. |
| NFR-CMP-006, FR-SEC-006 | A change made with the standard tools is displayed and is not overwritten without an action by the user. |
| NFR-REL-002, NFR-REL-004 | Configuration writes are validated and atomic. Steps of installation and update are idempotent. |
| FR-UPD-014 | After a release upgrade, files that kulea OS manages are merged automatically and the others are listed. |
| NFR-SEC-003, NFR-SEC-007 | Remote login stays disabled through updates. Secrets are stored only in their documented destination. |
| FR-DOC-002 | The documentation of each tool names the commands it runs and the files it reads and writes. |
| NG-3, AR-10, NFR-MNT-001 | The project authors no configuration database and bounds its component inventory. |
| DP-1, DP-3, DP-7, DP-8 | Build on the upstream system as released. Fewer parts. Transparent configuration. Fail safe, stay recoverable. |

## 3. Alternatives considered

- **A. Native files with recorded deviations.** Every setting of the system is stored in the file that OpenBSD documents for it. The defaults of the project are separate files where the base system reads one, and replaced or added files otherwise, each recorded in the deviation register. They are applied once, at installation. The graphical tools change the same files through the Privileged Helper, and leave a file whose content they do not recognize. The overlay of the original draft is this alternative without its delivery and upgrade rules.
- **B. A configuration database of the project with generated files.** Settings are stored in a store of the project, and a generator writes the files of `/etc` from it at each change and at each start.
- **C. Configuration only through first-start scripts.** The installation is that of the baseline release without changes. A script of the project applies all defaults from `rc.firsttime` at the first start, and again after each upgrade.
- **D. Changed file sets.** The project publishes its own configuration set, in which the files of the baseline release are replaced by those of the project.

A subordinate choice exists inside alternative A for the one replaced file of the configuration set, `/etc/pf.conf`:

- **A1.** The file is named in `/etc/sysmerge.ignore`, so that `sysmerge(8)` leaves it out (entry DEV-09 of the deviation register).
- **A2.** No exclusion. `sysmerge(8)` treats the file as a locally changed file.

## 4. Technical and security evaluation

### 4.1 Comparison

| Criterion | A | B | C | D |
|---|---|---|---|---|
| Where an administrator finds a setting | In the file that the OpenBSD manual names | In the store of the project. The file is an output. | In the file that the OpenBSD manual names | In the file that the OpenBSD manual names |
| An edit of a file with the standard tools (NFR-CMP-006) | Kept and displayed. The file becomes custom when the form is not recognized. | Overwritten at the next generation, unless the generator parses every file completely | Kept, unless the script runs again over it | Kept until the next upgrade of the changed set |
| Copies of state (AR-3) | None | The store and the files | None | None |
| State of the system at its first start | Defaults in place before the first start | Depends on the generator having run | The ruleset and services of the baseline release are active during the first start (fact 6) | Defaults in place |
| Unmodified file sets (NFR-CMP-001, PC-1) | Yes. Differences are entries of the register. | Yes | Yes | No. The checksum list of the release no longer matches. |
| Software that the project maintains | An apply script, the recognition code of each managed file | A store, a schema, a generator and a parser for each file format, migration of the store between releases | A script | A set build for each release and each base patch that touches the set |
| Behavior when the software of the project is removed | The files stay and are complete | The files stay as last generated. The store is orphaned. | The files stay | The next upgrade installs the set of OpenBSD over the files |

### 4.2 Evaluation of the alternatives

1. **B** contradicts AR-3 and AR-10. Its generator would have to own each generated file completely or to parse the full syntax of `pf.conf(5)`, `hostname.if(5)`, and the other formats in order to keep hand edits, and the OpenBSD documentation would no longer describe how to change a kulea OS system. It gives one property that A lacks: every setting could be read and restored from one place. kulea OS has no requirement for that property.
2. **C** applies the defaults too late. `rc.firsttime` runs after the daemons of the base system are started, so a newly installed system would run `sshd(8)` and the ruleset of the baseline release on the network that it is connected to during its first start. Running the script again after every upgrade would overwrite the changes of an administrator, or would need the recognition rules of A.
3. **D** ends the use of the unmodified file sets and with it the property on which `syspatch(8)` and `sysupgrade(8)` rest. ADR-0001 excludes it.
4. **A** uses the interfaces that the base system provides for local configuration (fact 2), replaces one file of the configuration set (fact 3), and adds files in directories that the base system provides. Its cost is the recognition code and the rules for upgrades, which sections 4.3 and 4.4 evaluate.

### 4.3 Properties and limits of alternative A

1. **Deviations are few and listed.** The deviation register has nine entries ([KOS-ARC-02](../architecture/openbsd-integration.md), section 6). One replaces the content of a file of the configuration set, and one changes a field of the account database. The others add files or settings in places that the baseline release leaves to the administrator, among them the exclusion entry that follows from the first.
2. **Recognition is strict.** The helper changes a file only when every line has a form that it writes. An added comment makes a file custom. The choice exchanges some convenience for certainty that no edit of an administrator is lost (KOS-ARC-08, section 5).
3. **Defaults are delivered once.** The apply script of the default configuration package applies each default at installation. On update it replaces a file only when the content is an earlier default of the project. A correction of a default therefore does not reach a system whose file was edited. The Update Manager lists such a file.
4. **A record of delivered defaults exists.** It lists which entries were applied and holds no value of a setting. It is needed to tell a service that was never enabled from one that an administrator disabled (KOS-ARC-08, section 6.3). It is the only state of the model outside the documented files.
5. **Settings of the components of the project have their own place.** `/etc/kulea/` holds values that only software of the project reads. It is not a store of system settings: no file of the base system is generated from it.
6. **Removal keeps the applied defaults.** After the kulea packages are removed, the ruleset, the service settings, `/etc/doas.conf`, and the login class remain, because the system depends on them. The removal procedure names the command that undoes each (KOS-ARC-08, section 9).

### 4.4 Behavior under `sysmerge(8)`

The behavior for each entry of the register is specified in KOS-ARC-02, section 6.3. The evaluation here concerns the model.

1. Eight of the nine entries are outside the comparison: they are not files of the reference sets, or they are account databases, which the tool never processes (fact 4).
2. `/etc/pf.conf` is the one compared file. While the reference ruleset does not change between releases, the tool does not compare it, with or without an exclusion. The reference ruleset last changed in 2017 ([S-SRC-PF-CONF]).
3. When the reference ruleset changes, the kulea ruleset counts as a locally changed file. The tool never replaces such a file by itself, so the protection of the ruleset is not at risk in either variant.
4. **Variant A2.** The first start after the upgrade reports the file as unhandled, before the apply script has replaced it with the default of the new series, because `rc.sysmerge` runs before `rc.firsttime`. The file then stays in the comparison of every later run, on every installed system, until an interactive run disposes of it (fact 4). People who use the default ruleset through Settings would carry a pending merge that they did not cause.
5. **Variant A1.** The tool leaves the file out. The apply script alone carries the ruleset to the new series. The cost is that the base tool no longer covers this file: the administrator of a custom ruleset is not told by `sysmerge(8)` that the reference ruleset changed. The Update Manager gives that notice in its place, and an administrator restores the standard behavior by removing one line (KOS-ARC-08, section 6.6).
6. The register adopts variant A1 as entry DEV-09, subject to VT-008.

### 4.5 Security evaluation

1. **Writers.** Files of system state are written by root only: by the installation script, the apply script, the tools of the base system, and the Privileged Helper. No graphical program writes them (AR-4).
2. **The apply script** runs as root at installation and at package updates. It takes no input from a user or the network, and its content is covered by the signature of its package. A party that can publish a kulea package can change the defaults of every system that still holds them. This authority is that of the package key, which [KOS-SEC-06](../security/supply-chain.md) protects.
3. **Validation before activation.** A ruleset is checked with `pfctl -nf` before it replaces the file, and every write is atomic with a restoration on failure (NFR-REL-002).
4. **Defaults before the first start.** The ruleset and the disabled state of remote login are applied by `install.site` and checked by the read-back of the installation (KOS-ARC-08, section 6.5).
5. **Secrets.** The model adds no place in which a secret is stored. Saved copies are made only of the ruleset. The previous content of an interface file, which contains network keys, is held in memory during an operation (KOS-ARC-08, section 4.2).
6. **Limits.** The model does not protect a file against an administrator or against a program that runs as root. It does not detect a harmful edit: a custom ruleset is displayed as custom, not evaluated.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | The file sets are unmodified. Local configuration uses the files and tools that the manual documents. One file of the configuration set is replaced and recorded. |
| DP-2 Reuse before authoring | `rcctl(8)`, the account tools, the sample mechanism of the package tools, and `install.site` carry most of the model. |
| DP-3 Fewer parts | No store, no generator, no configuration daemon. One apply script and one record of delivered defaults. |
| DP-5 Safe defaults, explicit changes | Defaults are in place before the first start. A default is replaced by the project only while unedited. |
| DP-7 Transparent configuration | The OpenBSD documentation describes every setting of a kulea OS system. Edits are displayed and kept. |
| DP-8 Fail safe, stay recoverable | Validated atomic writes, restoration on failed activation, saved copy before an explicit replacement. |
| DP-10 Evidence before claims | The behavior of `sysmerge(8)` was read in its script and is observed in the upgrade rehearsal before acceptance. |
| DP-13 Sustainable pace with upstream | Each baseline adoption reviews nine entries and one ruleset. |

## 5. Maintenance implications

1. **Each baseline adoption** compares the reference file of each entry of the register with that of the previous release, derives the default ruleset again when the reference ruleset changed, and repeats the verifying tests (KOS-ARC-02, section 5, step 6).
2. **Each change of a default** adds the previous content to the list of earlier defaults in the default configuration package. The list grows by one entry for each published change and is never shortened within the supported upgrade paths.
3. **Each managed file** needs recognition code in the platform library, a conformance test for the file format, and a row in KOS-ARC-08, section 4. The number of managed files is the main driver of maintenance cost. A file is added only with a requirement.
4. **Dependencies on behavior that the manual does not describe:** the form of the report of `sysmerge -b`, and the handling of the sample mechanism during an update. The first is entry UI-17 of the upstream interface inventory (KOS-ARC-02, section 7). The second has no entry there yet.
5. Alternative B would add a schema and its migration to every release. Alternative D would add a set build to every base patch.

## 6. Selected approach

**Recommendation:** System state lives only in the files that OpenBSD documents. No project configuration database. Project defaults are separate files where the base system supports them and recorded deviations otherwise.

This is alternative A with variant A1.

1. The four kinds of data and the rules of KOS-ARC-08, section 2, apply. Settings of kulea OS components are stored in `/etc/kulea/` and in the configuration directory of the user, records in `/var/db/kulea/`.
2. The files that kulea OS changes after installation are those of KOS-ARC-08, section 4, each written by named operations of the Privileged Helper with validation, atomic replacement, and read-back.
3. The recognize-or-leave rule of KOS-ARC-08, section 5, governs every change of a file, by an operation and by the delivery of defaults.
4. Defaults are delivered by the default configuration package and its apply script: in full by `install.site` at installation, and afterward only as replacements of earlier defaults (KOS-ARC-08, section 6).
5. Every file outside the locations assigned to the project is an entry of the deviation register before it is implemented.
6. Entry DEV-09 excludes `/etc/pf.conf` from the comparison of `sysmerge(8)`. VT-008 observes the upgrade rehearsal with the entry and without it. If the rehearsal shows that the pending state of section 4.4, item 4, does not arise on the baseline release, the entry is withdrawn and variant A2 applies. The recommendation is unchanged in either case.
7. Removing the kulea packages leaves the applied defaults in place and the system administrable (KOS-ARC-08, section 9).

## 7. Consequences

1. An administrator configures a kulea OS system as the OpenBSD documentation describes, and Settings displays the result.
2. A file that an administrator edits into a form that the helper does not write is no longer managed by Settings. The user guide states this, and Settings names the file.
3. The project cannot change a setting on installed systems whose file was edited. Security-relevant changes of a default are announced in the release notes and listed by the Update Manager.
4. On a kulea OS system `sysmerge(8)` does not compare `/etc/pf.conf`. This is a difference from a standard OpenBSD installation that the administrator guide states.
5. No function of the product can rely on a central list of all settings. Backup does not include system configuration ([KOS-ARC-05](../architecture/install-boot-storage.md), section 9), and a reinstalled system is configured again.
6. The installation depends on `install.site` for the defaults. An installation without the site set is an OpenBSD installation until an administrator installs the packages and runs the apply script.

## 8. Verification requirements

1. The base conformance test MUST report no difference between an installed system and the official file sets outside the mechanisms of the baseline release and the entries of the deviation register (NFR-CMP-001).
2. The upgrade rehearsal MUST record the behavior of `sysmerge(8)` for every entry of the deviation register, MUST show that the default ruleset of the previous series is replaced by that of the target series, and MUST show that a custom ruleset and a custom interface file are unchanged and listed (FR-UPD-014, NFR-CMP-006).
3. For each row of KOS-ARC-08, section 4, a test MUST show that a change made with the standard tool or by editing the file is displayed by Settings and remains in effect after a restart, a routine update, and a release upgrade (NFR-CMP-006).
4. For each row of KOS-ARC-08, section 4, the interruption test MUST show that the file is complete and valid after a loss of power at each step of the write sequence (NFR-REL-002).
5. Property-based tests MUST show that the recognition function of each managed file accepts every file that the write function produces and rejects a file that differs from such a file by one added, changed, or removed line.
6. A test MUST run the apply script twice in each mode and show that the second run changes nothing (NFR-REL-004).
7. The removal test of KOS-ARC-08, section 9.4, MUST pass (NFR-CMP-005).
8. The package checks MUST reject a kulea package that contains a file outside the locations of KOS-ARC-08, section 3, and the assigned entries of the deviation register.

Validation tasks:

- **VT-008** rehearses the release upgrade with the deviations applied and records the behavior of `sysmerge(8)` for each entry, with the exclusion entry and without it.
- **VT-027** establishes the base conformance test and the classification of every differing file.

## 9. Supporting references

- [S-MAN-RCCTL], [S-MAN-RC-CONF], [S-MAN-LOGIN-CONF], [S-MAN-XENODM], [S-MAN-SYSMERGE], [S-MAN-PKG-CREATE], [S-MAN-INSTALL-SITE], [S-MAN-SYSPATCH]
- [S-SRC-ETC], [S-SRC-ETC-DIST], [S-SRC-RC], [S-SRC-PF-CONF], [S-SRC-SYSMERGE-RUN], [S-SRC-PKG-SAMPLE], [S-SRC-PKG-RCSCRIPT]
- KOS-ARC-08; KOS-ARC-02, sections 4 to 7; [KOS-ARC-06](../architecture/packages-updates.md), section 5; [KOS-ARC-07](../architecture/network-services.md), sections 4 and 5; [KOS-SEC-03](../security/privilege-trust.md), sections 4 and 5; [ADR-0001](0001-distribution-model.md); [ADR-0015](0015-default-services-and-firewall.md)
- Original drafts: the technical architecture draft, sections on the system architecture and on configuration files

<!-- source-links -->
[S-MAN-INSTALL-SITE]: ../reference/sources.md#s-man-install-site
[S-MAN-LOGIN-CONF]: ../reference/sources.md#s-man-login-conf
[S-MAN-PKG-CREATE]: ../reference/sources.md#s-man-pkg-create
[S-MAN-RC-CONF]: ../reference/sources.md#s-man-rc-conf
[S-MAN-RCCTL]: ../reference/sources.md#s-man-rcctl
[S-MAN-SYSMERGE]: ../reference/sources.md#s-man-sysmerge
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MAN-XENODM]: ../reference/sources.md#s-man-xenodm
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-ETC-DIST]: ../reference/sources.md#s-src-etc-dist
[S-SRC-PF-CONF]: ../reference/sources.md#s-src-pf-conf
[S-SRC-PKG-RCSCRIPT]: ../reference/sources.md#s-src-pkg-rcscript
[S-SRC-PKG-SAMPLE]: ../reference/sources.md#s-src-pkg-sample
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-SYSMERGE-RUN]: ../reference/sources.md#s-src-sysmerge-run
