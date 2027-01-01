# Formal Methods Strategy

| Field | Value |
|---|---|
| Document ID | KOS-SEC-04 |
| Version | 1.0.6 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2027-01-01 |

## 1. Purpose

This document defines how kulea OS uses formal specification, model checking, bounded verification, and randomized testing, and how the results are reported. It fixes the vocabulary for verification claims, defines the assurance levels AL0 to AL5, lists the workflows that are specified as state machines, specifies each of them, evaluates the tools, and states the evidence that a release requires. The decision that it elaborates is ADR-0018. The tests, the suites, and the environments are defined in [KOS-SEC-05](verification-testing.md).

**Status of the content.** This document is a specification. No model, harness, or test that it describes has been written, and no property that it states has been checked by a tool. The state machines, invariants, and recovery properties of section 6 state what the models and tests have to contain and what they have to show. Statements about the verification tools of section 7 rest on the documentation of the tools, and none of them was executed in preparing this document. Where a validation task has observed a tool of the baseline release, the assumptions of section 6 name its record.

## 2. Approach

The strategy is proportionate and incremental. It follows from the design principles DP-8, DP-9, and DP-10 ([KOS-FND-04](../foundation/principles.md)) and from the planning constraint of a small team (RC-1).

1. **Assurance follows consequence.** Effort is spent where a defect destroys data, grants privilege, or accepts software that is not authentic, and where a failure is hard to undo. Each component has one assurance target (section 4). Ten workflows are specified formally (section 5). Everything else is verified by review and by tests.
2. **The design is checked before the code exists.** A workflow that changes the system is specified as a state machine, and its model is checked before the implementation is merged (AR-6). Model checking examines every order of steps and every interruption of a finite model. Errors of this kind are the ones that example-based tests find least reliably.
3. **The project models what it authors.** A model describes the orchestration that kulea OS components perform. A mechanism of OpenBSD, such as `pkg_add(1)` or the installation script, appears in a model as a step with the outcomes that its documentation states, including failure and interruption. The project does not verify OpenBSD.
4. **Each property is assigned to the least costly method that can establish it.** A property that the type system establishes is not tested again. A property that a test of all cases establishes is not model-checked. Bounded verification is reserved for small sequential functions at trust boundaries and for the arithmetic that decides what is written to a disk.
5. **Work proceeds in increments.** The validation tasks VT-028, VT-029, and VT-030 try each tool on one small subject first. Models are then written with the components that implement the workflows ([KOS-PMG-04](../project/backlog.md), section 4): the privileged operation request, the configuration change, and the routine update with the distribution layer; the installation, the passphrase change, and the start of the system with the installation media; the release upgrade with its rehearsal. The models of the remaining workflows precede the implementation of their operations in the same way.
6. **Results are reported with their limits.** Every statement about verification uses the vocabulary of section 3 and names the configuration, the bounds, or the number of executions.
7. **The project implements no cryptography.** Signature verification, key derivation, and encryption are those of the baseline release and of packaged software. No algorithm is implemented by the project to make it verifiable.

The strategy does not attempt the following in the first general release: a machine-checked proof of any component, the verification of toolkit or library code that the project does not author, the application of the tools of the Linux verification lane to the platform library, and the verification of the compiler.

The artifacts of the strategy and their relations are the following.

| Artifact | Content | Location | Relation |
|---|---|---|---|
| Workflow specification | State variables, invariants, preconditions and postconditions, permitted transitions, failure conditions, recovery guarantee, verification methods | Section 6 of this document | Names the states and transitions that the model and the code use. |
| Workflow model | A TLA+ specification of the workflow with one configuration file for each checked configuration | `models/`, one directory per workflow ([KOS-ARC-03](../architecture/languages-toolchain.md), section 9.1) | Checked with TLC. Reviewed against the workflow specification. |
| Model-checking record | Model revision, configuration, properties, tool version, number of distinct states, result | Release evidence (section 9) | Supports the claim "model-checked for configuration C". |
| Trace tests | Sequences of transitions obtained from the model, executed against the implemented state machine, with a comparison of the state after each transition | With the crate that implements the workflow | Support the conformance of the code to the model. They do not prove it. |
| Implementation | The state machine in the core library, the effects in the programs and in the platform library | `crates/` | Uses the transition names of the specification (rule CR-6 of KOS-ARC-03). |
| Harnesses | Bounded verification harnesses and fuzz targets for the designated functions | `verification/` | Support the claims "verified within bounds B" and "fuzzed for N executions". |

## 3. Claim vocabulary

A statement about the verification of a kulea OS component, in documentation, release notes, interface text, or any other published material, uses the terms of this section and no stronger term. The table assigns one or two terms to each verification method of [KOS-REF-03](../reference/conventions.md), section 5.4.

| Method | Term | The statement names | The term means | The term does not mean |
|---|---|---|---|---|
| I Inspection | "reviewed" | The artifact and its revision, the criterion, and the role of the reviewer | A person examined the artifact against the criterion and recorded the result. | That the behavior was observed. |
| A Analysis | "analyzed" | The analysis record and its assumptions | A reasoned evaluation exists in writing. | That the conclusion was tested. |
| T Test | "tested" | The suite and its revision, the lane, and the baseline release | The stated cases were executed and passed. | That cases outside the suite behave in the same way. |
| R Randomized testing | "property-tested" | The property, the generator, and the number of cases | The property held for every generated case. | That it holds for inputs that were not generated. |
| R Randomized testing | "fuzzed for N executions" | The target, the tool and its version, the number of executions, the corpus, and the lane | No failure occurred in the stated number of executions. | That no failing input exists. |
| D Demonstration | "demonstrated on M" | The machine model and the qualification record | The function was operated on the named model and observed to work. | That it works on another model. |
| M Model checking | "model-checked for configuration C" | The model and its revision, the configuration, the properties, the tool and its version, and the number of distinct states | The properties hold in every reachable state of the model for that configuration. | That they hold for a larger configuration, or for the implementation. |
| B Bounded verification | "verified within bounds B" | The function, the harness and its assumptions, the bounds, the tool and its version, the source revision, and the lane | The assertions of the harness hold for every input within the bounds, for the source code as compiled for the host of the tool. | That they hold beyond the bounds, for inputs that an assumption excludes, or for a binary built for another platform. |
| P Proof | "proven for theorem T" | The theorem, its assumptions, the proof tool, and the revision | A machine-checked deductive proof of the theorem exists. | Anything that the theorem does not state. |

Rules:

1. **One term per method.** A statement uses the term of the method that produced the evidence. When several methods support a property, each is named with its own scope.
2. **Scope is part of the claim.** A claim without its configuration, bounds, number of executions, lane, or revision is incomplete and is not published.
3. **Terms that are not used.** No kulea OS component is described as "proven", "formally verified", "mathematically verified", "verified" without bounds, "correct" without a stated property, "secure", "safe" without a stated property, or "guaranteed", unless evidence of the corresponding method exists and is named. No component of the first general release has a proof, so the term of method P does not occur in its material.
4. **Two senses of verification.** The verification of a signature by `signify(1)` or by a package tool is a cryptographic check of an artifact. It is described as "signature verified" and is not a statement about the correctness of the software that the artifact contains.
5. **Specified is not implemented.** A behavior that is designed and not yet implemented or observed is described as specified (KOS-REF-03, section 6). A specified property is not reported with a term of this section.
6. **A claim belongs to a revision.** A claim applies to the model revision or source revision that it names. A release repeats the checks for its own revision (section 9).
7. **Negative statements are permitted and encouraged.** A statement of what was not verified, such as "the platform library is not covered by bounded verification", uses plain language.
8. **No transfer by association.** A result for a model is not reported as a result for the code. A result for the core library is not reported as a result for a program that uses it. A result obtained in the Linux verification lane is not reported as a result for a shipped binary (ADR-0019).

The following statements illustrate the form. The letters stand for values that a record supplies.

| Permitted | Not permitted |
|---|---|
| "The request parser was verified within bounds: all inputs of at most N octets, no assumption on the content, tool version V, Linux verification lane, source revision R." | "The request parser is formally verified." |
| "The routine update model was model-checked for configuration C with TLC version V: invariants I1 to I12 and properties L1 and L2 hold in S distinct states." | "The update process is proven to survive power loss." |
| "The release descriptor parser was fuzzed for N executions in the Linux verification lane without a failure." | "The parser has no defects." |
| "Installation was tested in the virtual reference machine and demonstrated on the models listed in the qualified hardware list." | "Installation works on all computers." |

## 4. Assurance levels

### 4.1 Levels

An assurance level states which verification methods have been applied to a component. Each level includes the lower ones.

| Level | Name | Evidence | Term of section 3 |
|---|---|---|---|
| AL0 | Reviewed | A recorded review of the component against its specification. | "reviewed" |
| AL1 | Tested | Example-based tests derived from the specification. | "tested" |
| AL2 | Randomized-tested | Property-based tests and, for parsers of untrusted input, fuzzing. | "property-tested", "fuzzed for N executions" |
| AL3 | Model-checked design | A TLA+ specification checked with TLC for a stated finite configuration. Conformance of the code to the model by trace tests and review. | "model-checked for configuration C" |
| AL4 | Bounded-verified code | Kani harnesses for designated functions within stated bounds. | "verified within bounds B" |
| AL5 | Proven | A machine-checked deductive proof. Assigned to no component in the first general release. | "proven for theorem T" |

### 4.2 Rules

1. **Targets.** The component inventory assigns a target level to every component for the first general release ([KOS-ARC-01](../architecture/system.md), section 6). A target written as "AL3, with AL4 for" a named part applies the higher level to that part only.
2. **Target and level.** A component has reached its level for a release when the evidence of section 9 exists for the source revision of that release. Before that, the level is a target and is described as such.
3. **Changes.** Raising or lowering a target is a change of the component inventory and requires the approval of the project owner. A target is not lowered to make a release possible without a recorded waiver ([KOS-PMG-05](../project/release-readiness.md)).
4. **Scope of a level.** A level describes the code and the design that the project authors. It does not extend to the dependencies of a component, to the toolchain, to OpenBSD, or to hardware.
5. **Model and component.** A model at AL3 is an artifact of the design. NFR-REL-001 requires a model-checking record for every workflow of section 5, including workflows whose participating components have a target below AL3. In that case the record applies to the workflow design, and the participating components are verified by the tests of their own level.
6. **No external scheme.** The levels are defined by this document. They correspond to no external evaluation scheme and are not a certification.

### 4.3 Designated functions

The functions at AL4 are small, sequential, and free of input and output. They are part of the core library (KC-10), where the tools of the Linux verification lane can analyze them, and they follow rule CR-7 of KOS-ARC-03. The table is the complete list for the first general release. A function is added by a change of this table.

| Function | Used by | Input and its bound | Properties for bounded verification | Supplementary methods |
|---|---|---|---|---|
| Request parser of the helper protocol | KC-08 | A message of at most 4096 octets ([KOS-SEC-03](privilege-trust.md), section 5.4) | No panic, no access out of range, and no arithmetic overflow for any input. An accepted message has a known operation, exactly the fields of that operation, and field values within their limits. Encoding the parsed request yields the input octets. | Property-based tests of the same properties and of the round trip from every valid request. Fuzzing. |
| Parameter validators of the operation catalog | KC-08 | The typed fields of one request | No panic and no overflow. A value is accepted only if it satisfies the rule that KOS-SEC-03, section 4.3, states for its field. | Property-based tests. |
| Layout arithmetic | KC-02 | Disk size, memory size, and the size table of the layout | No overflow. The sum of all partition sizes does not exceed the disk. Every filesystem receives at least its minimum. A disk below the published minimum is rejected. The result is a function of the inputs only. | Property-based tests. |
| Response file generation | KC-02 | A validated installation plan | No panic. The output has exactly one line for each answer. A plan value that contains a control character, a line break, or a leading or trailing blank is rejected. No output line admits an official file set that fails verification. | Property-based tests. |
| Release descriptor parser | KC-04, KC-08, KC-16 | A byte string up to the size limit of the descriptor format ([KOS-ARC-06](../architecture/packages-updates.md), section 7) | No panic and no access out of range. The result is a complete descriptor or an error. A descriptor with an unknown format, an unknown name, a missing required name, or a malformed value is rejected as a whole. | Property-based tests. Fuzzing. |
| Parsers and writers of managed configuration files | KC-05, KC-08 | The content of one configuration file up to a stated size | No panic and no access out of range. Writing a parsed file without a change yields the input octets. Content that the parser does not recognize is preserved. | Property-based tests. Fuzzing of the parsers. |

The bounds for which a harness completes within the pipeline budget are established by VT-029. When the bounds are smaller than the input limit of a function, the claim states the bounds, and the remainder of the input space is covered by property-based tests and fuzzing only.

## 5. Workflows subject to formal specification

A workflow is specified formally when it changes persistent system state with privilege or destroys data, when it can be interrupted between its steps, or when it decides which software is trusted. The list is closed. A workflow is added by a change of this document, and NFR-REL-001 then applies to it.

| ID | Workflow | Priority area of the project brief | Components | Operations | Main requirements | Stated target |
|---|---|---|---|---|---|---|
| WF-01 | Installation | 1. Disk partitioning and installation | KC-01, KC-02 | None. The workflow runs in the installation environment. | FR-INS-005, FR-INS-007, FR-INS-015, FR-INS-016, FR-INS-017 | The disk that the user selected and confirmed |
| WF-02 | Disk passphrase change | 2. Full-disk encryption management | KC-05, KC-08 | OP-36 | FR-SEC-002 | The passphrase protection of the volume keys |
| WF-03 | Boot and recovery | 3. Boot and recovery procedures | KC-03, KC-12, KC-17, and the start sequence of the baseline release | None | NFR-REL-003, FR-DSK-010, FR-BKP-008 | None |
| WF-04 | Package installation and removal | 4. Package installation and update mechanisms | KC-04, KC-08 | OP-11, OP-12 | FR-SWM-002 to FR-SWM-006 | The set of installed packages |
| WF-05 | Routine update | 4. Package installation and update mechanisms | KC-04, KC-08, KC-09 | OP-01, OP-10, OP-38 | FR-UPD-003 to FR-UPD-007, FR-UPD-017 | Base patches, system databases, packages, and firmware of the installed release |
| WF-06 | Release upgrade | 4. Package installation and update mechanisms | KC-04, KC-08, KC-12 | OP-37 | FR-UPD-008 to FR-UPD-015 | The base system and all packages |
| WF-07 | Trust anchor management and signature verification, including key rollover | 5. Cryptographic verification and trust management | KC-04, KC-08, KC-12, KC-16 | Every operation that installs software | NFR-SEC-004, FR-UPD-004, FR-SWM-004 | The trust anchors in `/etc/signify` |
| WF-08 | Privileged operation request | 6. Privileged operations | KC-08 and every requesting component | The whole catalog | NFR-SEC-011, NFR-SEC-012, FR-ACC-003 | The state that the requested operation names |
| WF-09 | Backup and restore | 7. Portable workspace storage | KC-06 | None | FR-BKP-003, FR-BKP-004, FR-BKP-005 | The backup repository on the selected storage and, for a restore, the selected paths |
| WF-10 | Configuration change with rollback | 8. Failure recovery and interrupted operations | KC-05, KC-08 | The operations that replace a configuration file | NFR-REL-002 | One managed configuration file |

Notes on the mapping:

1. Priority area 7 is delivered as backup and restore of user data to removable storage (ADR-0029).
2. Priority area 8 is covered by WF-10 and by the recovery guarantee of every other workflow.
3. Functions that are not listed, such as session actions, removable storage, and the display of system state, change no persistent system state with privilege beyond a single operation of the catalog. They are covered by WF-08 for the request and by tests for their effect.

## 6. Workflow specifications

### 6.1 Form of a specification

Each specification has the same parts: scope, state variables, permitted transitions, invariants, preconditions and postconditions, failure conditions, recovery guarantee, verification methods, and the configuration and assumptions of the model. The following conventions apply to all of them.

1. **Names.** States are written with an initial capital. Transitions are identifiers in code type. Invariants are numbered I1, I2, and so on, properties of progress L1, L2, and so on, and assumptions A1, A2, and so on. A reference has the form "WF-05, I3".
2. **Permitted transitions.** A specification lists every permitted transition with its guard. A transition that is not listed is forbidden. The guard of a transition is its precondition, and the stated effect is its postcondition.
3. **Environment transitions.** Every model contains the transition `PowerLoss`, which is enabled in every state. It resets every volatile variable: processes, memory, connections, and authorization periods. Persistent variables keep their values. A persistent variable that a step was changing takes any of the values that the specification lists for the interruption of that step. Models contain `ToolFails`, `Disconnect`, `NetworkLoss`, and `StorageRemoved` where the workflow depends on a tool, a client, the network, or removable storage.
4. **Tool steps.** A model does not describe the inside of an OpenBSD tool. For each step that a tool performs, the specification lists the outcomes: completed, failed with a stated result, and interrupted with a stated set of possible results. Where OpenBSD does not document the result of an interruption, the specification names the validation task that establishes it. Until that record exists, the model uses the largest set of results for which the recovery procedure is designed.
5. **Classes of states.** Every state of a model belongs to one class. In a consistent state the system starts, the invariants hold, and no step of the workflow is pending. In a state in progress a step is running. A recoverable state was left by a failed or interrupted run, and the recovery procedure of the workflow, which is part of the model, leads from it to a consistent state.
6. **Recovery property.** NFR-REL-001 is expressed in each model by two properties. The first is an invariant: every reachable state belongs to a class, and no reachable state has lost user data outside the stated target of the workflow. The second is a property of progress: in every behavior in which no further `PowerLoss` occurs and every tool step terminates, a consistent state is reached. The number of `PowerLoss` transitions in a behavior is bounded by a constant of the configuration.
7. **Recovery guarantee.** The part with this name states the property that the design is required to have. It becomes a claim only with the model-checking record and the fault-injection record of a release, and then in the terms of section 3.
8. **Configuration.** Each specification states the minimum configuration for which the model is checked. A record names the configuration that was checked. Model checking with TLC covers finite configurations only (section 7.1).
9. **Assumptions.** Each specification lists what the model assumes about OpenBSD mechanisms, with the source of the documented behavior and the validation task or test that observes it.
10. **Methods.** The codes T, R, D, I, A, M, B, and P are those of KOS-REF-03, section 5.4.

### 6.2 WF-01 Installation

**Scope.** The graphical installation path of ADR-0012: the Installer (KC-01), which runs without privilege, and the installation back end (KC-02), which runs as root in the installation environment and runs the unmodified installation script of the baseline release. VT-001 showed that the script does not complete in this arrangement with its file tree unchanged, and that it completes with one program of the tree replaced (assumption A6). The trust boundary is TB-6. The stated target is the disk that the user selected and confirmed. All data on that disk are destroyed by design (DA-01). The standard installer path is the installer of the baseline release, is not modeled, and is covered by acceptance tests.

**State variables.**

| Variable | Values in the model | Meaning |
|---|---|---|
| `phase` | Collecting, Summary, Validating, Preparing, Running, Checking, Complete, Failed, Released | The step of the workflow |
| `plan` | A target disk, encryption on or off, and the remaining fields abstracted to valid or invalid | The installation plan that the Installer holds |
| `confirmed` | None, or a plan | The plan that the user confirmed on the summary screen |
| `written[d]` | False or true, for each disk `d` | Whether a block of the disk has been written since the Installer started |
| `content[d]` | Original, Partial, Installed | The content of each disk |
| `scriptPhase` | None, Partitioning, VolumeCreation, Filesystems, Extraction, SiteScript, BootLoader, Marker | The progress of the installation script |
| `volume` | Detached, Assembled | The state of a `softraid(4)` volume |
| `mounted` | False or true | Whether filesystems of the target disk are mounted |
| `secret` | Absent, InMemory | The disk passphrase and the response file |
| `report` | None, Success, Failure with the failed step and the disk state | What the Installer presents |

**Permitted transitions.**

| Transition | From | Guard | To, and effect |
|---|---|---|---|
| `EditPlan` | Collecting | None | Collecting. `plan` changes. Nothing outside the Installer changes. |
| `ShowSummary` | Collecting | The plan passes the checks of the Installer. | Summary |
| `Back` | Summary | None | Collecting |
| `Confirm` | Summary | The user confirms the erasure of the target disk with the distinct action of FR-INS-006 and, with encryption off, the installation without encryption (DA-02). | Validating. `confirmed` takes the value of `plan`, and the Installer sends it to the back end. |
| `RejectPlan` | Validating | A field of the plan is outside the specification, or a guard of `Prepare` fails. | Failed, with the disk state "not modified" |
| `Prepare` | Validating | Every field of the plan is valid. The `bsd.rd` and the site set of the media pass verification. No `softraid(4)` volume is assembled. The target disk is present, is not the installation media, and is the disk that the plan identifies. | Preparing. The back end builds the changed root in memory and generates the response file. `secret` is InMemory. |
| `StartRun` | Preparing | The changed root is complete. | Running. The script starts. From here `written[target]` can become true. |
| `ScriptStep` | Running | None | Running. `scriptPhase` advances. |
| `ScriptEnds` | Running | The script process has ended. | Checking. The back end overwrites and removes the response file, whatever the outcome. `secret` is Absent. The memory filesystem, in which the target is still mounted, is discarded after the read-back. |
| `StopRun` | Running | The script has produced no output for longer than the limit of its current step, and the user requests the stop ([KOS-ARC-05](../architecture/install-boot-storage.md), section 3.4). | Failed, with the step in which the script was stopped. The back end ends the script and its child processes and overwrites and removes the response file. `secret` is Absent. |
| `MarkerAbsent` | Checking | The completion marker is absent. | Failed, with the step derived from the output of the script |
| `ReadBackDiffers` | Checking | The marker is present, and the state read back differs from the plan. | Failed, with the step "check of the result" |
| `ReadBackMatches` | Checking | The marker is present. The mounted filesystems equal the specified layout. With encryption on, the root filesystem is on a CRYPTO volume whose chunk is on the target disk. With encryption off, it is on the target disk itself. | Complete. `report` is Success. The back end removes the swap partition of the target from use and unmounts its filesystems, so that `mounted` is false. With encryption on, `volume` stays Assembled until the computer restarts: a detach would clear the mark by which the boot loader starts from the volume (record of VT-001). |
| `Release` | Failed | None | Released. `report` is Failure. The back end unmounts the filesystems of the target and what else the script has left mounted, and detaches the volume. |
| `StartAgain` | Released | The user chooses a new installation. | Collecting. `confirmed` is None. |
| `PowerLoss` | Any | None | Collecting, after the installation environment has started again. `secret` is Absent, `volume` is Detached, `mounted` is false. `content` and `written` keep their values. |

**Invariants.**

| ID | Invariant | Derives from |
|---|---|---|
| I1 | While `confirmed` is None, `written[d]` is false for every disk other than the installation media. | FR-INS-005 |
| I2 | `written[d]` is false for every disk other than the target of `confirmed`. | FR-INS-007 |
| I3 | The plan that the back end executes equals `confirmed`. No transition changes `plan` between `Confirm` and `StartAgain`. | FR-INS-006 |
| I4 | `report` is Success only in the state Complete, and Complete is entered only by `ReadBackMatches`. | FR-INS-015, NFR-REL-006 |
| I5 | In the state Complete, the encryption state of the installed system equals the choice in `confirmed`. | ADR-0013, rule 11 |
| I6 | `secret` is InMemory only in the states Preparing and Running. | FR-INS-018, NFR-SEC-007 |
| I7 | The script is started at most once for each `Confirm`. | DA-01 |
| I8 | The script is not started while `volume` is Assembled. | ADR-0013, rule 11 |
| I9 | In the state Released, `mounted` is false and `volume` is Detached. | FR-INS-017 |
| L1 | Every behavior without further `PowerLoss` in which the script terminates or is stopped reaches Complete or Released. | FR-INS-016 |
| L2 | From Released, and from the state that follows `PowerLoss`, a behavior to Complete exists. | FR-INS-017 |

**Preconditions and postconditions.** The preconditions are the guards of `Confirm` and `Prepare`. In the state Complete, the following hold: the filesystems equal the specified layout, the encryption state is the confirmed one, the completion marker is present, neither the response file nor the passphrase remains in the installation environment, and no disk other than the target was written. With encryption on, the volume stays assembled until the restart, and the kernel holds its key as it does for every assembled volume. In the state Released, the target disk is unmounted and detached, and the report names the failed step and states whether the disk was modified.

**Failure conditions.**

| Condition | Detected by | Outcome | Target disk |
|---|---|---|---|
| A field of the plan is outside the specification. | Back end | `RejectPlan` | Not modified |
| The `bsd.rd` or the site set fails verification. | Back end | `RejectPlan` | Not modified |
| A `softraid(4)` volume is assembled before the run. | Back end | `RejectPlan` | Not modified |
| The target disk is absent or is not the disk of the plan. | Back end | `RejectPlan` | Not modified |
| An official file set differs from the signed checksum list. | Installation script (A2) | `MarkerAbsent` | Modified. The set is not extracted. |
| The script fails in one of its phases. | Absence of the marker | `MarkerAbsent` | Modified from the first write of the script |
| The script produces no output for longer than the limit of its current step. | Installer, from the progress reports of the back end | `StopRun`, on the decision of the user. The back end does not end a running script on its own. | Modified from the first write of the script |
| A package or a firmware file of the media fails verification. | `pkg_add(1)` or `fw_update(8)` in the site script | The installation does not reach Complete. | Modified |
| The state read back differs from the plan. | Back end | `ReadBackDiffers` | Modified |
| Power is lost, the media are removed, or the installation environment fails. | None | `PowerLoss` | Unchanged before `StartRun`. Any intermediate content after it. |

**Recovery guarantee.** Before `StartRun`, every failure and every interruption leaves all disks with their original content. After `StartRun`, a failure or an interruption leaves the target disk with intermediate content. The data that the target disk held are destroyed from the first write of the script, which is the confirmed purpose of the workflow, and no other disk is modified. From every such state a new installation on the same disk completes without manual cleanup: after a failure through `Release` and `StartAgain`, and after an interruption through the restart of the installation environment. An installation that failed or was interrupted is never presented as complete. A target disk whose installation was interrupted in a late phase can contain a system that starts in part. The Installer has reported no completion for it, and the documented recovery is a new installation.

**Verification methods.**

| Property | Method | Means |
|---|---|---|
| I1 to I5, I7 to I9, L1 on the model | M | TLC, for the configuration below |
| L2 on the model | M | Reachability: the negation is stated as an invariant, and the model checker has to report a behavior that violates it. |
| I1, I2 on the implementation | T | Comparison of the content of every disk before and after, in the two-disk variant of the virtual reference machine |
| I1 by construction | I | The account of the Installer has no write access to a disk device in the installation environment. |
| I4, L1 on the implementation | T | A failure injected in each phase of the script, and a script that is held in each phase and then stopped. The completion screen does not appear. |
| I6 | T, I | Marker values as passphrase and password, searched for on the media, the target disk, the logs, and the process lists |
| Recovery guarantee | T | Power removed at each step boundary, followed by a new installation ([KOS-SEC-05](verification-testing.md), section 6) |
| Response file generation, layout arithmetic | R, B | Section 4.3 |
| Conformance of the back end to the model | T, I | Trace tests and review |

**Model configuration and assumptions.** The minimum configuration has the installation media and two candidate disks, both values of the encryption choice, a valid and an invalid plan, a verification failure of each verified artifact, a failure in each phase of the script, a stop of the script in each phase, at most two `PowerLoss` transitions, and at most two installations after a failure.

- A1. The installation script writes only to the disk that the response file names. Observed by VT-001 and tested for every release with the two-disk variant.
- A2. The script does not extract a file set whose checksum differs from the signed list ([S-SRC-INSTALL-SUB]). Observed by VT-001.
- A3. The script completes on a disk in any state that a failed or interrupted run has left. VT-001 observed it for a failure or a stop in each of five phases of the script, and for a disk that holds the volume of an earlier installation. An interruption by a loss of power is the subject of VT-006.
- A4. A session does not change the installation media. Established by VT-002.
- A5. The script terminates, or the user stops it through `StopRun`. The back end does not end a running script on its own (KOS-ARC-05, section 3.4, and ADR-0012, section 6, rule 9). VT-001 recorded the duration of each step in the test rig; the limits are not set yet.
- A6. The script can make the device nodes that it needs. VT-001 showed that this does not hold in a changed root: the kernel refuses a device node to such a process, and the script ends. In the prototype the back end made the nodes on request, and the observations of A1 to A3 were made with that replacement (KOS-ARC-05, section 3.4, item 10). Whether the design takes it over is matter 15 of [KOS-PMG-02](../project/decisions.md), section 7. When it does, the check of such a request enters the model as a guard.

### 6.3 WF-02 Disk passphrase change

**Scope.** Operation OP-36 of the Privileged Helper, requested by Settings (KC-05). It is a class C operation and the destructive action DA-10. The stated target is the passphrase protection of the volume keys in the metadata of the CRYPTO volume that holds the root filesystem.

The mechanism is that of the baseline release. `bioctl -P` changes the passphrase of a CRYPTO volume, and with the option `-s` it reads passphrases from standard input "without prompts, confirmation or retry on mismatch" ([S-MAN-BIOCTL]). The program reads the current passphrase first and the new passphrase second ([S-SRC-BIOCTL]). The kernel decrypts the stored volume keys with a key derived from the current passphrase and compares a keyed check value. On a mismatch it returns an error and leaves the metadata unchanged. On a match it encrypts the same volume keys with a key derived from the new passphrase and saves the metadata ([S-SRC-SOFTRAID-CRYPTO]). The volume keys and the stored data are not changed by the operation.

**State variables.**

| Variable | Values in the model | Meaning |
|---|---|---|
| `phase` | Idle, Pending, Authorized, Changing, Done, Refused, Failed | The step of the workflow |
| `unlocks` | Old, New, Neither | The passphrase that the stored metadata accept |
| `held` | False or true | Whether the helper holds the two passphrases |
| `result` | None, `ok`, `failed`, or a refusal code | The response of the helper |

**Permitted transitions.**

| Transition | From | Guard | To, and effect |
|---|---|---|---|
| `Request` | Idle | Settings has presented the confirmation of DA-10. The new passphrase was entered twice in Settings, because `bioctl -s` performs no confirmation, and it satisfies the length rule and the character rule of ADR-0013, rule 9. | Pending. `held` is true. |
| `Authorize` | Pending | The requester is an administrator and has authenticated for this request (WF-08, class C). The root filesystem is on a CRYPTO volume. No other operation is running. | Authorized |
| `Refuse` | Pending | A guard of `Authorize` fails, or the helper finds the new passphrase outside the rules. | Refused. `held` is false. `unlocks` is unchanged. |
| `Change` | Authorized | None | Changing. The helper determines the volume of the root filesystem and starts `bioctl -s -P` with both passphrases on standard input. |
| `ToolAccepts` | Changing | Exit status 0 | Done. `unlocks` is New. `held` is false. `result` is `ok`. |
| `ToolRejects` | Changing | Another exit status | Failed. `unlocks` is unchanged. `held` is false. `result` is `failed`. |
| `PowerLoss` | Changing | None | Idle after the next start. `unlocks` takes a value of the set that A3 states. |

**Invariants.**

| ID | Invariant | Derives from |
|---|---|---|
| I1 | `unlocks` changes only in `ToolAccepts`, or in `PowerLoss` from the state Changing. | FR-SEC-002 |
| I2 | The state Changing is entered only after an authentication for this request. | NFR-SEC-011, class C |
| I3 | A wrong current passphrase leaves `unlocks` at Old. | FR-SEC-002 |
| I4 | `result` is `ok` only when the tool ended with exit status 0. | NFR-REL-006 |
| I5 | `held` is true only in the states Pending, Authorized, and Changing. | NFR-SEC-007 |
| I6 | The request names no volume. The operation acts on the volume of the root filesystem only. | KOS-SEC-03, section 4.3 |
| I7 | No transition creates, detaches, or deletes a volume. | DA-10 |
| I8 | `unlocks` is never Neither. | FR-SEC-002, NFR-REL-001 |

**Preconditions and postconditions.** The preconditions are the guards of `Request` and `Authorize`. After Done, the next start of the system accepts the new passphrase and refuses the old one. The helper cannot test the new passphrase against the volume while the system runs from it, so the read-back of this operation is the exit status of the tool (KOS-SEC-03, section 4.3). Settings states after Done that the next start requires the new passphrase.

**Failure conditions.**

| Condition | Detected by | Outcome | Volume |
|---|---|---|---|
| The requester is not an administrator, or the authentication fails. | Helper | `Refuse` | Unchanged |
| The new passphrase is outside the length rule or the character rule. | Settings and helper | `Refuse` | Unchanged |
| The system is not installed on a CRYPTO volume. | Helper | `Refuse` | Not applicable |
| The current passphrase is wrong. | Kernel, reported by `bioctl(8)` | `ToolRejects` | Unchanged (A1) |
| `bioctl(8)` fails for another reason. | Exit status | `ToolRejects` | Stated by A2 |
| Power is lost during the change. | None | `PowerLoss` | Stated by A3 |

**Recovery guarantee.** A request that is refused or rejected leaves the volume unchanged. An interruption before `Change` leaves the volume unchanged. After an interruption during `Change`, the design requires that the volume accept the old or the new passphrase at the next start, which is invariant I8. The mechanism is the metadata update of `softraid(4)`, which the project does not author. Whether I8 holds under loss of power is established by VT-005, whose scope includes the interruption of the change ([KOS-PMG-04](../project/backlog.md)). A negative result is submitted to the project owner with two alternatives: to offer the operation with a stated risk and the advice to make a backup first, or to withdraw it from the release, in which case FR-SEC-002 is not met.

**Verification methods.**

| Property | Method | Means |
|---|---|---|
| I1, I2, I4 to I7 on the model, under A1 to A3 | M | TLC, for the configuration below |
| I3 | T | A request with a wrong current passphrase in the virtual reference machine, followed by a start with the old passphrase |
| Postcondition of Done | T | A start with the new passphrase succeeds, and a start with the old passphrase is refused. |
| I5 | T, I | Marker values as passphrases, searched for in logs, process lists, and files |
| I8 | T | Power removed during `Change`, repeated at different delays, followed by a start with each passphrase |
| Character rule of the new passphrase | R | Property-based test of the validator against the character table of each keyboard layout |

**Model configuration and assumptions.** The minimum configuration has an encrypted and an unencrypted system, an administrator and a standard account, a correct and a wrong current passphrase, a tool failure, and one `PowerLoss` in each state.

- A1. A wrong current passphrase is rejected without a change of the metadata ([S-SRC-SOFTRAID-CRYPTO]). Observed by VT-005.
- A2. A failure of the tool before the kernel request leaves the metadata unchanged ([S-SRC-BIOCTL]). Observed by VT-005.
- A3. After loss of power during the change, the metadata accept the old or the new passphrase. The model is checked under this assumption. I8 is therefore not a result of model checking. It is established by the fault-injection test alone, first in VT-005.
- A4. The running system is not affected by the change, because the volume keys in use do not change ([S-SRC-SOFTRAID-CRYPTO]).

### 6.4 WF-03 Boot and recovery

**Scope.** The start of an installed system from power-on to a session, the points at which it fails, and the recovery path from each. The start sequence is that of the baseline release. kulea OS contributes the default configuration (KC-12), the first-start steps, the configuration of the display manager and of the session, the Setup Assistant (KC-03), the detection of interrupted operations, and the recovery entry of the installation media (KC-17, FR-BKP-008). The workflow has no stated target. It changes persistent state only through first-start steps and through steps of the workflows WF-04 to WF-06 that continue at a start.

The following facts of the baseline release shape the workflow.

1. The boot loader loads `/bsd` after 5 seconds unless a command is typed. `boot(8)` documents no authentication for its command line, which accepts a start in single-user mode and the start of another kernel ([S-MAN-BOOT8]).
2. On a system with disk encryption, the boot loader requires the passphrase or the key disk of the CRYPTO volume at boot time. The kernel is stored on that volume ([S-MAN-SOFTRAID], [S-MAN-BOOT8]).
3. When `/bsd.upgrade` exists and is executable, the boot loader loads it in place of `/bsd` and removes its execute permission ([S-SRC-STAND-BOOT]).
4. `rc(8)` checks the filesystems with `fsck -p` unless `/fastboot` exists. When the check ends with an error that it cannot repair, the startup script stops, and the system is in single-user mode ([S-SRC-RC], [S-MAN-FSCK]).
5. The console is marked as secure in the default terminal configuration, so that the shell of single-user mode starts without a password ([S-SRC-ETC], [S-MAN-INIT]).
6. `rc(8)` renames `/etc/rc.firsttime`, executes the renamed file once, and removes it. A run that is interrupted is not repeated by `rc(8)` at the next start ([S-SRC-RC]).
7. The default terminal configuration offers login prompts on the virtual consoles independently of the display manager ([S-SRC-ETC]).

**State variables.**

| Variable | Values in the model | Meaning |
|---|---|---|
| `stage` | Off, BootLoader, Passphrase, Kernel, FilesystemCheck, SingleUser, Startup, SignIn, Session, Fallback, Console, UpgradeEnvironment, RecoveryEnvironment | The stage of the start |
| `encrypted` | False or true | Whether the system is installed with disk encryption |
| `filesystems` | Clean, Repairable, NotRepairable | The state that `fsck -p` finds |
| `upgradeKernel` | Absent, Executable, NotExecutable | The state of `/bsd.upgrade` |
| `scheduled` | A set of first-start steps | The steps that the next start executes |
| `done` | A set of first-start steps | The steps that have recorded their completion |
| `helper` | Running, Failed, Disabled | The state of the Privileged Helper |
| `display` | Running, Failed | The state of the display manager |
| `sessionConfiguration` | Intact, Broken | The session configuration of the account |
| `interrupted` | None, or the record of an operation of WF-04, WF-05, or WF-06 | An operation that an earlier run left unfinished |

**Permitted transitions.**

| Transition | From | Guard | To, and effect |
|---|---|---|---|
| `PowerOn` | Off | None | BootLoader |
| `AskPassphrase` | BootLoader | `encrypted` is true. | Passphrase |
| `PassphraseAccepted` | Passphrase | The passphrase is correct. | Kernel |
| `PassphraseRejected` | Passphrase | The passphrase is wrong. | Passphrase |
| `LoadKernel` | BootLoader | `encrypted` is false. | Kernel |
| `LoadUpgradeKernel` | BootLoader or Passphrase | `upgradeKernel` is Executable, and the disk is readable. | UpgradeEnvironment. `upgradeKernel` is NotExecutable. The continuation is WF-06, step U4. |
| `LoadFails` | BootLoader or Passphrase | No kernel can be loaded. | BootLoader |
| `StartMedia` | Off | The user starts the installation media. | RecoveryEnvironment |
| `CheckFilesystems` | Kernel | None | FilesystemCheck |
| `CheckPasses` | FilesystemCheck | `filesystems` is Clean or Repairable. | Startup. `filesystems` is Clean. |
| `CheckFails` | FilesystemCheck | `filesystems` is NotRepairable. | SingleUser |
| `ManualCheck` | SingleUser | The administrator follows the documented procedure. | Off, with `filesystems` Clean, or RecoveryEnvironment when the procedure does not repair the filesystem |
| `RunFirstStart` | Startup | `scheduled` is not empty. | Startup. Each scheduled step runs, records its completion in `done`, and is removed from `scheduled`. |
| `StartServices` | Startup | None | SignIn if `display` is Running. Console otherwise. `helper` takes any of its values. |
| `AcceptSignIn` | SignIn | The credentials are accepted, and `sessionConfiguration` is Intact. | Session |
| `SessionFails` | SignIn | `sessionConfiguration` is Broken. | SignIn. The fallback session is selectable. |
| `StartFallback` | SignIn | The user selects the fallback session by the documented method. | Fallback |
| `Recover` | RecoveryEnvironment | The user selects the repetition of an upgrade, a new installation, or the shell. | The continuation is WF-06, WF-01, or a manual procedure. |
| `PowerLoss` | Any | None | Off. `filesystems` takes any value. A first-start step that was running is in `scheduled` if I4 holds. |

**Invariants.**

| ID | Invariant | Derives from |
|---|---|---|
| I1 | No transition from BootLoader to SignIn has a guard that depends on `helper` or on a program that the project authors. With `helper` Failed or Disabled, SignIn and Session are reachable. | NFR-REL-003, AR-8 |
| I2 | With `encrypted` true, no stage after BootLoader is reached without `PassphraseAccepted`. | NFR-SEC-008 |
| I3 | `LoadUpgradeKernel` occurs at most once for each time that `upgradeKernel` became Executable. | Fact 3, NFR-REL-001 |
| I4 | A first-start step that is not in `done` is in `scheduled` at every start. A script that runs from `/etc/rc.firsttime` schedules its next run before its first change and removes that schedule after its last step. | NFR-REL-001, fact 6 |
| I5 | A first-start step that runs again after its completion or after an interruption produces the same state. | NFR-REL-004 |
| I6 | Every stage other than Session has a transition toward Session or toward a stage whose recovery procedure the user guide documents: Passphrase, SingleUser, Console, Fallback, and RecoveryEnvironment. | FR-DSK-010, FR-BKP-008 |
| I7 | A value of `interrupted` other than None persists across starts until the workflow that wrote it has handled it. No start discards it. | FR-SWM-006, FR-UPD-013 |
| I8 | The recovery environment writes to no internal disk before an action of the user. | FR-INS-005 |
| L1 | With `filesystems` Clean or Repairable, `upgradeKernel` not Executable, and a correct passphrase where one is required, every start reaches SignIn or Console. | NFR-REL-003 |

**Preconditions and postconditions.** A start has no precondition other than a disk that the firmware can read. In the stage Session, the following hold: every first-start step is in `done` or in `scheduled`, the filesystems have been checked, and an interrupted operation is presented to an administrator when the Update Manager is opened ([KOS-ARC-06](../architecture/packages-updates.md), section 10.1).

**Failure conditions.**

| Condition | Stage reached | Recovery path |
|---|---|---|
| The disk passphrase is wrong. | Passphrase | Entry of the correct passphrase. Without it the data cannot be read, which is the purpose of disk encryption and is stated to the user when the passphrase is set (FR-INS-009). |
| No kernel can be loaded. | BootLoader | Start of the installation media and the recovery environment. |
| The filesystem check cannot repair a filesystem. | SingleUser | The documented manual check, then a restart. If it does not succeed, the recovery environment and a restore from backup. |
| The upgrade environment did not finish. | A mixture of two releases | The recovery environment repeats the upgrade of the base system (WF-06). |
| The Privileged Helper fails or is disabled. | SignIn | The components show the state of the system and offer no administrative change (KOS-SEC-03, section 5.9). The tools of the base system remain usable. |
| The display manager or the X server fails. | Console | Login on a virtual console. The Hardware Report runs there (FR-TRB-004). |
| The session of the account does not start. | SignIn | The fallback session (FR-DSK-010). |
| A first-start step fails or is interrupted. | SignIn | The step stays scheduled (I4) and its failure is recorded. |

**Recovery guarantee.** A loss of power at any stage leaves a system that starts again through the same sequence, with the filesystem check of the baseline release. No start depends on a component that the project authors. Every failure stage has a documented path to a session or to the recovery environment. The workflow gives no protection that the baseline release does not give: on a system without disk encryption, a person at the console reaches a root shell through single-user mode (fact 5), and on any system a person at the console can start another kernel or other media (fact 1). These limits are part of the threat model ([KOS-SEC-01](threat-model.md)).

**Verification methods.**

| Property | Method | Means |
|---|---|---|
| I3, I4, I6, I7, L1 on the model | M | TLC, for the configuration below |
| I1 | T | A start with each project daemon disabled, and with all of them disabled (NFR-REL-003) |
| I2 | T | A start of an encrypted installation without the passphrase and with a wrong passphrase |
| I4, I5 | T | Power removed during each first-start step, followed by a start and a comparison with an uninterrupted first start |
| I6 | T, I | A filesystem that `fsck -p` does not repair, a broken session configuration, and a display manager that does not start, each in the virtual reference machine. Inspection of the user guide for each recovery procedure. |
| I8 | T | Comparison of the internal disk before and after a start of the media without an action |
| Start on physical computers | D | Qualification item Q-BOOT ([KOS-OPS-03](../operations/hardware-qualification.md)) |

**Model configuration and assumptions.** The minimum configuration has both values of `encrypted`, the three values of `filesystems` and of `upgradeKernel`, two first-start steps, every value of `helper`, `display`, and `sessionConfiguration`, one interrupted operation, and at most two `PowerLoss` transitions.

- A1. The boot loader, the filesystem check, and the startup script behave as facts 1 to 7 state. Each fact is re-verified for every baseline release by the baseline conformance suite.
- A2. A filesystem that `fsck -p` reports as repaired contains every file that was synchronized to storage before the interruption. This is a property of the filesystem of the baseline release and is outside the model.

### 6.5 WF-04 Package installation and removal

**Scope.** The operations OP-11 and OP-12, requested from the software view of the Update Manager (KC-04) and performed by the Privileged Helper (KC-08) with `pkg_add(1)` and `pkg_delete(1)` ([KOS-ARC-06](../architecture/packages-updates.md), section 9). The trust boundaries are TB-2 and TB-3. The stated target is the set of installed packages. The package database of the baseline release is the only record of that set (AR-3).

**State variables.**

| Variable | Values in the model | Meaning |
|---|---|---|
| `phase` | Idle, Pending, Authorized, Repairing, Journaled, Running, SignerCheck, ReadBack, Reported, RepairNeeded | The step of the workflow |
| `request` | Install or remove, with a set of package names | The request |
| `database[p]` | Absent, Installed, Partial, for each package `p` | The package database |
| `signer[p]` | The key that the package tools recorded for an installed package | The signer annotation of the package |
| `journal` | None, or the open record of an operation | The journal of the helper (KOS-ARC-06, section 10.1) |
| `result[p]` | None, Installed, Removed, NotChanged, FailedVerification, Failed | The result reported for each name |

**Permitted transitions.**

| Transition | From | Guard | To, and effect |
|---|---|---|---|
| `Request` | Idle | The view sends OP-11 or OP-12 with 1 to 20 names. | Pending |
| `Refuse` | Pending | A check of WF-08 fails, a name violates the syntax, a name to install is absent from the listing of the repository that its prefix selects, or a name to remove is not installed. | Idle. Nothing changes. |
| `Authorize` | Pending | The checks of WF-08 for a class B operation pass. No other operation is running. | Authorized |
| `Repair` | Authorized | `journal` is open, or a package is Partial. | Repairing, then Authorized. The helper runs `pkg_check(8)` with the option that removes invalid package information, installs again the items of the interrupted operation that the database no longer contains, and closes the old record. |
| `OpenJournal` | Authorized | No interrupted operation is recorded. | Journaled. The helper appends the start record. |
| `RunTool` | Journaled | None | Running. The helper starts the tool with the validated names, the package path of the request, and an environment that it constructs. |
| `ToolEnds` | Running | The tool has ended. | SignerCheck for an installation. ReadBack for a removal. |
| `CheckSigners` | SignerCheck | None | ReadBack. The helper compares the signer of every installed package, and not only of those that the run installed, with the key expected for its name (KOS-ARC-06, section 3.2, rule 5). |
| `ReadBack` | ReadBack | The consistency check passes. | Reported. `result` is computed from the database. The helper appends the end record. |
| `ConsistencyFails` | ReadBack | The consistency check fails. | RepairNeeded. `journal` stays open. |
| `Detect` | Idle | `journal` is open, or a package is Partial. | RepairNeeded |
| `Disconnect` | Any | The view ends or closes its connection. | The same state. The operation continues to Reported, and its result is in the update history. |
| `PowerLoss` | Any | None | Idle after the next start. `journal` keeps its value. Each package of a running operation takes a value of the set that A4 states. |

**Invariants.**

| ID | Invariant | Derives from |
|---|---|---|
| I1 | The tool is started only with names that passed validation, and each name is requested from the repository that its prefix selects: a name that begins with `kulea-` from the kulea package repository, every other name from the OpenBSD repository. | FR-SWM-005, NFR-SEC-012 |
| I2 | No transition sets `TRUSTED_PKG_PATH`, passes the definition that admits unsigned packages, or answers a question of a tool. | FR-SWM-004, NFR-SEC-004 |
| I3 | A package whose signature fails verification does not become Installed. Its result is FailedVerification. | FR-SWM-004 |
| I4 | The state Running is entered only with an open journal record. A record is closed only in `ReadBack` and in `Repair`. | FR-SWM-006 |
| I5 | `result[p]` is Installed only if `database[p]` is Installed and `signer[p]` is the expected key. It is Removed only if `database[p]` is Absent. | NFR-REL-006 |
| I6 | A signer other than the expected key yields FailedVerification and a log record. | KOS-ARC-06, section 3.2 |
| I7 | A package that an installed package requires is not removed. | FR-SWM-003 |
| I8 | At most one operation of WF-04, WF-05, and WF-06 is running. | KOS-SEC-03, section 5.9 |
| I9 | An open journal record or a Partial package leads to RepairNeeded when the helper starts and when the Update Manager is opened. The next package operation begins with `Repair`. | FR-SWM-006 |
| I10 | No variable of the workflow other than the journal holds a copy of the set of installed packages. | AR-3 |
| L1 | Every run reaches Reported or RepairNeeded when the tool terminates. | NFR-REL-001 |
| L2 | From RepairNeeded, `Repair` and a new run reach Reported with a database that passes the consistency check. | NFR-REL-001 |

**Preconditions and postconditions.** The preconditions are the guards of `Authorize` and `RunTool`. In the state Reported, every requested name has a result, the result of each name agrees with the package database, the journal record is closed, and the update history contains the run.

**Failure conditions.**

| Condition | Detected by | Outcome | Package database |
|---|---|---|---|
| A name is invalid or not offered by its repository. | Helper | `Refuse` | Unchanged |
| The requester is not authorized. | Helper | `Refuse` | Unchanged |
| The signature of a package fails verification. | `pkg_add(1)` | Reported, FailedVerification | The package is not installed (A1). |
| A filesystem is read-only or has not enough space. | `pkg_add(1)`, before it installs the package ([S-SRC-PKG-VSTAT]) | Reported, Failed | Unchanged for that package |
| The network is lost during retrieval. | Tool error | Reported, Failed | Unchanged for the items not yet installed |
| A package to remove is required by another package. | `pkg_delete(1)` (A2) | Reported, NotChanged, with the packages that require it | Unchanged |
| The signer of an installed package is not the expected key. | Helper | Reported, FailedVerification | The package is installed. The check detects and does not prevent. |
| The tool reports success and the database differs from the request. | Helper | Reported, Failed | As read back |
| Power is lost or the tool is terminated. | Journal, `partial-` entries | RepairNeeded | Stated by A4 |

**Recovery guarantee.** A refused request changes nothing. A run that fails without interruption leaves a package database that passes the consistency check, and the result names every item that was not installed or removed. After an interruption, the open journal record and the entries that `pkg_add(1)` marks as partial identify the operation. The repair removes invalid package information with `pkg_check(8)`, which OpenBSD documents as the tool "to recover after a catastrophic system failure in the middle of" a package operation ([S-MAN-PKG-CHECK]), and installs again what the database no longer contains. The workflow does not make a package operation atomic: between an interruption and the repair, an application whose package was being replaced can be unusable. Home directories are outside the stated target and are not written by the workflow. After a loss of power the guarantee is not established: assumptions A3 and A4 below state what VT-007 found.

**Verification methods.**

| Property | Method | Means |
|---|---|---|
| I1 to I10, L1, L2 on the model | M | TLC, for the configuration below |
| Name validation | R, B | Parameter validators (section 4.3) |
| I2 | I, T | Inspection of the invocation table of the helper. A test that records the argument vector and the environment of every started tool. |
| I3 | T | A package changed by one octet, an unsigned package, and a package signed with a key that is not a trust anchor, in a test repository |
| I5 | T | The tool replaced by a stub that ends successfully without a change (NFR-REL-006) |
| I6 | T | A package under an official name signed with a key of the project, in a test repository |
| I7 | T | A removal request for a package that the desktop profile requires |
| Recovery guarantee | T | Power removed during an installation and during a removal ([KOS-SEC-05](verification-testing.md), section 6) |
| Conformance of the helper to the model | T, I | Trace tests and review |

**Model configuration and assumptions.** The minimum configuration has three packages, of which one is a kulea package and one is required by the two others, two repositories, one package with a failing signature, one package with an unexpected signer, two requests, and at most two `PowerLoss` transitions.

- A1. `pkg_add(1)` verifies the signature of a package before it decompresses and unpacks it, and rejects unsigned packages by default ([S-MAN-PKG-ADD]). VT-007 and VT-010 show a limit: a package with changed content can be unpacked in part before it is refused. `pkg_add(1)` then reports a premature end of the archive and not a signature, and leaves an entry `partial-` with files (KOS-ARC-06, section 4.6; KOS-ARC-05, section 3.5).
- A2. `pkg_delete(1)` does not delete a package that other installed packages require ([S-MAN-PKG-DELETE]).
- A3. After an interruption, `pkg_check(8)` leaves a package database that passes its own checks ([S-MAN-PKG-CHECK]). VT-007 shows that this does not hold in general: on the state that a loss of power during an update had left, the database did not pass the check after the repair. On the state after an interrupted installation it did (record of VT-007, row XR-2).
- A4. An interruption leaves each package of the running operation absent, installed, or recorded as partial. VT-007 shows that this does not hold after a loss of power: packages stayed listed as installed with files that were neither the old nor the new ones, and none was recorded as partial (record of VT-007, rows XK-4 to XK-7). Under `PowerLoss` the model therefore does not describe the system, and the recovery guarantee of this workflow is not established (KOS-ARC-06, section 10.5).

### 6.6 WF-05 Routine update

**Scope.** The check (OP-01, class A), the installation of updates (OP-10, class B), and the reverting of a base patch (OP-38, class C), as designed in KOS-ARC-06, section 4. The components are the Update Manager (KC-04), the Session Agent (KC-09), and the Privileged Helper (KC-08). The stated target is the set of base patches, system databases, packages, and firmware of the installed release.

**State variables.**

| Variable | Values in the model | Meaning |
|---|---|---|
| `phase` | Idle, Checked, Installing, Reported, RepairNeeded | The state of the workflow, with the names of KOS-ARC-06, section 4.1 |
| `step` | None, 1a, 1b, 2, 3, 4 | The step of the installation: base patches, system databases, official packages, kulea packages, firmware |
| `available` | A set of items for each category | The result of the last check |
| `approved` | None, or a set of categories | The categories that an administrator approved |
| `system` | For each item: NotInstalled, Installed, Partial | The state of the system, as the tools report it |
| `stepResult[s]` | None, Done, Failed, Deferred, Skipped | The result of each step |
| `journal` | None, or the open record of a run | The journal of the helper |
| `relink` | Idle, Running | The kernel relink that follows every system start |
| `stored` | The result of a check with its time | The copy that the requesting component keeps for display |

**Permitted transitions.**

| Transition | From | Guard | To, and effect |
|---|---|---|---|
| `Check` | Idle, Checked, Reported | The limit for OP-01 allows a new check. | Checked. `available` and `stored` are set. `system` is unchanged. |
| `Approve` | Checked | The checks of WF-08 for a class B operation pass. No other operation is running. No interrupted operation is recorded, or `Repair` has run. | Installing, with `step` 1a. The helper appends the start record. |
| `RunStep` | Installing | The category of the step is approved and has an item, and the precondition of the step holds (KOS-ARC-06, section 4.4). | Installing. The tool of the step runs. |
| `SkipStep` | Installing | The category of the step is not approved or has no item. | Installing, with the next step. `stepResult` is Skipped. |
| `DeferStep` | Installing, step 1a | `relink` is Running after the bounded wait. | Installing, with the next step. `stepResult` is Deferred. |
| `RunAgain` | Installing, step 1a | `syspatch(8)` ended with exit status 2, and the read-back still lists a patch. | Installing. The tool runs a second time. |
| `StepSucceeds` | Installing | The read-back of the step shows no pending item. | Installing, with the next step. `stepResult` is Done. |
| `StepFails` | Installing | The tool reported a failure, and the consistency check passes. | Installing, with the next step. `stepResult` is Failed. |
| `StepBreaks` | Installing | The consistency check fails. | RepairNeeded. `journal` stays open. |
| `Finish` | Installing, after step 4 | Every step has a result. | Reported. The result of each item is computed from the state before and after its step. The helper appends the end record and the history entry. |
| `Revert` | Idle, Checked, Reported | The checks of WF-08 for a class C operation pass. | Reported. `syspatch -r` reverts the most recently installed patch, and the read-back finds it among the available patches again. |
| `Repair` | RepairNeeded | An administrator requests the repair or a new operation. | Idle, by the repair of WF-04 and the consistency check of the base patches. |
| `PowerLoss` | Any | None | Idle after the next start. `journal` keeps its value. The items of the running step take a value of the set that A2 states. |

**Invariants.**

| ID | Invariant | Derives from |
|---|---|---|
| I1 | `Check` changes no item of `system`. | KOS-ARC-06, section 4.2 |
| I2 | The state Installing is entered only by `Approve`, which requires an administrator. | FR-UPD-005 |
| I3 | The steps run in the order 1a, 1b, 2, 3, 4. A step starts only when the preceding step has a result. | KOS-ARC-06, section 4.4 |
| I4 | An item whose verification fails is not installed, and the result names it. | FR-UPD-004 |
| I5 | A failed step with a passing consistency check does not prevent the following steps. | FR-UPD-017 |
| I6 | A failed consistency check ends the run in RepairNeeded. | FR-UPD-017 |
| I7 | The result of every item in Reported equals the state of `system` for that item. No result is taken from the output of a tool. | FR-UPD-006, NFR-REL-006 |
| I8 | The state Installing implies an open journal record. The record is closed only by `Finish` and by `Repair`. | KOS-ARC-06, section 10.1 |
| I9 | No guard and no result uses `stored` as the state of the system. | AR-3 |
| I10 | A step that runs again after its completion or after an interruption yields the same state of `system`. | NFR-REL-004 |
| I11 | Every tool runs with an environment that the helper constructs and that relaxes no verification (WF-07, I6). | NFR-SEC-004 |
| I12 | `Revert` changes the most recently installed base patch and nothing else. | FR-UPD-018 |
| L1 | Every run reaches Reported or RepairNeeded when the tools terminate. | NFR-REL-001 |
| L2 | From RepairNeeded, `Repair` and a new run reach Reported. | NFR-REL-001 |

**Preconditions and postconditions.** The preconditions are the guards of `Approve` and of each `RunStep`. In the state Reported, every approved item has a result that agrees with the system, the journal record is closed, the history contains the run, and the indication that a restart is required is derived from the system (KOS-ARC-06, section 4.5).

**Failure conditions.**

| Condition | Detected by | Outcome | System |
|---|---|---|---|
| The network is lost before or during a step. | Tool error | `StepFails` | The items of the step stay available. A later run installs them. |
| A base patch fails verification. | `syspatch(8)` | `StepFails`. The later patches of the run are not installed, because patches are installed in sequence. | Unchanged for these patches |
| A package or a firmware file fails verification. | `pkg_add(1)`, `fw_update(8)` | `StepFails` for the item | The item is not installed. |
| The kernel relink is running. | `syspatch(8)` refuses | `DeferStep` | Unchanged for base patches |
| The installation of a patch fails. | `syspatch(8)`, which reverts the patch from its rollback archive ([S-SRC-SYSPATCH]) | `StepFails` | The patch is not installed. |
| The package database fails the consistency check. | Helper | `StepBreaks` | RepairNeeded |
| A tool reports success and the read-back shows a pending item. | Helper | The item is reported as not installed. | As read back |
| Power is lost during a step. | Journal | RepairNeeded at the next start | Stated by A2 |

**Recovery guarantee.** A failure in one step affects the items of that step only. Items that were installed stay installed, and each installed patch or package is complete as far as the tools of the baseline release provide. After an interruption, the open journal record leads to the repair, and a new run installs what is missing, because every step is repeatable. After a loss of power this is not established (assumption A2 below). A base patch whose installation fails is reverted by `syspatch(8)`. The workflow does not revert a package update or a firmware update: OP-38 reverts the most recent base patch only.

**Verification methods.**

| Property | Method | Means |
|---|---|---|
| I1 to I12, L1, L2 on the model | M | TLC, for the configuration below |
| I1 | T | Comparison of the patch directories, the package database, and the firmware entries before and after a check |
| I4 | T | A patch archive, a package, and a firmware file, each changed by one octet, in a test mirror |
| I5, I6 | T | A failure injected in each step |
| I7 | T | Each tool replaced by a stub that ends successfully without a change |
| I10 | T, R | Each step executed twice, and each step interrupted and repeated |
| Interpretation of tool output | R, T | Property-based tests of the functions that interpret the output. Tests of the output formats in the baseline conformance suite. |
| Recovery guarantee | T | Power removed at each step boundary (KOS-SEC-05, section 6) |
| Conformance of the helper to the model | T, I | Trace tests and review |

**Model configuration and assumptions.** The minimum configuration has two base patches, one official package with one dependency, one kulea package, one firmware item, a verification failure, a tool failure, and a consistency failure in each step, a running relink, two runs, and at most two `PowerLoss` transitions.

- A1. Each tool verifies its artifacts before it installs them (KOS-ARC-06, section 3.1).
- A2. An interruption of a step leaves each item of that step not installed, installed, or partial. VT-007 shows that this does not hold for `pkg_add(1)` and `fw_update(8)` after a loss of power, except where the tool had replaced nothing yet and after `sync(8)` (record of VT-007, rows XK-1 to XK-9 and XF-1 to XF-3). The rows of VT-007 on a loss of power during `syspatch(8)` are run; their results are withheld for now ([KOS-OPS-05](../operations/maintenance-support.md), section 5.6). Under `PowerLoss` the model therefore does not describe the system, and the recovery guarantee of this workflow is not established (KOS-ARC-06, section 10.5).
- A3. Each tool installs only what is missing, so that a repeated step converges ([S-MAN-SYSPATCH], [S-MAN-PKG-ADD], [S-MAN-FW-UPDATE]). VT-007 shows it for each of the four tools where no power was lost (for a loss of power see A2): a second run installs nothing (record of VT-007, rows P-2, B-2, K-2, and F-2), and for `syspatch(8)`, `dbupdate(8)`, and `pkg_add(1)` a run after the cause of a failure is removed installs the rest (rows P-3, B-3, and K-3).
- A4. The check modes of the tools install nothing, so that no item changes its state by a check. VT-007 shows that `syspatch -c`, the dry run of `pkg_add(1)`, and `fw_update -n` change no path, and that `dbupdate -n` creates the directory `/var/dbupdate` and a file in it (record of VT-007, row M-2).

### 6.7 WF-06 Release upgrade

**Scope.** Operation OP-37, a class C operation and the destructive action DA-11, with the steps U1 to U9 of KOS-ARC-06, section 5.3. The components are the Update Manager (KC-04), the Privileged Helper (KC-08), and the completion script of the default configuration (KC-12). The mechanisms are `sysupgrade(8)`, the upgrade environment, `sysmerge(8)`, and the package tools of the baseline release. The stated target is the base system and all packages. The workflow has no return to the previous release.

**State variables.**

| Variable | Values in the model | Meaning |
|---|---|---|
| `recorded` | None, Requested, Armed, OfficialPackagesDone, KuleaPackagesDone, ConfigurationDone, Complete | The last step in the state file of the workflow (KOS-ARC-06, section 5.6) |
| `target` | None, or the release that follows the running release | The recorded target |
| `running` | Previous, Target, Mixed | The release of the installed base system |
| `upgradeKernel` | Absent, Executable, NotExecutable | The state of `/bsd.upgrade` |
| `sets` | Absent, Partial, Verified | The file sets in the download directory |
| `packages` | Previous, Mixed, Target | The series of the installed packages |
| `scheduled` | False or true | Whether the completion script runs at the next start |
| `network` | Up, Down | Whether a default route exists |
| `prerequisites` | Met, Unmet | The prerequisites of KOS-ARC-06, section 5.2 |

**Permitted transitions.**

| Transition | Step | From | Guard | To, and effect |
|---|---|---|---|---|
| `Request` | U1 | None | The checks of WF-08 for a class C operation pass. `prerequisites` is Met when the helper evaluates it. | Requested. `target` is the release that follows the running release. |
| `Stage` | U2 | Requested | `sysupgrade(8)` has ended without an error. | Armed. `sets` is Verified, and `upgradeKernel` is Executable. |
| `StageFails` | U2 | Requested | `sysupgrade(8)` has ended with an error. | Requested. The installed system is unchanged. |
| `Arm` | U3 | Armed | The staged upgrade is read back. | Armed. `scheduled` is true. The computer restarts. |
| `UpgradeBase` | U4 | Armed | The boot loader has loaded the upgrade kernel (WF-03). | Armed. `running` is Target. `upgradeKernel` is NotExecutable. |
| `StartTarget` | U5 | Armed | `running` is Target. | Armed. The base system merges its configuration and runs the first-start script. |
| `UpdateOfficialPackages` | U6 | Armed | `running` equals `target`. `network` is Up. | OfficialPackagesDone |
| `UpdateKuleaPackages` | U7 | OfficialPackagesDone | `network` is Up. | KuleaPackagesDone. `packages` is Target. |
| `ApplyConfiguration` | U8 | KuleaPackagesDone | None | ConfigurationDone |
| `CheckResult` | U9 | ConfigurationDone | Every installed package has a signer of the target series or is listed as having no version in the target release. The consistency check passes. | Complete. `scheduled` is false. |
| `Postpone` | U6 to U8 | Armed to ConfigurationDone | `network` is Down after the bounded wait, or a step failed. | The same state. `scheduled` is true. The start continues to the sign-in screen. |
| `Continue` | U6 to U9 | Armed to ConfigurationDone, with `running` equal to `target` | An administrator sends OP-37 in the form `continue`. | The next step |
| `NotPerformed` | U4 | Armed | `running` is Previous, and `upgradeKernel` is NotExecutable. | None. The installed system is unchanged, and the Update Manager reports that the upgrade did not take place. |
| `RecoverBase` | U4 | Armed, with `running` Mixed | The user repeats the upgrade of the base system from an installation kernel of the target release (KOS-ARC-05, section 7.5). | Armed. `running` is Target. |
| `PowerLoss` | Any | Any | None | The state that KOS-ARC-06, section 5.6, lists for the step. |

**Invariants.**

| ID | Invariant | Derives from |
|---|---|---|
| I1 | `target` is the release that immediately follows the running release at the time of `Request`. The request carries no version and no location. | FR-UPD-015 |
| I2 | `Request` occurs only with `prerequisites` Met. | FR-UPD-009 |
| I3 | Until `UpgradeBase`, `running` is Previous and `packages` is Previous. The workflow has changed only the staged sets, the upgrade kernel, the entry in the first-start script, and its state file. | NFR-REL-001 |
| I4 | `upgradeKernel` is Executable only if `sets` is Verified. | NFR-SEC-004 |
| I5 | `UpgradeBase` is attempted at most once for each `Stage` (WF-03, I3). | NFR-REL-001 |
| I6 | The steps U6 to U9 run in order, and only while `running` equals `target`. | KOS-ARC-06, section 5.3 |
| I7 | The state file changes only by atomic replacement at a transition and records only the target and the last completed step. Every other variable is read from the system. | AR-3 |
| I8 | After U5, every state has a transition toward Complete that needs no manual repair. | FR-UPD-013 |
| I9 | Every reachable state has a transition toward Complete or toward the documented recovery procedure. | NFR-REL-001 |
| I10 | Complete is recorded only by `CheckResult`. | FR-UPD-012 |
| I11 | `scheduled` is true in every state from Armed to ConfigurationDone at every start. The completion script schedules its next run before its first change (WF-03, I4). | NFR-REL-001 |
| I12 | No transition changes `running` from Target to Previous. | KOS-ARC-06, section 5.7 |
| I13 | The steps U6 to U8 yield the same state when they run again after completion or interruption. | NFR-REL-004 |
| L1 | From every state after U5, with `network` Up and without further `PowerLoss`, Complete is reached. | FR-UPD-013 |

**Preconditions and postconditions.** The precondition is the guard of `Request`. In the state Complete, the running release is the target release, every package is of the target series or is listed in the completion report, the consistency check has passed, and the configuration files that were not merged are recorded for presentation (KOS-ARC-06, section 5.5).

**Failure conditions.**

| Condition | State found | Continuation |
|---|---|---|
| A prerequisite is unmet. | None | The helper refuses the request. Nothing changes. |
| The list of the target release cannot be retrieved, or a set fails verification. | Requested | `StageFails`. A new request repeats U2. |
| An interruption during U2. | Requested, with the installed system unchanged | A new request repeats U2. |
| An interruption between U2 and the restart. | Armed, with `upgradeKernel` Executable | The next start performs U4. |
| An interruption during U4. | Armed, with `running` Mixed. The system is not relied on to start. | `RecoverBase`, the documented recovery procedure, with the sets that are still in the download directory. |
| U4 did not take place. | Armed, with `running` Previous and `upgradeKernel` NotExecutable | `NotPerformed` |
| No network at the first start. | Armed, with `running` Target | `Postpone`, then the next start or `Continue` |
| An interruption or a failure during U6, U7, or U8. | The last completed step | The next start or `Continue` |
| The check of U9 fails. | ConfigurationDone | The report names the packages concerned. The repair of WF-04 and `Continue` follow. |
| The graphical session of a partly upgraded system does not start. | The last completed step | The user guide gives the command that runs the completion script from the console. |

**Recovery guarantee.** Before the restart into the upgrade environment, every failure and every interruption leaves the installed system at the previous release, unchanged apart from the staged files. During U4, an interruption can leave a base system that is a mixture of two releases. This is the one state of the workflow that needs a manual procedure: the repetition of the base upgrade from an installation kernel of the target release, because the upgrade environment removes the upgrade kernel from the disk before it extracts the sets (KOS-ARC-05, section 7.5). After U5, every interruption is continued without manual repair, at the next start or from the Update Manager. VT-008 shows that this does not hold after a loss of power in step U6: the repeated step failed on damaged package records, in the two starts that were observed (KOS-ARC-06, section 5.6). Under `PowerLoss` in that step the model does not describe the system, and I8, I13, and L1 are not established for it. What the product offers in that state is not decided ([KOS-PMG-02](../project/decisions.md), section 7, matter 8). No step writes to a home directory. The download directory of `sysupgrade(8)` is the only location under `/home` that the workflow uses. The workflow offers no return to the previous release, which is why the confirmation presents the state of the backup before the request is sent (FR-UPD-010).

**Verification methods.**

| Property | Method | Means |
|---|---|---|
| I1 to I13, L1 on the model | M | TLC, for the configuration below |
| I2 | T | Each prerequisite unmet in turn |
| I3 | T | Comparison of the base system files and the package database before the restart |
| I4 | T | A file set changed by one octet in a test mirror. The upgrade kernel is not installed. |
| I8, I9, I11, recovery guarantee | T | Power removed at each step boundary from U2 to U9, without and with disk encryption (VT-006, then for every release) |
| Recovery from an interrupted U4 | T | The recovery workflow of the installation media completes the upgrade (FR-BKP-008). |
| The complete sequence | T, D | The upgrade rehearsal in the virtual reference machine and on the Tier 1 reference machines (VT-008, then for every release) |
| State file | R, T | Property-based tests of its reader and writer in the helper. Interrupted writes of the helper and of the completion script in the fault-injection test. |
| Conformance | T, I | Trace tests for the part in the helper. The completion script is a shell script and is tested by execution in a virtual machine and by review. |

**Model configuration and assumptions.** The minimum configuration has two releases, one official package, one kulea package, one package without a version in the target release, both values of `network`, each failure of the table, one `Continue`, and at most two `PowerLoss` transitions.

- A1. `sysupgrade(8)` verifies the file sets against the signed checksum list of the target release before it installs the upgrade kernel ([S-SRC-SYSUPGRADE]).
- A2. The boot loader starts the upgrade kernel once ([S-SRC-STAND-BOOT]).
- A3. The upgrade environment installs the sets from the local directory and schedules the configuration merge and the firmware update for the next start ([S-SRC-INSTALL-SUB]).
- A4. A base system left by an interrupted U4 is completed by repeating the upgrade. Established by VT-006.
- A5. `rc(8)` does not repeat an interrupted first-start script ([S-SRC-RC]). I11 therefore depends on the completion script and not on the baseline release.

### 6.8 WF-07 Trust anchor management and signature verification

**Scope.** Which keys an installed system trusts, how they arrive, how they change with a release series, and which check precedes the use of each artifact. The components are the default configuration (KC-12), which delivers the public keys of the project, the Privileged Helper (KC-08), the Update Manager (KC-04), and the release descriptor (KC-16). The trust boundary is TB-3. The stated target is the set of public key files in `/etc/signify`. The generation, storage, and use of private keys are procedures of [KOS-SEC-06](supply-chain.md) and are outside the model, which treats a private key as held by its publisher or by an adversary.

**State variables.**

| Variable | Values in the model | Meaning |
|---|---|---|
| `anchors` | A set of public keys, each with its owner, its type, and its release or series | The key files in `/etc/signify` |
| `series` | The installed release series | The series of the system |
| `holder[k]` | Publisher or Adversary, for each private key | Who can sign with the key |
| `presented` | An artifact with its class, its name, its signer, and the property intact or altered | What a repository, a mirror, or a medium presents |
| `accepted` | A set of artifacts | The artifacts that were installed or used |
| `sequence` | A number | The sequence number of the last accepted release descriptor |
| `relaxed` | False or true | Whether a tool was started with a setting that waives verification |

**Permitted transitions.**

| Transition | Guard | Effect |
|---|---|---|
| `InstallAnchors` | An installation (WF-01). The site set was verified with the media key of the image. | `anchors` holds the keys of OpenBSD from the file sets and the four keys of the project: the package key and the media key of the installed series and of the following series. |
| `Accept` | The tool of the artifact class verified the artifact with a key of `anchors` that the class admits (KOS-ARC-06, section 3.1). | The artifact is added to `accepted`. |
| `Reject` | The verification failed. | Nothing is installed or used. The result names the artifact. |
| `CheckSigner` | A package operation has ended. | A package whose recorded signer is not the key expected for its name is reported as a failed verification. |
| `AcceptDescriptor` | The signature verifies with the media key of the installed series, named explicitly. The series and the baseline of the descriptor are those of the system. Its sequence number is not lower than `sequence`. | `sequence` takes the number of the descriptor. |
| `Rollover` | A release upgrade (WF-06). The default configuration package of the new series was accepted with the package key of that series, which was in `anchors` before. | `anchors` holds the keys of OpenBSD of the new release, loses the keys of the project for the previous series, and gains those for the series after the next. `series` advances. |
| `Replace` | A routine update (WF-05) signed with the package key of the following series, after the disclosure of a key (KOS-SEC-06, section 9). | The affected key leaves `anchors`. |
| `AddBaseKeys` | `sysupgrade(8)` does not find the base key of the target release and accepts a key bundle that verifies with a key of `anchors` (KOS-SEC-06, section 3.3). | The base and firmware keys of the target release enter `anchors`. |
| `Present` | None. This is a transition of the environment. | `presented` is any artifact. Its signer is a key whose `holder` is the party that presents it. An intact artifact that was published earlier can be presented again. |

**Invariants.**

| ID | Invariant | Derives from |
|---|---|---|
| I1 | Every artifact in `accepted` was verified by the tool of its class with a key that was in `anchors` at that time and that the class admits. | NFR-SEC-004 |
| I2 | A key enters `anchors` only by `InstallAnchors`, `Rollover`, `AddBaseKeys`, or an accepted package of the project. No operation of the catalog has a key as a parameter, and no component of the project writes to `/etc/signify` outside the package tools. | KOS-SEC-06, section 3.1 |
| I3 | Every key of the project in `anchors` was delivered by the installation or by an artifact that was accepted with a key of the project of an earlier or the same series. | ADR-0020 |
| I4 | A release descriptor is accepted only with the media key of the installed series. A descriptor signed with any other key of `anchors` is rejected. | KOS-ARC-06, section 7.3 |
| I5 | `sequence` never decreases. | KOS-ARC-06, section 7.3 |
| I6 | `relaxed` is false in every reachable state. | NFR-SEC-004, FR-SWM-004 |
| I7 | Every accepted package whose signer is not the key expected for its name has a reported failed verification. | KOS-ARC-06, section 3.2 |
| I8 | After `Rollover`, `anchors` holds the keys of the project for the new series and for the series that follows it, and none for the previous series. | KOS-SEC-06, section 3.1 |
| I9 | An artifact whose verification failed is not in `accepted`. | FR-UPD-004 |
| I10 | With every `holder` equal to Publisher, every artifact in `accepted` was published by OpenBSD or by the project. | NFR-SEC-004 |

**Preconditions and postconditions.** The precondition of every use of an artifact is the guard of `Accept`. After `Accept`, the artifact is intact as signed. The verification states nothing about the content of the artifact beyond its origin and integrity.

**Failure conditions.**

| Condition | Detected by | Outcome |
|---|---|---|
| An artifact was altered, or is signed with a key that is not a trust anchor. | The tool of its class | `Reject` |
| A package is signed with a trust anchor that is not the key expected for its name. | The signer check | The package is installed, and the mismatch is reported and logged. `pkg_add(1)` accepts every package key of `/etc/signify` for every repository and name ([S-SRC-SIGNIFY], [S-SRC-PKG-PATH]). |
| An older descriptor, or a descriptor of another series, is presented. | The acceptance rules | Rejected. No upgrade offer is created. |
| No newer descriptor can be obtained. | The review date of the last descriptor | The Update Manager states that the maintenance status is not known. |
| An update that changes key files is interrupted. | WF-04, WF-05 | The design requires that a key file is complete, absent, or unreadable, so that in the last two cases the artifacts signed with that key are rejected. This is not established, and how the update is then completed is not decided (KOS-SEC-06, section 3.1). |
| A private key is disclosed. | Outside the workflow | The response of KOS-SEC-06, section 9. `signify(1)` has no mechanism to revoke a key and no expiry of keys ([S-MAN-SIGNIFY]). |

**Recovery guarantee.** A failed verification leaves the system unchanged for the artifact concerned. An interrupted change of the key files is required to fail closed: a missing or unreadable key causes rejection. This is not established. No run interrupted the replacement, VT-007 found files after a loss of power that were neither the old nor the new ones, and how the key files are put back on a system that refuses the packages of the project is not decided (KOS-SEC-06, section 3.1). The workflow cannot recover from the disclosure of a private key by its own means. The public key stays a trust anchor on every system that does not install the update that removes it, and I10 does not hold for such a system.

**Verification methods.**

| Property | Method | Means |
|---|---|---|
| I1 to I10 on the model, with every private key held by its publisher | M | TLC, for the configuration below |
| Effect of a disclosed key | A, M | The model is checked again with one private key held by the adversary, once for each key type. The invariants that fail are recorded as the consequence of that disclosure in the threat model ([KOS-SEC-01](threat-model.md)). |
| I1, I9 | T | An altered artifact of each class in a test mirror and a test repository |
| I4, I5 | T, R | A descriptor signed with the package key, a descriptor of another series, a descriptor with a lower sequence number, and an altered descriptor. Property-based tests of the acceptance function. |
| I6 | I, T | Inspection of the invocation table of the helper. A test that records the argument vector and the environment of every started tool. |
| I7 | T | A package under an official name signed with a key of the project. VT-009 installed such a package with a test key, by name and as a dependency: `pkg_add(1)` accepted it without a message, and the installed packing list names its signer (rows S-4 and R-4). |
| I8 | T | The list of key files before and after the upgrade rehearsal |
| Handling of private keys | I | The records of the signing sessions (KOS-SEC-06, section 4.6) |

**Model configuration and assumptions.** The minimum configuration has three release series, the four key types of OpenBSD and the two key types of the project for each series that the model needs, one artifact of each class, intact and altered, one `Rollover`, one `Replace`, and the adversary configurations of the table.

- A1. Each tool verifies as KOS-ARC-06, section 3.1, states.
- A2. `pkg_add(1)` accepts a package that is signed with any package key in `/etc/signify`, for every repository and every name ([S-SRC-SIGNIFY], [S-SRC-PKG-PATH]). Observed by VT-009 (rows S-1 to S-4).
- A3. The package tools deliver and remove the key files of the project as KOS-SEC-06, section 3.1, specifies. VT-009 established it for key files that were not changed (rows T-1 and T-2). It does not hold in two cases: a changed key file of the previous series is kept and stays trusted, so that I8 then rests on the comparison of KOS-SEC-06, section 3.1, item 5; and the removal of the package removes every key of the project (row T-3).
- A4. A signature that verifies was made with the private key of the named public key. The cryptographic primitives of `signify(1)` are outside every result of this strategy.

### 6.9 WF-08 Privileged operation request

**Scope.** The authorization protocol of the Privileged Helper (KC-08) for every operation of its catalog: connection, eligibility, request, classification, authentication, validation, execution, read-back, and response ([KOS-SEC-03](privilege-trust.md), sections 4 and 5). The trust boundaries are TB-2 and TB-8. The effect of an operation on the system is specified by the operation and, for the operations of other workflows, by those workflows.

**State variables.**

| Variable | Values in the model | Meaning |
|---|---|---|
| `connection[c]` | Closed, Accepted, Ready, Pending, AwaitingAuthentication, Executing | The state of each connection |
| `peer[c]` | An account | The identity that the kernel reports for the peer |
| `sessionUser` | An account, or none | The local session user according to the session record |
| `administrators` | A set of accounts | The members of the group `wheel`, read at each decision |
| `pending[c]` | None, or a request with its operation and parameters | The request of a connection |
| `attempts[c]` | 0 to 3 | The authentication attempts for the pending request |
| `failures[a]` | 0 to 5, for each account | The consecutive failed authentications |
| `blocked[a]` | False or true | Whether authentication is refused for the account |
| `period[a]` | None, or active for a session | The class B authorization period |
| `busy` | None, or a connection | The connection whose operation is in execution |
| `limit[a, o]` | Open or closed | Whether the limit of a class A operation allows an execution |
| `log` | A sequence of records | The log records of the executor |

**Permitted transitions.**

| Transition | From | Guard | To, and effect |
|---|---|---|---|
| `Accept` | Closed | Fewer than 4 connections are open. | Accepted. The executor takes `peer[c]` from the kernel. |
| `RejectPeer` | Accepted | `peer[c]` is not `sessionUser`, or there is no session user. | Closed. No octet is read. A log record is written. |
| `StartParser` | Accepted | `peer[c]` is `sessionUser`. The protocol version of the client is that of the helper. | Ready. A request parser serves the connection. |
| `Receive` | Ready | The parser passes a well-formed request, and the executor finds the typed message valid. `peer[c]` is `sessionUser` at this time. | Pending |
| `Violation` | Ready, Pending, AwaitingAuthentication | A message violates the grammar, or a typed message fails the check of the executor. | Closed. `pending[c]` is dropped. A log record is written. |
| `RejectStale` | Ready, Pending, AwaitingAuthentication | `peer[c]` is not `sessionUser`. | Closed. `pending[c]` is dropped. A log record is written. |
| `RefuseClass` | Pending | The operation is of class B or C, and `peer[c]` is not in `administrators`. | Ready, with `refused-not-administrator` |
| `RefuseLimit` | Pending | The operation is of class A, and its limit is closed. | Ready, with `refused-limit` |
| `RequireAuthentication` | Pending | The operation is of class C, or of class B without an active period of `peer[c]` for the current session. `blocked` is false. | AwaitingAuthentication, with `authentication-required` |
| `AuthenticationSucceeds` | AwaitingAuthentication | BSD Authentication accepts the password of `peer[c]`. | Pending, marked as authorized. `failures` is 0. For class B, `period` becomes active. For class C, `period` is unchanged. |
| `AuthenticationFails` | AwaitingAuthentication | BSD Authentication rejects the password, or `blocked` is true. | AwaitingAuthentication while `attempts[c]` is below 3. Ready otherwise, with `authentication-failed` and `pending[c]` dropped. `failures` increases. At 5, `blocked` becomes true for 5 minutes. |
| `Validate` | Pending | `peer[c]` is `sessionUser`. The request is of class A within its limit, of class B within an active period, or marked as authorized. `busy` is none, or the operation is OP-07. Every rule of the operation holds against the state of the system. | Executing. `busy` is `c`. |
| `RefuseInvalid` | Pending | As for `Validate`, and a parameter fails its rule or the state of the system forbids the operation. | Ready, with `refused-invalid` or `refused-precondition`. Nothing changes. |
| `RefuseBusy` | Pending | `busy` is another connection, and the operation is not OP-07. | Ready, with `refused-busy` |
| `Complete` | Executing | The tools have ended, and the state was read back. | Ready, with `ok`, `failed`, or `failed-verification`. `busy` is none. A log record is written. |
| `Disconnect` | Any | The client closes the connection, or a time limit of the connection passes. | Closed. A pending request is dropped. An operation in execution continues to `Complete`. |
| `EndPeriod` | Any | 5 minutes have passed since the authentication, the session has ended, OP-05 suspends or hibernates the computer, or the helper restarts. | `period` is none. |
| `ChangeSession` | Any | The session record is removed or replaced. | `sessionUser` changes. Every period is none. |
| `PowerLoss` | Any | None | Every connection is Closed, every pending request is dropped, every period is none, and `failures` and `blocked` are reset. |

**Invariants.**

| ID | Invariant | Derives from |
|---|---|---|
| I1 | A request is performed only if the peer of its connection is the local session user when the connection is accepted, when the request is received, and when the request is validated. The executor therefore evaluates the session record for every request, in addition to the reading at the acceptance of a connection that KOS-SEC-03, section 6.2, specifies. Without this rule, a connection that stays in use outlasts the session in which it was accepted. | KOS-SEC-03, section 4.1, rule 1 |
| I2 | An operation of class B or C is performed only if the requester is an administrator when the request is validated. | NFR-SEC-011 |
| I3 | An operation of class C is performed only after a successful authentication of the requesting account for that request on that connection. Such an authentication authorizes one request and starts no period. | NFR-SEC-011 |
| I4 | An operation of class B is performed only after a successful authentication for that request, or within an active period of the same account and session. A period lasts at most 5 minutes and is not extended. | KOS-SEC-03, section 4.1 |
| I5 | The request that is performed after an authentication is the request that was pending when the authentication was required. No transition changes a pending request. | KOS-SEC-03, section 5.5 |
| I6 | An authentication uses the password of the requesting account only. | KOS-SEC-03, section 4.1 |
| I7 | No tool is started for a request before `Validate`. A refused request changes nothing. | NFR-SEC-012 |
| I8 | At most one operation other than OP-07 is in execution. The rules of an operation are evaluated against the state of the system in the same step that sets `busy`. | KOS-SEC-03, section 5.9 |
| I9 | `administrators` is never empty. OP-30 and OP-31 are refused when their target is the last administrator. | FR-ACC-003 |
| I10 | The response `ok` is sent only when the state read back equals the requested state. | NFR-REL-006 |
| I11 | Every request that reaches the executor has exactly one log record, and no record contains a secret. VT-012 showed that a single record at the end is lost when the helper ends during the request, and KOS-SEC-03, section 5.8, now requires a record at the acceptance and another with the result. The invariant and the transitions of the table do not state this yet. | FR-SEC-008 |
| I12 | After `Violation`, no request of that connection is performed. | NFR-SEC-012 |
| I13 | A pending request has at most three authentication attempts. After 5 consecutive failures of an account, authentication for that account is refused for 5 minutes. The account is not locked. | KOS-SEC-03, section 5.5 |
| I14 | A pending request of a closed connection is never performed. An operation in execution reaches `Complete` when its connection closes. | KOS-SEC-03, section 5.9 |
| I15 | A message on one connection changes no pending request, no authorization, and no response of another connection. Connections interact only through `busy`, through the limits, and through the authorization period of their account. | KOS-SEC-03, section 5.1 |
| L1 | Every request receives a response, or its connection is closed. | KOS-SEC-03, section 5.2 |
| L2 | After a restart of the helper or of the system, no period is active and no request is pending. | KOS-SEC-03, section 5.9 |

**Preconditions and postconditions.** The precondition of an execution is the guard of `Validate`. After `Complete` with `ok`, the state that the operation names has been read back from the system. After every other response, the response names the reason, and for `failed` and `failed-verification` it carries the state read back. For OP-05 the state read back is the exit status of the tool: `ok` then says that the request was passed on, not that the computer slept (KOS-SEC-03, section 5.9).

**Failure conditions.**

| Condition | Outcome |
|---|---|
| The peer is not the local session user. | `RejectPeer`. The connection is closed before a request is read. |
| A message violates the grammar. | `Violation`. The connection is closed. |
| The requester is not an administrator. | `refused-not-administrator` |
| The authentication fails, or the limit on failures applies. | `authentication-failed` |
| A parameter fails its rule, or the state of the system forbids the operation. | `refused-invalid` or `refused-precondition`. Nothing changes. |
| Another operation is running. | `refused-busy` |
| A tool reports an error. | `failed`, with the exit status and the state read back |
| A tool reports success, and the state read back differs. | `failed-verification` |
| The executor detects an inconsistency in its own state or in a message of a parser. | The request is refused, and the connection is closed. |
| A parser process ends abnormally. | The executor closes the connection. A pending request is dropped. |
| The helper is not running. | The components show the state of the system and offer no administrative change. |

**Recovery guarantee.** The protocol keeps no persistent state. Authorization periods, pending requests, failure counts, and limits are volatile. A restart of the helper or of the system discards them, and a discarded authorization is never replaced by a granted one. An operation that was in execution at an interruption is governed by the workflow of that operation: WF-02, WF-04 to WF-06, or WF-10. An operation that is performed by one tool of the base system outside these workflows, such as an account operation, has the interruption behavior of that tool, and the components read the resulting state from the system at their next start (AR-3).

**Verification methods.**

| Property | Method | Means |
|---|---|---|
| I1 to I15, L1, L2 on the model | M | TLC, for the configuration below |
| Request parser, parameter validators | B, R | Section 4.3. Fuzzing of the parser. |
| I1 | T | A connection from another account, from the same account after its session has ended, and without a session. A request on a connection that was accepted before the session ended. |
| I3, I4 | T | Two class C requests in sequence. A class B request within and after the period, after a suspend, after a restart of the helper, and in a new session. |
| I5, I12, I15 | R, T | Property-based tests of the executor state machine with generated sequences of messages on two connections |
| I7 | T | For each operation, a request with an invalid parameter. Stub tools record that none was started. |
| I9 | T | With one administrator, direct requests of OP-30 and OP-31 for that account. With two administrators, each changing the role of the other in turn. |
| I10 | T | Each tool replaced by a stub that ends successfully without a change (NFR-REL-006) |
| I11 | T, I | The log for each result code. Marker values as secrets. |
| No request data reaches a command interpreter | I | Source inspection (NFR-SEC-012) |
| Conformance of the executor to the model | T, I | Trace tests and review |

**Model configuration and assumptions.** The minimum configuration has two administrators and one standard account, two connections, one change of the session, one operation of class A with a limit, one of class B, one of class C, the operations OP-05, OP-07, OP-30, and OP-31, both outcomes of every authentication, time abstracted to the events "limit elapsed", "period ended", and "refusal of authentication ended", one restart of the helper, and one `PowerLoss`.

- A1. `getpeereid(3)` returns the user ID of the peer of a local socket ([S-MAN-GETPEEREID]).
- A2. BSD Authentication accepts the password of the named account only ([S-MAN-BSDAUTH]). VT-012 shows its use from a daemon without a terminal, for the password of the requester only (record of VT-012, row D-3).
- A3. The session record is written and removed as KOS-SEC-03, section 6.2, specifies. VT-012 shows it (rows R-1 to R-6), with two limits: the setup program does not run when an account is signed in automatically, and after an abnormal end of `xenodm(1)` the record stays until the session is signed out (KOS-SEC-03, sections 6.2 and 6.3).
- A4. A request parser influences the executor only through typed messages. This rests on the separation of the processes and on `pledge(2)` ([S-MAN-PLEDGE]). VT-012 shows for its prototype that the kernel ends a parser that opens a file, makes a socket, or forks (row D-5).

### 6.10 WF-09 Backup and restore

**Scope.** Backup (KC-06) operates the packaged backup engine as the signed-in user and writes to an encrypted repository on removable storage (ADR-0029). The trust boundary is TB-5. The stated target of a backup run is the repository on the selected storage. The stated target of a restore is the set of selected paths. The workflow uses no privileged operation.

**State variables.**

| Variable | Values in the model | Meaning |
|---|---|---|
| `phase` | Idle, Preparing, Writing, SnapshotWritten, Verifying, Tagging, Complete, Failed, Interrupted, Restoring | The stage of a run, with the stages of ADR-0029, rule 5 |
| `storage` | Absent, Present, Full, Corrupting | The removable storage |
| `snapshots` | A set of snapshots, each with the properties "all files read" and "carries the completion tag" | The content of the repository |
| `locks` | None, Stale | Locks that a run left in the repository |
| `lastCompleted` | None, or a snapshot | What Backup presents as the last completed backup |
| `passphrase` | NotHeld, Held | Whether Backup holds the passphrase of the repository in memory |
| `path[f]` | Absent, Existing, Restored, for each selected path | The target of a restore |

**Permitted transitions.**

| Transition | From | Guard | To, and effect |
|---|---|---|---|
| `Start` | Idle | `storage` is Present. The repository exists, or the user creates it and sets its passphrase. The space check passes. | Preparing. `passphrase` is Held. |
| `BeginWrite` | Preparing | The engine accepts the passphrase. | Writing |
| `SnapshotStored` | Writing | The engine reports that every selected file was read and that the snapshot is stored. | SnapshotWritten. The new snapshot carries no completion tag. |
| `ReadIncomplete` | Writing | The engine reports a snapshot in which a selected file was not read. | Failed. The snapshot carries no completion tag. |
| `BeginVerify` | SnapshotWritten | None | Verifying. The engine reads the stored data of the new snapshot. |
| `VerifySucceeds` | Verifying | The check reports no error. | Tagging |
| `VerifyFails` | Verifying | The check reports an error. | Failed. The snapshot carries no completion tag. |
| `SetTag` | Tagging | None | Complete. The new snapshot carries the completion tag. `lastCompleted` is the new snapshot. |
| `Interrupt` | Writing, SnapshotWritten, Verifying, Tagging | The storage is removed, power is lost, or the engine is terminated. | Interrupted. `locks` can be Stale. The new snapshot has a state of the set that A2 states. |
| `Resume` | Interrupted | `storage` is Present. | Idle. Backup removes stale locks and offers to repeat the run. It performs no repair of the repository. |
| `Restore` | Idle | The user selects a snapshot and paths. The engine accepts the passphrase. | Restoring |
| `WritePath` | Restoring | The path is Absent, or the user confirmed the overwriting of existing files (DA-13). | Restoring. The path is Restored. |
| `RestoreEnds` | Restoring | Every selected path was handled. | Idle. The report names every path that was not restored. |
| `Remove` | Idle | The user removes a snapshot or a repository by an explicit action (DA-14). | Idle. The snapshot is deleted. |

Every transition that leaves a run or a restore sets `passphrase` to NotHeld.

**Invariants.**

| ID | Invariant | Derives from |
|---|---|---|
| I1 | A snapshot carries the completion tag only if the engine reported that every selected file was read and the verification of its stored data succeeded. | FR-BKP-003 |
| I2 | `lastCompleted` is none or a snapshot with the completion tag. A snapshot without the tag is presented as not verified. | FR-BKP-004 |
| I3 | No transition other than `Remove` deletes or changes a snapshot that carries the completion tag. | FR-BKP-004 |
| I4 | After an interruption, Backup removes stale locks and performs no other change of the repository. | ADR-0029, rule 6 |
| I5 | `passphrase` is Held only during a run or a restore. The passphrase reaches the engine through a pipe and is not stored. | NFR-SEC-007 |
| I6 | A restore overwrites an existing file only after the confirmation of the user. | FR-BKP-005 |
| I7 | No transition requests an operation of the Privileged Helper. | ADR-0029, rule 1 |
| I8 | A run does not start when the space check fails. | NFR-REL-005 |
| I9 | A snapshot is deleted only by `Remove`. | NFR-USA-003 |
| L1 | Every run reaches Complete, Failed, or Interrupted. From Interrupted, `Resume` and a new run reach Complete when the storage is present and intact. | NFR-REL-001 |

**Preconditions and postconditions.** The preconditions are the guards of `Start` and `Restore`. In the state Complete, the new snapshot carries the completion tag, its stored data were read back, and Backup reports its date and size. After `RestoreEnds`, every selected path is restored or named in the report, and no existing file was overwritten without confirmation.

**Failure conditions.**

| Condition | Detected by | Outcome | Earlier completed backups |
|---|---|---|---|
| The storage is removed, or power is lost, during a run. | Engine error, or the next start of Backup | `Interrupt` | Unchanged (A1) |
| The storage is full. | Space check, or engine error | The run does not start, or `Interrupt` | Unchanged |
| The storage corrupts written data. | Verification | `VerifyFails` | Unchanged, as far as the corruption does not affect them |
| A selected file cannot be read or changes during the run. | Engine report | `ReadIncomplete` | Unchanged |
| The passphrase is wrong. | Engine | The run or the restore does not start. | Unchanged |
| The target of a restore has not enough space. | Space check, or engine error | The report names the paths that were not restored. | Unchanged |
| The passphrase is lost. | None | The backup cannot be read. The interface states this when the passphrase is set. | Not readable |

**Recovery guarantee.** After an interruption at any stage of a run, every earlier completed backup on the same storage restores completely without a repair of the repository, and the interrupted run is not presented as complete. Repeating the run produces a new snapshot. The property rests on the repository format of the engine, in which files are written once and are not modified, and in which a snapshot is written only at the successful end of a backup ([S-RESTIC-DESIGN], [S-RESTIC-MANUAL]). The workflow gives no protection against the loss or the destruction of the storage itself.

**Verification methods.**

| Property | Method | Means |
|---|---|---|
| I1 to I9, L1 on the model | M | TLC, for the configuration below |
| I1 | T | Storage that corrupts one written block. Backup reports a verification failure and no completion. |
| I2, I3, recovery guarantee | T | A second run interrupted at each stage by removal of the storage and by removal of power, followed by a complete restore of the first run (VT-040, then for every release) |
| I5 | T, I | Marker values as passphrase, searched for in argument lists, environments, and files |
| I6 | T | A restore over existing files without and with confirmation |
| Restore content | T | Comparison of restored content with the source of the reference data set |
| Restore without kulea OS | T, D | A restore on an OpenBSD installation without kulea packages (FR-BKP-006) |
| Conformance of Backup to the model | T, I | Trace tests and review |

**Model configuration and assumptions.** The minimum configuration has two runs, one earlier completed snapshot, every value of `storage`, an interruption in each stage, one restore with an existing path, one `Remove`, and at most two interruptions.

- A1. An interrupted run of the engine does not change the files of earlier snapshots ([S-RESTIC-DESIGN], [S-RESTIC-MANUAL]). Observed by VT-040.
- A2. After an interruption, the new snapshot is absent, or present without the completion tag, or, for an interruption in the stage Tagging, present with or without the tag. No other snapshot is affected. Established by VT-040.
- A3. The check of the engine detects stored data that differ from what was written. Observed by VT-040.

### 6.11 WF-10 Configuration change with rollback

**Scope.** Every direct write of the Privileged Helper (KC-08) to a managed configuration file (NFR-REL-002, KOS-SEC-03, section 5.9). The files, their validation, their activation, and their rollback are listed in [KOS-ARC-08](../architecture/configuration.md), section 4.1, and the write sequence in its section 4.2. Settings (KC-05) and other components request the changes. The stated target is one managed configuration file. A change that is made only through a tool of the base system, such as `rcctl(8)` and the account tools, is outside the write sequence: the tool replaces its files itself, and the helper reads back the result. The replacement of this workflow is also the mechanism of the state files that the helper replaces atomically.

The mechanism rests on three documented properties of the baseline release. `rename(2)` "guarantees that if to already exists, an instance of to will always exist, even if the system should crash in the middle of the operation". `fsync(2)` "causes all modified data and attributes of fd to be moved to a permanent storage device" ([S-MAN-RENAME]). With the default mount options, the metadata of a filesystem are written synchronously ([S-MAN-MOUNT]).

**State variables.**

| Variable | Values in the model | Meaning |
|---|---|---|
| `phase` | Idle, Validated, Recognized, Staged, Checked, Replaced, Activating, Committed, RollingBack, RolledBack, Failed | The step of the write sequence |
| `file` | Previous, New | The content at the path of the configuration file |
| `staged` | None, Partial, Complete | The temporary file in the same directory |
| `held` | None, Previous | The previous content in the memory of the executor |
| `active` | Previous, New, Neither | The configuration that the consuming program uses |
| `result` | None, `ok`, a refusal, `failed`, `failed-verification` | The response of the helper |

**Permitted transitions.**

| Transition | From | Guard | To, and effect |
|---|---|---|---|
| `Validate` | Idle | The parameters pass their rules (WF-08). | Validated |
| `RefuseInvalid` | Idle | A parameter fails its rule. | Idle, with a refusal. Nothing changes. |
| `Recognize` | Validated | The executor reads the present file and finds its content recognized (KOS-ARC-08, section 5), or the operation is the explicit replacement of OP-19. | Recognized. `held` is Previous. The explicit replacement first copies the replaced file to the directory for saved files. |
| `RefuseCustom` | Validated | The content of the present file is custom. | Idle, with a refusal. Nothing changes. |
| `Stage` | Recognized | None | Staged. The new content is computed from the present content and the change by a function without side effects. It is written to a temporary file in the same directory, with the owner and the mode of the target. |
| `StageFails` | Recognized | The write fails. | Idle, with `failed`. The temporary file is removed. `file` is unchanged. |
| `Check` | Staged | The base tool has no checking mode for the file, or its check accepts the temporary file. | Checked |
| `CheckFails` | Staged | The check of the base tool rejects the temporary file. | Idle, with a refusal. The temporary file is removed. `file` is unchanged. |
| `Replace` | Checked | `staged` is Complete. | Replaced. The temporary file is synchronized to storage with `fsync(2)` and put in place with `rename(2)`. `file` is New. |
| `Activate` | Replaced | None | Activating. The command of the file applies the change. |
| `ReadBackMatches` | Activating | The activation succeeded, and the state read back from the file and from the running system equals the new configuration. | Committed, with `ok`. `active` is New. `held` is None. |
| `ActivationFails` | Activating | The activation failed, or the state read back differs. | RollingBack |
| `RollbackSucceeds` | RollingBack | The previous content was written back by the same sequence and activated. | RolledBack, with `failed` or `failed-verification` and the name of the failed step. `file` is Previous. `active` is Previous. |
| `RollbackFails` | RollingBack | The restoration or its activation failed. | Failed, with `failed`. The response and the log state the content of the file and the active configuration. |
| `PowerLoss` | Any | None | Idle after the next start. `file` keeps its value. `held` is None. A temporary file can remain. `active` is the configuration that the start of the system applies from `file`. |
| `CleanUp` | Idle | The helper starts. | A temporary file that an interruption left behind is removed. It is never used as content. |

**Invariants.**

| ID | Invariant | Derives from |
|---|---|---|
| I1 | In every state, including every state after `PowerLoss`, the path of the configuration file holds the complete previous content or the complete new content. | NFR-REL-002 |
| I2 | `Replace` occurs only after `Validate`, `Recognize`, and `Check`. | NFR-REL-002 |
| I3 | A file whose content is custom is changed by no transition other than the explicit replacement of OP-19, which keeps a copy of the replaced file. | NFR-CMP-006 |
| I4 | `Replace` occurs only when the temporary file is complete and synchronized to storage. | NFR-REL-002 |
| I5 | `result` is `ok` only in Committed, where `file` is New and `active` is New. | NFR-REL-006 |
| I6 | In RolledBack, the file equals the previous content octet for octet, and `active` is Previous. | NFR-REL-002 |
| I7 | In Committed and RolledBack, `active` is the configuration of `file`. In Failed, the response states the difference. | NFR-REL-007 |
| I8 | The new content differs from the present content only in the lines that the operation manages. Every other line is kept octet for octet. | KOS-ARC-08, section 4.1 |
| I9 | At most one change is in progress. | KOS-SEC-03, section 5.9 |
| I10 | Applying a change to its own result yields the same content. | NFR-REL-004 |
| I11 | The previous content of a file that contains keys exists only in that file and in the memory of the executor. The temporary file has the mode of the target from its creation. | NFR-SEC-007 |
| I12 | No program reads a temporary file as configuration. Its name matches no name that a program of the base system reads, and the helper removes it at its start. | KOS-ARC-08, section 3.1 |
| L1 | Every change reaches Committed, RolledBack, or Failed when the tools terminate. | NFR-REL-001 |
| L2 | After `PowerLoss`, the system starts with the configuration of `file`, and `CleanUp` removes the temporary file. | NFR-REL-001 |

**Preconditions and postconditions.** The preconditions are the guards of `Validate`, `Recognize`, `Check`, and `Replace`. In Committed, the file holds the new content, the consuming program uses it, and no temporary file remains. In RolledBack, the file and the active configuration are the previous ones.

**Failure conditions.**

| Condition | Detected by | Outcome | File |
|---|---|---|---|
| A parameter fails its rule. | Helper | `RefuseInvalid` | Previous |
| The content of the file is custom. | Helper | `RefuseCustom`. The component presents the setting as configured by hand. | Previous |
| The base tool rejects the new content in its checking mode. | Helper | `CheckFails` | Previous |
| The filesystem is full or read-only. | Write error | `StageFails` | Previous |
| The activation fails, or the state read back differs. | Helper | Rollback | Previous after `RollbackSucceeds` |
| The rollback fails. | Helper | Failed, with the state in the response and in the log | Stated in the response |
| Power is lost before `Replace`. | None | The previous file is in effect. A temporary file is removed by `CleanUp`. | Previous |
| Power is lost after `Replace`. | None | The new file is in effect at the next start. | New |

**Recovery guarantee.** At no time does the path of a managed configuration file hold partial content or no file. A change that the read-back does not confirm is rolled back within the request. A loss of power leaves the previous file or the new file. The new file has passed validation and, where a checking mode exists, the check of the base tool, and the base system applies it at the next start (KOS-ARC-08, section 4.2). The design has one stated limit: after a loss of power between `Replace` and the read-back, the new content is in effect without the confirmation of a read-back, and the previous content no longer exists, because it is held in memory only. The components read the resulting state from the system at their next start (AR-3). The durability of the sequence under loss of power rests on the three properties named above and is observed by the fault-injection test.

**Verification methods.**

| Property | Method | Means |
|---|---|---|
| I1 to I12, L1, L2 on the model | M | TLC, for the configuration below |
| I1, L2 | T | For each file of KOS-ARC-08, section 4.1, power removed at each step of the write sequence. The file holds the previous or the new content, the system starts with it, and no temporary file remains after the start of the helper ([KOS-SEC-05](verification-testing.md), section 6). |
| I2, I6 | T | Content that the base tool rejects. An activation that fails. The previous content is restored and active. |
| I3 | T, R | A file with custom content for each managed file. Property-based tests of the recognition function. |
| I5 | T | An activation replaced by a stub that ends successfully without effect |
| I8, I10 | R, B | Parsers and writers of managed configuration files (section 4.3) |
| I11 | T, I | Marker values as keys, searched for in every file other than the target |
| Conformance of the helper to the model | T, I | Trace tests and review |

**Model configuration and assumptions.** The minimum configuration has one file, two changes, recognized and custom content, a base tool with and without a checking mode, success and failure of the write, of the activation, of the read-back, and of the rollback, one start of the helper between two changes, and at most two `PowerLoss` transitions.

- A1. `rename(2)` replaces a file so that an instance of the target exists at every time ([S-MAN-RENAME]).
- A2. A file that was synchronized with `fsync(2)` and a completed `rename(2)` survive a loss of power on a filesystem with the default mount options ([S-MAN-RENAME], [S-MAN-MOUNT]). Observed by the fault-injection test of this workflow, first in VT-006 ([KOS-PMG-04](../project/backlog.md)).
- A3. At a start of the system, the base system applies each managed configuration file.
- A4. The executor and the display of Settings decide recognition with the same function (KOS-ARC-08, section 5.2).

## 7. Tool evaluation

Each tool is evaluated for what a result establishes, what it does not establish, the conditions under which the tool runs, and its use in the project. The statements about capabilities and limits are those of the documentation of each tool. Operation on OpenBSD was not observed and is established by the validation tasks named.

| Tool or method | Kind of result | On the baseline release | Use in the project |
|---|---|---|---|
| TLA+ with TLC | Model checking of a finite model | A Java runtime is packaged. Operation is established by VT-028. | Workflow models (AL3) |
| Apalache | Symbolic checking of bounded executions and of inductive invariants | Not examined | Not used. Candidate when a model exceeds what TLC explores. |
| TLA+ proof system | Machine-checked proofs of safety properties of a specification | Not examined | Not used |
| Kani | Bounded verification of sequential Rust code | Not available. Linux verification lane. | Designated functions (AL4) |
| Rust type system | Properties that the compiler checks for code without `unsafe` | The compiler of the baseline release | All code |
| Contracts in the Rust language | None for the project | An unstable feature | Not used |
| Property-based testing | Randomized testing | A library for the stable compiler. Operation is established by VT-030. | Parsers, validators, state machines (AL2) |
| Fuzzing | Coverage-guided randomized testing | The libFuzzer route is not available. The packaged fuzzer is evaluated by VT-030. | Parsers of untrusted input (AL2) |
| Miri | Detection of undefined behavior on executed paths | Not available. Linux verification lane. | Tests of the platform-independent crates |
| Static analysis | Absence of stated patterns in the source | Packaged | Merge gate |
| Runtime checks and assertions | Detection of a violated condition in a run | Available | Checks that fail closed. Assertions in tests and harnesses. |
| Deductive proof tools | Machine-checked proof about code | Not available | Not used (AL5) |

### 7.1 TLA+ with TLC

TLC "is an explicit-state model checker that can check both safety and liveness properties" ([S-TLA-TOOLS]). It generates the behaviors of a specification for a finite model that the user supplies ([S-TLA-BOOK]).

| Aspect | Statement |
|---|---|
| Establishes | For a stated model and configuration, every stated invariant holds in every reachable state, and every stated temporal property holds in every behavior under the stated fairness conditions. |
| Does not establish | A property for a configuration larger than the one checked. The book on the language states that many systems have errors that show up only on models too large to check exhaustively, that a finite model can mask errors, and that a violation of a liveness property can be impossible to discover with a finite model ([S-TLA-BOOK]). A property of the implementation: no TLA+ tool relates a specification to a Rust program. A property that the model does not state. |
| Conditions | Java 11 or later ([S-TLA-TOOLS]). Java runtimes are packaged for the baseline release, and the TLA+ tools have no port ([S-PORTS-VERIFICATION]). The tools are distributed as one Java archive. |
| Reported use | An industrial report describes a design defect whose shortest error trace "contained 35 high-level steps" ([S-AWS-TLA-CACM]). |
| Use | Every workflow model. The version of the tools is fixed by the pilot and recorded with every result. |

A successful run is examined before it is recorded. For every model, a check shows that each transition is enabled in a reachable state and that each value of the main state variable is reached, so that a property does not hold only because a part of the model is unreachable. For every invariant, a variant of the model with a deliberate error has to produce a violation. The number of distinct states is recorded and compared with the preceding run.

### 7.2 Apalache

Apalache "translates TLA+ into the logic supported by SMT solvers" and "can check inductive invariants (for fixed or bounded parameters) and check safety of bounded executions" ([S-TLA-APALACHE]).

| Aspect | Statement |
|---|---|
| Establishes | Safety properties for executions up to a stated length, and inductive invariants for bounded parameters. |
| Does not establish | Properties of progress. Properties of the implementation. |
| Conditions | The distribution includes native solver libraries. Its operation on OpenBSD was not examined. |
| Use | Not used in the first general release. It is evaluated in the Linux verification lane when a workflow model cannot be checked with TLC for its minimum configuration within the budget of the pipeline. |

### 7.3 TLA+ proof system

The TLA+ proof system checks proofs that are written in TLA+. Its documentation states that it "does not perform temporal reasoning" and that it is "suitable for verifying safety properties of non-trivial algorithms". It names Linux, macOS, and the Windows Subsystem for Linux as supported systems ([S-TLA-TLAPS]).

| Aspect | Statement |
|---|---|
| Establishes | A safety property of a specification for all configurations that the theorem covers. |
| Does not establish | Properties of progress. Properties of the implementation. |
| Conditions | Its operation on OpenBSD was not examined. |
| Use | Not used. A proof would extend the evidence for a workflow design from one finite configuration to all configurations and would leave the relation to the code unchanged. It is considered only for a model that has been stable over several releases, and only by a decision that assigns the level AL5 to a design. |

### 7.4 Kani

Kani is "a bit-precise model checker for Rust". It checks a harness for panics, arithmetic overflows, and properties stated as assertions ([S-KANI-DOCS]).

| Aspect | Statement |
|---|---|
| Establishes | For a harness, that no checked failure occurs for any input that the harness generates, within its bounds and under its assumptions. |
| Does not establish | Anything beyond the bounds: "Kani performs bounded model checking", and results "are sound only if all unwinding assertions pass". Anything for inputs that an assumption of the harness excludes. A user of the tool states that "all guarantees from the harness are only valid based on the set of assumptions" in it ([S-FIRECRACKER-FV]). Properties of concurrent code: "Kani verifies sequential code only." The absence of undefined behavior in general: results are "subject to the proviso that the program under verification does not contain UB". Properties of a binary: the tool analyzes the source code as compiled for its own host with its own pinned compiler ([S-KANI-DOCS]). |
| Conditions | Linux on x86_64 or macOS, a Rust installation through rustup, and a pinned nightly compiler. Function contracts, loop contracts, and stubbing are experimental options ([S-KANI-DOCS]). A user reports that harnesses can require significant memory ([S-FIRECRACKER-FV]). |
| Use | The designated functions of section 4.3, in the Linux verification lane. |

Rules for harnesses:

1. A harness states its bounds as named constants, and the record of a result repeats them.
2. Every assumption in a harness is listed in the record with its reason. A harness that makes no assumption about the content of its input is preferred.
3. Unwinding assertions stay enabled. A result with a failed unwinding assertion is a failure.
4. No claim for a release depends on a feature that the tool marks as experimental.
5. Each harness has a companion check that shows that it reaches the function: a deliberately false assertion after the call has to be reported.
6. Each property of a harness is also a property-based test that runs on OpenBSD with the baseline toolchain, so that the property is exercised on the code as shipped.

### 7.5 Rust type system and contracts

| Aspect | Statement |
|---|---|
| Establishes | For code without `unsafe`, the compiler rejects programs with the memory and type errors that the language defines as undefined behavior, on the condition that the `unsafe` code on which the program depends is sound. The documentation of the language states that safe code "inherently has to trust that any Unsafe Rust it touches has been written correctly" ([S-RUST-REFERENCE]). |
| Does not establish | The language reference lists behavior that the compiler does not prevent: deadlocks, leaks of memory and other resources, integer overflow, and logic errors. It states that "there is no formal model of Rust's semantics for what is and is not allowed in unsafe code" ([S-RUST-REFERENCE]). The soundness of the standard library, of the dependencies, and of the compiler is assumed. The compiler for OpenBSD is a Tier 3 target, which the Rust project does not build or test (constraint TC-1 of [KOS-ARC-03](../architecture/languages-toolchain.md)). In the package build, an integer overflow wraps without a panic (TC-6). |
| Conditions | The stable compiler of the baseline release. |
| Use | `unsafe` code is forbidden by lint level in every crate other than the platform library. Types carry design rules: a request reaches the executor only as a validated type, a workflow state is an enumeration without invalid combinations, a validated name is a distinct type, and a secret is a type without formatting (rules CR-6, CR-9, and CR-10 of KOS-ARC-03). |

Contracts as a language feature are unstable ([S-RUST-PROOF-TOOLS]) and are not used, because the project uses the stable compiler only (TC-2). Preconditions and postconditions of functions are stated in the specification of the function and are expressed as tests, property-based tests, and assertions of harnesses.

### 7.6 Property-based testing

| Aspect | Statement |
|---|---|
| Establishes | A property held for every generated case of a run. |
| Does not establish | The property for inputs that were not generated. The documentation of one library states that "only a randomly sampled portion of the input space can be explored" and that property testing "is extremely unlikely to find single-value edge cases in a large space" ([S-PROPTEST]). |
| Conditions | The libraries are built with the stable compiler and state no restriction of platform. proptest 1.12.0 requires Rust 1.88, and quickcheck 1.1.0 requires Rust 1.85 ([S-PROPTEST]). Both requirements are below the compiler of the baseline release. Operation on OpenBSD is established by VT-030. |
| Use | Every parser, validator, generator, and state machine of the core library, in the OpenBSD native lane, in the development profile and in the profile of the package build. The number of cases of each suite is fixed and recorded. Every failing case becomes an example-based test. |

The library is a dependency for tests only and is admitted under the dependency policy (KOS-ARC-03, section 7). VT-030 selects it. The first candidate is proptest, and its documentation states that it "mainly sees passive maintenance" ([S-PROPTEST]). The task also evaluates a harness library that runs one harness as a test, under a fuzzer, and under Kani ([S-BOLERO]).

Project code avoids threads that share mutable state: the processes of the Privileged Helper communicate by messages. Libraries that explore the interleavings of concurrent code ([S-LOOM]) are therefore not part of the strategy. They are evaluated when a component introduces such code.

### 7.7 Fuzzing

| Aspect | Statement |
|---|---|
| Establishes | No failure occurred in the stated number of executions. A finding is a concrete input that reproduces the failure. |
| Does not establish | That no failing input exists. |
| Conditions | The libFuzzer route requires a nightly compiler and the sanitizer support of LLVM, which its documentation lists for Linux, macOS, and Windows ([S-CARGO-FUZZ]). The base system of OpenBSD builds neither the required sanitizer runtimes nor libFuzzer ([S-SRC-COMPILER-RT]). A fuzzer that does not depend on libFuzzer is packaged for amd64 ([S-PORTS-VERIFICATION]). Its use with Rust on OpenBSD is evaluated by VT-030. |
| Use | The parsers of untrusted input: the request parser of the helper, the release descriptor parser, the parsers of managed configuration files, and the functions that interpret the output of tools. Campaigns run in the Linux verification lane on the platform-independent crates. |

The corpus of each target is kept in the repository. Every input of the corpus, and every input that produced a finding, is also a test case that runs in the OpenBSD native lane, so that the accumulated inputs are executed on the code as shipped.

### 7.8 Miri

| Aspect | Statement |
|---|---|
| Establishes | On the paths that the interpreted tests execute, none of the kinds of undefined behavior that the tool detects occurred. |
| Does not establish | Soundness. Its documentation states that Miri "does not catch every violation of the Rust specification", that it "tests one of many possible executions", and that it "fundamentally cannot ensure that your code is sound" ([S-MIRI-README]). |
| Conditions | A component of nightly toolchains. The program "has no access to most platform-specific APIs or FFI" ([S-MIRI-README]). |
| Use | The tests of the core library and of the other platform-independent crates, in the Linux verification lane, on a schedule and for every release candidate. Project code in these crates contains no `unsafe`, so the tool exercises the `unsafe` code of the dependencies and of the standard library that the tests reach. The platform library is not covered. |

### 7.9 Static analysis

| Aspect | Statement |
|---|---|
| Establishes | The source code that was checked contains none of the patterns that the enabled lints detect, and it is formatted as the formatter prescribes. The lock file names no crate version for which the advisory database listed an advisory at the time of the check. |
| Does not establish | The absence of defects. A lint detects a pattern and has no knowledge of the specification. An advisory database lists known problems only. |
| Conditions | The compiler, Clippy, and the formatter are packages of the baseline release, as is the advisory check for lock files ([S-PORTS-VERIFICATION]). Clippy describes itself as a collection of more than 800 lints ([S-RUST-LINTS]). |
| Use | The merge gate of KOS-ARC-03, section 6. |

The static checks carry a part of the assurance argument that the other methods rely on. The lint level that forbids `unsafe` code bounds the code that the tools of the Linux verification lane cannot see. The arithmetic lints enforce the explicit arithmetic that the package build requires. The lints against panics enforce that an error is a value.

### 7.10 Runtime checks and assertions

| Aspect | Statement |
|---|---|
| Establishes | In a run in which a checked condition is violated, the violation is detected at the check. |
| Does not establish | That the condition holds in runs that were not executed, or at places without a check. |
| Conditions | The package build disables debug assertions and overflow checks ([S-MAN-CARGO-MODULE], [S-CARGO-BOOK]). A check that is written with a debug assertion does not exist in a shipped program. |
| Use | See below. |

1. **Shipped code checks and returns.** A condition that the code relies on at a trust boundary or at a transition of a workflow is checked explicitly, and a violation is returned as an error that refuses the request (rule CR-2 of KOS-ARC-03). The Privileged Helper closes the connection on an inconsistency in its own state ([KOS-SEC-03](privilege-trust.md), section 5.9).
2. **A panic is a defect.** No code relies on a panic for control flow or for safety. The processes of the helper and of the installation back end install a panic hook that records the event and terminates the process, so that no operation continues in an inconsistent state (rule CR-3).
3. **Assertions belong to verification.** Assertion macros state the properties of tests, of property-based tests, and of harnesses.
4. **Two build profiles in tests.** The tests run in the development profile, in which an integer overflow causes a panic and therefore a failed test, and in the profile of the package build, in which the shipped behavior is observed.

### 7.11 Deductive proof tools

The deductive verification tools for Rust accept a subset of the language and require a Rust installation through rustup, a pinned nightly compiler, or both. One describes itself as a prototype, and another as under active development ([S-RUST-PROOF-TOOLS]). Interactive proof assistants are in the ports tree ([S-PORTS-VERIFICATION]). The published proof of one operating system kernel of 8,700 lines of C took about 20 person-years in total and assumes the correctness of the compiler, of the assembly code, and of the hardware ([S-SEL4-SOSP09]).

| Aspect | Statement |
|---|---|
| Establishes | A theorem about the code, for all inputs that the theorem covers, under the assumptions of the proof. |
| Does not establish | Anything outside the theorem and its assumptions. |
| Conditions | None of the tools for Rust runs with the toolchain of the baseline release. |
| Use | Not used. The level AL5 is assigned to no component. A proof tool is evaluated again when it supports the stable Rust release of a baseline in the Linux verification lane and when a designated function has an input space that bounded verification cannot cover. The assignment of AL5 is a decision of the project owner. |

Verification tools for C are packaged for amd64 ([S-PORTS-VERIFICATION]). The project ships no C code. C is written for contributions to upstream projects, which are reviewed and tested by the process of the receiving project (KOS-ARC-03, section 5).

## 8. CI integration

The pipeline and its lanes are defined in [KOS-OPS-02](../operations/ci.md) and ADR-0019. This section states what the strategy requires of them.

| Check | Runs | Lane | Blocks |
|---|---|---|---|
| Static checks | For every change | OpenBSD native | Merge |
| Unit tests, property-based tests, and trace tests, in both build profiles | For every change | OpenBSD native | Merge |
| Replay of the fuzzing corpus as tests | For every change | OpenBSD native | Merge |
| Agreement of the transition names in the workflow specification, the model, and the code | For every change | OpenBSD native | Merge |
| Model check of a workflow model for its minimum configuration | For every change to the model, to the workflow specification, or to the code of the workflow, and for every release candidate | OpenBSD native, when VT-028 shows that TLC operates there. Linux verification otherwise. | Merge and release |
| Bounded verification harnesses | For every change to a designated function or to a harness. All harnesses for every release candidate. | Linux verification | Merge and release |
| Fuzzing, short run | For every change to a fuzzed function | Linux verification | Merge, on a finding |
| Fuzzing campaign with the stated number of executions | For every release candidate, and on a schedule | Linux verification | Release, on an unresolved finding |
| Miri | For every release candidate, and on a schedule | Linux verification | Release, on an unresolved finding |
| Mutation testing of the core library | For every release candidate, and on a schedule | The lane that KOS-SEC-05, section 7, fixes | Release, through the adequacy review of KOS-SEC-05, section 7 |
| Fault injection of each workflow | For every change to the workflow, and for every release candidate | VM graphical | Release |

Rules:

1. **One change.** A change to a workflow changes its specification in this document, its model, its trace tests, and its code together (NFR-MNT-006).
2. **Two lanes for one revision.** A result of the Linux verification lane counts only when the same source revision passes the OpenBSD native lane (ADR-0019).
3. **Budgets.** A model check or a harness that exceeds its time budget fails. The configuration or the bounds are then changed by a reviewed change, which also changes the claim.
4. **Records.** Every model check, every harness run, and every campaign writes a record with the fields that section 3 requires for its claim. The records of a release candidate are release evidence.
5. **No silent exceptions.** A check is not disabled to pass a gate. A waiver is a recorded decision of the project owner ([KOS-PMG-05](../project/release-readiness.md)) and does not change the wording of a claim.
6. **Trace tests.** For each model, a set of transition sequences that covers every transition and every failure branch is obtained from the model and stored with the crate that implements the workflow. The trace test executes each sequence against the implemented state machine, with its effects replaced by stubs, and compares the state after each transition with the state of the model. The method that obtains the sequences is established by VT-028. A set that no longer matches the model fails the check of the transition names.
7. **Pinned tools.** The versions of TLC, of Kani, of the fuzzer, and of the nightly compilers are pinned. An update is a reviewed change after which every affected check runs again.

## 9. Evidence required for release acceptance

A release is accepted with the following evidence for its source revision and its baseline release. The evidence for a level includes the evidence of the lower levels. The required methods for each component are in the matrix of [KOS-SEC-05](verification-testing.md), section 4.

| Level | Evidence | Records |
|---|---|---|
| AL0 | A review of the component against its specification, with the role of the reviewer, the revision, the findings, and their resolution. | Review records ([KOS-OPS-04](../operations/quality-assurance.md), section 4) |
| AL1 | Tests derived from the specification pass: in the OpenBSD native lane, and in the VM graphical lane for behavior that needs an installed system. A table maps each specified behavior to its tests. | Test records |
| AL2 | Property-based tests exist for every parser, validator, generator, and state machine of the component and pass in both build profiles, with the number of cases stated. For each parser of untrusted input, a fuzzing campaign with the stated number of executions has no unresolved finding, and the corpus replay passes on OpenBSD. | Test records, campaign records |
| AL3 | The workflow specification of section 6 at the revision of the release. The model and a model-checking record for at least the minimum configuration, with every invariant and every property of progress. The checks of section 7.1 against vacuous results. The list of assumptions, each with the record that observed it or the statement that it is open. Passing trace tests. A review of the model against the specification and of the code against the model. The fault-injection record of the workflow. | Model-checking records, review records, fault-injection records |
| AL4 | For each designated function: a harness result without a failing assertion and without a failed unwinding assertion, the bounds, the assumptions of the harness, the tool version, and the lane. The companion property-based tests pass on OpenBSD. A statement of the part of the input space that lies outside the bounds. | Harness records |
| AL5 | None in the first general release. | None |

The following evidence applies to the release as a whole.

1. **Unsafe code.** The record of the inspection of every `unsafe` block of the platform library against its justification (NFR-SEC-015).
2. **Assumption register.** One list of all assumptions of section 6 with their state for the baseline release of the release: observed, with the validation or test record, or open. A property that depends on an open assumption is published only with that assumption.
3. **Claims review.** A review that finds every published statement about verification in the terms of section 3 and supported by a record.
4. **Failed checks.** A failed model check, a failing harness, or an unresolved finding blocks the release. A waiver of the project owner is recorded with its reason and with the limitation that is published.
5. **Validity across baselines.** Test evidence is valid for the baseline release on which it was produced. A model-checking record stays valid while the model, the specification, and the assumptions are unchanged, and the baseline conformance suite observes the assumptions again for every baseline release (NFR-MNT-002).

## 10. Limits of the strategy

1. **A model is not the code.** Evidence at AL3 concerns a design. The conformance of the code rests on trace tests and review, and an implementation can deviate where neither reaches.
2. **Finite configurations.** A model-checking result holds for the configuration that was checked. An error that needs a larger configuration is not excluded.
3. **Assumptions about OpenBSD.** Every model assumes the documented behavior of the mechanisms of the baseline release. A defect in such a mechanism, or behavior that differs from its documentation, is outside every result. The assumptions are observed by tests on the configurations that were tested.
4. **Interruptions inside a tool.** The state that a loss of power leaves inside a step of an OpenBSD tool is observed by fault injection at a finite number of moments. Fault injection samples these moments and does not enumerate them.
5. **Bounded verification.** A result holds within the bounds and under the assumptions of the harness, for sequential code, as compiled for a Linux host by the pinned compiler of the tool. That compiler is not the compiler that builds the packages.
6. **Toolchain.** The Rust compiler for OpenBSD is a Tier 3 target (TC-1). The compiler and the standard library are assumed to be correct. No method of this strategy examines a shipped binary other than by testing it.
7. **Platform library.** The code that calls OpenBSD interfaces, which contains all `unsafe` code of the project, is outside the tools of the Linux verification lane. It is covered by tests on OpenBSD and by inspection.
8. **Dependencies.** The toolkit, its bindings, and the other crates are reviewed and tested as dependencies ([KOS-SEC-06](supply-chain.md), section 6). They are not verified.
9. **Randomized methods.** Property-based tests and fuzzing find failures. They do not show the absence of failures.
10. **Virtual power loss.** Fault injection ends a virtual machine. A physical storage device can lose or reorder writes that it has acknowledged, which a virtual disk in the test rig does not reproduce.
11. **Properties outside the strategy.** Side channels, timing, exhaustion of resources beyond the stated limits of the helper, and the question whether a person understands a confirmation are not addressed by these methods. The last is examined by the usability walkthroughs (KOS-OPS-04, section 7).
12. **Procedures of people.** The handling of signing keys is verified by the inspection of records only.
13. **No claim of security.** The strategy reduces the likelihood of stated classes of defects in stated artifacts. It does not establish that kulea OS is secure, and no statement of the project presents it as doing so.

<!-- source-links -->
[S-AWS-TLA-CACM]: ../reference/sources.md#s-aws-tla-cacm
[S-BOLERO]: ../reference/sources.md#s-bolero
[S-CARGO-BOOK]: ../reference/sources.md#s-cargo-book
[S-CARGO-FUZZ]: ../reference/sources.md#s-cargo-fuzz
[S-FIRECRACKER-FV]: ../reference/sources.md#s-firecracker-fv
[S-KANI-DOCS]: ../reference/sources.md#s-kani-docs
[S-LOOM]: ../reference/sources.md#s-loom
[S-MAN-BIOCTL]: ../reference/sources.md#s-man-bioctl
[S-MAN-BOOT8]: ../reference/sources.md#s-man-boot8
[S-MAN-BSDAUTH]: ../reference/sources.md#s-man-bsdauth
[S-MAN-CARGO-MODULE]: ../reference/sources.md#s-man-cargo-module
[S-MAN-FSCK]: ../reference/sources.md#s-man-fsck
[S-MAN-FW-UPDATE]: ../reference/sources.md#s-man-fw-update
[S-MAN-GETPEEREID]: ../reference/sources.md#s-man-getpeereid
[S-MAN-INIT]: ../reference/sources.md#s-man-init
[S-MAN-MOUNT]: ../reference/sources.md#s-man-mount
[S-MAN-PKG-ADD]: ../reference/sources.md#s-man-pkg-add
[S-MAN-PKG-CHECK]: ../reference/sources.md#s-man-pkg-check
[S-MAN-PKG-DELETE]: ../reference/sources.md#s-man-pkg-delete
[S-MAN-PLEDGE]: ../reference/sources.md#s-man-pledge
[S-MAN-RENAME]: ../reference/sources.md#s-man-rename
[S-MAN-SIGNIFY]: ../reference/sources.md#s-man-signify
[S-MAN-SOFTRAID]: ../reference/sources.md#s-man-softraid
[S-MAN-SYSPATCH]: ../reference/sources.md#s-man-syspatch
[S-MIRI-README]: ../reference/sources.md#s-miri-readme
[S-PORTS-VERIFICATION]: ../reference/sources.md#s-ports-verification
[S-PROPTEST]: ../reference/sources.md#s-proptest
[S-RESTIC-DESIGN]: ../reference/sources.md#s-restic-design
[S-RESTIC-MANUAL]: ../reference/sources.md#s-restic-manual
[S-RUST-LINTS]: ../reference/sources.md#s-rust-lints
[S-RUST-PROOF-TOOLS]: ../reference/sources.md#s-rust-proof-tools
[S-RUST-REFERENCE]: ../reference/sources.md#s-rust-reference
[S-SEL4-SOSP09]: ../reference/sources.md#s-sel4-sosp09
[S-SRC-BIOCTL]: ../reference/sources.md#s-src-bioctl
[S-SRC-COMPILER-RT]: ../reference/sources.md#s-src-compiler-rt
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-PKG-PATH]: ../reference/sources.md#s-src-pkg-path
[S-SRC-PKG-VSTAT]: ../reference/sources.md#s-src-pkg-vstat
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-SIGNIFY]: ../reference/sources.md#s-src-signify
[S-SRC-SOFTRAID-CRYPTO]: ../reference/sources.md#s-src-softraid-crypto
[S-SRC-STAND-BOOT]: ../reference/sources.md#s-src-stand-boot
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
[S-SRC-SYSUPGRADE]: ../reference/sources.md#s-src-sysupgrade
[S-TLA-APALACHE]: ../reference/sources.md#s-tla-apalache
[S-TLA-BOOK]: ../reference/sources.md#s-tla-book
[S-TLA-TLAPS]: ../reference/sources.md#s-tla-tlaps
[S-TLA-TOOLS]: ../reference/sources.md#s-tla-tools
