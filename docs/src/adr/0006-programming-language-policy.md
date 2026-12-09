# ADR-0006: Programming language policy

| Field | Value |
|---|---|
| Decision ID | ADR-0006 |
| Title | Programming language policy |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Verified |
| Decision gate | G1 |

## 1. Context

The project authors a bounded set of components: graphical programs, one privileged daemon, an installation back end, two libraries, packaging, and build tooling ([KOS-ARC-01](../architecture/system.md), section 6). A language policy fixes the implementation language of each kind of component, the toolchain that builds it, and the limits within which other languages are used. The policy determines which verification methods are applicable ([KOS-SEC-04](../security/formal-methods.md)), what a contributor has to know, and what the project maintains for every baseline release.

The following facts bear on the decision.

1. The OpenBSD base system is written mainly in C. It contains a C compiler (clang 22.1.6), the shell `ksh(1)`, which is also `/bin/sh`, make, and Perl. It contains no Rust compiler and no Python interpreter ([S-SRC-TREE], [S-MAN-KSH]).
2. Every OpenBSD target of the Rust compiler is a Tier 3 target, which the Rust project neither builds nor tests, and for which it publishes no compiler, no standard library, and no installer ([S-RUST-PLATFORM], [S-RUST-OPENBSD], [S-RUST-DIST]).
3. OpenBSD provides Rust itself, through the port `lang/rust`, on the stable channel. OpenBSD 8.0 contains Rust 1.98.1 with Clippy and rustfmt as packages for amd64 and aarch64. The three most recent OpenBSD releases contain three different compiler versions ([S-PORTS-RUST], [S-OB-78], [S-OB-79], [S-OB-80], [S-MIR-80-PKG-AMD64]).
4. The ports tree builds Rust programs through a cargo module that vendors every dependency as a checksummed archive, builds without network access, and sets the release profile, including `overflow-checks = false` and `panic = 'unwind'` ([S-PORTS-CARGO-MODULE], [S-MAN-CARGO-MODULE]). More than 120 ports use the module ([S-PORTS-TREE]).
5. The `libc` crate declares the OpenBSD interfaces `pledge(2)` and `unveil(2)` as raw foreign functions. The Rust project and the crate build these declarations for OpenBSD without running tests on OpenBSD ([S-RUST-LIBC]).
6. The Rust verification tools that the original drafts name (a bounded model checker, an interpreter that detects undefined behavior, and a coverage-guided fuzzer) require a nightly compiler installed through rustup or sanitizer runtimes, neither of which exists on OpenBSD ([S-KANI-DOCS], [S-MIRI-README], [S-CARGO-FUZZ], [S-SRC-COMPILER-RT]). ADR-0019 decides where they run.
7. Verification and analysis tools for C are packaged for the baseline release on amd64: a bounded model checker for C, two fuzzers, and static analyzers ([S-PORTS-VERIFICATION], [S-PORTS-LINT-TOOLS]).
8. OpenBSD accepts contributions in the language and style of its source tree, C in the form that `style(9)` defines, under the ISC license. It does not accept code under the Apache License 2.0 (PC-17, [S-MAN-STYLE9], [S-OB-POLICY]).
9. Python 3.14 and the Python bindings for GTK are in the ports tree, and the packaged screen reader depends on both ([S-PORTS-TREE], [S-PORTS-A11Y]).
10. The original project drafts propose Rust as the primary language for original software and for desktop applications; C for "OpenBSD kernel modifications", for "Device drivers and low-level OS integration", and for "OpenBSD base-system contributions"; "POSIX shell, Make, and optionally Python" for build and release automation; and TLA+ for formal specifications. They state that Rust "allows development and testing of some distribution utilities on Linux, macOS, and Windows", and they require that the toolchain come from the ports tree, that code be compiled and tested on OpenBSD, and that Linux-built binaries not be used as deliverables.
11. The development rules of the project prescribe, for Rust code, the 2024 edition, a module layout without `mod.rs` files, and tests in files separate from the implementation.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| NFR-SEC-015 | Components are implemented in the languages that this decision permits, and `unsafe` code is confined and justified. |
| NFR-SEC-012, NFR-SEC-005 | The request parser of the Privileged Helper processes untrusted input at the privilege boundary. |
| NFR-MNT-003 | Every component builds on the baseline release with its packaged tools and without network access. |
| NFR-MNT-004, NFR-LIC-007 | Every compiled-in dependency is recorded, reviewed, and under an approved license. |
| NFR-MNT-005 | Formatter, warnings as errors, and lints gate every merge ([KOS-ARC-03](../architecture/languages-toolchain.md), section 6). |
| NFR-LIC-001 | Project-authored files are under the Apache License 2.0. Contributions carry the license of the receiving project. |
| NFR-CMP-001, NG-1 | The base system is not modified. The project writes no kernel code. |
| LN-003 | Text and names are processed as UTF-8 and as byte strings without failure. |
| DP-3, RC-1 | The number of languages, toolchains, and ecosystems that a small team maintains is kept low. |
| DP-9, DP-10, O-8 | The language has to support specification-based testing and the verification methods of KOS-SEC-04. |
| DP-13, PC-16 | The toolchain changes with every OpenBSD release, twice a year. |

## 3. Alternatives considered

**A. Rust for all project-authored programs, C for upstream contributions only.** All programs and libraries of the component inventory are written in Rust on the stable channel of the baseline release. C is written only for contributions to upstream projects. Shell and make are used where OpenBSD interfaces require them and for thin build glue, within stated limits. The project authors no Python.

**B. The policy of the original drafts.** Rust is the primary language. C is used for kernel modifications, device drivers, low-level integration, and base-system contributions. Build and release automation uses shell, make, and optionally Python.

**C. C for all components.** All components are written in C with the compiler of the base system, in the style of the base system.

**D. Rust for privileged components, Python for graphical programs and tooling.** The Privileged Helper, the installation back end, and the libraries are written in Rust. The graphical programs and the build tooling are written in Python with the packaged GTK bindings.

Other compiled memory-safe languages are packaged for the baseline release, for example Go, at version 1.27.1 in the ports tree of the release, for five architectures ([S-PORTS-TREE], [S-PORTS-ARCH-DEFINES]). They were not evaluated as primary language. The development rules of the project and the original drafts name Rust, and the evaluation below found restrictions on the use of Rust on OpenBSD but no obstacle to it. A different primary language would be a new decision with its own evaluation of bindings, toolkits, and verification tools.

## 4. Technical and security evaluation

| Criterion | A: Rust, C upstream only | B: original drafts | C: C for all | D: Rust and Python |
|---|---|---|---|---|
| Memory safety of project code | Safe Rust excludes memory errors in project code outside `unsafe` blocks. `unsafe` is confined to one library. | As A for Rust code. Kernel and driver code in C is outside this protection. | Depends on manual discipline in all code, including the parser at the privilege boundary. | Both languages are memory-safe for project code outside `unsafe` blocks and native extensions. |
| Consistency with the distribution model | Consistent: no code in the base system (ADR-0001). | Kernel modifications and drivers contradict ADR-0001 and NG-1. | Consistent. | Consistent. |
| Toolchain on the baseline release | Packaged: Rust 1.98.1, Clippy, rustfmt. Tier 3 upstream, maintained by the OpenBSD port. | As A, plus Python where used. | Base system only. No packaged toolchain is needed. | Rust and Python, both packaged. |
| Build without network access | Provided by the cargo module with vendored crates. | As A. Python tooling needs its modules as packages. | Provided by the base system. | Two dependency mechanisms: vendored crates and Python packages. |
| Verification tools | Unit and property-based tests on OpenBSD. Bounded verification, Miri, and coverage-guided fuzzing only on another operating system, for platform-independent code (ADR-0019). | As A. | A bounded model checker for C, fuzzers, and static analyzers are packaged for the baseline release. | Rust part as A. Python code is checked by tests. Type errors appear at run time unless a separate checker is added. |
| Access to OpenBSD interfaces | Through foreign function declarations in one library, with manual soundness reasoning. | As A. | Direct. | Rust part as A. Python part through modules or helper programs. |
| Languages a contributor has to master | Rust. Reading knowledge of C. `ksh` and make for packaging. | Rust, C for kernel work, shell, make, Python. | C, `ksh`, make. | Rust, Python, `ksh`, make. |
| Dependency ecosystems to review | One (crates), plus the packages of the baseline release. | Up to two. | None beyond the packages of the baseline release. | Two. |
| Maintenance per baseline release | Rebuild with the new compiler, resolve new lints, review dependencies. | As A, plus kernel changes to carry forward. | Rebuild. | As A, plus adaptation to the Python version of each release. |

The evaluation leads to the following observations.

1. **Alternative B differs from A in two points, and both conflict with other decisions.** Kernel modifications and drivers are excluded by the distribution model. Python in release automation adds an interpreter and its modules to the path that produces signed artifacts (TB-7). In every other point B and A agree, including the drafts' rule that deliverables are built and tested on OpenBSD. The drafts' statement about development on other operating systems holds only for code that does not use OpenBSD interfaces, which is the reason for the division into a core library and a platform library.
2. **Alternative C has the simplest toolchain and the weakest protection where it matters most.** C needs nothing beyond the base system, is the language of every interface that the components call, and has packaged verification tools. The components that decide this alternative are the request parser of the Privileged Helper and the parsers of the installation back end and of the release descriptor, which process untrusted input with or near root privilege. In C, the absence of memory errors in these parsers would have to be established by verification effort for each release. In safe Rust it follows from the language for all code outside `unsafe` blocks, and the verification effort is available for logic.
3. **Alternative D spends its second language where the risk is lowest.** Graphical programs run without privilege (AR-4), so their language matters less for the privilege boundary. A second language nevertheless doubles the static checks, the dependency review, and the review competence, and it makes the Python interpreter a part of every installed system and of the release path. The validated parsers and state machines of the core library would be reachable from Python only through an additional binding layer.
4. **Alternative A concentrates risk in a small, named place.** Memory safety depends on manual reasoning only in the platform library and in the foreign code that it calls. The restrictions of Rust on OpenBSD are known and bounded: one compiler version per release, stable features only, vendored offline builds, profile settings fixed by the cargo module, and verification tools that run elsewhere (KOS-ARC-03, section 3.4).

The security argument for A has stated limits. Rust does not prevent logic errors, incorrect authorization decisions, or misuse of an operating system interface. It does not cover `unsafe` code, the C libraries that a component links, or the kernel. Its OpenBSD targets are not tested by the Rust project, so a compiler defect specific to OpenBSD would be found by the OpenBSD port or by the project's own tests. The choice of language removes one class of defects from most of the project's code. It is not evidence that a component is secure.

### Review against the design principles

| Principle | Assessment of alternative A |
|---|---|
| DP-1 Build on the upstream system as released | The toolchain is the one that the baseline release packages. The project builds no compiler and patches none. |
| DP-2 Reuse before authoring | The ports cargo module, the packaged linters, and the packaged advisory checker are used as provided. |
| DP-3 Fewer parts | One implementation language and one dependency ecosystem. Shell and make only where an OpenBSD interface requires them. |
| DP-6 Least privilege | Unaffected by the language. The confinement of `unsafe` code to one library supports the review of privileged code. |
| DP-8 Fail safe, stay recoverable | The coding rules require explicit error values and checked arithmetic, because the package build neither checks overflow nor terminates at a panic. |
| DP-9 Specify before implementing | State machines are written as explicit types that follow the workflow specifications. |
| DP-10 Evidence before claims | The limits of the language are stated. Claims about components rest on the verification methods of KOS-SEC-04, not on the language. |
| DP-13 Sustainable pace with upstream | The compiler changes with each baseline. The update procedure is defined (KOS-ARC-03, section 10) and its cost recurs twice a year. |

## 5. Maintenance implications

1. For every baseline release the project rebuilds all packages with the new compiler, resolves the findings of the new Clippy, reviews its dependencies against the new compiler version, and repeats the toolchain checks of the baseline conformance suite (KOS-ARC-03, section 10).
2. The project depends on the continued maintenance of the Rust port by OpenBSD. The dependency is shared with the more than 120 ports that use the cargo module. A baseline release without a usable Rust toolchain would block a kulea OS release on that baseline. This is recorded as a risk ([KOS-PMG-03](../project/risks.md)).
3. Third-party crates are a recurring review obligation ([KOS-SEC-06](../security/supply-chain.md), section 6). The dependency policy keeps their number low.
4. Contributors need Rust, reading knowledge of C for the manual pages and headers of the interfaces they wrap, and `ksh` and make for packaging. C is written rarely, for contributions, and is reviewed against `style(9)` by a person who knows it.
5. The platform library is the part that changes when an OpenBSD interface changes. Its binding conformance tests detect such changes for each baseline.

## 6. Selected approach

**Recommendation:** Rust on the stable channel of the baseline release for project-authored programs. C for contributions to upstream projects. Shell and make for packaging and build glue within stated limits. No Python in shipped or release-critical tooling.

This is alternative A. KOS-ARC-03 elaborates it. Its main rules are the following.

1. Every program and library of the component inventory is written in Rust, edition 2024, with the compiler that the baseline release packages. The minimum supported Rust version is that compiler version.
2. `unsafe` code and calls to OpenBSD interfaces exist only in the platform library (KC-11). Logic that does not depend on the operating system is in the core library (KC-10), which builds on OpenBSD and on Linux.
3. Code does not rely on overflow checks or on termination at a panic, because the package build provides neither.
4. C is written only for contributions to upstream projects, in the style and under the license of the receiving project, and is sent through that project's process.
5. Shell is written for the `ksh(1)` of the base system, for the scripts that OpenBSD interfaces require and for fixed command sequences, with no untrusted input, no secrets, and no program logic. make is used for ports and for developer targets.
6. The project authors no Python code that is installed or that takes part in building, signing, verifying, or publishing a release. Packaged third-party software written in Python is unaffected.
7. TLA+ is the language of the workflow models (ADR-0018).
8. Any further language requires a new ADR.

## 7. Consequences

**Positive**

- One implementation language, one set of static checks, and one dependency ecosystem for all components.
- Memory errors are excluded by the language in all project code outside the platform library.
- Parsers and state machines are written once, in the core library, and are used on both sides of the privilege boundary.
- The build route is the one that the ports tree already uses for Rust programs.

**Negative**

- The compiler is a Tier 3 target upstream. Its quality on OpenBSD depends on the OpenBSD port and is checked by the project for each baseline.
- The most capable verification tools for Rust do not run on OpenBSD and never see the platform library (ADR-0019).
- The package build disables overflow checks and unwinds at a panic. Both are compensated by coding rules and lints, which cost review effort.
- Rust on OpenBSD is not available for i386. This is without effect while ADR-0003 selects amd64 and arm64.
- Contributions to OpenBSD require a second language and a second license, and code cannot be moved between a component and a contribution without the agreement of its authors.

**Neutral**

- The policy makes no statement about the languages of packaged third-party software.
- The GUI toolkit is decided separately (ADR-0007), within this policy.

## 8. Verification requirements

1. The build MUST fail when a crate other than the platform library contains `unsafe` code, and inspection MUST find a soundness comment on every `unsafe` block of the platform library (NFR-SEC-015).
2. Every component MUST build on the baseline release with the packaged toolchain and with outbound network access blocked (NFR-MNT-003).
3. The formatter, the compiler with warnings treated as errors, and the lint configuration of KOS-ARC-03, section 6, MUST pass in the OpenBSD native lane before a change is merged (NFR-MNT-005).
4. Every shell script MUST pass `ksh -n`, the packaged analyzer, and the limit checks of KOS-ARC-03, section 4.2.
5. An inspection for each release MUST confirm that the release contains no Python file authored by the project and that no step of the release procedure invokes a Python program authored by the project.
6. The toolchain constraints TC-1 to TC-11 MUST be part of the baseline conformance suite and MUST be verified again for every baseline release (NFR-MNT-002).
7. Validation task VT-031 MUST record, for a test package built through the ports cargo module on the baseline release: the effective overflow-check and panic settings, the result of each documented route for changing them, the result of a build with outbound network access blocked, the behavior of a process whose panic hook terminates it, and the presence of every lint of the configuration in the packaged Clippy.

The decision is taken at gate G1 with the record of VT-031. A negative result for the offline build changes the packaging method (ADR-0021) and not the language. The result on the profile settings changes no rule: the coding rules assume the settings that the module imposes. A lint that the packaged Clippy lacks turns the corresponding rule into a review criterion.

## 9. Supporting references

- [S-RUST-PLATFORM], [S-RUST-OPENBSD], [S-RUST-DIST], [S-RUST-LIBC], [S-PORTS-RUST], [S-PORTS-CARGO-MODULE], [S-MAN-CARGO-MODULE], [S-PORTS-ARCH-DEFINES], [S-PORTS-TREE], [S-PORTS-VERIFICATION], [S-PORTS-LINT-TOOLS], [S-PORTS-A11Y], [S-SRC-TREE], [S-SRC-COMPILER-RT], [S-MAN-KSH], [S-MAN-STYLE9], [S-OB-POLICY], [S-OB-78], [S-OB-79], [S-OB-80], [S-MIR-80-PKG-AMD64], [S-KANI-DOCS], [S-MIRI-README], [S-CARGO-FUZZ]
- [KOS-PMG-02](../project/decisions.md), section 5.3 (register entry)
- [KOS-ARC-03](../architecture/languages-toolchain.md) (elaboration: toolchain constraints, coding rules, static checks, dependency policy, layout, update procedure)
- [KOS-ARC-01](../architecture/system.md), sections 4 and 6 (architecture rules AR-4, AR-5, AR-9; component inventory)
- [KOS-FND-04](../foundation/principles.md), section 3 (PC-16, PC-17)
- ADR-0001 (distribution model), ADR-0007 (GUI toolkit), ADR-0018 (formal methods and assurance levels), ADR-0019 (build, CI, and verification environments), ADR-0021 (packaging), ADR-0022 (licensing)
- Validation task VT-031 ([KOS-PMG-04](../project/backlog.md), section 3)
- The original project drafts, appendix on programming languages and formal verification (proposal described as alternative B)

<!-- source-links -->
[S-CARGO-FUZZ]: ../reference/sources.md#s-cargo-fuzz
[S-KANI-DOCS]: ../reference/sources.md#s-kani-docs
[S-MAN-CARGO-MODULE]: ../reference/sources.md#s-man-cargo-module
[S-MAN-KSH]: ../reference/sources.md#s-man-ksh
[S-MAN-STYLE9]: ../reference/sources.md#s-man-style9
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIRI-README]: ../reference/sources.md#s-miri-readme
[S-OB-78]: ../reference/sources.md#s-ob-78
[S-OB-79]: ../reference/sources.md#s-ob-79
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-POLICY]: ../reference/sources.md#s-ob-policy
[S-PORTS-A11Y]: ../reference/sources.md#s-ports-a11y
[S-PORTS-ARCH-DEFINES]: ../reference/sources.md#s-ports-arch-defines
[S-PORTS-CARGO-MODULE]: ../reference/sources.md#s-ports-cargo-module
[S-PORTS-LINT-TOOLS]: ../reference/sources.md#s-ports-lint-tools
[S-PORTS-RUST]: ../reference/sources.md#s-ports-rust
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-PORTS-VERIFICATION]: ../reference/sources.md#s-ports-verification
[S-RUST-DIST]: ../reference/sources.md#s-rust-dist
[S-RUST-LIBC]: ../reference/sources.md#s-rust-libc
[S-RUST-OPENBSD]: ../reference/sources.md#s-rust-openbsd
[S-RUST-PLATFORM]: ../reference/sources.md#s-rust-platform
[S-SRC-COMPILER-RT]: ../reference/sources.md#s-src-compiler-rt
[S-SRC-TREE]: ../reference/sources.md#s-src-tree
