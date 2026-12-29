# ADR-0019: Build, CI, and verification environments

| Field | Value |
|---|---|
| Decision ID | ADR-0019 |
| Title | Build, CI, and verification environments |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |
| Result of VT-032 | 2026-12-12, on OpenBSD 8.0 (record of VT-032). Section 8, item 1: shown for one test port without dependencies, through the ports framework with separate fetch and build accounts. The bulk build tool built the port only after the mode of `/usr/obj` had been changed for the one run (KOS-OPS-01, section 5.2). The packet filter rule of the release blocks only the TCP and UDP sockets of the build account; a rule set that blocks every packet stopped every way out that was tried (KOS-OPS-02, section 6.2). Item 2: not established. An addition of 2026-12-14 observed a `vmd(8)` guest inside a guest of the rig: it was installed without manual input, operated by a program, cut off from the network, and it built the test port. Build times were not measured, and no physical OpenBSD host was used (record of VT-032, section 6.24). Item 3: shown on a Linux host with KVM acceleration and QEMU 11.1.4, on a display without acceleration. Item 4: shown, with a raw disk image. The host operating system of the rig (section 6, rule 6) is Linux with KVM; no other was examined. |

## 1. Context

The project builds packages and installation media for OpenBSD, tests them, and collects verification evidence for its components. Three kinds of work have different needs. Building deliverables needs the toolchain and libraries of the baseline release. Several verification tools for Rust need a compiler and runtime libraries that do not exist on OpenBSD. Tests of graphical workflows need a machine with a display that an automated test can control. This record decides in which environment each kind of work runs and what a result from each environment is allowed to establish.

The following facts bear on the decision. No tool named here was executed on OpenBSD in preparing this record.

1. The procedure by which OpenBSD builds a release runs on a running OpenBSD system of the same branch and architecture. The ports infrastructure builds packages for the architecture of the machine on which it runs, and it provides a bulk builder, a tool that prepares a changed root for builds, and separate accounts for fetching and building ([S-MAN-RELEASE8], [S-PORTS-INFRA], [S-MAN-PORTS7]).
2. The ports cargo module builds Rust programs from vendored, checksummed crates with network access disabled ([S-PORTS-CARGO-MODULE]).
3. The Rust project publishes no compiler and no standard library for OpenBSD targets. Its platform page states that the targets "are natively compiled and could be cross-compiled". Building the standard library as part of a program build is an unstable Cargo feature that requires a nightly toolchain. No source describes a supported procedure for compiling Rust programs for OpenBSD on another operating system, including the OpenBSD libraries that linking requires ([S-RUST-OPENBSD], [S-RUST-DIST], [S-CARGO-BOOK]).
4. The Kani bounded model checker is offered for Linux on x86_64 and for macOS, and it requires a Rust installation through rustup with a pinned nightly compiler. It builds the code under verification for the platform on which it runs ([S-KANI-DOCS]).
5. Miri is a component of nightly toolchains installed through rustup. It "runs the program as a platform-independent interpreter, so the program has no access to most platform-specific APIs or FFI" ([S-MIRI-README]).
6. Fuzzing with cargo-fuzz requires a nightly compiler and the sanitizer support of LLVM, which its documentation lists for Linux, macOS, and Windows hosts. The base system of OpenBSD builds neither the sanitizer runtimes that this requires nor libFuzzer ([S-CARGO-FUZZ], [S-SRC-COMPILER-RT]).
7. The deductive verification tools for Rust require rustup, a pinned nightly compiler, or both ([S-RUST-PROOF-TOOLS]).
8. Test libraries that run under the stable compiler (property-based testing, exhaustive and randomized concurrency testing) state no platform restriction. A Java runtime, which the TLA+ model checker requires, is packaged for the baseline release. A fuzzer that does not depend on libFuzzer is packaged for amd64. Operation of these tools on OpenBSD was not observed ([S-PROPTEST], [S-LOOM], [S-TLA-TOOLS], [S-PORTS-VERIFICATION]).
9. Guests of `vmd(8)`, the virtual machine daemon of the base system, have no graphical console and are operated through a serial console. The `vmm(4)` driver that it uses is documented for amd64 only ([S-OB-FAQ-VMM], [S-MAN-VMD]).
10. QEMU is packaged for the baseline release ([S-PORTS-QEMU]). Its performance on an OpenBSD host was not examined.
11. The original project drafts list Miri, cargo-fuzz, proptest, TLC, and Kani, and state that "Kani, property-based testing, fuzzing, and other appropriate techniques should be incorporated into CI". They require that code be compiled and tested on the OpenBSD target, that release builds be separate for each architecture and OpenBSD release, and that Linux-built binaries not be used as deliverables. They also state that Rust allows development and testing of some utilities on other operating systems.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| NFR-MNT-003 | Every component builds on the baseline release with its tools and without network access. |
| NFR-MNT-005 | Static checks gate every merge in the continuous integration pipeline. |
| NFR-MNT-008 | Two builds of a package on separately installed build hosts are compared. |
| NFR-SEC-012 | The request parser of the Privileged Helper has a fuzzing campaign and a bounded verification harness. |
| NFR-REL-001 | Each workflow has a model-checking record and a fault-injection test in a virtual machine. |
| NFR-MNT-002 | The baseline conformance suite runs for every baseline release. |
| HW-015 | Automated acceptance tests run on the virtual reference machine. |
| AX-001, AX-002 | Keyboard and accessibility tree tests run against rendered interfaces. |
| NFR-SEC-013 | Signing keys are never present in a build or test environment. |
| DP-10, O-8 | A published claim names the method and the environment that support it ([KOS-SEC-04](../security/formal-methods.md), section 3). |
| RC-1 | The environments are maintained by a small team. |

## 3. Alternatives considered

**A. Four lanes with separate roles.** Deliverables are built and tested natively on the baseline release, without network access. A Linux lane runs the verification tools that do not exist on OpenBSD, on platform-independent code only, and produces no deliverable. Graphical tests run in QEMU guests that run the baseline release. Hardware qualification runs on reference machines.

**B. OpenBSD hosts only.** All building, testing, and verification runs on OpenBSD. Verification uses only the tools that run there.

**C. Build on Linux by cross-compilation.** Deliverables are compiled for OpenBSD on Linux hosts, where continuous integration services and all Rust tools are available, and are tested on OpenBSD.

**D. The pipeline of the original drafts.** One continuous integration pipeline incorporates the listed tools. Development and testing take place on several operating systems, and deliverables are built on OpenBSD. The drafts do not state on which hosts the verification tools run or to which code their results apply.

## 4. Technical and security evaluation

| Criterion | A: four lanes | B: OpenBSD only | C: cross-compilation | D: original drafts |
|---|---|---|---|---|
| Deliverables built with the baseline toolchain | Yes. | Yes. | No. The compiler, the standard library, and the linker inputs come from another system. | Yes. |
| Supported by the toolchain as documented | Yes. Native builds are the documented route of the Rust port and of the ports infrastructure. | Yes. | No supported procedure was found (fact 3). | Yes for the build. |
| Bounded verification, Miri, and libFuzzer-based fuzzing available | Yes, for platform-independent crates, in the Linux lane. | No (facts 4 to 6). NFR-SEC-012 cannot be met as written. | Yes. | Stated as intended. The drafts do not address facts 4 to 6. |
| Results apply to the shipped binary | Tests on OpenBSD: yes. Linux lane results: to the source code only, under stated assumptions. | Yes for everything that runs. | Tests on OpenBSD: yes, for a binary whose build route is unsupported. | Not stated. |
| Graphical tests automated | In QEMU guests. `vmd(8)` guests have no graphical console (fact 9). | Only with QEMU on OpenBSD hosts or on physical machines. | As A. | Not addressed. |
| Environments to maintain | OpenBSD build and test hosts, a Linux host with pinned toolchains, a QEMU rig, reference machines. | OpenBSD hosts, reference machines. | Linux hosts, an OpenBSD system image for linking, OpenBSD test hosts. | As A, without stated boundaries. |
| Build integrity | Build hosts contain only the baseline release and official packages and have no network access during a build. Third-party toolchains of the Linux lane never touch a deliverable. | As A for the build. | The build host carries toolchains from several sources. | Not stated. |

The evaluation leads to the following observations.

1. **Alternative C is not supported by the evidence.** A deliverable built by an undocumented cross-compilation route would differ from every Rust program that OpenBSD packages, would not use the build route that the packaging decision relies on (ADR-0021), and would contradict NFR-MNT-003 and the build rules of the original drafts.
2. **Alternative B gives up verification methods that the requirements name.** Without the Linux lane, no bounded verification of the request parser exists, no interpreter checks the parsers for undefined behavior, and fuzzing depends on a fuzzer whose use with Rust on OpenBSD is unobserved. The assurance level AL4 would have no tool.
3. **Alternative D agrees with A in its build rules and leaves the decisive boundary open.** The tools that the drafts list cannot run in one pipeline on OpenBSD. Without a rule that says to which code a result from another operating system applies, a report could attribute a verification result to code that the tool never analyzed.
4. **Alternative A makes that boundary explicit.** The Linux lane sees only crates that contain no OpenBSD-specific code and no conditional compilation on the operating system ([KOS-ARC-03](../architecture/languages-toolchain.md), rule CR-5). Its results are statements about source code compiled for another platform. They transfer to the shipped program under three assumptions that are written into every assurance record: the source revision is the one that is shipped, the code has no platform-dependent behavior, and the compilers for both platforms are correct. The platform library receives no evidence from this lane and is covered by tests on OpenBSD and by inspection.

The security evaluation concerns two boundaries. The first is the trust boundary between the build infrastructure and the published artifacts (TB-7, [KOS-SEC-03](../security/privilege-trust.md), section 3). Under A, the only environment that produces deliverables is an installation of the baseline release with official packages, without network access during builds, and without signing keys, which stay offline (ADR-0020). The second is the integrity of evidence. A compromised Linux lane could falsify a verification record but could not change a deliverable. The toolchains of that lane are pinned by version and checksum, and its records are reviewed as evidence, not trusted as gates that release software by themselves.

### Review against the design principles

| Principle | Assessment of alternative A |
|---|---|
| DP-1 Build on the upstream system as released | Deliverables are built with the tools of the baseline release, by the route that OpenBSD uses for its own packages. |
| DP-2 Reuse before authoring | The ports infrastructure, QEMU, and existing verification tools are used as provided. The project authors test suites, not build systems. |
| DP-3 Fewer parts | Four lanes are more than alternative B needs. Each exists for a requirement that no other lane can serve. |
| DP-6 Least privilege | Builds run under the separate accounts of the ports infrastructure. No lane holds a signing key. |
| DP-9 Specify before implementing | Unaffected. |
| DP-10 Evidence before claims | Each lane has a fixed list of claims that it supports and of claims that it does not. |
| DP-13 Sustainable pace with upstream | The OpenBSD lanes are reinstalled for each baseline release and run against development snapshots before a release. |

## 5. Maintenance implications

1. Build and test hosts for the baseline release are installed for each release series ([KOS-OPS-01](../operations/build-release.md), section 4.2). During the period in which two series are maintained, hosts for both exist.
2. The Linux lane holds pinned toolchains: the stable Rust release that equals the compiler of the baseline, and the nightly compilers that the verification tools require. The pins are reviewed for each baseline (KOS-ARC-03, section 10) and when a tool is updated.
3. The QEMU rig holds the configuration of the virtual reference machine ([KOS-OPS-03](../operations/hardware-qualification.md), section 3) and the automation that installs and operates a guest. It is the part of the test infrastructure that the project authors itself.
4. Continuous integration for OpenBSD runs on hosts that the project operates. Their operation and security are defined in [KOS-OPS-02](../operations/ci.md), section 6.
5. A core library that builds on two operating systems requires discipline in every change. A pipeline check fails when OpenBSD-specific code enters a platform-independent crate (section 8, item 7).

## 6. Selected approach

**Recommendation:** Deliverables are built natively on the baseline release without network access. Verification tools that are unavailable on OpenBSD run in a Linux lane on platform-independent code only.

This is alternative A. The lanes, their content, and the claims they support are the following. KOS-OPS-02 defines their operation.

| Lane | Environment | Work | A result supports | A result does not support |
|---|---|---|---|---|
| OpenBSD native lane | An installation of the baseline release on amd64 with official packages. A physical machine or a `vmd(8)` guest, since no display is needed. No network access during builds. | Building every crate and every kulea package. Static checks. Unit, property-based, trace, and integration tests. Conformance suites that need no display. Model checking of the workflow models. Advisory check of the lock file. | "Built on the baseline release." "Tested" and "property-tested" for the deliverable as built. "Model-checked for configuration C" for a model. | Any statement about graphical behavior or about physical hardware. |
| Linux verification lane | A Linux system on x86_64 with Rust toolchains installed through rustup at pinned versions. | Bounded verification harnesses. Miri. Coverage-guided fuzzing. Test coverage measurement. Model checking of the workflow models as a second run. | "Verified within bounds B" and "fuzzed for N executions" for the source code of a platform-independent crate at a stated revision, compiled for the host of the lane. | Any statement about the platform library, about code that is specific to OpenBSD, about a shipped binary, or about behavior on OpenBSD. No artifact from this lane is shipped. |
| VM graphical lane | QEMU guests with UEFI firmware that run the baseline release with kulea packages, in the configuration of the virtual reference machine (HW-015). | Installation tests. Acceptance tests of graphical workflows, operated through AT-SPI. Accessibility tree tests. Upgrade rehearsal. Fault injection by ending a guest without shutdown. | "Tested in the virtual reference machine." | Any statement about physical hardware: graphics acceleration, wireless networking, suspend, firmware. |
| Hardware lane | The reference machines ([KOS-REQ-03](../requirements/hardware.md), section 6). | Hardware qualification. Performance indicators. Acceptance tests that need hardware. | "Qualified on model M" and "demonstrated on model M". | Any statement about another model. |

The following rules apply.

1. Every deliverable is built in the OpenBSD native lane, on the baseline release that it targets, from vendored sources, without network access. Nothing built in another lane is shipped.
2. No deliverable is cross-compiled.
3. A result of the Linux verification lane is recorded with the source revision, the tool and its version, the bounds or the number of executions, and the three assumptions of section 4. It counts for a release only when the same revision passes its tests in the OpenBSD native lane.
4. Only crates that satisfy rule CR-5 of KOS-ARC-03 enter the Linux verification lane.
5. Graphical tests do not run in `vmd(8)` guests.
6. The host operating system of a QEMU guest is not part of the tested system. It is selected in VT-032.
7. No lane holds a signing key. Signing takes place offline (ADR-0020).
8. The OpenBSD lanes run against development snapshots of OpenBSD before a release to detect changes early. Nothing built on a snapshot is delivered (NG-5).

## 7. Consequences

**Positive**

- Deliverables are built by the route that the baseline release documents and uses.
- The verification methods that the requirements name are available for the code that most needs them: parsers, validators, and state machines of the core library.
- Every verification claim carries the environment in which it was obtained.

**Negative**

- The platform library, which contains all `unsafe` code of the project, receives no evidence from bounded verification, Miri, or sanitizers.
- Evidence from the Linux lane transfers to the shipped program only under assumptions about the compilers, which the project cannot verify.
- Two operating systems and a virtual machine rig are operated and kept current.
- Continuous integration for OpenBSD requires hosts that the project operates.

**Neutral**

- Contributors can develop and test platform-independent crates on other operating systems. The result that counts is that of the OpenBSD native lane.
- The decision does not select a continuous integration service. KOS-OPS-02, section 2.6, sets the criteria for the selection. The selection is made with BL-020 and is recorded in that section.

## 8. Verification requirements

Validation task VT-032 MUST produce, on the baseline release:

1. A build host installed from the official file sets and packages, on which a test package is built through the ports infrastructure under separate fetch and build accounts with outbound network access blocked.
2. A statement of whether a `vmd(8)` guest is adequate as such a host, with build times.
3. A QEMU guest with UEFI firmware in which the baseline release with an Xfce session is installed by an automated procedure and in which an automated test operates a program through AT-SPI, with the host operating system and the virtualization settings used.
4. The procedure that ends a guest at a chosen step and starts it again, as needed for fault injection ([KOS-SEC-05](../security/verification-testing.md), section 6).

Validation tasks VT-028 and VT-030 MUST establish, respectively, that the workflow model checker runs on the baseline release with a packaged Java runtime, and that property-based tests run on the baseline release with the baseline toolchain. VT-029 MUST establish the Kani configuration of the Linux verification lane.

The following requirements apply after the decision.

5. The release procedure MUST verify that every shipped package was built in the OpenBSD native lane from the tagged source revision.
6. Every record from the Linux verification lane MUST state the source revision, the tool version, the bounds or execution count, and the assumptions under which it transfers.
7. A pipeline check MUST fail when a crate admitted to the Linux verification lane contains conditional compilation on the target operating system or depends on the platform library.
8. A published statement about verification MUST use the vocabulary of KOS-SEC-04, section 3, and MUST name the lane.

A negative result of VT-032 for the QEMU rig moves graphical acceptance tests to the hardware lane until a rig exists, and is a risk for the release alignment objective. A negative result for `vmd(8)` guests as build hosts leads to physical build hosts. Neither changes the rule that deliverables are built natively.

## 9. Supporting references

- [S-MAN-RELEASE8], [S-PORTS-INFRA], [S-MAN-PORTS7], [S-PORTS-CARGO-MODULE], [S-RUST-OPENBSD], [S-RUST-DIST], [S-CARGO-BOOK], [S-KANI-DOCS], [S-MIRI-README], [S-CARGO-FUZZ], [S-SRC-COMPILER-RT], [S-RUST-PROOF-TOOLS], [S-PROPTEST], [S-LOOM], [S-TLA-TOOLS], [S-PORTS-VERIFICATION], [S-OB-FAQ-VMM], [S-MAN-VMD], [S-PORTS-QEMU]
- [KOS-PMG-02](../project/decisions.md), section 5.3 (register entry) and section 5.4 (dependence on ADR-0006)
- [KOS-FND-04](../foundation/principles.md), section 3 (PC-14)
- [KOS-ARC-03](../architecture/languages-toolchain.md), sections 3.4, 6.3, 9.2, and 10; [KOS-SEC-04](../security/formal-methods.md), sections 3, 7, and 8; [KOS-SEC-05](../security/verification-testing.md), section 2; [KOS-OPS-02](../operations/ci.md), section 2
- ADR-0006 (language policy), ADR-0018 (formal methods and assurance levels), ADR-0020 (signing), ADR-0021 (packaging)
- Validation tasks VT-028, VT-029, VT-030, VT-032, VT-011 ([KOS-PMG-04](../project/backlog.md), section 3)
- The original project drafts, appendix on programming languages and formal verification (proposal described as alternative D)

<!-- source-links -->
[S-CARGO-BOOK]: ../reference/sources.md#s-cargo-book
[S-CARGO-FUZZ]: ../reference/sources.md#s-cargo-fuzz
[S-KANI-DOCS]: ../reference/sources.md#s-kani-docs
[S-LOOM]: ../reference/sources.md#s-loom
[S-MAN-PORTS7]: ../reference/sources.md#s-man-ports7
[S-MAN-RELEASE8]: ../reference/sources.md#s-man-release8
[S-MAN-VMD]: ../reference/sources.md#s-man-vmd
[S-MIRI-README]: ../reference/sources.md#s-miri-readme
[S-OB-FAQ-VMM]: ../reference/sources.md#s-ob-faq-vmm
[S-PORTS-CARGO-MODULE]: ../reference/sources.md#s-ports-cargo-module
[S-PORTS-INFRA]: ../reference/sources.md#s-ports-infra
[S-PORTS-QEMU]: ../reference/sources.md#s-ports-qemu
[S-PORTS-VERIFICATION]: ../reference/sources.md#s-ports-verification
[S-PROPTEST]: ../reference/sources.md#s-proptest
[S-RUST-DIST]: ../reference/sources.md#s-rust-dist
[S-RUST-OPENBSD]: ../reference/sources.md#s-rust-openbsd
[S-RUST-PROOF-TOOLS]: ../reference/sources.md#s-rust-proof-tools
[S-SRC-COMPILER-RT]: ../reference/sources.md#s-src-compiler-rt
[S-TLA-TOOLS]: ../reference/sources.md#s-tla-tools
