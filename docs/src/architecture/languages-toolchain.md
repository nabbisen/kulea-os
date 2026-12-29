# Programming Languages and Toolchain

| Field | Value |
|---|---|
| Document ID | KOS-ARC-03 |
| Version | 1.0.3 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document defines the programming languages in which kulea OS components are written, the toolchain with which they are built, the rules that follow from the way Rust is provided on OpenBSD, the static checks that every change passes, the dependency policy, and the layout of the source repository. It elaborates the recommendations of ADR-0006 (programming language policy), ADR-0007 (GUI toolkit), and ADR-0019 (build, CI, and verification environments), which are Proposed decisions listed in [KOS-PMG-02](../project/decisions.md).

No product code of the project exists. The document specifies the rules under which the code is to be written ([KOS-REF-03](../reference/conventions.md), section 6). Facts about Rust, Cargo, and the OpenBSD ports infrastructure are taken from the cited sources. Two prototypes in Rust were built as packages and run on OpenBSD 8.0 (VT-012 and VT-017). They are no product code, and the text names their records where it rests on them. Where the effect of a toolchain property is not observed yet, the observation is assigned to validation task VT-031 ([KOS-PMG-04](../project/backlog.md)).

## 2. Language policy

The policy assigns each language a use and a boundary. A use that is not listed is not permitted.

| Language | Used for | Boundary |
|---|---|---|
| Rust, edition 2024, stable channel, in the compiler version packaged for the baseline release | Every program and library of the component inventory ([KOS-ARC-01](system.md), section 6): the graphical programs, the installation back end, the Privileged Helper, the Session Agent, the core library, the platform library, the parser of the release descriptor, the media builder, the conformance and test suites, and the verification harnesses. | Language features and library interfaces of the stable channel only. `unsafe` code only in the platform library (KC-11). Coding rules of section 3.5. |
| C | Contributions to upstream projects whose code is written in C (section 5). | No C source file is part of a kulea package. Declarations of C interfaces that a component calls are written in Rust inside the platform library. |
| Shell, in the language accepted by `/bin/sh` of the baseline release | Scripts that an OpenBSD interface requires to be a shell script, and short fixed command sequences in packaging (section 4.2). | No processing of untrusted input, no handling of secrets, no program logic. Limits of section 4.2. |
| make, in the dialect of the base system | The Makefiles of the ports directory (KC-18), which the ports infrastructure requires, and one top-level Makefile whose targets invoke Cargo and the checks of section 6. | No build logic that Cargo expresses. No extension of another make implementation. |
| TLA+ | The workflow models ([KOS-SEC-04](../security/formal-methods.md), section 6). | A specification language. Models are not compiled into any component and are not installed. |
| Python | No use. | The project authors no Python code that is installed on a user's system or that takes part in building, signing, verifying, or publishing a release (section 4.4). |

Declarative formats are not programming languages under this policy: Markdown for documentation, the manifest and lock file formats of Cargo, message catalogs, and the interface description and style files of the GUI toolkit. A format that embeds executable logic is treated as a language and falls under the table.

The following rules apply to every language.

1. Source code, identifiers, and comments are written in English (RC-3).
2. Every source file carries an SPDX license identifier. Files of kulea OS components are licensed under the Apache License 2.0. Files prepared for an upstream project carry the license that the upstream project requires (NFR-LIC-001).
3. A language is added to the table only by an ADR that states the function it serves, the existing languages that were evaluated for that function, and the recurring cost (AR-9, DP-3).

## 3. Rust on OpenBSD

### 3.1 Support status in the Rust project

Every OpenBSD target of the Rust compiler is a Tier 3 target ([S-RUST-OPENBSD], [S-RUST-PLATFORM]). The Rust project describes Tier 3 targets as those "which the Rust codebase has support for, but which the Rust project does not build or test automatically, so they may or may not work", and its target tier policy states: "Rust provides no guarantees about tier 3 targets; they exist in the codebase, but may or may not build." The platform page for OpenBSD adds that the Rust project ships no pre-compiled artifacts for these targets, that the targets are natively compiled, and that all OpenBSD versions are treated as major versions that can be binary incompatible.

The stable release manifest of the Rust project contains no artifact for any OpenBSD target, and the installer of the Rust project (rustup) is not offered for OpenBSD ([S-RUST-DIST]). Compiler builds from the nightly channel and components that are distributed through rustup are therefore not obtainable for OpenBSD from the Rust project.

The correctness of the Rust toolchain on OpenBSD rests on the work of the OpenBSD port maintainers and on the tests that the port runs, not on the test infrastructure of the Rust project. The project treats the toolchain as a dependency whose behavior is checked for every baseline release (section 10).

### 3.2 The toolchain of the baseline release

OpenBSD provides Rust through the port `lang/rust` ([S-PORTS-RUST]).

| Property | Value for OpenBSD 8.0 | Source |
|---|---|---|
| Compiler version | Rust 1.98.1 | [S-OB-80], [S-MIR-80-PKG-AMD64] |
| Channel | Stable. The port configures `channel = "stable"`. | [S-PORTS-RUST] |
| Packages | `rust`, `rust-clippy`, `rust-rustfmt`, `rust-src`, and `rust-gdb`, each in version 1.98.1, for amd64 and aarch64 | [S-MIR-80-PKG-AMD64], [S-MIR-80-PKG-AARCH64] |
| Architectures | The ports infrastructure defines Rust for aarch64, amd64, riscv64, and sparc64. The architectures selected in ADR-0003 are within this list. | [S-PORTS-ARCH-DEFINES] |
| Versions of earlier releases | OpenBSD 7.8 shipped Rust 1.90.0 and OpenBSD 7.9 shipped Rust 1.94.1. The compiler advances by several versions with each baseline release. | [S-OB-78], [S-OB-79] |
| Updates within a release | The directory of updated stable packages for OpenBSD 8.0 contained no Rust package on 2026-12-05. | [S-MIR-STABLE-80] |

The minimum supported Rust version of every kulea OS crate is the compiler version of the baseline release. The `rust-version` field of the workspace manifest states it. Cargo reports an error when a package is compiled with a toolchain older than its `rust-version` ([S-CARGO-BOOK]), so a dependency that requires a newer compiler than the baseline fails the build on the baseline. The 2024 edition was released with Rust 1.85.0 and is available in the baseline compiler ([S-RUST-EDITION]).

### 3.3 The ports cargo module

kulea packages are built with the ports infrastructure of the baseline release from the ports directory (KC-18, [KOS-OPS-01](../operations/build-release.md)). A port of a Rust program uses the cargo module of the ports tree ([S-PORTS-CARGO-MODULE], [S-MAN-CARGO-MODULE]). The module determines how every kulea OS program is compiled.

1. **Dependencies are distribution files.** The port lists every crate with its version in `MODCARGO_CRATES`. Each crate is downloaded from the crates.io registry as one archive, and the SHA-256 checksum of each archive is recorded in the `distinfo` file of the port. The helper target `modcargo-gen-crates` derives the list from the lock file of the program.
2. **The build is offline.** The module unpacks the crates into a vendor directory and writes a Cargo configuration that replaces the registry with that directory and sets `offline = true`. The manual page states: "cargo is configured to use MODCARGO_VENDOR_DIR instead of the standard crates-io network source."
3. **The module sets the build profile.** The Cargo configuration written by the module defines the release profile, including `opt-level = 2`, `debug-assertions = false`, `overflow-checks = false`, `lto = false`, and `panic = 'unwind'`. Cargo documents that a profile in a configuration file overrides the settings of the manifest ([S-CARGO-CONFIG]). A manifest of the project therefore cannot enable overflow checks or select termination on panic for the packaged program.
4. **The module builds, tests, and installs with fixed commands.** It runs `cargo build --release`, `cargo test --release`, and `cargo install` with the manifest path of the port and the options that the port supplies. It does not pass `--locked`.
5. **Native libraries come from the system.** The manual page states that the module "may modify vendored crates in order to prefer system libraries instead of bundled upstream copies". Crates that wrap a C library link against the library of the baseline release.
6. **Licenses are listed from the crates.** The helper target `modcargo-gen-crates-licenses` prints the crate list with the license that each vendored crate declares in its manifest.

### 3.4 Toolchain constraints

The constraints TC-1 to TC-11 are the properties of the toolchain that the design respects. They are part of the baseline conformance suite (NFR-MNT-002) and are verified again for every baseline release (section 10).

| ID | Constraint | Consequence for the design | Source |
|---|---|---|---|
| TC-1 | OpenBSD targets are Tier 3 in the Rust project: not built and not tested by the Rust project. | The toolchain is a dependency that the project checks for every baseline. The assurance argument of a component names the toolchain as an assumption (KOS-SEC-04, section 10). | [S-RUST-PLATFORM], [S-RUST-OPENBSD] |
| TC-2 | The toolchain available on OpenBSD is the stable channel of the port. Nightly builds and rustup components are not available. | Components use stable language features only. Tools that require a nightly compiler or rustup do not run on OpenBSD (ADR-0019). | [S-PORTS-RUST], [S-RUST-DIST] |
| TC-3 | Each baseline release ships one compiler version, and the compiler advances by several versions between baselines. | The minimum supported Rust version equals the baseline compiler. It moves with each baseline and never within a release series. | [S-OB-78], [S-OB-79], [S-OB-80] |
| TC-4 | Package builds are offline and use vendored crates whose checksums are in the port. | Every dependency is a registry crate with a recorded version and checksum. Build scripts that download files cannot work (NFR-MNT-003, NFR-MNT-004). | [S-PORTS-CARGO-MODULE] |
| TC-5 | The crate list of a port is derived from registry entries of the lock file. | Dependencies on Git repositories and on paths outside the workspace are not used. | [S-PORTS-CARGO-MODULE], [S-MAN-CARGO-MODULE] |
| TC-6 | The package build compiles with `overflow-checks = false`, and the manifest cannot change this. | Integer overflow wraps silently in the shipped program. Code does not rely on an overflow panic (CR-1). | [S-PORTS-CARGO-MODULE], [S-CARGO-CONFIG] |
| TC-7 | The package build compiles with `panic = 'unwind'`, and the manifest cannot change this. | A panic unwinds the stack of its thread and does not terminate the process by itself. Code does not rely on termination at a panic (CR-3). | [S-PORTS-CARGO-MODULE], [S-CARGO-CONFIG] |
| TC-8 | Crates that wrap native libraries are directed to the libraries of the system. | A component that uses a native library depends on the official package of that library. No private copy of a native library is compiled into a component. | [S-MAN-CARGO-MODULE] |
| TC-9 | Rust programs on OpenBSD link dynamically against the C library of the release, and OpenBSD versions are binary incompatible with one another in the terms of the Rust platform page. | Every kulea package is rebuilt for every baseline release. A binary of one release series is never installed on another. | [S-RUST-OPENBSD], [S-RUST-LIBC], [S-PORTS-RUST] |
| TC-10 | The `libc` crate declares the OpenBSD interfaces, including `pledge(2)` and `unveil(2)`, as raw foreign functions. Its own checks build the OpenBSD targets and run no tests on them. | The platform library wraps these declarations and is tested on OpenBSD against the baseline release. A binding is trusted after its conformance test has passed (section 9.2). | [S-RUST-LIBC] |
| TC-11 | The base system builds no sanitizer runtime other than the profile runtime and the minimal undefined-behavior runtime, and libFuzzer is not enabled for OpenBSD. | Sanitizer-based testing and libFuzzer-based fuzzing do not run on OpenBSD. They run in the Linux verification lane on platform-independent code (ADR-0019). | [S-SRC-COMPILER-RT] |

Three further properties have consequences only for the build environment. No supported procedure for compiling Rust programs for OpenBSD on another operating system was found: the Rust project publishes no standard library for OpenBSD targets, and building the standard library as part of a program build is an unstable Cargo feature that requires a nightly toolchain ([S-RUST-DIST], [S-CARGO-BOOK]). Deliverables are therefore built on OpenBSD (ADR-0019). The Cargo option that removes build paths from compiled output is unstable ([S-CARGO-BOOK]), which bears on reproducible builds (NFR-MNT-008, VT-011). The checksum file that Cargo keeps in a vendor directory is documented as "not a security mechanism" ([S-CARGO-BOOK]), so the integrity of dependencies rests on the checksums in the port ([KOS-SEC-06](../security/supply-chain.md), section 6).

Cargo ranks environment variables above configuration files, and the cargo module passes compiler flags that a port supplies in `MODCARGO_RUSTFLAGS` ([S-CARGO-CONFIG], [S-MAN-CARGO-MODULE]). Whether a kulea port can enable overflow checks by one of these routes is established by VT-031, together with the effective compiler settings of a package built through the module. The coding rules of section 3.5 hold under either outcome.

### 3.5 Coding rules for Rust

The rules CR-1 to CR-12 apply to all Rust code of the project. The static checks of section 6 enforce those that a tool can check. The others are review criteria ([KOS-OPS-04](../operations/quality-assurance.md)).

| ID | Rule | Reason |
|---|---|---|
| CR-1 | Arithmetic on values that derive from input, sizes, offsets, counts, or time uses the checked, saturating, or explicitly wrapping operations of the standard library. Conversions between integer types use fallible conversions. No code relies on a panic at overflow. | TC-6 |
| CR-2 | Errors are values. A function that can fail returns a result type, and the caller handles it. A panic indicates a defect. Code outside tests contains no `unwrap`, no `expect`, no explicit panic, and no indexing that can fail. | DP-8, NFR-REL-007 |
| CR-3 | No code relies on process termination at a panic. A component remains correct when a panic unwinds: no operation is continued after a panic was caught, and shared state that a panicking thread held is not used again. Each process of the Privileged Helper and of the installation back end installs a panic hook at start that records the event and terminates the process, and the process that supervises it treats the termination as a failed request. | TC-7, NFR-SEC-005 |
| CR-4 | `unsafe` code exists only in the platform library, in modules listed in its unsafe-code inventory. Each `unsafe` block contains one unsafe operation and carries a comment that states the conditions under which it is sound. | NFR-SEC-015 |
| CR-5 | The core library performs no input and no output, contains no call to an operating system interface, and contains no code that is conditional on the target operating system. It receives bytes and values and returns values. Effects are requested through interfaces that the platform library and the programs implement. | AR-5, ADR-0019 |
| CR-6 | A workflow is implemented as a state machine with an explicit state type. Each transition is a function that returns the next state or an error, and it carries the name that the workflow specification gives it (KOS-SEC-04, section 6). | AR-6 |
| CR-7 | A function designated for bounded verification uses integer types of fixed width, bounds every loop explicitly, and takes its maximum input size from a named constant. | KOS-SEC-04, section 7 |
| CR-8 | No data from a request, a file, or the network is passed to a command interpreter. A child process is started with an argument vector and an explicit environment. | NFR-SEC-012 |
| CR-9 | Names that originate outside the program, such as file names and wireless network names, are handled as byte strings until they have been validated. They are converted for display without changing the stored bytes. | LN-003 |
| CR-10 | A secret is held in a type that does not implement formatting for display or debugging and that is overwritten when it is released. A secret is never placed in a command-line argument, an environment variable, or a log message. | NFR-SEC-007 |
| CR-11 | Build scripts of project crates access no network and run only tools that are part of the baseline release. | TC-4, NFR-MNT-003 |
| CR-12 | Every crate declares the edition and the `rust-version` of the workspace. A language or library feature that is newer than the baseline compiler is not used. | TC-3 |

The panic hook of CR-3 uses a documented property of the standard library: "The panic hook is invoked when a thread panics, but before the panic runtime is invoked. As such, the hook will run with both the aborting and unwinding runtimes." ([S-RUST-STD]). VT-012 tested the termination of a helper process at a panic in a package built through the cargo module, and shows it for both process roles of its prototype: the hook records the event and ends the process (record of VT-012, section 6.2).

## 4. C, shell, make, and Python

### 4.1 C

C is the language of the OpenBSD base system and of most software that kulea OS integrates. The project writes C only as a contributor to those projects (section 5). The reasons are the following.

1. The project authors no kernel code, no device driver, and no change to the base system (NG-1, RC-6, AR-10). The functions for which C is required on OpenBSD are outside the scope of the project.
2. The components that the project authors process untrusted input at a privilege boundary (the Privileged Helper), from an unprivileged program and from the disks of the computer (the installation back end), and from the network (the release descriptor). A memory-safe language removes one class of defects from this code. It does not remove logic errors, and it does not extend to the C libraries and the kernel that the components call.
3. C interfaces of the base system are reached through foreign function declarations in the platform library. The declarations and their wrappers are the only place where the memory safety of a component depends on manual reasoning (CR-4).

A component does not include C source files, does not compile C code in a build script, and does not vendor a C library (TC-8).

### 4.2 Shell

`/bin/sh` of the base system is `ksh(1)` ([S-MAN-KSH]). Shell scripts of the project are written for this shell and use no feature of another shell.

Shell is permitted for the following uses.

| Use | Interface that requires it | Source |
|---|---|---|
| Service control script of the Privileged Helper | The service control scripts of OpenBSD are `ksh(1)` scripts that include the routines of `/etc/rc.d/rc.subr`. | [S-MAN-RCSUBR] |
| Site-set script and first-start script of an installation | The installer runs the executable file `/install.site` of a site set at the end of the installation. The startup script of the system, which is a `ksh(1)` script, reads `rc.firsttime` as shell commands once and deletes it. | [S-MAN-INSTALL-SITE], [S-MAN-RC], [S-SRC-RC] |
| Session start scripts of the desktop profile | `xenodm(1)` runs a session script as the user who signed in. | [S-MAN-XENODM] |
| Commands in packing lists | A packing list names commands that the package tools execute during installation and removal. | [S-MAN-PKG-CREATE] |
| Power management hooks | `apmd(8)` runs action hook files at power events. Each is "an executable binary or shell script". | [S-MAN-APMD] |
| Developer convenience scripts | None. These scripts invoke Cargo, make, and the test runners with fixed arguments. | — |

The limits are the following.

1. A script receives no untrusted input. It reads no data from the network, from removable storage, or from a request of a session program.
2. A script handles no secret (NFR-SEC-007).
3. A script contains no program logic beyond a fixed sequence of commands with their error handling. A script that needs to parse data, compute a value, or keep state between runs is replaced by a Rust program.
4. A script enables the shell options that stop it at a failed command and at an unset variable, quotes every expansion, and names the commands that it runs with root privilege by absolute path.
5. A script is at most 100 lines long, excluding comments. A longer script is a sign that limit 3 is exceeded.
6. Every script passes the syntax check and the analyzer of section 6.

### 4.3 make

The ports infrastructure of OpenBSD is written for the make of the base system, and a port is a Makefile ([S-MAN-PORTS7]). The Makefiles of the ports directory (KC-18) follow the conventions of the ports tree and use its modules. One top-level Makefile gives contributors short target names for the checks of section 6 and for the test suites. It contains no build logic: every target invokes Cargo or a test runner.

### 4.4 Python

The project authors no Python code that is installed on a user's system and none that takes part in building, signing, verifying, or publishing a release. The reasons are the following.

1. Python is not part of the OpenBSD base system. A build or release step written in Python adds an interpreter and its library ecosystem to the build environment, which is specified to consist of the base system and the official packages that a build needs (NFR-MNT-003, DP-3).
2. Release tooling is part of the trust boundary between the build infrastructure and the published artifacts (TB-7, [KOS-SEC-03](../security/privilege-trust.md), section 3). Tooling in the language of the components is covered by the same static checks, the same dependency review, and the same review competence.
3. The task for which the original project drafts allowed Python, build and release automation, is covered by make, shell within the limits of section 4.2, and Rust programs such as the media builder (KC-17).

The rule does not concern third-party software. Packages of the baseline release that are written in Python, among them the screen reader of the accessibility stack ([S-PORTS-A11Y]), are installed as OpenBSD provides them.

Tools that a contributor uses on a development host and that neither produce release content nor decide a release gate are outside the rule. A tool that becomes a release gate moves under the rule from that point.

### 4.5 Exceptions

An exception to this policy is an ADR (section 2, rule 3). No exception exists.

## 5. Upstream contributions

kulea OS installs the software of OpenBSD and of the packaged projects as released and carries no private patches (AR-1, AR-10, DP-1). When the project finds a defect or needs a change in that software, the change is offered to the project that owns the code. [KOS-ARC-02](openbsd-integration.md), section 9, describes the relations with upstream projects. This section defines the form of a contribution.

1. **Language and style.** A contribution is written in the language and style of the receiving project. A contribution to the OpenBSD source tree is written in C in the kernel normal form that `style(9)` defines ([S-MAN-STYLE9]). `style(9)` prescribes no automatic formatter. Conformance is checked by the author and by a second reviewer before submission.
2. **License.** A contribution carries the license that the receiving project requires. New code for OpenBSD is licensed under the ISC license in the form of the license template of the source tree ([S-SRC-LICENSE-TEMPLATE], [S-OB-POLICY]). Code under the Apache License 2.0 is not accepted into OpenBSD (PC-17). A contribution to OpenBSD is therefore written as separate work under the ISC license. Code of a kulea OS component is reused in it only where every author of that code has agreed to the ISC license (NFR-LIC-001, [KOS-OPS-06](../operations/licensing.md), section 3).
3. **Process.** A contribution is sent through the process of the receiving project. For the OpenBSD source tree this is a diff against the development branch, generated in the format that OpenBSD documents and sent inline to the technical mailing list ([S-OB-FAQ-FLAVORS], [S-OB-MAIL]). Changes to ports are sent to the port maintainer or to the ports mailing list ([S-OB-FAQ-PORTS]). Defects are reported with `sendbug(1)` or to the bugs mailing list after the errata and newer releases have been checked ([S-OB-REPORT]). Suspected vulnerabilities are reported privately as described in [KOS-OPS-05](../operations/maintenance-support.md).
4. **Checks before submission.** `style(9)` asks that code be run through a code checker, such as the compiler with additional warning options, and produce minimal warnings. A C contribution is compiled with the compiler of the base system with those options, and each remaining warning is explained in the submission. Where the base system has a regression test for the changed code, the test is run and extended ([S-MAN-REGRESS]). A contribution is tested on a development snapshot of OpenBSD, because that is the branch against which it is reviewed.
5. **No dependence on acceptance.** A kulea OS release does not depend on a contribution that the receiving project has not released. Until the baseline release contains the change, the affected function is absent or is documented as a limitation. The project does not ship the change itself (NG-1, NG-4).
6. **Scope.** Contributions are corrections and small improvements that the use of the product reveals, and reports from hardware qualification ([KOS-OPS-03](../operations/hardware-qualification.md)). The project does not undertake kernel or driver development (RC-6).
7. **Record.** Each contribution is recorded with its subject, the date of submission, the place of submission, and its state. The record is public and is part of the upstream relations described in KOS-ARC-02, section 9.

**Guidance:** A report that states the release, the hardware, the exact steps, and the observed and expected behavior, and that confirms that the problem occurs on unmodified OpenBSD, is more useful to the receiving project than a patch without that context. Problems that occur only with kulea OS components installed are problems of kulea OS and are not reported upstream.

## 6. Static checks and lint configuration

NFR-MNT-005 requires that source code pass the formatter, the compiler with warnings treated as errors, and the lint configuration of this section before it is merged. The checks use the tools of the baseline release, so the result does not depend on a tool version that differs from the compiler that builds the packages.

### 6.1 Rust

| Check | Mechanism | Fails when |
|---|---|---|
| Format | `cargo fmt --all -- --check` with the rustfmt package of the baseline release. The file `rustfmt.toml` of the workspace sets `style_edition = "2024"` and no other option. | The formatter would change any file ([S-RUSTFMT]). |
| Compiler warnings as errors | The pipeline sets the Cargo configuration value `build.warnings` to `deny` through the environment variable `CARGO_BUILD_WARNINGS` for every build, test, and lint invocation. | Any lint warning is emitted for a crate of the workspace ([S-CARGO-CONFIG]). |
| Lints | `cargo clippy` for all targets of all crates of the workspace, with the lint tables below. | Any lint of the configuration reports. |
| Unsafe code | The lint `unsafe_code` at level `forbid` in every crate except the platform library. A lint at this level produces an error and cannot be lowered by an attribute in the source code. | A crate other than the platform library contains `unsafe` code or another construct that the lint covers ([S-RUST-LINTS]). |
| Supported compiler version | `rust-version` in the workspace manifest equals the compiler version of the baseline release, and the lint check runs with that compiler. | A crate or a dependency requires a newer compiler ([S-CARGO-BOOK]). |

The setting `build.warnings` is respected by Cargo from version 1.97 and affects the packages of the workspace, not their dependencies ([S-CARGO-CONFIG]). The baseline toolchain is newer. The setting is applied by the pipeline and is not written into the source files or into the ports. A package build therefore does not fail because of a warning that a later compiler introduces, and the adoption of a new baseline shows such warnings as failures of the check, where they are resolved (section 10).

Lint levels are set in the workspace manifest in the table `[workspace.lints]`, and every crate except the platform library inherits them with `[lints] workspace = true` ([S-CARGO-BOOK]). Cargo applies these levels to the crates of the workspace and not to dependencies.

| Lint | Tool | Level | Purpose |
|---|---|---|---|
| `unsafe_code` | rustc | forbid | CR-4, NFR-SEC-015 |
| `arithmetic_side_effects` | Clippy | deny | CR-1: reports arithmetic that can overflow or panic |
| `cast_possible_truncation`, `cast_sign_loss`, `cast_possible_wrap` | Clippy | deny | CR-1: reports lossy conversions written with `as` |
| `unwrap_used`, `expect_used`, `panic`, `todo`, `unimplemented` | Clippy | deny | CR-2 |
| `indexing_slicing` | Clippy | deny | CR-2 |
| `dbg_macro`, `print_stdout`, `print_stderr` | Clippy | deny | Output goes through the logging and user interface layers (NFR-REL-008) |
| `exit` | Clippy | deny | A program ends through its main function, so that cleanup runs |
| `mem_forget` | Clippy | deny | CR-10: a forgotten value is not overwritten |
| Clippy groups `correctness`, `suspicious`, `style`, `complexity`, `perf` | Clippy | default levels, turned into errors by `build.warnings` | General defects |

Clippy places the named lints in its groups `restriction` and `pedantic`, which are allowed by default, and states that the `restriction` group "should, *emphatically*, not be enabled as a whole" ([S-RUST-LINTS]). The configuration follows this: it enables individual lints, each for a stated rule, and enables no allowed-by-default group as a whole. Test code is exempt from five of these lints. The Clippy configuration file of the workspace sets the options that allow `unwrap_used`, `expect_used`, `panic`, and `indexing_slicing` in test code, and test modules allow `arithmetic_side_effects` by an attribute.

The platform library does not inherit the workspace table. Its own table equals the workspace table with three differences, and a pipeline check compares the two tables.

| Lint | Tool | Level in the platform library | Purpose |
|---|---|---|---|
| `unsafe_code` | rustc | allow in the modules of the unsafe-code inventory, deny elsewhere in the crate | NFR-SEC-015 |
| `unsafe_op_in_unsafe_fn` | rustc | deny | Every unsafe operation is inside an explicit `unsafe` block |
| `undocumented_unsafe_blocks`, `multiple_unsafe_ops_per_block` | Clippy | deny | CR-4: each block has a soundness comment and one unsafe operation |

The lint names and groups were verified against the lint list of the stable channel on 2026-12-08, which describes a later Clippy than that of the baseline release. The presence and behavior of each lint in the Clippy package of the baseline release is part of VT-031. A lint that the baseline Clippy does not provide is removed from the table, and the rule it supported becomes a review criterion.

A lint is suppressed in source code only for a single item, with an attribute that carries a reason, and only for lints at level deny. The review of a change examines every new suppression.

### 6.2 Shell, make, and C

| Subject | Check | Tool |
|---|---|---|
| Shell scripts | Syntax check with `ksh -n`. The option makes the shell read the script without executing commands ([S-MAN-KSH]). | Base system |
| Shell scripts | Analysis with the packaged shell script analyzer, with every finding resolved or suppressed with a reason. | Official package ([S-PORTS-LINT-TOOLS]) |
| Shell scripts | Limits of section 4.2: length, absence of network and interpreter commands, absolute paths. | Pipeline check |
| Port Makefiles | `portcheck(1)`, which validates the structure of a port, and a package build in the build environment. | Ports infrastructure ([S-MAN-PORTCHECK], [S-MAN-PORTS7]) |
| C contributions | Compilation with the warning options named in `style(9)`. Formatting by inspection. | Base system compiler |

### 6.3 Where the checks run

| Stage | Checks | Environment |
|---|---|---|
| Before a contributor publishes a change | Format check, Clippy for the changed crates, tests of the changed crates. | The contributor's host. For crates that build only on OpenBSD, an OpenBSD host. |
| Merge gate | All checks of sections 6.1 and 6.2 for the whole workspace, with the tools of the baseline release. | OpenBSD native lane ([KOS-OPS-02](../operations/ci.md), section 2). This result is authoritative. |
| Baseline adoption | All checks with the tools of the new baseline release. | OpenBSD native lane on the new baseline (section 10). |

The checks of this section are static: they examine source text and types. What they establish and what they do not is stated in KOS-SEC-04, section 7. Tests, model checking, and bounded verification are defined in KOS-SEC-04 and [KOS-SEC-05](../security/verification-testing.md).

## 7. Dependency policy

Every third-party crate that is compiled into a component is a liability that the project accepts for the life of the component: it is reviewed, tracked for advisories, rebuilt for every baseline, and included in the license inventory. The policy keeps the set small (DP-3) and fully recorded (NFR-MNT-004).

1. **Registry crates only.** A dependency is a crate published in the crates.io registry, named with an exact version in the lock file. Dependencies on Git repositories and on paths outside the workspace are not used (TC-5).
2. **The lock file is committed.** Development and pipeline builds run with `--locked`, which makes Cargo fail when the lock file does not match the manifests ([S-CARGO-BOOK]). The crate list of each port is generated from the lock file, and a pipeline check fails when the two differ. This check stands in for `--locked` in the package build, which the cargo module runs without that option (section 3.3).
3. **Checksums are recorded in the port.** The SHA-256 checksum of every crate archive is in the `distinfo` file of the port and is verified by the ports infrastructure before the build (TC-4). The archives are kept with the sources of the release, so that a release can be rebuilt without the registry.
4. **Admission is by review.** A crate enters the lock file through the dependency review of KOS-SEC-06, section 6. This document adds the conditions that the toolchain imposes: the crate builds with the baseline compiler (`rust-version` not above the baseline), its build script satisfies CR-11, a crate that wraps a native library uses the library of the baseline release (TC-8), and its license is on the approved list of KOS-OPS-06, section 4 (NFR-LIC-007).
5. **Reuse is weighed against cost.** A crate is added when authoring and verifying the function in the project would cost more than reviewing the crate and following its releases. A crate that is needed for a few lines of logic is not added. The standard library is preferred over a crate that duplicates it.
6. **Native libraries come from official packages.** A component links dynamically against the libraries of the base system and of official packages, and its port declares them as library dependencies. A security fix for such a library reaches the installed system as a base patch or as an updated stable package of OpenBSD. The monitoring of updated stable packages ([KOS-OPS-05](../operations/maintenance-support.md), section 4) includes every library that a kulea package links against, and determines for each update whether the kulea packages are rebuilt.
7. **Advisories are checked for every build and on a schedule.** The lock file is checked against the RustSec advisory database with `cargo-audit`, which is an official package of the baseline release ([S-PORTS-VERIFICATION], [S-RUST-SUPPLY-TOOLS]). The check runs in a pipeline stage that has a copy of the database. It is not part of the offline package build. The tool is always given the committed lock file: its documentation warns that it generates a lock file when none is present.
8. **Licenses are listed from the vendored crates.** The helper target of the cargo module prints the declared license of every vendored crate ([S-MAN-CARGO-MODULE]). The pipeline compares this list with the approved license list and with the reviewed dependency list. The declared license is the statement of the crate's author. The dependency review reads the license files of the crate itself.
9. **Updates are deliberate.** A dependency is updated by a change that names the reason: an advisory, a defect, a requirement of the new baseline compiler, or a scheduled review. No job updates the lock file automatically.

**Guidance:** Additional review aids that are not packaged for OpenBSD, such as tools that check audits or license policies across the dependency graph ([S-RUST-SUPPLY-TOOLS]), can be run in the Linux verification lane. They are not required by this policy, and no release gate depends on them.

## 8. GUI toolkit

Every graphical component of the inventory uses one toolkit (KOS-ARC-01, section 8). ADR-0007 recommends GTK 4 through the gtk4-rs bindings and names validation task VT-017 as the deciding evidence. The following consequences for this document hold under that recommendation.

1. GTK 4 is a C library that is installed from the official package of the baseline release and linked dynamically (section 7, rule 6). The bindings are registry crates under the MIT license ([S-PORTS-GTK-RS-APPS]). The versions of the binding crates published on the access date declare a minimum compiler version of 1.92, which is below the baseline compiler ([S-CRATES-INDEX]).
2. The binding crates contain `unsafe` code that wraps the C interfaces of GTK. This code is third-party code under dependency review. The rule that `unsafe` code of the project exists only in the platform library (CR-4) is unaffected: graphical programs of the project contain no `unsafe` code and use the safe interface of the bindings.
3. Interface text is held in message catalogs (LN-002, ADR-0025). The packaged programs that use these bindings obtain translated text through the gettext library by way of a binding crate ([S-PORTS-GTK-RS-APPS]). The components use the same mechanism.
4. The logic of a graphical program is separated from its presentation: state and decisions are in the core library or in a module without toolkit types, so that they are tested without a display ([KOS-SEC-05](../security/verification-testing.md), section 3).
5. Programs built on the toolkit restrict their filesystem view with `unveil(2)` (NFR-SEC-006). Whether a graphical component also runs under `pledge(2)` is decided at gate G1 ([KOS-ARC-04](desktop.md), section 10). VT-017 recorded the sets of both calls for one prototype with GTK 4.22.5 (record of VT-017, sections 4.9 to 4.16). They are the sets of that program and not a rule for every component:
   1. The paths are those of the display and its authority file, of the accessibility bus, of the fonts and their configuration and cache, of the themes, of the libraries of the X11 tree, of the input method modules and sockets, and the data directory of the program.
   2. `pledge(2)` is called twice: before the toolkit starts, with `stdio rpath wpath cpath unix prot_exec flock proc`, and once the window is shown, with `stdio rpath wpath cpath`.
   3. The program sets the Cairo renderer. The renderer that the toolkit selects on a display without acceleration makes a call that no promise allows, and shows nothing on that display.
   4. A restart of the IBus daemon ends a program with the second set; a restart of fcitx5 does not.
   5. A password field of the toolkit ends a program under `pledge(2)`, because the toolkit locks the memory of the field with `mlock(2)`, which no promise allows. The program lives with the promise `error`, or with an entry whose text is hidden; in both cases the memory is not locked ([KOS-ARC-04](desktop.md), section 10).

The toolkit decision does not change the language policy. The alternatives and their evaluation are in ADR-0007.

## 9. Repository and crate layout

### 9.1 Repository

The documentation, the workflow models, the source code, the ports directory, and the test suites are kept in one repository, so that a specification and its implementation change in one reviewed change (NFR-MNT-006). The Rust code is one Cargo workspace with one lock file.

```text
Cargo.toml          workspace manifest: members, edition, rust-version, lint tables
Cargo.lock          committed lock file
rustfmt.toml        style_edition = "2024"
Makefile            developer targets (section 4.3)
crates/
  core/             KC-10  core library
  platform/         KC-11  platform library
  <program>/        one crate per program of the component inventory
docs/               this documentation set
models/             KC-20  TLA+ models, one directory per workflow
verification/       KC-20  bounded verification harnesses and fuzz targets
suites/             KC-19  conformance suites and virtual machine tests
ports/              KC-18  ports directory, one port per kulea package
config/             KC-12  sources of the default configuration
```

Directory and crate names are assigned when the repository is created (backlog item BL-020). The structure and the rules of this section are the specified part.

### 9.2 Core library and platform library

The division between the two libraries carries the verification strategy (AR-5, ADR-0018, ADR-0019).

| Property | Core library (KC-10) | Platform library (KC-11) |
|---|---|---|
| Content | Data models, parsers, validators, the request grammar of the Privileged Helper, the release descriptor format, layout arithmetic, and the workflow state machines. | Wrappers for OpenBSD interfaces: `pledge(2)`, `unveil(2)`, BSD Authentication, the routing socket, device controls, peer credentials of local sockets, and the invocation of base system commands. |
| Operating system dependence | None. The crate builds and its tests pass on OpenBSD and on Linux. It contains no conditional compilation on the target operating system (CR-5). | Builds on OpenBSD only. |
| `unsafe` code | Forbidden by the lint level. | Permitted in the modules of the unsafe-code inventory, under CR-4. |
| Input and output | None (CR-5). | All calls to the operating system that the components make. |
| Size | As large as the logic requires. | Thin: a wrapper converts types, calls the interface, and converts the result. It contains no decision that belongs to a workflow. |
| Verification | Unit tests, property-based tests, and trace tests on OpenBSD. Bounded verification of designated functions, fuzzing, and interpretation under Miri in the Linux verification lane (KOS-SEC-04, section 8). | Unit and integration tests on OpenBSD. Inspection of every `unsafe` block. Binding conformance tests. No tool of the Linux verification lane covers this crate. |
| Assurance target | AL2, with AL4 for designated functions. | AL2, with inspection of every `unsafe` block. |

The unsafe-code inventory of the platform library is a file in the crate that lists each module that contains `unsafe` code, the interface it wraps, and the reviewer and date of the last inspection (NFR-SEC-015). A change that adds a module to the inventory requires the review that KOS-OPS-04 defines for security-relevant changes.

A binding conformance test exists for every foreign declaration that the platform library writes itself. It compares the declaration with the header of the baseline release: sizes, alignments, field offsets, constants, and function signatures. The tests are part of the baseline conformance suite (NFR-MNT-002) and are built with the platform library (backlog item BL-023). Declarations taken from the `libc` crate are covered by tests that call the wrapped interface on the baseline release (TC-10).

Programs depend on both libraries. A program crate contains the composition of its parts, its user interface, and its entry point. It contains no parser of untrusted input and no workflow logic: those belong to the core library, where the verification methods reach them.

### 9.3 Modules and tests

1. A crate uses the module layout without `mod.rs` files: a module `name` is the file `name.rs`, and its submodules are in the directory `name/`.
2. Tests are separate from the code they test. The unit tests of the module `src/name.rs` are in `src/name/tests.rs`, which the module includes only in test builds. When that file grows too large, it is divided into submodules under `src/name/tests/`. A test module is not written inside an implementation file.
3. Integration tests in the `tests` directory of a crate follow the same division into files.
4. Tests are derived from the specification of the unit: its requirement, its workflow specification, or its interface description. A test that restates the implementation is not counted toward the adequacy criteria of KOS-SEC-05, section 7.
5. Bounded verification harnesses and fuzz targets are not part of the code that is built into packages. They are kept in the `verification` directory and are built only in the Linux verification lane. The mechanism that gives a harness access to the function under verification is fixed with the pilot of VT-029.
6. A crate that contains a workflow state machine includes a trace test that executes the transition sequences generated from the workflow model (KOS-SEC-04, section 8).

## 10. Toolchain update procedure

The toolchain changes with every baseline release (TC-3) and not within a release series. The procedure below is part of the baseline adoption procedure of KOS-ARC-02, section 5, and starts on development snapshots of OpenBSD before the release is published ([KOS-OPS-01](../operations/build-release.md), section 3).

| Step | Action | Result recorded |
|---|---|---|
| 1 | Read the versions of the compiler, Clippy, rustfmt, and Cargo from the package index of the new baseline, and the revisions of the cargo module and the Rust module from its ports tree. | Toolchain record of the baseline |
| 2 | Compare the cargo module and the Rust module with the revisions recorded for the previous baseline. Review every change of a profile setting, an environment variable, or a build command against TC-4 to TC-8. | Review note, and changes to this document where a constraint changes |
| 3 | Run the toolchain checks of the baseline conformance suite: the effective profile settings of a test package, an offline build from vendored crates, the termination of a test process at a panic, and the binding conformance tests. | Conformance suite result (NFR-MNT-002) |
| 4 | Set `rust-version` of the workspace to the new compiler version. | Manifest change |
| 5 | Run the static checks of section 6 with the new tools. Resolve every new finding in the code, or suppress it for one item with a reason. Verify that every lint of the configuration exists in the new Clippy. | Pipeline record |
| 6 | Review the dependencies: update those that the new compiler or a new library version of the baseline requires, pass each changed crate through the dependency review, and regenerate the crate lists and checksums of the ports. | Reviewed dependency list (NFR-MNT-004) |
| 7 | Set the toolchains of the Linux verification lane: the stable toolchain to the Rust release of the baseline, and the pinned toolchains of the verification tools to versions that accept the code. | Lane configuration (KOS-OPS-02) |
| 8 | Rebuild every kulea package on the new baseline (TC-9) and run the complete test suites. | Build and test records |
| 9 | Produce again the verification evidence that KOS-SEC-04, section 9, requires for a release: model checking records, harness results, and campaign records. | Assurance evidence of the release |

A failure in steps 2, 3, or 8 that the project cannot resolve by a change of its own code is reported to the owning project (section 5) and is recorded as a risk for the release alignment objective ([KOS-PMG-03](../project/risks.md)).

The edition is not changed by this procedure. A change of edition is a change of the language policy and requires an ADR.

The first execution of steps 1 to 3 for OpenBSD 8.0 is validation task VT-031. Its written record ([KOS-PMG-04](../project/backlog.md), section 2) replaces the statements of section 3 that rest on reading the ports infrastructure with statements that rest on observation. For each release, the results of this procedure are part of the release readiness record ([KOS-PMG-05](../project/release-readiness.md)).

<!-- source-links -->
[S-CARGO-BOOK]: ../reference/sources.md#s-cargo-book
[S-CARGO-CONFIG]: ../reference/sources.md#s-cargo-config
[S-CRATES-INDEX]: ../reference/sources.md#s-crates-index
[S-MAN-APMD]: ../reference/sources.md#s-man-apmd
[S-MAN-CARGO-MODULE]: ../reference/sources.md#s-man-cargo-module
[S-MAN-INSTALL-SITE]: ../reference/sources.md#s-man-install-site
[S-MAN-KSH]: ../reference/sources.md#s-man-ksh
[S-MAN-PKG-CREATE]: ../reference/sources.md#s-man-pkg-create
[S-MAN-PORTCHECK]: ../reference/sources.md#s-man-portcheck
[S-MAN-PORTS7]: ../reference/sources.md#s-man-ports7
[S-MAN-RC]: ../reference/sources.md#s-man-rc
[S-MAN-RCSUBR]: ../reference/sources.md#s-man-rcsubr
[S-MAN-REGRESS]: ../reference/sources.md#s-man-regress
[S-MAN-STYLE9]: ../reference/sources.md#s-man-style9
[S-MAN-XENODM]: ../reference/sources.md#s-man-xenodm
[S-MIR-80-PKG-AARCH64]: ../reference/sources.md#s-mir-80-pkg-aarch64
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-MIR-STABLE-80]: ../reference/sources.md#s-mir-stable-80
[S-OB-78]: ../reference/sources.md#s-ob-78
[S-OB-79]: ../reference/sources.md#s-ob-79
[S-OB-80]: ../reference/sources.md#s-ob-80
[S-OB-FAQ-FLAVORS]: ../reference/sources.md#s-ob-faq-flavors
[S-OB-FAQ-PORTS]: ../reference/sources.md#s-ob-faq-ports
[S-OB-MAIL]: ../reference/sources.md#s-ob-mail
[S-OB-POLICY]: ../reference/sources.md#s-ob-policy
[S-OB-REPORT]: ../reference/sources.md#s-ob-report
[S-PORTS-A11Y]: ../reference/sources.md#s-ports-a11y
[S-PORTS-ARCH-DEFINES]: ../reference/sources.md#s-ports-arch-defines
[S-PORTS-CARGO-MODULE]: ../reference/sources.md#s-ports-cargo-module
[S-PORTS-GTK-RS-APPS]: ../reference/sources.md#s-ports-gtk-rs-apps
[S-PORTS-LINT-TOOLS]: ../reference/sources.md#s-ports-lint-tools
[S-PORTS-RUST]: ../reference/sources.md#s-ports-rust
[S-PORTS-VERIFICATION]: ../reference/sources.md#s-ports-verification
[S-RUST-DIST]: ../reference/sources.md#s-rust-dist
[S-RUST-EDITION]: ../reference/sources.md#s-rust-edition
[S-RUST-LIBC]: ../reference/sources.md#s-rust-libc
[S-RUST-LINTS]: ../reference/sources.md#s-rust-lints
[S-RUST-OPENBSD]: ../reference/sources.md#s-rust-openbsd
[S-RUST-PLATFORM]: ../reference/sources.md#s-rust-platform
[S-RUST-STD]: ../reference/sources.md#s-rust-std
[S-RUST-SUPPLY-TOOLS]: ../reference/sources.md#s-rust-supply-tools
[S-RUSTFMT]: ../reference/sources.md#s-rustfmt
[S-SRC-COMPILER-RT]: ../reference/sources.md#s-src-compiler-rt
[S-SRC-LICENSE-TEMPLATE]: ../reference/sources.md#s-src-license-template
[S-SRC-RC]: ../reference/sources.md#s-src-rc
