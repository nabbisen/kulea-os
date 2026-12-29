# Maintenance and Support Policy

| Field | Value |
|---|---|
| Document ID | KOS-OPS-05 |
| Version | 1.0.2 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document specifies what the project maintains after a release, for how long, and by which procedures: the support periods of a release series, the handling of base patches from OpenBSD, the monitoring of updated packages, security advisories and the vulnerability contact, the handling of problem reports, and the recurring baseline adoption cycle.

The division of work follows the distribution model (ADR-0001). The table states it. The sources of software and what OpenBSD maintains are specified in [KOS-ARC-06](../architecture/packages-updates.md), section 2.

| Part of an installed system | Corrected by | Reaches the user through | Duty of the project |
|---|---|---|---|
| Base system | OpenBSD, as base patches for its two most recent releases (PC-3) | `syspatch(8)`, started by the routine update | Test each patch on kulea OS and report the result (section 3) |
| Packaged applications and libraries | OpenBSD, as updated stable packages for its most recent release, for amd64 and i386 (PC-4) | `pkg_add(1)`, started by the routine update | Monitor, measure the latency, and advise when a fix is missing (section 4) |
| kulea packages, default configuration, installation media, documentation | The project | The kulea package repository and the download location ([KOS-OPS-01](build-release.md), section 8) | Correct, release, and publish advisories (sections 2 and 5) |

The project operates no service that receives data from installed systems (RC-5). Every procedure of this document works from published sources and from the project's own test systems.

Of the procedures of this document, only that of section 5.6 is in operation. The others start with backlog item BL-092, and criterion RRC-38 of the release readiness review requires that they operate for a release series before its first general release ([KOS-PMG-05](../project/release-readiness.md), section 4).

The document sets the following periods. They are proposed values. The project owner approved this document with them, and their confirmation before the first general release is matter 6 of KOS-PMG-02, section 7.

| Period | Value | Section |
|---|---|---|
| End of maintenance of the previous series | 30 days after the upgrade path to the following series is published | 2.3 |
| Retention of the package directory of an ended series | 12 months after its end of maintenance | 2.4 |
| Review period of a release descriptor, and interval of renewal | 90 days, renewed at least every 60 days | 2.5 |
| Erratum test | Completed within 3 days of the publication of the erratum | 3.3 |
| Advisory after a failed erratum test that affects users | Within 1 day of the confirmed failure | 3.4 |
| Threshold for a missing security update of a default application | 7 days after the security release of its developers | 4.4 |
| Acknowledgment and first assessment of a vulnerability report | 3 days and 7 days | 5.2 |

## 2. Support periods and end of maintenance

### 2.1 States of a release series

A release series is the set of kulea OS releases on one baseline release (ADR-0026). At any time a series is in one of the following states.

| State | From | Until | Maintenance by the project |
|---|---|---|---|
| Current | The publication of the series | The publication of the upgrade path to the following series | Full. Defects and vulnerabilities of kulea OS components are corrected in later releases of the series. Erratum tests, package monitoring, and advisories operate. A new image is published when a correction concerns the installation. |
| Previous | The publication of the upgrade path to the following series | Its end of maintenance, 30 days later | For upgrade only. The project corrects defects that prevent the upgrade, and security defects of kulea packages (ADR-0002). Erratum tests and advisories continue. No other change is released. |
| Ended | Its end of maintenance | — | None. The project publishes no kulea package, runs no test, and evaluates no advisory for the series. |

A development preview is in none of these states. It has no maintenance and no upgrade path to a general release (KOS-OPS-01, section 2).

At most two series are maintained at a time, and for 30 days of each cycle only. This bound is a condition of the plan for a small team (RC-1, RSK-40).

### 2.2 What a system receives in each state

| Source | Current series | Previous series | Ended series |
|---|---|---|---|
| Base patches from OpenBSD | Yes | Yes | As long as OpenBSD publishes patches for that release. OpenBSD patches its two most recent releases and maintains a stable branch for one year after a release ([S-OB-80-ERRATA], PC-3). |
| Updated stable packages from OpenBSD (amd64) | Yes, until OpenBSD publishes its next release | No (PC-4) | No |
| Corrections of kulea packages | All | Upgrade and security only | None |
| Advisories of the project | Yes | Yes | No |
| Offer of the release upgrade | When the following series is published | Yes | Yes, as long as the artifacts are retained (section 2.4) |

Two consequences are stated to users in the release notes and by the Update Manager (FR-UPD-016, KOS-ARC-06, section 5.8).

1. The applications of a system stop receiving security updates on the day on which OpenBSD publishes its next release, not at the end of maintenance of the series. The release alignment objective bounds the time until the upgrade is available (KOS-OPS-01, section 3).
2. A system of an ended series can still receive base patches from OpenBSD for some months. It receives no corrections of kulea packages and no application updates, and it is not a maintained system.

The observed dates agree with the policy of OpenBSD: the last patches for OpenBSD 7.8 are dated 2026-10-20, the day on which 8.0 was published, and patches for 7.9 were still published on 2026-12-03 ([S-OB-ERRATA-PREV]).

### 2.3 End of maintenance

The end of maintenance of a series is the date in the field `end-of-maintenance` of its release descriptor (KOS-ARC-06, section 7.2). The date is the thirtieth day after the day on which the upgrade path to the following series is published.

1. The descriptor issue of a series that names the following series is signed as part of the release candidate of step U (KOS-OPS-01, section 7.2). Its date of issue is the planned day of the publication, and the upgrade path is published on that day. The end of maintenance in it is that day plus 30 days.
2. When the approval of step U is not given by that day, the issue is not published. A new issue with a later date is signed, with the next sequence number.
3. The end of maintenance is announced by the descriptor, which the Update Manager evaluates, by the release notes of the new series (criterion RRC-34), and on the project site.
4. When the release alignment objective is missed, the current series stays current until the upgrade path is published. The 30 days always start at the actual publication.
5. After the end of maintenance the private keys of the series are destroyed under the key procedure ([KOS-SEC-06](../security/supply-chain.md), section 3.4). From then on nothing can be signed for the series.

With the objective met, a cycle has this course: OpenBSD publishes a release on day 0, the upgrade path follows by day 7, the installation media by day 21, and the previous series ends by day 37.

### 2.4 Retention after the end of maintenance

OpenBSD supports an upgrade only from one release to the next ([S-OB-80-UPGRADE]), and the Update Manager offers only the following series (FR-UPD-015). A system that missed one or more series upgrades through each of them in order.

1. The package directory of an ended series and its last release descriptor stay in the kulea package repository, unchanged, for 12 months after the end of maintenance. They are then removed from the repository and remain in the release records.
2. The packages of an ended series are not corrected. A system that passes through an ended series during a sequence of upgrades continues to the current series without delay, and the Update Manager states this.
3. Such a sequence also needs the file sets and packages of the intermediate OpenBSD releases on the mirrors of OpenBSD. The project does not control how long they are kept.
4. The installation image of a series is removed from the download location at the end of maintenance of the series. Its source archive stays available as [KOS-OPS-06](licensing.md), section 5.4, specifies.
5. For a system whose series is no longer retained, the documented way is a new installation of the current series and a restore from backup.

### 2.5 Issues of the release descriptor

The release descriptor carries a review date, after which a system that has obtained no newer issue states that its maintenance status is not known (KOS-ARC-06, section 7.3). The period limits how long withheld or replayed information stays unnoticed (KOS-SEC-06, section 8.2).

| Issue | When | Review date |
|---|---|---|
| First issue | With the publication of the series | Date of issue plus 90 days |
| Renewal | At least every 60 days while the series is current, and with every release of the series | Date of issue plus 90 days |
| Issue that names the following series | Step U of the following series (section 2.3) | The end of maintenance |

Every issue is signed in a signing session with the media key of the series (KOS-SEC-06, section 4.5). A current series therefore needs a signing session at least every 60 days, also when no release is due. A shorter period would detect withheld information earlier and would require more sessions of two persons. The values are confirmed after VT-025 has measured the time that a session takes.

### 2.6 Architectures

The states and periods apply to the amd64 artifacts of every release. Where the project owner has decided to publish arm64 artifacts for a release (ADR-0003), the same states apply to them. OpenBSD publishes base patches for arm64 and no updated packages for it (PC-1, PC-4), so section 4 has no effect on arm64, and every arm64 entry of the qualified hardware list says so.

## 3. Base patch handling

### 3.1 Facts

1. OpenBSD publishes corrections of the base system as errata. Each erratum is a signed source patch. For amd64, arm64, and i386 OpenBSD also provides binary patches, which `syspatch(8)` installs ([S-OB-80-ERRATA], [S-OB-STABLE], PC-1).
2. `syspatch(8)` fetches, verifies, installs, and reverts binary patches. Its manual states that patches are cumulative and that a subset of them cannot be installed. It lists the available patches, lists the installed patches, reverts the most recently installed patch, and reverts all patches ([S-MAN-SYSPATCH]).
3. Errata are frequent and arrive in groups. For OpenBSD 8.0, 31 errata were published between 2026-10-20 and 2026-12-03 on seven days, four of them on the day of the release ([S-OB-80-ERRATA]). On 2026-12-03 the errata pages of OpenBSD 7.9, 7.8, and 7.7 listed 65, 75, and 42 errata ([S-OB-ERRATA-PREV]).

### 3.2 Position of the project

A base patch reaches an installed system from OpenBSD through the routine update (KOS-ARC-06, section 4). The project does not redistribute, change, delay, or select base patches. Its duty is to know, for every patch, that it installs and reverts on a kulea OS system and that the system works afterward, and to tell users when that is not so (NFR-CMP-002).

Because a patch is available to users from the moment OpenBSD publishes it, the time until the test result is a period in which a failure can reach users before the project knows of it. The limit of 3 days bounds that period. It does not remove it.

### 3.3 Erratum test

The test is started by tracking job T2 ([KOS-OPS-02](ci.md), section 5) for every erratum of the baseline release of every maintained series. Errata that OpenBSD publishes on one day are tested together, because `syspatch(8)` installs all missing patches.

| Property | Specification |
|---|---|
| System under test | Two guests of the virtual reference machine with the current general release of the series, installed from its published artifacts, with every earlier patch installed: one with disk encryption, which the Installer preselects, and one without |
| Time limit | The test is completed by the end of the third day after the date that the errata page of OpenBSD states for the erratum |
| Method | Automated. A person reads every failure. |

| Step | Action | Passes when |
|---|---|---|
| 1 | Record the list of installed patches. | — |
| 2 | Run the check of the Update Manager. | The check lists every new patch and no other base patch. |
| 3 | Install through the routine update. | The update reports success, and the list of installed patches contains every new patch. |
| 4 | Restart the guest. | The system starts, the disk passphrase is accepted where the disk is encrypted, and the sign-in screen is reached. |
| 5 | Run the base conformance test and the part of the acceptance suite that KOS-SEC-05 marks for this test. | Both pass (NFR-CMP-001). |
| 6 | Revert every new patch, most recent first, and restart. | The list of installed patches equals the list of step 1, and the system starts. |
| 7 | Install the patches again. | As step 3. The guest is then the system under test for the next erratum. |

The erratum test record states the numbers of the errata, the date on the errata page, the time at which job T2 observed the patch, the kulea OS version, the result of each step for each guest, the time of completion, and the interval. The records of a series are the evidence for criterion RRC-08, and during a release candidate cycle the test follows the same limit (KOS-OPS-04, section 10.3).

### 3.4 Results

| Result | Action |
|---|---|
| Passed | The record is completed. The hosts of the OpenBSD lanes install the patch (KOS-OPS-02, section 6.2). |
| Failed, cause in a kulea OS component or in the default configuration | A defect record is opened with the severity of its effect ([KOS-OPS-04](quality-assurance.md), section 5). An advisory is published within 1 day of the confirmed failure when a user system is affected, with the action to take. The correction is released as a later release of the series (KOS-OPS-01, section 9). |
| Failed, cause in the patch itself | The failure is reproduced on an OpenBSD installation without the distribution layer and reported to OpenBSD (section 6.4). An advisory is published when users have to act. |
| Not completed within the limit | The delay and its reason are recorded and appear in the maintenance report (section 4.6). The test is completed as the first priority of the development role. |

A patch whose installation requires a manual step that OpenBSD describes in the erratum is announced by an advisory that states the step for a kulea OS system.

## 4. Package update monitoring

### 4.1 Facts

OpenBSD publishes updated packages for its most recent release only, and as binary packages for amd64 and i386 ([S-OB-FAQ-SYSMGMT], PC-4). On 2026-12-04 the directory of updated packages for OpenBSD 8.0 on amd64 held 386 packages, among them updates of a browser (`firefox-esr`), of an email client (`thunderbird`), and of the backup engine that ADR-0029 recommends (`restic`) ([S-MIR-STABLE-80]). The project builds none of these packages (ADR-0004, ADR-0005). The policy for security updates of applications is specified in KOS-ARC-06, section 8. This section specifies the monitoring on which that policy relies.

### 4.2 Monitored set

The monitored set is fixed for each release series with its first release and is a file of the release records. It is generated from the package set of the installation image (KOS-OPS-01, section 6.4) and classified by the architecture role.

| Group | Members | Reason |
|---|---|---|
| A | Every application of the default application set (ADR-0030) | KOS-ARC-06, section 8.1 |
| B | The packaged libraries through which group A processes content from the network | KOS-ARC-06, section 8.1 |
| C | Every library of an official package that a kulea package links against | [KOS-ARC-03](../architecture/languages-toolchain.md), section 7 |
| D | The backup engine, and the packages of the default desktop profile that lock the session or handle a password | ADR-0029; KOS-ARC-04 |

### 4.3 Observation and tests

Tracking job T3 observes the directory of updated stable packages and records every change with its date (KOS-OPS-02, section 5). For a change of a monitored package, the job installs the update through the routine update in a guest of the current general release and runs the checks of the table. The checks are completed within 3 days of the observed change.

| Group | Check after the update | On failure |
|---|---|---|
| A | The application starts, opens a local test document, and the signer of the package is the package key of OpenBSD for the baseline release. | Defect record. Report to OpenBSD (section 6.4). Advisory when users are affected. |
| B | The applications of group A that use the library pass their check. | As group A |
| C | Every kulea program starts, and the part of the acceptance suite that KOS-SEC-05 marks for this test passes. When the installed kulea packages cannot be used with the updated library, they are rebuilt and released as a later release of the series. | Defect record with the severity of its effect. Advisory. |
| D | The engine conformance tests of ADR-0029, and the lock tests of the acceptance suite. | Defect record. Advisory when users are affected. |

### 4.4 Update latency and missing updates

1. **Upstream security releases.** For every application of group A, the monitored set names the place where its developers announce security releases. The development role reads these places at least once a week and records each security release with its date.
2. **Latency.** The update latency of a security release is the number of days from that date to the day on which job T3 observed the corresponding updated stable package (KOS-ARC-06, section 8.2).
3. **Threshold.** When no updated stable package is available 7 days after the security release of an application of group A, the update is missing in the sense of KOS-ARC-06, section 8.2. The project reports the missing update to OpenBSD through the channel for ports (section 6.4) and publishes an advisory that names the package, the affected versions, a mitigation, and the status. The advisory is revised when the update arrives.
4. **Earlier action.** When the developers of the application state that a vulnerability is being exploited, the architecture role publishes the advisory without waiting for the threshold.
5. **Calibration.** The threshold is a proposed value. VT-020 records the versions of the default applications in the release and in the updated stable packages over one release cycle, and the project owner confirms or changes the threshold on that evidence before the first general release.

The project cannot deliver a fix for a packaged application before OpenBSD publishes it. An update of an official package built by the project is an exception that the project owner approves for one vulnerability and one package (KOS-ARC-06, section 8.2).

### 4.5 End of updates for a baseline

Updated packages for a baseline release end when OpenBSD publishes its next release. Job T3 records the date of the last change of the directory. An end of updates before that day is the condition of risk RSK-05 and is reported to the project owner at once.

### 4.6 Maintenance report

A maintenance report is published for the current series once a month and at the end of maintenance of a series. It is generated from the tracking records.

| Part | Content |
|---|---|
| Base patches | Errata published, test results, and the interval from publication to result for each |
| Packages | Updates observed for the monitored set, the latency of each security release of group A, and every open missing update |
| Releases | Releases of the series, and the withdrawn versions |
| Advisories | Advisories published and revised |
| Objective | For a new series, the intervals of the release alignment objective (KOS-OPS-01, section 3.4) |

## 5. Security advisories and contact

### 5.1 Vulnerability contact

The project publishes one contact for reports of vulnerabilities (NFR-SEC-014).

1. The contact is published on the project site, in the user guide, and in the release notes of every release.
2. The contact is not the public problem tracker. Reports sent to it are read by at least two named persons, whom the project owner appoints.
3. The published instructions state how a report is sent confidentially.
4. The scope of the contact is the software and the infrastructure of the project: kulea OS components, the default configuration, the installation media, the kulea package repository, the project site, and the signing keys.
5. A report that concerns the base system or packaged software is answered with the place at which its own project receives such reports. OpenBSD publishes a private address for reports of security problems ([S-OB-SECURITY], [S-OB-MAIL]). The project passes a report on only with the consent of the reporter.

Before each first release of a series, a test report is sent to the contact and its acknowledgment is recorded. The record is part of the evidence for criterion RRC-38.

### 5.2 Handling of a vulnerability in a kulea OS component

| Step | Action | Time |
|---|---|---|
| 1 | Acknowledge the report. | Within 3 days |
| 2 | Open a defect record with restricted access (KOS-OPS-04, section 5). Assess the report: confirmed or not, the affected versions of the current and the previous series, and the severity. Inform the reporter of the assessment. | Within 7 days |
| 3 | Develop the correction as a reviewed change with restricted access. | By severity |
| 4 | Release the corrected version for every maintained series that is affected, by the release procedure (KOS-OPS-01, section 9). The project owner can approve it with waivers when a delay exposes users to more risk than an open criterion (KOS-PMG-05, section 4.12). | — |
| 5 | Publish the advisory together with the corrected version, and open the defect record. | Same day as step 4 |
| 6 | Name the reporter in the advisory when the reporter agrees. | — |

A vulnerability that is publicly known before a corrected version exists is announced at once by an advisory with a mitigation, and the advisory is revised when the corrected version is published. Ended series are not assessed, and an advisory says so.

### 5.3 Kinds of advisory

Security advisories are deliverable DLV-7 of the charter. The project publishes an advisory in the following cases.

| Kind | Case | Defined in |
|---|---|---|
| Vulnerability | A vulnerability is corrected in a kulea OS component, or is publicly known. | NFR-SEC-014, section 5.2 |
| Upstream issue with user action | A base patch fails its erratum test or needs a manual step. A security update of a default application is missing. | Sections 3.4 and 4.4 |
| Dependency | A vulnerability of a third-party library that is compiled into a kulea OS component affects the component. | KOS-SEC-06, section 6.4 |
| Keys and infrastructure | A signing key is disclosed or suspected of misuse. The repository or the project site was altered. A withdrawn candidate contains a security defect. | KOS-SEC-06, section 9; KOS-OPS-01, section 7.4 |
| Maintenance notice | The release alignment objective is missed. A series reaches its end of maintenance. | KOS-OPS-01, section 3.4; section 2.3 |

The project does not repeat every erratum of OpenBSD as an advisory. The errata page and the announcement list of OpenBSD are the sources for them ([S-OB-MAIL]), and the Update Manager lists the available patches.

### 5.4 Content of an advisory

| Field | Content |
|---|---|
| Identifier | `KOS-ADV-YYYY-NN`, numbered within the year |
| Dates | Date of publication, and the date and reason of every revision |
| Kind and title | One of the kinds of section 5.3, and a title that names the affected part |
| Affected releases | The series, versions, and architectures that are affected, and those that were assessed and are not |
| Description | What the issue allows or causes, in terms that let a user decide how urgent it is |
| Corrected version | The version that corrects the issue, or the status when none exists |
| Action required | What the user does: install an update with the Update Manager, perform a stated step, or apply a stated mitigation |
| References | The erratum number of OpenBSD, identifiers that other parties assigned to the issue, and the place of the developers' announcement |
| Credit | The reporter, with consent |

An advisory states what the project has verified and uses the claim vocabulary of the documentation ([KOS-REF-03](../reference/conventions.md)). It does not state that a system is secure after the action.

### 5.5 Publication

1. Advisories are published on the advisory page of the project site, in the order of their identifiers, and are never removed. A revision replaces the text and keeps the history.
2. The release notes of a corrected version name its advisories (KOS-OPS-01, section 10.1).
3. The advisory page offers a feed, and the project announces each advisory on its announcement channel. The channel is chosen with the start of the maintenance procedures (BL-092).
4. An installed system has no channel for advisories other than the updates themselves and the release descriptor, which states the maintenance status. A user who does not follow the published channels learns of a corrected vulnerability through the update and its release notes. An advisory whose action is not an update therefore reaches only the users who follow the channels. This limit is stated in the user guide.

### 5.6 A vulnerability that the project finds in software of others

The project examines software that it does not maintain: the base system, packages, and libraries. When it finds a vulnerability there, the following holds.

1. The project owner decides whether it is reported, and to whom. A report goes to the place at which the project of that software receives such reports in private (section 5.1, item 5), and follows the rules of that project for a report.
2. Until that project has corrected the vulnerability or agreed to its publication, the public material of the project states the result and not the way in which the vulnerability is used. The material says what is withheld and why.
3. The project owner sets the latest date of publication when the report is sent.
4. What is withheld is not described outside the working copies of the project. This includes a query to a search service.
5. What is withheld is kept, and is published afterwards in the place of the shortened material.

The first case is the record of VT-017 (2026-12-23), and the second is the record of VT-007 (2026-12-27).

## 6. Problem reports

### 6.1 Principle

A problem is reported to the project that can correct it ([KOS-FND-01](../foundation/charter.md), section 7). The built-in documentation states where problems of kulea OS components are reported and how problems of the baseline release and of packaged software reach their own projects (FR-TRB-005).

OpenBSD asks reporters to make sure that a problem is not caused by unsupported software or build options before they report it ([S-OB-REPORT]). A kulea OS system adds a distribution layer to OpenBSD. The procedures below therefore keep reports about that layer away from the channels of OpenBSD and make every report to OpenBSD state its origin.

### 6.2 Where a problem is reported

| Problem in | Reported to | How |
|---|---|---|
| A kulea OS component: Installer, Setup Assistant, Update Manager, Settings, Backup, Hardware Report, the default configuration, the installation media, the documentation | The project | The public problem tracker of the project, with the kulea OS version and, where it helps, the Hardware Report, which contains the installed release and patch level (FR-TRB-001) |
| A vulnerability in one of these | The project | The vulnerability contact (section 5.1), not the public tracker |
| A problem whose origin the user cannot determine | The project | As the first row. The project determines the origin. |
| The base system of OpenBSD, with the origin determined | OpenBSD | The procedure that OpenBSD documents: check the errata and whether a newer release exists, then report with `sendbug(1)` or to the bugs mailing list ([S-OB-REPORT], [S-OB-MAIL]). The report states that the system was installed as kulea OS and names its version. |
| Packaged software, as packaged by OpenBSD | The maintainer of the port, or the ports mailing list of OpenBSD | As OpenBSD documents for ports, with the OpenBSD version ([S-OB-FAQ-PORTS]) |
| The behavior of an application that does not depend on OpenBSD | The developers of the application | Their own channel |
| Hardware that does not work or is not listed | The project | The submission procedure of [KOS-OPS-03](hardware-qualification.md), section 6 |

### 6.3 Handling by the project

1. Every report becomes a defect record with a severity, or is closed with a stated reason (KOS-OPS-04, section 5).
2. The project gives no commitment on response times for problem reports. The periods of section 5.2 for vulnerability reports are the exception.
3. Reports for a previous series are handled when they concern the upgrade or security. Reports for an ended series and for development previews are answered with the upgrade path.
4. The problem tracker is public. The user guide tells a reporter to read the Hardware Report before attaching it. What the report contains is specified in KOS-ARC-08, section 7.

### 6.4 Reports from the project to OpenBSD

When the project determines that a problem lies in the base system or in an official package, it acts as any user of OpenBSD does.

1. The problem is reproduced on an OpenBSD installation of the baseline release without the distribution layer. A problem that does not occur there is a problem of kulea OS.
2. The report goes through the channel that OpenBSD documents for the kind of problem, with the information that OpenBSD asks for.
3. The project carries no private patch of the base system and no rebuilt official package while it waits ([KOS-ARC-02](../architecture/openbsd-integration.md), section 10). A workaround in the distribution layer is an entry of the deviation register or a documented limitation.
4. A correction that the project contributes follows KOS-ARC-03, section 5, and KOS-OPS-06, section 3.

## 7. Baseline adoption cycle

OpenBSD publishes a release about every six months (PC-16). Each release starts one adoption, and the adoption is the largest recurring maintenance task of the project (backlog item BL-100). Its integration steps are specified in KOS-ARC-02, section 5, and its build and publication steps in KOS-OPS-01, section 3. This section places them in the cycle together with the other duties of this document.

| Phase | Time | Activities | Defined in |
|---|---|---|---|
| Tracking | Whole cycle | Weekly runs against development snapshots. Erratum tests. Package monitoring. Maintenance reports. Descriptor renewals. | KOS-OPS-02, section 5; sections 2.5, 3, and 4 |
| Key preparation | Before the current series is published | Generation of the keys of the following series, so that the current series carries their public parts. | KOS-SEC-06, section 4.4 |
| Adoption | Day 0 to the publication of the upgrade path | Verification of the release, re-verification of constraints and interfaces, rebuild, upgrade rehearsal, release candidate, review, step U. | KOS-ARC-02, section 5; KOS-OPS-01, sections 3.6 and 9 |
| Media | Until the publication of the installation media | Image assembly, hardware qualification, license review, review, step M. | KOS-OPS-01, section 6; KOS-OPS-03; KOS-OPS-06 |
| Overlap | 30 days from the publication of the upgrade path | Two maintained series: erratum tests for both baselines, corrections of the previous series for upgrade and security. | Sections 2.1 and 3.3 |
| Close | After the end of maintenance of the previous series | Final maintenance report. Destruction of the keys of the ended series. Review of the cycle. | Section 4.6; KOS-SEC-06, section 3.4 |

The following rules apply.

1. **Precedence.** From day 0 until the upgrade path is published, the adoption has precedence over all development work, and the upgrade path has precedence over the installation media (KOS-OPS-01, section 3.1).
2. **Rehearsal during development.** Before the first general release, every OpenBSD release that is published is adopted by the same procedure with development previews, and the intervals are measured without commitment ([KOS-PMG-01](../project/roadmap.md)).
3. **Review of the cycle.** After each cycle the architecture role records the two intervals, the duration of each activity, the failures of the tracking jobs that the release itself still revealed, and the changes to the procedures. The record is input to the risk register (RSK-02, RSK-40) and to the plan of the next cycle.
4. **Capacity.** When the measured durations show that the periods of this document cannot be kept with the available people, the project owner decides between a reduction of scope and a change of the periods. A period is not exceeded silently: every miss is recorded and, where users are affected, announced (section 5.3).

<!-- source-links -->
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-OB-80-ERRATA]: ../reference/sources.md#s-ob-80-errata
[S-OB-80-UPGRADE]: ../reference/sources.md#s-ob-80-upgrade
[S-OB-ERRATA-PREV]: ../reference/sources.md#s-ob-errata-prev
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-OB-FAQ-SYSMGMT]: ../reference/sources.md#s-ob-faq-sysmgmt
[S-OB-MAIL]: ../reference/sources.md#s-ob-mail
[S-OB-REPORT]: ../reference/sources.md#s-ob-report
[S-OB-SECURITY]: ../reference/sources.md#s-ob-security
[S-OB-STABLE]: ../reference/sources.md#s-ob-stable
