# ADR-0018: Formal methods and assurance levels

| Field | Value |
|---|---|
| Decision ID | ADR-0018 |
| Title | Formal methods and assurance levels |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |

## 1. Context

kulea OS performs a small number of operations whose failure is costly and hard to undo: it erases a disk, sets up disk encryption, installs and updates software with root privilege, decides which signing keys are trusted, and upgrades a system from one release to the next. These operations are sequences of steps that can be interrupted at any point. The project has to decide how much assurance it seeks for each component, by which methods, and how it reports what the methods have and have not established. Objective O-8 and success criterion SC-6 require written specifications and verification evidence for the security-critical workflows.

The following facts bear on the decision. No model, harness, or test of the project exists, and no tool named here was executed in preparing this record.

1. TLC is an explicit-state model checker for TLA+ specifications that checks safety and liveness properties of a finite model that the user supplies. The book that documents the language and the tool states that errors can exist that show up only in models too large to check, and advises suspicion of a successful run ([S-TLA-TOOLS], [S-TLA-BOOK]).
2. A TLA+ specification is a separate artifact from program code. None of the TLA+ tools relates a specification to a Rust program ([S-TLA-TOOLS], [S-TLA-APALACHE], [S-TLA-TLAPS]).
3. An industrial report describes a design defect found by model checking whose shortest error trace "contained 35 high-level steps" ([S-AWS-TLA-CACM]).
4. Kani is a bit-precise bounded model checker for Rust. Its results hold within the unwinding bounds of a run, for sequential code, and under the proviso that the program contains no undefined behavior. A project that uses it states that "all guarantees from the harness are only valid based on the set of assumptions" of the harness ([S-KANI-DOCS], [S-FIRECRACKER-FV]).
5. Property-based testing explores "only a randomly sampled portion of the input space". Fuzzing reports failures for the inputs that it generated ([S-PROPTEST], [S-CARGO-FUZZ]).
6. The deductive verification tools for Rust accept subsets of the language, require nightly compilers, and describe themselves as under active development or as prototypes. Contracts in the Rust language are an unstable feature ([S-RUST-PROOF-TOOLS]).
7. The machine-checked proof of one operating system kernel covered 8,700 lines of C and 600 lines of assembler, took about 20 person-years in total, and assumes the correctness of compiler, assembly code, and hardware ([S-SEL4-SOSP09]).
8. Kani, Miri, and libFuzzer-based fuzzing do not run on OpenBSD. They run on another operating system and analyze code compiled for that system (ADR-0019).
9. The project is planned for a small team (RC-1), and the operations listed above are orchestrations of OpenBSD mechanisms: the installation script, `bioctl(8)`, `pkg_add(1)`, `syspatch(8)`, `sysupgrade(8)`, and `signify(1)`. The project does not implement cryptographic algorithms, a package manager, or a filesystem (AR-10).
10. The original project drafts propose four levels of formal methods: formal specification, model checking, implementation verification, and mathematical proof. They name TLA+ with TLC, Kani, Miri, cargo-fuzz, and proptest, rank components by priority, and give example state machines and invariants for the installer and the updater. They state that formal verification "does not automatically establish that a model corresponds to its implementation", that the project "should not implement our own cryptographic algorithms merely to make formal verification easier", that "Published security claims must distinguish between formally proven properties, model-checked properties, tested behavior, and unverified assumptions", and that "Verification failures must block release until resolved or formally reviewed and dispositioned".

## 2. Requirements involved

| Item | Relevance |
|---|---|
| NFR-REL-001 | Every workflow listed in [KOS-SEC-04](../security/formal-methods.md), section 5, has a model-checking record of its recovery invariant and a fault-injection test. |
| FR-INS-005, FR-INS-007, FR-INS-015 | Properties of the installation state model: no write before confirmation, only the confirmed disk, completion only after every step was checked. |
| FR-ACC-003 | The last administrator account cannot be removed, including by a direct request to the Privileged Helper. |
| FR-UPD-009, FR-UPD-013 | Upgrade prerequisites, and no reachable upgrade state without a way to completion or to a documented recovery. |
| FR-BKP-004 | An interrupted backup preserves the previous backup and is not presented as complete. |
| NFR-SEC-012 | Property-based tests, a fuzzing campaign, and a bounded verification harness for the request parser of the Privileged Helper. |
| NFR-MNT-006 | A specification and its implementation change together. |
| DP-8, DP-9, DP-10 | Recoverable failure, specification before implementation, and evidence before claims. |
| O-8, SC-6 | Written specifications and evidence for security-critical workflows. |
| RC-1 | The effort has to be proportionate to a small team. |

## 3. Alternatives considered

**A. Graded assurance with a fixed claim vocabulary.** Six assurance levels are defined and one is assigned to each component. The security-critical workflows are specified in TLA+ and model-checked. Designated pure functions are checked by bounded verification. All parsers and state machines have property-based tests, and parsers of untrusted input are fuzzed. Every verification claim uses a fixed vocabulary that names the method and its bounds.

**B. The four levels of the original drafts.** Formal specification, model checking, implementation verification, and mathematical proof are applied in that order of ambition to components ranked by priority, with the tools that the drafts name.

**C. Testing only.** Components are verified by unit tests, integration tests, and fuzzing. No formal specification language and no model checker is used.

**D. Deductive verification of the critical components.** The Privileged Helper and the installation back end are verified by machine-checked proofs of their implementation.

**E. Models in the implementation language only.** Workflow state machines are written once, in Rust, and are explored by property-based tests and by the bounded model checker. No separate specification language is used.

## 4. Technical and security evaluation

| Criterion | A: graded assurance | B: four levels of the drafts | C: testing only | D: deductive verification | E: Rust models only |
|---|---|---|---|---|---|
| Design errors across interleavings and interruptions | Found by exhaustive exploration of a finite model, for the configuration checked. | As A. | Found only when a test happens to exercise the sequence. | Covered by the proof for what the theorem states. | Random exploration samples sequences. Bounded verification covers sequential code only. |
| Implementation errors in parsers and arithmetic | Property-based tests, fuzzing, and bounded verification within stated bounds. | As A, by the listed tools. | Tests and fuzzing. | Covered by the proof. | As A. |
| Relation between model and code | Not proven. Maintained by trace tests generated from the model and by review. | Stated as an open limitation. | No model. | The proof is about the code. | The model is the code. |
| Tools available to the project | TLC needs a Java runtime, which is packaged. The Rust tools run in the Linux verification lane. | The drafts do not say where the tools run. | Available on OpenBSD. | Tools need nightly compilers and support subsets of Rust. None runs on OpenBSD. | As A without TLC. |
| Effort | Ten workflow models, harnesses for a short list of functions, and their upkeep per release. | Not bounded: no rule assigns a level to a component. | Lowest. | Highest. The published proof effort for a small kernel is about 20 person-years. | Lower than A by the models. |
| Reporting of results | Each claim names method, configuration or bounds, and environment. | The drafts require the distinction and define no vocabulary. | Not applicable. | A proven theorem with its assumptions. | As A without model checking claims. |
| Coverage of all components | Every component has a level, from reviewed to bounded-verified. | Levels start at formal specification. Components below that have no level. | All components, one method. | Two components. | Every component. |

The evaluation leads to the following observations.

1. **Alternative C leaves the class of error that matters most for this product to chance.** The critical workflows fail through unexpected orders of steps and interruptions: power loss between two writes, a second request during the first, a verification failure after a partial download. Such errors are design errors. Example-based tests cover the sequences that their author thought of. Exhaustive exploration of a small model covers all sequences of that model, and the cited report shows that the difference is practical. C also cannot meet NFR-REL-001 as written.
2. **Alternative D is not proportionate and not available.** The tools that would be needed do not run on OpenBSD, accept only parts of the language, and are described by their authors as in development. The published cost of a deductive proof of systems code exceeds the planned capacity of the project by a wide margin. A proof would cover the project's code and would still rest on unverified OpenBSD mechanisms, compilers, and hardware.
3. **Alternative E saves a language and loses the exhaustive check.** A model written in Rust has no gap between model and code, which is its advantage. The tools that explore it are a random sampler and a bounded checker for sequential code. Neither checks all interleavings of concurrent requests or temporal properties such as "every started upgrade reaches completion or a documented recovery state".
4. **Alternative B has the right ingredients and no assignment rule.** Its four levels describe methods in order of ambition. They do not say which component has to reach which level for a release, what evidence shows it, or how a component that merits only review and tests is classified. Its tool list does not account for where the tools run. A adopts the methods and the stated cautions of the drafts and adds the levels below formal specification, the per-component assignment, the release evidence, and the vocabulary.
5. **Alternative A bounds the effort by scope.** Models are written for ten workflows, at the level of the orchestration that the project authors. The mechanisms of OpenBSD appear in a model as steps with documented outcomes, including failure. Bounded verification is applied to functions that are small, sequential, free of input and output, and security-relevant: parsers and validators at trust boundaries and the arithmetic that decides what is written to a disk.

The limits of A are part of the decision.

1. A model-checking result holds for the model and the finite configuration that was checked. It does not hold for larger configurations, and it does not hold for the program unless the program behaves as the model does.
2. The correspondence between a model and its implementation is supported by trace tests and review. It is not proven.
3. A bounded verification result holds within the bounds, for the source code as compiled for the host of the verification tool, and under the assumptions of the harness.
4. Models treat OpenBSD mechanisms as correct with respect to their documentation. A defect in such a mechanism is outside every result.
5. No component is proven correct. The level for deductive proof is defined so that the vocabulary is complete, and it is assigned to no component in the first general release.
6. Formal methods reduce the likelihood of specific classes of defects in specific artifacts. They do not establish that the system is secure.

### Review against the design principles

| Principle | Assessment of alternative A |
|---|---|
| DP-2 Reuse before authoring | Existing tools are used. The project authors models, harnesses, and tests, and no verification tool. |
| DP-3 Fewer parts | TLA+ is one additional language, used for ten models. Alternative E would avoid it at the cost stated above. |
| DP-8 Fail safe, stay recoverable | The recovery invariant of every workflow is a model-checked property and a fault-injection test. |
| DP-9 Specify before implementing | A workflow at AL3 is implemented after its model has been checked. |
| DP-10 Evidence before claims | The vocabulary prevents a claim that is stronger than the method. Every claim names its bounds and assumptions. |
| DP-13 Sustainable pace with upstream | Models and harnesses are re-checked for each release. The effort recurs and is bounded by the number of workflows and designated functions. |

## 5. Maintenance implications

1. Each workflow model is maintained with the workflow. A change to a workflow changes its specification, its model, its trace tests, and its implementation in one reviewed change (NFR-MNT-006).
2. Models are re-checked and harnesses are re-run for every release and after every change to the artifacts they cover. The run time of the checks is a budgeted part of the pipeline ([KOS-OPS-02](../operations/ci.md)).
3. The pinned toolchains of the verification tools are updated deliberately. A tool update can change which code the tool accepts.
4. At least two contributors are able to read and change the models, so that a model is reviewed by a person who did not write it.
5. When the model of a workflow can no longer be checked for its stated configuration within the budget, the configuration is reduced and the reduction is recorded with the claim. The claim never states a configuration that was not checked.
6. A change of the mechanisms of OpenBSD that a model abstracts, found by the baseline conformance suite, leads to a review of the model's assumptions for that baseline.

## 6. Selected approach

**Recommendation:** Six assurance levels, assigned per component. TLA+ models for the security-critical workflows, bounded verification for selected pure functions, and a fixed vocabulary for verification claims.

This is alternative A. KOS-SEC-04 elaborates it, and [KOS-SEC-05](../security/verification-testing.md) defines the tests. The six assurance levels are the following. Each level includes the lower ones.

| Level | Name | Evidence |
|---|---|---|
| AL0 | Reviewed | A recorded review against the specification. |
| AL1 | Tested | Example-based tests derived from the specification. |
| AL2 | Randomized-tested | Property-based tests and, for parsers of untrusted input, fuzzing. |
| AL3 | Model-checked design | A TLA+ specification checked with TLC for a stated finite configuration. Conformance of the code to the model by trace tests and review. |
| AL4 | Bounded-verified code | Kani harnesses for designated functions within stated bounds. |
| AL5 | Proven | A machine-checked deductive proof. Assigned to no component in the first general release. |

The approach consists of the following rules.

1. **Assignment.** The component inventory assigns a target level to each component ([KOS-ARC-01](../architecture/system.md), section 6). A change of a target is a change of the inventory and requires approval by the project owner.
2. **Workflow models.** The ten workflows WF-01 to WF-10 of KOS-SEC-04, section 5, are specified as state machines with invariants, preconditions, postconditions, permitted transitions, failure conditions, and a recovery property. Each is modeled in TLA+ and checked with TLC before it is implemented.
3. **Bounded verification.** Kani harnesses are written for the request parser and the parameter validators of the Privileged Helper, for the layout arithmetic and the response-file generation of the installation back end, for the parser of the release descriptor, and for further functions of the core library that are designated in their specification.
4. **Randomized testing.** Every parser, validator, and state machine has property-based tests that run on OpenBSD. Parsers of untrusted input are fuzzed in the Linux verification lane.
5. **Claim vocabulary.** A statement about verification uses one of the following forms and nothing stronger than the method supports: reviewed; tested; property-tested; fuzzed for N executions; model-checked for configuration C; verified within bounds B; proven for theorem T.
6. **Release rule.** A release contains the evidence that KOS-SEC-04, section 9, requires for the level of each component. A failed check blocks the release until it is resolved or until the project owner approves a recorded waiver ([KOS-PMG-05](../project/release-readiness.md)).
7. **Cryptography.** The project implements no cryptographic algorithm and no cryptographic protocol. It uses those of the baseline release.

Apalache and the TLA+ proof system are not part of the selected approach. KOS-SEC-04, section 7, states what each would add.

## 7. Consequences

**Positive**

- The design of every system-changing workflow is examined for all interleavings and interruptions of a finite model before code is written.
- Every component has a stated level, and every release shows the evidence for it.
- Published statements cannot present a tested or model-checked property as proven without violating a written rule.

**Negative**

- The project maintains a second kind of artifact, in a second language, for ten workflows.
- The correspondence between models and code rests on tests and review.
- Bounded verification and fuzzing evidence comes from another operating system and does not cover the platform library (ADR-0019).
- Model checking and harness runs take pipeline time and need hosts with sufficient memory.
- The approach requires skills that have to be built and kept in a small team.

**Neutral**

- The levels state which methods were applied. They are not a certification and correspond to no external scheme.
- Components at AL0 and AL1 are unaffected by the formal tools.

## 8. Verification requirements

The validation tasks MUST produce the following before the decision at gate G1.

1. VT-028: one workflow model checked with TLC on the baseline release with a packaged Java runtime and on a Linux host, with the configuration, the number of distinct states, the run time, and the memory used. The record MUST state whether the results of the two hosts are identical.
2. VT-029: Kani harnesses for one parser of the core library in the Linux verification lane with the pinned toolchain, with the bounds, the run time, the memory used, and the classes of defect that the harnesses exclude within the bounds. The record MUST state the largest input size that is verified within the pipeline budget.
3. VT-030: property-based tests of the same parser executed on the baseline release with the baseline toolchain, a fuzzing campaign of the parser in the Linux verification lane, and an evaluation of the packaged fuzzer with Rust on the baseline release.

The following requirements apply after the decision.

4. Every workflow of KOS-SEC-04, section 5, MUST have a specification, a TLA+ model, and a model-checking record for a stated configuration before its implementation is merged.
5. Every function designated for bounded verification MUST have a harness whose bounds are stated and whose result is recorded for each release.
6. Every published statement about verification MUST use the claim vocabulary and MUST name the configuration, the bounds, or the number of executions.
7. A release MUST NOT be approved with a failed model check, a failing harness, or an unresolved fuzzing finding, unless the project owner has approved a recorded waiver.
8. An inspection for each release MUST confirm that no project document, release note, or interface text describes a component as proven, verified, or secure beyond the recorded evidence.

Consequences of negative results: if TLC does not run on the baseline release (VT-028), model checking runs in the Linux verification lane, which does not weaken the result, because a model does not depend on the operating system that checks it. If Kani cannot verify the pilot parser for useful bounds within the budget (VT-029), the affected AL4 targets are lowered to AL2 with an extended fuzzing campaign, the acceptance criterion of NFR-SEC-012 is revised, and both changes are submitted to the project owner. If property-based tests do not run on the baseline release with the selected library (VT-030), another library for the stable compiler is evaluated by the same task.

## 9. Supporting references

- [S-TLA-TOOLS], [S-TLA-BOOK], [S-TLA-APALACHE], [S-TLA-TLAPS], [S-AWS-TLA-CACM], [S-KANI-DOCS], [S-FIRECRACKER-FV], [S-MIRI-README], [S-CARGO-FUZZ], [S-PROPTEST], [S-RUST-PROOF-TOOLS], [S-SEL4-SOSP09], [S-PORTS-VERIFICATION]
- [KOS-PMG-02](../project/decisions.md), section 5.3 (register entry)
- [KOS-SEC-04](../security/formal-methods.md) (elaboration: vocabulary, levels, workflows, workflow specifications, tool evaluation, release evidence, limits)
- [KOS-SEC-05](../security/verification-testing.md) (test classes, verification matrix, fault injection)
- [KOS-ARC-01](../architecture/system.md), sections 4 and 6 (AR-5, AR-6, assurance targets)
- [KOS-FND-02](../foundation/vision.md) (objective O-8); [KOS-FND-01](../foundation/charter.md) (success criterion SC-6)
- ADR-0006 (language policy), ADR-0019 (verification environments), ADR-0008 (privilege elevation model), ADR-0012 (installation architecture)
- Validation tasks VT-028, VT-029, VT-030 ([KOS-PMG-04](../project/backlog.md), section 3)
- The original project drafts, appendix on programming languages and formal verification (proposal described as alternative B)

<!-- source-links -->
[S-AWS-TLA-CACM]: ../reference/sources.md#s-aws-tla-cacm
[S-CARGO-FUZZ]: ../reference/sources.md#s-cargo-fuzz
[S-FIRECRACKER-FV]: ../reference/sources.md#s-firecracker-fv
[S-KANI-DOCS]: ../reference/sources.md#s-kani-docs
[S-MIRI-README]: ../reference/sources.md#s-miri-readme
[S-PORTS-VERIFICATION]: ../reference/sources.md#s-ports-verification
[S-PROPTEST]: ../reference/sources.md#s-proptest
[S-RUST-PROOF-TOOLS]: ../reference/sources.md#s-rust-proof-tools
[S-SEL4-SOSP09]: ../reference/sources.md#s-sel4-sosp09
[S-TLA-APALACHE]: ../reference/sources.md#s-tla-apalache
[S-TLA-BOOK]: ../reference/sources.md#s-tla-book
[S-TLA-TLAPS]: ../reference/sources.md#s-tla-tlaps
[S-TLA-TOOLS]: ../reference/sources.md#s-tla-tools
