# ADR-0002: OpenBSD baseline selection and release alignment

| Field | Value |
|---|---|
| Decision ID | ADR-0002 |
| Title | OpenBSD baseline selection and release alignment |
| Status | Accepted |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Policy |
| Decision gate | G0 |
| Decision date | 2026-12-08 |
| Conditions | The objectives of 7 and 21 days apply from the first general release. The project owner confirms or changes the values before it, on the intervals measured during the development previews (section 7, item 7). VT-008 verifies the decided approach after the decision (section 8). |
| Result of VT-008 | 2026-12-30 (record of VT-008). Section 8, item 2: the rehearsal procedure exists, and it completed without and with disk encryption on the released artifacts of OpenBSD 7.9 and 8.0. The base conformance test did not pass on the upgraded systems (KOS-ARC-02, section 5), so this rehearsal does not meet the condition of item 2 for the publication of an upgrade path. The rehearsal took about 16 hours of work up to its record, without the work after the review; a second one with its files is estimated at 6 to 8 hours (row T-1). The space is in the header of ADR-0013. |

## 1. Context

Under ADR-0001, a kulea OS system is an unmodified OpenBSD release with a distribution layer. This decision selects which OpenBSD release a kulea OS release is built on, how many OpenBSD releases the project follows, and how quickly it follows them. The choice lies within the discretion of the project owner. The evidence below bounds it.

1. OpenBSD has three flavors: releases, "shipped every six months"; -current, the development branch; and -stable, a release plus the patches of its errata page ([S-OB-FAQ-FLAVORS]). Release 7.9 was published on 2026-05-19 and release 8.0 on 2026-10-20 ([S-OB-79], [S-OB-80]). This is platform constraint PC-16.
2. "Only the two most recent OpenBSD releases receive security and reliability fixes for the base system" ([S-OB-FAQ-FLAVORS]). On 2026-12-05 the errata list of release 7.9 had 65 entries, the latest dated 2026-12-03, and the latest entry for release 7.8 was dated 2026-10-20, the day on which release 8.0 was published ([S-OB-ERRATA-PREV]). This is PC-3.
3. "For ports, many security and some other updates are backported to -stable for the most recent release only. Updated packages are built for a limited set of architectures" ([S-OB-FAQ-FLAVORS]). The directory of updated packages for release 7.9 was last changed on 2026-10-21, one day after release 8.0 was published. The directory for release 8.0 held 628 files on 2026-12-04. Updated packages exist for amd64 and i386 ([S-MIR-STABLE-79], [S-MIR-STABLE-80], [S-OB-FAQ-SYSMGMT]). This is PC-4.
4. Upgrades are supported from one release to the release that immediately follows, and the manual of `sysupgrade(8)` states that only upgrades from one version to the next are tested ([S-OB-80-UPGRADE], [S-MAN-SYSUPGRADE]). This is PC-2.
5. A development ports tree is not supported on a release or on its stable branch ([S-OB-FAQ-PORTS]). This is PC-5.
6. Development snapshots "are builds of whatever code is in the tree at the time" ([S-OB-FAQ-FLAVORS]). `syspatch(8)` does not operate on a kernel whose version string is not that of a release ([S-SRC-SYSPATCH]), so a system that runs a snapshot receives corrections only by moving to a newer snapshot.
7. A release carries the public keys of the release that follows it in `/etc/signify` ([S-SRC-SIGNIFY-KEYS]), so that an installed system can verify the next release.
8. The original project drafts plan to follow the OpenBSD release cycle with an integration phase of one to two months after each OpenBSD release. They exclude snapshot images for regular use and name the baseline "8.0-STABLE".

Facts 2 and 3 have a direct consequence for users. From the day on which OpenBSD publishes release N+1, a system on release N receives no further updated packages, which include the web browser and the email client. It continues to receive base patches until release N+2 is published.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| O-4, O-7, SC-3 | Updates are timely, maintenance is sustainable, and a kulea OS release follows each OpenBSD release within the release alignment objective. |
| FR-UPD-008, FR-UPD-015 | The Update Manager offers the upgrade to the release series that follows the installed one, and to no other. |
| FR-UPD-011, NFR-CMP-003 | The release upgrade uses the unmodified `sysupgrade(8)` with official file sets. |
| FR-UPD-016 | The end of maintenance of the installed baseline is stated to the user with the available upgrade. |
| NFR-MNT-002 | The baseline conformance suite is executed for every baseline release. |
| NG-5 | Development snapshots are not delivered, and kulea OS is not a rolling release. |
| DP-13 | Design choices that lengthen the adoption of an OpenBSD release are costs. |
| PC-2, PC-3, PC-4, PC-5, PC-16 | The platform constraints that bound the choice. |

## 3. Alternatives considered

**A. Every release, with a short alignment objective.** The baseline is the most recent OpenBSD release. The project publishes one release series per OpenBSD release and commits to an objective, measured in days, for the availability of the upgrade path and of installation media. Preparation takes place on development snapshots before the OpenBSD release.

**B. Every release, with an integration phase after the release.** The baseline is the most recent OpenBSD release, and the project starts its integration when OpenBSD publishes the release. The original project drafts plan one to two months for this phase.

**C. Following the development branch.** The project delivers OpenBSD development snapshots, with its distribution layer, as a continuously updated system.

**D. Skipping releases.** The project adopts every second OpenBSD release and publishes one release series per year.

**E. Long-lived release series.** The project keeps a release series in maintenance beyond the period for which OpenBSD maintains the baseline release, and produces the missing corrections itself.

## 4. Technical and security evaluation

The alternatives are compared for a system that is installed on release N and kept up to date by its user. "Gap" means the time in each cycle during which the system receives no application security updates from OpenBSD although its user installs everything that is offered.

| Criterion | A. Short objective | B. Integration phase | C. Development branch | D. Skipping releases | E. Long-lived series |
|---|---|---|---|---|---|
| Application security updates (PC-4) | Gap of at most the objective per cycle: 7 days under the selected values. | Gap of 30 to 60 days in each cycle of about 180 days. | Packages follow the development branch. No gap in the sense above. | Gap of about six months per year: updated packages for release N end when release N+1 is published. | None from OpenBSD after release N+1. The project builds every update. |
| Base system fixes (PC-3) | Covered throughout. | Covered throughout. | No errata and no binary patches (fact 6). Corrections arrive with later snapshots, together with unrelated changes. | Covered until release N+2 is published, which is the planned upgrade date. A delay leaves the base system without fixes. | None from OpenBSD after release N+2. The project builds every patch, which `syspatch(8)` does not distribute for it (PC-1). |
| Upgrade path (PC-2) | One supported step, N to N+1. | One supported step. | Snapshot to snapshot. | Two steps in sequence, N to N+1 to N+2, each performed and tested. The intermediate release is without updated packages when it is installed. | The supported step exists only while release N+1 is available. Later, several steps in sequence. |
| Stability of interfaces during a series | Fixed for a series. | Fixed for a series. | Any interface of the upstream interface inventory can change with any snapshot. | Fixed for a series. | Fixed. |
| Application versions (PC-5) | Those of the release and its updated packages. | The same. | Those of the development branch. | The same as A, one year old at the end of a series. | Those of release N, with corrections made by the project. |
| Project work | Two adoptions per year, each prepared on snapshots, with the release steps concentrated in the days after the OpenBSD release. | Two adoptions per year, spread over one to two months each. | Continuous qualification of every delivered snapshot. | One adoption per year that covers the changes of two releases, plus the rehearsal of a two-step upgrade. | Build and patch infrastructure for base system and packages, as in alternative C of ADR-0001. |

Further observations:

1. Alternatives A and B differ only in when the integration work is done. The work of an adoption is the same: the baseline adoption procedure of [KOS-ARC-02](../architecture/openbsd-integration.md), section 5. Under A, its steps that need no released artifacts are executed on snapshots in advance, and the steps that need them are few and automated.
2. The gap of alternative B falls in the weeks after an OpenBSD release. In these weeks, corrections for the default applications that process untrusted network content, such as the web browser, are published as packages for the new release only (fact 3).
3. Alternative C conflicts with NG-5 and with the verification model of the project. A qualified hardware list, an accessibility evaluation, and a conformance record apply to one defined system. A snapshot is a build of the development tree at one moment, has no errata, and is corrected only by a later snapshot (fact 6).
4. Alternative D is the only one that reduces the number of adoptions, and it does so by placing users outside the application update period for half of every year. FR-UPD-016 would then require the Update Manager to announce the end of maintenance for six months of every series.
5. Alternative E contradicts ADR-0001 and non-goals NG-1 and NG-4.
6. No alternative shortens the time in which OpenBSD itself produces a correction. The objective of alternative A bounds only the project's own delay.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | A and B deliver releases as OpenBSD publishes them and stay within the supported upgrade step. C delivers development builds. E replaces OpenBSD's maintenance with the project's. |
| DP-5 Safe defaults, explicit changes | Under A, a user who accepts every offered update and upgrade stays within the application update period, except for the days of the objective. Under B and D, the same user is outside it for weeks or months of every cycle. |
| DP-8 Fail safe, stay recoverable | A, B, and D use the tested upgrade step. D chains two steps, which doubles the states in which an interruption has to be handled. |
| DP-10 Evidence before claims | The objective is measured for every OpenBSD release and reported (SC-3). A missed objective is published, not concealed. |
| DP-13 Sustainable pace with upstream | A makes the adoption time an explicit objective and moves the work before the release date. It requires automation of the adoption steps. |

## 5. Maintenance implications

Alternative A commits the project to two adoptions per year on dates that OpenBSD sets (PC-16). The recurring work is the procedure of KOS-ARC-02, section 5. To meet a 7-day objective, the project needs:

1. a conformance suite that runs unattended against development snapshots throughout the cycle, so that changed upstream interfaces are known before the release;
2. kulea packages that build on a snapshot of the coming release without manual changes, with the build repeated on the release itself;
3. an upgrade rehearsal and a base conformance test that run unattended in virtual machines, without and with disk encryption;
4. a signing procedure for the keys of the new release series that can be executed at short notice by the two persons it requires (ADR-0020);
5. the public keys of the new series already present on systems of the current series, which fixes the key generation for series N+1 before series N is released.

The installation media have a longer objective because they additionally require the hardware qualification on the Tier 1 reference machines and the inventory of redistributed software ([KOS-OPS-03](../operations/hardware-qualification.md), [KOS-OPS-06](../operations/licensing.md)).

A small team carries a risk of missing the objective when an adoption coincides with absence of a key person. The consequence is bounded: users stay on a series whose base system still receives patches, and the Update Manager states the end of application updates (FR-UPD-016). The risk is recorded in [KOS-PMG-03](../project/risks.md).

## 6. Selected approach

**Decision:** Use the most recent OpenBSD release as the baseline. Publish one kulea OS release series per OpenBSD release, with an upgrade path within 7 days and installation media within 21 days of the OpenBSD release. Never deliver snapshots.

The approach is alternative A, with these rules:

1. **Baseline.** The baseline release of a new release series is the most recent OpenBSD release. The first development previews of the project are built on OpenBSD 8.0, and the previews follow each later OpenBSD release under the rules of this decision. The first general release is built on the OpenBSD release that is the most recent one when it is published (ADR-0026).
2. **One series per release.** Every OpenBSD release is adopted. No release is skipped, and the Update Manager offers an upgrade only to the series that immediately follows the installed one (FR-UPD-015).
3. **Release alignment objective.** The objective has two values, both counted from the day on which OpenBSD publishes the release:
   - the upgrade path from the current release series to the new one is published within 7 days;
   - installation media of the new release series are published within 21 days.
4. **Upgrade path.** The upgrade path is published when the kulea packages for the new series are in the kulea package repository, the release descriptor of the current series names the new series, and the upgrade rehearsal and the base conformance test have passed on the released OpenBSD artifacts ([KOS-ARC-06](../architecture/packages-updates.md), [KOS-OPS-01](../operations/build-release.md), section 3).
5. **Preparation on snapshots.** The baseline adoption procedure starts on OpenBSD development snapshots before the release. Snapshots are used on project test systems only. No artifact built on a snapshot is published as a release or as an update.
6. **Previous series.** When the upgrade path to series N+1 is published, series N is maintained for upgrade only: the project corrects defects that prevent the upgrade and security defects in kulea packages. Series N reaches its end of maintenance 30 days after the publication of the upgrade path. Base patches for its baseline release continue to come from OpenBSD until OpenBSD ends them (PC-3). Updated packages for it do not (PC-4).
7. **Missed objective.** When a value of the objective is not met, the project publishes a notice on the day the objective expires, with the reason and the expected date, and repeats it weekly until publication. The Update Manager shows the end-of-maintenance statement of FR-UPD-016 from the day on which updated packages for the installed baseline end.
8. **Measurement.** The two intervals are recorded for every OpenBSD release and reported in the release record. Success criterion SC-3 is evaluated on these records.

The baseline named "8.0-STABLE" in the original project drafts corresponds to release 8.0 with its base patches (ADR-0001). The integration phase of one to two months in the drafts is replaced by the objective of rule 3.

## 7. Consequences

1. The project has two fixed periods of high workload per year, which OpenBSD schedules. Other work is planned around them ([KOS-PMG-01](../project/roadmap.md)).
2. For up to 7 days after an OpenBSD release, users of the current series have no path to the release that receives updated packages. For up to 21 days, a new installation uses media of the previous series and upgrades afterward.
3. Users perform a release upgrade about every six months. The upgrade workflow is therefore a routine workflow of the product and is specified and tested as one (WF-06, [KOS-ARC-06](../architecture/packages-updates.md)).
4. A user who does not upgrade within 30 days after the upgrade path is published runs a series without maintenance of its kulea packages and without updated third-party packages. The Update Manager says so.
5. Application versions change only with a release upgrade or with an updated package from OpenBSD. Requests for newer application versions within a series are declined (ADR-0004).
6. The supported upgrade is one step. A system that missed a series upgrades through each intermediate series in order, as far as the artifacts of those series remain available. The retention of old series is specified in [KOS-OPS-05](../operations/maintenance-support.md).
7. The objective applies from the first general release. During the development previews the intervals are measured and reported without commitment, and they provide the evidence on which the owner confirms or changes the values before the first general release.

## 8. Verification requirements

1. For every OpenBSD release, the release record MUST state the publication date of the OpenBSD release, the publication date of the upgrade path, and the publication date of the installation media.
2. The upgrade path MUST NOT be published before the upgrade rehearsal has completed without and with disk encryption on the released OpenBSD artifacts and the base conformance test has passed on the upgraded systems. Validation task VT-008 establishes the rehearsal procedure, its duration, and its space requirement on the present baseline.
3. The release build MUST fail when the file sets on the installation media do not verify against the checksum list signed with the OpenBSD base key of the baseline release, or when the version of the kernel on the media carries a suffix that marks a development build.
4. A test of the Update Manager MUST show that it offers only the series that immediately follows the installed one and that it shows the end-of-maintenance statement from the configured date (FR-UPD-015, FR-UPD-016).
5. The baseline conformance suite MUST run against development snapshots at least weekly during the six weeks before an expected OpenBSD release, and its results MUST be recorded.

VT-008 is required before the first development preview that supports an upgrade. No validation task has to be completed before this decision.

## 9. Supporting references

- [S-OB-FAQ-FLAVORS], [S-OB-79], [S-OB-80], [S-OB-ERRATA-PREV], [S-MIR-STABLE-79], [S-MIR-STABLE-80], [S-OB-FAQ-SYSMGMT], [S-OB-80-UPGRADE], [S-MAN-SYSUPGRADE], [S-OB-FAQ-PORTS], [S-SRC-SYSPATCH], [S-SRC-SIGNIFY-KEYS], [S-OB-GOALS]
- [KOS-PMG-02](../project/decisions.md), section 5.3 (register entry)
- [KOS-FND-04](../foundation/principles.md), section 3 (PC-2 to PC-5, PC-16)
- [KOS-ARC-02](../architecture/openbsd-integration.md), section 5 (baseline adoption procedure)
- [KOS-OPS-01](../operations/build-release.md), section 3 (release alignment)
- [KOS-PMG-04](../project/backlog.md), section 3 (VT-008)
- ADR-0001, ADR-0004, ADR-0020, ADR-0026

<!-- source-links -->
[S-MAN-SYSUPGRADE]: ../reference/sources.md#s-man-sysupgrade
[S-MIR-STABLE-79]: ../reference/sources.md#s-mir-stable-79
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-OB-79]: ../reference/sources.md#s-ob-79
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-80-UPGRADE]: ../reference/sources.md#s-ob-80-upgrade
[S-OB-ERRATA-PREV]: ../reference/sources.md#s-ob-errata-prev
[S-OB-FAQ-FLAVORS]: ../reference/sources.md#s-ob-faq-flavors
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-OB-FAQ-SYSMGMT]: ../reference/sources.md#s-ob-faq-sysmgmt
[S-OB-GOALS]: ../reference/sources.md#s-ob-goals
[S-SRC-SIGNIFY-KEYS]: ../reference/sources.md#s-src-signify-keys
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
