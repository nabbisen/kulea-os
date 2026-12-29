# Continuous Integration and Delivery Strategy

| Field | Value |
|---|---|
| Document ID | KOS-OPS-02 |
| Version | 1.0.4 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document specifies the operation of the build and test lanes that [ADR-0019](../adr/0019-build-ci-and-verification-environments.md) defines: which checks run in which lane, at which stage a result blocks a change or a release, what starts a job, how the project tracks changes of the OpenBSD baseline, how the infrastructure is protected, and what is recorded.

The pipeline integrates changes and produces evidence. It delivers nothing to users. Every publication is an action of a person after an approval of the project owner ([KOS-OPS-01](build-release.md), section 8), and no job holds a signing key or a credential for publication.

The design of the tests is specified in [KOS-SEC-05](../security/verification-testing.md), the verification jobs and their bounds in [KOS-SEC-04](../security/formal-methods.md), section 8, the static checks in [KOS-ARC-03](../architecture/languages-toolchain.md), section 6, and the release procedure in KOS-OPS-01. This document assigns them to lanes, stages, and triggers.

No lane exists. The lanes are set up under backlog item BL-020 after the validation tasks VT-028 to VT-032 have produced their results ([KOS-PMG-04](../project/backlog.md)).

## 2. Lanes

### 2.1 Overview

The four lanes and the statements that a result of each lane supports are decided in ADR-0019, section 6. The table adds their operation.

| Lane | Hosts and state | Jobs |
|---|---|---|
| OpenBSD native lane | Hosts of the project that run the baseline release on amd64 with the official packages that the build and the checks need. A job runs in an environment that is restored to a recorded state before the next job. | Static checks. Build of every crate and of every kulea package through the ports framework. Unit, property-based, trace, and integration tests. Conformance suites that need no display. Model checking of the workflow models. License, dependency, and advisory checks. |
| Linux verification lane | One Linux host on x86_64 with Rust toolchains at pinned versions. | Bounded verification harnesses, Miri, coverage-guided fuzzing, coverage measurement, and a second run of the model checker, for platform-independent crates only. |
| VM graphical lane | A test rig that runs QEMU guests in the configuration of the virtual reference machine ([KOS-OPS-03](hardware-qualification.md), section 3.1). | Installation tests, the automated acceptance suite, accessibility tree tests, the upgrade rehearsal, the erratum test, and fault injection. |
| Hardware lane | The reference machines ([KOS-REQ-03](../requirements/hardware.md), section 6) with the reference environment of KOS-OPS-03, section 3. | Hardware qualification, performance indicators, and the acceptance tests that need hardware. The jobs are started and attended by a person. |

### 2.2 OpenBSD native lane

1. The lane builds with the ports directory and the ports framework that the release build uses (KOS-OPS-01, section 5), with the same privilege separation and with the network of the host closed as section 6.2, rule 4, states. A pipeline build and a release build therefore differ in the host and in the signature, not in the method. VT-032 showed the method on OpenBSD 8.0 for one port without dependencies (record of VT-032), and VT-009 built a port with dependencies from a project ports directory with the same framework and accounts (record of VT-009, rows B-1 to B-4).
2. The tools of the lane are those of the baseline release: the compiler, Clippy, and rustfmt of the official Rust packages, the shell and `make(1)` of the base system, and the advisory tool `cargo-audit`, which is an official package ([S-PORTS-VERIFICATION]). The result of this lane is the authoritative result of the static checks (KOS-ARC-03, section 6.3).
3. The model checker of the workflow models needs a Java runtime, which the lane takes from the official packages. That the checker runs on the baseline release is established by VT-028 ([S-TLA-TOOLS]).
4. The lane has no display. A job that needs a graphical session belongs to the VM graphical lane.
5. Whether a `vmd(8)` guest is adequate as a job environment of this lane is not established. VT-032 observed the functions that the lane needs in a `vmd(8)` guest inside a guest of the test rig: installation without manual input, start and stop by a program, a console that a program records, a start from a derived disk image, and the build of a test port with the network cut off. It measured no build time, and it lists what a physical OpenBSD host has to show (record of VT-032, section 6.24; KOS-OPS-01, section 4.2).

### 2.3 Linux verification lane

The lane exists because three tools that the assurance strategy uses do not run on OpenBSD. Kani is provided for Linux on x86_64 and for macOS and installs a pinned nightly toolchain through rustup ([S-KANI-DOCS]). Miri is a component of the nightly toolchain ([S-MIRI-README]). `cargo-fuzz` needs a nightly compiler and the fuzzing runtime of the compiler, which the base system of OpenBSD does not build ([S-CARGO-FUZZ], KOS-ARC-03, section 3.4, constraint TC-11). OpenBSD provides the stable toolchain only ([S-PORTS-RUST]).

1. Only crates that satisfy rule CR-5 of KOS-ARC-03 are admitted to the lane. A pipeline check fails when an admitted crate contains conditional compilation on the target operating system or depends on the platform library (ADR-0019, section 8).
2. The stable toolchain of the lane is the Rust release of the baseline. The toolchains of the verification tools are pinned, and a pin changes only by a reviewed change (KOS-ARC-03, section 10, step 7).
3. A result of the lane counts for a release only when the same revision passes its tests in the OpenBSD native lane (ADR-0019, section 6, rule 3).
4. Nothing that this lane builds is shipped, packaged, or copied to another lane.

### 2.4 VM graphical lane

Graphical tests do not run in `vmd(8)` guests, because such a guest has a serial console and no display (PC-14, [S-MAN-VMD], [S-OB-FAQ-VMM]). The lane uses QEMU. QEMU 11.1.1 is an official package of OpenBSD 8.0 for amd64 and arm64 ([S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64]). Its operation on an OpenBSD host has not been examined. The host operating system of the rig is Linux with KVM acceleration. VT-032 carried out all of its work on such a host with QEMU 11.1.4, and examined no other host operating system (ADR-0019, section 6, rule 6; record of VT-032).

The rig is operated by the rig controller, a program of the conformance and test suites (KC-19). The controller starts each guest with a fixed configuration and operates it through the QEMU Machine Protocol, a protocol for applications that operate QEMU at the machine level ([S-QEMU-DOCS]).

| Need | Mechanism | Source |
|---|---|---|
| Input before a system is installed, at the sign-in screen, and in the Installer | Key and pointer events sent to the guest with the commands `send-key` and `input-send-event`. Pointer events go to a USB tablet device. | [S-QEMU-DOCS], VT-032 |
| Evidence of what a screen showed | Capture of the guest display to a file with the command `screendump` | [S-QEMU-DOCS], VT-032 |
| Removal of power at a chosen step | End of the QEMU process, or the command `system_reset`, which performs a hard reset of the guest. The target disk is a raw image (rule 4). | [S-QEMU-DOCS], VT-032 |
| A guest that starts from a known disk state | A copy of a recorded disk image for each test, or the option that writes to temporary files instead of the disk image | [S-QEMU-DOCS], VT-032 |
| Operation of programs in an installed system | The accessibility interface of the session, used by a test program that runs as the session user (ADR-0019, section 6) | VT-032 |
| Transfer of test programs into a guest and of result files out of it | A second virtual disk that is attached to the guest. It is a raw image that holds one archive, and the host reads it as data. | VT-032 |
| Short text results and signals of a guest | The serial port of the guest, which QEMU writes to a file of the run | VT-032 |
| Knowledge that a guest is ready for the next step | A signal that a program of the rig in the guest writes to the serial port. The installation script and the sign-in screen run no such program; for them, a display that has not changed for a stated time. | VT-032 |

The following rules apply.

1. The software under test is unmodified. The image and the packages in a guest are the artifacts of the build under test. Content that exists only for a test enters the guest after the installation, as files of the test account, and is listed in the test record.
2. The guests reach a local copy of the OpenBSD release, package, patch, and firmware directories on a network that only the rig controls. Every artifact from the copy is verified by the tools of the guest against the keys of OpenBSD, as on a user system. `pkg_add(1)` in a guest refused a package of the copy in which one byte was changed (record of VT-032).
3. A guest of a pipeline run is discarded after the run.
4. The procedure that ends a guest at a chosen step and starts it again was established by VT-032 and is the basis of the fault-injection method of KOS-SEC-05, section 6. For such a test the target disk is a raw image, and the command line states its format. A copy-on-write image of the format qcow2 lost completed writes of the guest when the QEMU process was ended (record of VT-032).
5. The result of VT-032 for the rig is positive. A guest was installed without manual input, and a test operated a program of an Xfce session through the accessibility interface on the display without acceleration, in five of five runs. The graphical acceptance tests therefore stay in this lane (ADR-0019, section 8).
6. A test does not depend on the speed of the host. Typed input is used only for a sign-in and for one short line, and the guest confirms what it received. A test through the accessibility interface sets a time limit for every call, treats a call that reaches it as a failure, and confirms by a second means a property that it reads (record of VT-032).

### 2.5 Hardware lane

The hardware lane is not triggered by changes. Its jobs run for each release candidate, for each baseline adoption, and when a person starts them for a change that concerns hardware. Their procedures and records are specified in KOS-OPS-03.

### 2.6 Orchestration

ADR-0019 leaves the selection of the software that schedules the jobs to this document. The selection is bound by the following criteria.

| No. | Criterion | Reason |
|---|---|---|
| 1 | Jobs run on hosts that the project operates. | Continuous integration for OpenBSD requires such hosts (ADR-0019, section 7). |
| 2 | The job hosts open the connection to the scheduler. No job host accepts connections from outside the project network. | Section 6 |
| 3 | The scheduler and the job hosts hold no signing key and no credential for publication. | NFR-SEC-013, section 6 |
| 4 | The definition of the pipeline is a file of the repository and is reviewed like source code. | [KOS-OPS-04](quality-assurance.md), section 4 |
| 5 | Every check is a target of the top-level Makefile or a program of the test suites (KOS-ARC-03, section 4.3). The scheduler starts targets and collects results, and contains no logic of a check. | A check gives the same result on the host of a contributor and in the pipeline, and the scheduler can be replaced. |
| 6 | The pipeline definition is not a program in a language that the language policy excludes. | KOS-ARC-03, section 4.4: a tool that decides a release gate falls under the policy. |
| 7 | The scheduler is available as an official package of the baseline release, or runs on a host outside the lanes that receives results only. | DP-2, DP-3 |

The package set of OpenBSD 8.0 for amd64 contains job scheduling software: Buildbot 4.3.0 with a separate package for its workers, Jenkins in two versions, and a job runner for GitLab in version 14.2.0, which is not in the package set for arm64 ([S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64], [S-PORTS-CI]). Buildbot is a Python program, and Jenkins runs on a Java runtime ([S-PORTS-CI]). The package set also contains Rundeck 5.18.0 and Nomad 2.0.0 (record of VT-032).

VT-032 evaluated the five candidates against the criteria, from their ports and their documentation, and tried Nomad in a guest. No candidate is shown to meet all seven criteria. Criterion 3 depends on the configuration of the project and is open for all. Buildbot does not meet criteria 4 and 6, Jenkins does not meet criterion 6, the job runner for GitLab does not meet criterion 7, and Rundeck does not meet criterion 2. For Nomad, criteria 5 and 6 are open: its client did not start on OpenBSD 8.0 in the trial, so no job ran, and on OpenBSD it runs jobs only in a way that has no isolation. The record states the license marker of each port; that of Nomad is `BSL-1.1`. The last criterion allows a scheduler outside the lanes, and criterion 5 keeps what a scheduler has to do small.

The product is selected against the criteria as part of BL-020, together with the hosting of the source repository, and the selection is recorded as a change of this section. The project owner decides the budget for the hosts at gate G0 (RSK-43).

## 3. Pipeline stages and gates

### 3.1 Stages

| Stage | Subject | Lanes | Effect of a failure |
|---|---|---|---|
| S1 Merge gate | A proposed change | OpenBSD native, Linux verification | The change is not merged. |
| S2 Main branch | Every commit of the main branch after a merge, and the complete suites once a day | OpenBSD native, VM graphical | A defect record is opened (KOS-OPS-04, section 5). No further change is merged except corrections of the failure. |
| S3 Scheduled verification | The main branch, once a week | All lanes except the hardware lane | A defect record is opened. |
| S4 Release candidate | The artifacts of a candidate | VM graphical, hardware | The candidate does not proceed (KOS-OPS-04, section 10). |
| S5 Baseline tracking | Changes of the OpenBSD baseline | OpenBSD native, VM graphical | Section 5 |

### 3.2 Merge gate

A change is merged only when every check of the table has passed for its last commit and the reviews of KOS-OPS-04, section 4, are complete.

| Check | Fails when | Lane | Requirement |
|---|---|---|---|
| Format, compiler warnings, lint configuration | A check of KOS-ARC-03, section 6.1, reports a finding. | OpenBSD native | NFR-MNT-005 |
| Shell scripts, Makefiles, ports | A check of KOS-ARC-03, section 6.2, reports a finding. | OpenBSD native | NFR-MNT-005 |
| Tests | A unit, property-based, trace, or integration test fails. | OpenBSD native | KOS-SEC-05 |
| Package build | A port affected by the change does not build with the network blocked, or a check of KOS-OPS-01, section 5.3, fails. | OpenBSD native | NFR-MNT-003, NFR-CMP-004 |
| License of source files | A file has no SPDX identifier, or an identifier that the license manifest does not allow ([KOS-OPS-06](licensing.md), section 2.4). | OpenBSD native | NFR-LIC-001 |
| License of dependencies | The license list that the cargo module prints for the vendored crates contains a license outside the approved list (KOS-OPS-06, section 4.7; KOS-ARC-03, section 7). | OpenBSD native | NFR-LIC-007 |
| Dependency list | The lock file differs from the reviewed list, or the crate list of a port differs from the lock file. | OpenBSD native | NFR-MNT-004 |
| Advisories | `cargo-audit` reports an advisory for the lock file that has no recorded decision ([KOS-SEC-06](../security/supply-chain.md), section 6.5). The check runs on a job host with a copy of the advisory database and outside the package build. | OpenBSD native | NFR-MNT-004 |
| Sign-off | A commit of the change lacks the sign-off of its author (KOS-OPS-06, section 9). | OpenBSD native | KOS-OPS-06 |
| Lane admission | A crate admitted to the Linux verification lane contains conditional compilation on the target operating system or depends on the platform library. | OpenBSD native | ADR-0019 |
| Verification jobs | A bounded verification harness or a Miri run that KOS-SEC-04, section 8, assigns to the merge gate fails. | Linux verification | KOS-SEC-04 |
| Documentation | The consistency checks of the documentation set fail: structure, links, cross-references, and the editorial checks. | OpenBSD native | KOS-REF-03 |
| Traceability | A requirement of priority P1 has no verification item. | OpenBSD native | NFR-MNT-007 |

The book of the documentation set is published by a workflow of the service that hosts the repository, `.github/workflows/docs.yml`. The workflow runs the consistency checks of [KOS-REF-03](../reference/conventions.md), section 12, and publishes only when they pass. It gates no change, and it is not the check "Documentation" of this table, which runs in the OpenBSD native lane. The book is no build of the product: the rules of section 6.2 on signing and publication concern builds and are not changed.

### 3.3 Main branch and scheduled verification

| Stage | Jobs |
|---|---|
| S2, every commit | The checks of the merge gate for the whole workspace. Build of all kulea packages. Assembly of a test image with test keys. Installation of the test image in a guest through both installation paths, and the part of the acceptance suite that KOS-SEC-05 marks for every commit. |
| S2, once a day | The complete automated acceptance suite on the virtual reference machine. The conformance suites of KOS-SEC-05, section 5. The accessibility tree tests. |
| S3, once a week | Fuzzing campaigns with the number of executions recorded. Model checking of every workflow model in both lanes. Coverage measurement. The complete fault-injection suite. The upgrade rehearsal from the preceding series. |

The packages and images of these stages are signed with test keys. Test keys follow the rules for preview keys of KOS-SEC-06, section 3.2: no general release installs them as trust anchors.

### 3.4 Release candidates

The pipeline takes two parts in a release, and no other.

1. Step A4 of the release procedure confirms that every check of the merge gate and of stage S2 passed for the commit that is tagged (KOS-OPS-01, section 9).
2. The automated suites of the release candidate cycle run on the rig and on the reference machines against the artifacts of the candidate, which were built on a release build host and signed in a signing session (KOS-OPS-04, section 10.2).

The release build, the image assembly, the signing sessions, and the publication are not pipeline jobs.

### 3.5 Rules for gates

1. **A result belongs to a commit and an environment.** Every result is recorded with the commit identifier, the revision of the pipeline definition, the baseline release and patch level of the host, and the versions of the tools (section 7).
2. **The gate is defined by the main branch.** A proposed change is evaluated with the pipeline definition of the main branch, so that a change cannot remove the check that would reject it. A change of the pipeline definition takes effect when it is merged.
3. **No gate is bypassed.** When a check cannot run because a lane is not available, the change waits. An exception for one change is decided by the architecture role and recorded with its reason. No exception exists for a commit that is tagged for a release.
4. **A test that fails intermittently is a defect.** It is not repeated until it passes. It is disabled only by a reviewed change that refers to its defect record.
5. **Evidence is not transferred between lanes.** A statement about verification names the lane and uses the claim vocabulary of KOS-SEC-04, section 3 (ADR-0019, section 8).
6. **Nothing reaches users from the pipeline.** No job writes to the kulea package repository, to the download location, or to the project site.

**Guidance:** The merge gate is kept short enough that contributors wait for it instead of working around it. A check whose duration grows is moved to stage S2 or S3 only together with a statement of which defects are then found later.

## 4. Triggers

| Trigger | Jobs started |
|---|---|
| A change is proposed or updated by a member of the project team | Stage S1 |
| A change is proposed by another person | Stage S1, after a member of the team has released it for execution (section 6) |
| A commit reaches the main branch | Stage S2, every commit |
| Daily schedule | Stage S2, once a day. The advisory check for the lock file of every maintained series. |
| Weekly schedule | Stage S3. The snapshot tracking job. |
| A change of a watched directory of OpenBSD | The tracking job for that directory (section 5) |
| A tag is created | None. The release procedure is started by a person. |
| A person starts a job | Hardware lane jobs, the suites of a release candidate, and the repetition of a tracking job |

The watched directories are read at least every six hours. A poll retrieves the signed checksum list or the listing of a directory and nothing else.

## 5. Baseline tracking jobs

### 5.1 Purpose

kulea OS consists largely of software that OpenBSD changes without notice to the project: the next release takes shape in development snapshots, base patches appear for the current release, and updated stable packages replace applications. The tracking jobs turn each of these changes into a test result within a stated time. They are the technical basis of the release alignment objective (KOS-OPS-01, section 3) and of the maintenance procedures ([KOS-OPS-05](maintenance-support.md)).

### 5.2 Jobs

| Job | Watches | Actions on a change | Result | Time limit |
|---|---|---|---|---|
| T1 Development snapshots | The snapshot directory for amd64 | Install the snapshot in a guest. Run the baseline conformance suite, including the toolchain checks. Build the kulea packages with the toolchain of the snapshot. Run their tests. Rehearse the upgrade from the current series and the installation from a test image. | List of changed interfaces and failed constraints, each with an owner ([KOS-ARC-02](../architecture/openbsd-integration.md), section 5, step 1) | At least one complete run each week |
| T2 Base patches | The patch directory of the baseline release of every maintained series ([S-MIR-SYSPATCH-80]) | The erratum test of KOS-OPS-05, section 3, on a guest with the current general release | Erratum test record (criterion RRC-08) | Completed within 3 days of the publication of the erratum (NFR-CMP-002) |
| T3 Updated stable packages | The directory of updated stable packages of the baseline release for amd64 ([S-MIR-STABLE-80]) | Record the changed names and versions with the date. For a package of the monitored set, install the update through the routine update in a guest and run the application checks. For a library that a kulea package links against, determine whether the kulea packages are rebuilt. | Monitoring record (KOS-OPS-05, section 4) | Completed within 3 days of the change |
| T4 New release | The release directories of the mirror | Notify the project team. A person confirms day 0 and starts the adoption (KOS-OPS-01, section 3.6). | Entry in the publication record | The same day |
| T5 Advisories | The advisory database for Rust crates | `cargo-audit` for the lock file of every maintained series (KOS-SEC-06, section 6.5) | Advisory check record | Daily |
| T6 Firmware | The signed list of the firmware directory for the baseline release | Compare the list with the firmware on the current image and with the firmware license review (KOS-OPS-06, section 6). | Entry for the next image assembly | Completed within 7 days |

### 5.3 Rules

1. **Snapshots.** Job T1 runs every week of a release cycle. The requirement of ADR-0002 for weekly runs during the six weeks before an OpenBSD release is therefore met without a forecast of the release date. The file sets of a snapshot are verified against the signed checksum list of the snapshot directory with the key that the list names. On 2026-12-08 that list was signed with the base key of OpenBSD 8.0 and named the sets as the release does ([S-MIR-SNAPSHOTS]), so the job records the build date of each snapshot to identify it. Everything that the job builds is signed with test keys, and nothing of it is published (NG-5).
2. **Results on snapshots are warnings.** They produce defect records and work items. They are not evidence for a release (KOS-PMG-05, section 3).
3. **Missing updates.** Job T3 also records the date of the last change of the directory. The record makes visible when updated packages for the baseline release stop, which is the condition of risk RSK-05 ([KOS-PMG-03](../project/risks.md)).
4. **Failure of a tracking job.** A failed test of job T2 or T3 opens a defect record. Its handling, including the advisory to users, is specified in KOS-OPS-05, sections 3 to 5.
5. **Supervision.** Each job reports its last completed run. A job that has not completed a run within twice its interval raises an alert to the project team, because the time limits of the table depend on the jobs running.
6. **No automatic consequence for users.** A tracking job changes nothing that an installed system receives. Base patches and updated packages reach installed systems from OpenBSD whether or not a job has run.

## 6. Infrastructure security

### 6.1 Threats

The infrastructure is the boundary between the reviewed sources and the published artifacts (TB-7, [KOS-SEC-03](../security/privilege-trust.md), section 3). The threats are a compromised job host or build host that alters an artifact (RSK-31), the disclosure of a signing key (RSK-30), the misuse of a publication credential, and code of a proposed change that runs on a job host before any review.

### 6.2 Rules

1. **No signing key online.** No lane, no scheduler, and no host with a network connection holds a key of a release series (ADR-0019, section 6, rule 7; KOS-SEC-06, section 2.2). The keys in the lanes are test keys.
2. **No publication from the pipeline.** The credentials that allow publication are issued to named persons whom the project owner appoints. They are kept outside the repository, the scheduler, and the job hosts, and are protected by a second authentication factor at the hosting service. Each use is entered in the publication record. They allow the replacement of files at the publication locations and nothing else (KOS-SEC-06, section 8.3).
3. **Separate hosts for separate trust.** Job hosts execute proposed changes, which includes the build scripts and tests of code that nobody has reviewed. Release build hosts build tagged revisions of reviewed code only and run no pipeline job (KOS-OPS-01, section 4.2). The assembly machine exists for one assembly. The signing machine has no network connection (KOS-SEC-06, section 4.3).
4. **Isolated job environments.** A job runs without a credential other than the one that reports its result, without access to another host of the project, and with outgoing network traffic blocked during builds and tests. The environment is restored to its recorded state after each job. For a host that builds, the following applies (record of VT-032).
   - The packet filter rule that the baseline release installs for the build account is not sufficient. It covers the TCP and UDP sockets of that account and nothing else. As the build account, VT-032 sent packets to another host with `ping(8)` and `traceroute(8)` over IPv4 and IPv6, and handed a mail to the local mail service, which tried to deliver it to another host.
   - The host uses a rule set that blocks every packet in both directions and passes only the connections of the fetch account to the location of the distribution files. With such a rule set every attempt failed, and the build passed.
   - The file system of the build directory is mounted `nosuid`. In such a directory `ping`, `ping6`, `traceroute`, and `traceroute6` kept their set-user-ID bit and did not receive its rights.
   - The host runs no service that sends data of a local account to another host. The build account reaches the services of the host over the loopback interface, which the rule set does not filter. This rule was not tested.
   - What a host in operation has to pass in addition (address assignment, name service, time, and the retrieval of dependency packages) is specified with the host. Each connection that is passed is listed in its installation record.
5. **Outgoing connections only.** Job hosts and build hosts accept no connection from outside the project network. Administrative access uses personal accounts of named persons.
6. **Changes from outside the team.** A job for a change of a person outside the project team starts after a member of the team has read the change and released it for execution.
7. **Reviewed pipeline.** The pipeline definition, the scripts, and the configuration of the lanes are files of the repository. Section 3.5, rule 2, applies.
8. **Verified inputs.** Software of the OpenBSD lanes is installed from official packages and file sets with their signatures verified. The local copy of the OpenBSD directories is not trusted for integrity. The tools of the Linux verification lane are installed at pinned versions, and their results are evidence, not artifacts.
9. **Protected main branch and tags.** The main branch changes only through merged changes that passed the gate. Tags are created by named persons. Accounts with write access use a second authentication factor. Rewriting the history of the main branch and of tags is disabled. The project owner reviews the list of persons with write access at every release.
10. **Patched hosts.** The hosts of the OpenBSD lanes install a base patch after its erratum test has passed (KOS-OPS-05, section 3).

These rules reduce the chance of an altered artifact and limit what a compromised job host can reach. They do not detect a release build host that produces a wrong package. That detection needs two builds that agree (KOS-OPS-01, section 11).

### 6.3 Infrastructure needs

The table states what the lanes and the release procedure need, as the basis of the budget decision at gate G0 (RSK-43). Counts are minimums for the first general release, which is built for amd64 only.

| Need | Minimum | Specified in |
|---|---|---|
| Job host of the OpenBSD native lane, amd64 | 1, with job environments for the baseline release and for the development snapshot | Section 2.2 |
| Release build host, amd64 | 1, and a second one when builds are compared | KOS-OPS-01, sections 4.2 and 11 |
| Assembly machine | Created for each assembly | KOS-OPS-01, section 6.2 |
| Host of the Linux verification lane | 1 | Section 2.3 |
| Rig host of the VM graphical lane | 1, with memory for several guests at a time | Section 2.4, VT-032 |
| Local copy of the OpenBSD directories, and reference host | 1 | Section 2.4; KOS-OPS-03, section 3.3 |
| Reference machines and reference access point | 3 machines for Tier 1 | KOS-REQ-03, section 6; KOS-OPS-03 |
| Signing machine, key volumes, and their storage places | 1 machine | KOS-SEC-06, section 4.3 |
| Hosting of the source repository and of the scheduler | 1 service or host | Section 2.6 |
| Hosting of the kulea package repository, the download location with the source archives, and the project site | Static files over HTTPS. The size of the source archives is a result of VT-037. | KOS-OPS-01, section 8.1 |

## 7. Records

1. **Job record.** Every job records the commit identifier, the revision of the pipeline definition, the lane and the host, the baseline release and patch level or the Linux distribution of the host, the versions of the tools, the start and end time, the result of each check, the complete log, and the checksums of the artifacts it produced.
2. **Records of the Linux verification lane.** In addition, each record states the tool version, the bounds or the number of executions, and the assumptions under which the result transfers to the shipped program (ADR-0019, section 8).
3. **Tracking records.** Each run of a tracking job records what changed upstream, when the change was observed, what was tested, and the result. The records of job T2 are the erratum test records, and those of job T3 are the monitoring records of KOS-OPS-05.
4. **Retention.** The records for a tagged commit, for a release candidate, and for jobs T2 and T3 of a release series are release records and are kept with them (KOS-OPS-01, section 10.5). Other job records are kept for at least two years.
5. **Visibility.** The state of the main branch and the last run of every tracking job are visible to all contributors.
6. **Measured durations.** The duration of every stage is recorded. The durations of the adoption activities feed the planning of the next baseline adoption (KOS-OPS-01, section 3.6).

<!-- source-links -->
[S-CARGO-FUZZ]: ../reference/sources.md#s-cargo-fuzz
[S-KANI-DOCS]: ../reference/sources.md#s-kani-docs
[S-MAN-VMD]: ../reference/sources.md#s-man-vmd
[S-MIR-80-PKG-AARCH64]: ../reference/sources.md#s-mir-80-pkg-aarch64
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-SNAPSHOTS]: ../reference/sources.md#s-mir-snapshots
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-MIR-SYSPATCH-80]: ../reference/sources.md#s-mir-syspatch-80
[S-MIRI-README]: ../reference/sources.md#s-miri-readme
[S-OB-FAQ-VMM]: ../reference/sources.md#s-ob-faq-vmm
[S-PORTS-CI]: ../reference/sources.md#s-ports-ci
[S-PORTS-RUST]: ../reference/sources.md#s-ports-rust
[S-PORTS-VERIFICATION]: ../reference/sources.md#s-ports-verification
[S-QEMU-DOCS]: ../reference/sources.md#s-qemu-docs
[S-TLA-TOOLS]: ../reference/sources.md#s-tla-tools
