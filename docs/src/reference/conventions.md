# Documentation Conventions and Editorial Policy

| Field | Value |
|---|---|
| Document ID | KOS-REF-03 |
| Version | 1.0.3 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document defines how the kulea OS documentation set is written, identified, and changed. It applies to every document under `docs/src`. Its rules exist so that a reader can always tell a requirement from a decision, a specified behavior from an implemented one, and a verified fact from a planned validation.

## 2. Document identification

### 2.1 Identifiers

Every document carries an identifier of the form `KOS-<GROUP>-<NN>`.

| Group | Scope |
|---|---|
| FND | Project foundation |
| REQ | Requirements |
| ARC | Technical architecture |
| SEC | Security and assurance |
| OPS | Project operations |
| PMG | Project management |
| REF | Reference material |

Architecture Decision Records are identified as `ADR-NNNN`.

### 2.2 Versions

Documents use a three-part version, `MAJOR.MINOR.PATCH`.

- `0.y.z` identifies a proposed baseline that the project owner has not yet approved.
- `1.0.0` identifies the first approved baseline of a document.
- A change to a requirement statement, a decision, or a specified interface increments MINOR. Every other change increments PATCH: an editorial correction, the result of a validation task, and a rule or a section that is added to a design description without changing a requirement, a decision, or a specified interface. The project owner decides MAJOR increments.

The version of a document is not the version of the project. The project has one version, which identifies a published state of the documents, of the validation records and, later, of the software. `ROADMAP.md` at the top of the repository defines it, together with [ADR-0026](../adr/0026-versioning-and-release-identification.md) for releases. `CHANGELOG.md` lists the versions of the project with the documents that each changed.

### 2.3 Status values

| Status | Meaning |
|---|---|
| Draft | Work in progress. Not suitable as a basis for implementation. |
| Proposed | Complete and internally reviewed. Awaiting project-owner approval. |
| Approved | Approved by the project owner. Authoritative. |
| Superseded | Replaced by a later document, which is named in the header. |

ADR status values are defined in [KOS-PMG-02](../project/decisions.md), section 2.

## 3. Classes of statement

The documentation set distinguishes five classes of statement. Each class has one home and one notation.

| Class | Binding force | Notation | Home |
|---|---|---|---|
| Requirement | Normative. The product is measured against it. | A record with an identifier such as `FR-INS-001`, using the keywords of section 4. | KOS-REQ documents |
| Decision | Normative once its ADR is Accepted. | An ADR with a status. | `adr/` and KOS-PMG-02 |
| Design description | Normative description of the specified system. Derived from requirements and decisions. | Plain prose in the present tense (see section 6). | KOS-ARC and KOS-SEC documents |
| Guidance | Non-normative advice to implementers. | A paragraph that begins with **Guidance:**. | Any document |
| Recommendation | A proposal addressed to a decision-maker. Not binding. | The "Selected approach" of a Proposed ADR, or a paragraph that begins with **Recommendation:**. | ADRs and assessments |

A statement belongs to exactly one class. When a design description and a requirement disagree, the requirement governs and the disagreement is a defect in the documentation.

## 4. Requirement language

The keywords MUST, MUST NOT, SHOULD, SHOULD NOT, and MAY are used as defined in BCP 14 (RFC 2119 and RFC 8174) when, and only when, they appear in capitals ([S-RFC2119], [S-RFC8174]).

- **MUST** and **MUST NOT** state an absolute condition of conformance.
- **SHOULD** and **SHOULD NOT** state a condition that holds unless a documented justification has been approved through the decision process.
- **MAY** states a permitted option.

Keywords are used only inside requirement records and ADR verification requirements.

## 5. Requirement records

### 5.1 Identifier scheme

| Prefix | Class | Defined in |
|---|---|---|
| `FR-<AREA>-NNN` | Functional requirement | [KOS-REQ-01](../requirements/functional.md) |
| `NFR-<AREA>-NNN` | Non-functional requirement | [KOS-REQ-02](../requirements/non-functional.md) |
| `HW-NNN` | Hardware support requirement | [KOS-REQ-03](../requirements/hardware.md) |
| `AX-NNN` | Accessibility requirement | [KOS-REQ-04](../requirements/accessibility-localization.md) |
| `LN-NNN` | Localization requirement | [KOS-REQ-04](../requirements/accessibility-localization.md) |

Identifiers are never reused. A withdrawn requirement keeps its identifier and is marked Withdrawn with a reason.

### 5.2 Record fields

Every requirement record contains the following fields.

| Field | Content |
|---|---|
| Statement | One testable sentence that uses a keyword of section 4. |
| Priority | P1, P2, or P3 (section 5.3). |
| Rationale | The user need or technical constraint that justifies the requirement. |
| Dependencies | Requirements, decisions, and external conditions on which the requirement depends. |
| Acceptance criterion | The observable condition under which the requirement is met. |
| Verification | One or more methods from section 5.4. |

### 5.3 Priorities

| Priority | Meaning |
|---|---|
| P1 | Required for the first general release. A P1 requirement that is not met blocks that release unless the project owner approves a recorded waiver. |
| P2 | Scheduled after the first general release. Not a criterion for the first general release. |
| P3 | Candidate. Requires a decision before it is scheduled. |

Priority and keyword are independent. The keyword states how strictly a release that includes the requirement must meet it. The priority states which release includes it.

### 5.4 Verification methods

| Code | Method | What it establishes |
|---|---|---|
| T | Test | The behavior was observed for the specific cases executed, by an automated or documented manual procedure with a pass or fail result. |
| R | Randomized testing | The behavior held for the generated inputs of a property-based test or a fuzzing campaign. It does not establish the behavior for inputs that were not generated. |
| D | Demonstration | The function was operated on qualified hardware and observed to work. |
| I | Inspection | A reviewer examined an artifact (configuration, source code, document, package metadata) against a stated criterion. |
| A | Analysis | A reasoned evaluation, such as a threat analysis or a license review, recorded in writing. |
| M | Model checking | A model of the design was explored exhaustively for a stated finite configuration and the stated properties held in every reachable state of that configuration. |
| B | Bounded verification | The implementation was checked for all inputs within stated bounds by a bounded model checker. |
| P | Proof | A machine-checked deductive proof established the property for all inputs covered by the theorem statement. |

The vocabulary that may be used to report the result of each method is fixed in [KOS-SEC-04](../security/formal-methods.md), section 3.

## 6. Specified behavior and implementation status

1. Design descriptions are written in the present tense. The present tense describes the **specified** system. It does not state that the behavior has been implemented, tested, or released.
2. Implementation, verification, and qualification status is recorded only in status tables, in the release readiness record defined in [KOS-PMG-05](../project/release-readiness.md), and in the hardware qualification records defined in [KOS-OPS-03](../operations/hardware-qualification.md).
3. A feature is described as implemented, supported, verified, or qualified only when the corresponding evidence exists and is referenced.
4. A decision that has not been made is recorded as a Proposed ADR that lists its alternatives and the validation required to decide. Work that is required to obtain missing evidence is recorded as a validation task (`VT-NNN`) in [KOS-PMG-04](../project/backlog.md).

## 7. Evidence and sources

1. Every substantial factual claim about third-party software, hardware, or standards carries a source reference of the form `[S-NAME]`.
2. Source references resolve to the source register, [KOS-REF-02](sources.md), which records the source, its version or publication date, the date it was accessed, and the claims it supports.
3. A claim that depends on a software release names the release.
4. Primary sources are preferred: official documentation, release notes, manual pages, source code, and package metadata of the project concerned.
5. A claim for which no source has been verified is not stated as a fact. It is recorded as a validation task.
6. A fact that a validation task observed on the baseline release is cited as "record of VT-NNN", with the section or the row of the record where one applies. The records are in the directory `validation/` of the repository. Such a sentence names the task, is written in the past tense, and states what was observed in the runs of the record, not what holds in general.

## 8. Editorial policy

### 8.1 Tone

The documentation is precise, direct, and neutral. It states what the system does, under which conditions, and with which limitations.

### 8.2 Security statements

1. A security control is described by what it protects against, what it assumes, and what it does not cover.
2. No component, programming language, signature scheme, or verification technique is described as guaranteeing the security of the system.
3. Statements about verification use the fixed vocabulary of [KOS-SEC-04](../security/formal-methods.md), section 3. A property that was tested is described as tested.

### 8.3 Other projects

1. Third-party software is named where a fact about it is required, with a source.
2. The documentation does not rank, praise, or criticize other projects or their maintainers, and does not present kulea OS as following or succeeding another project.
3. kulea OS requirements are stated on their own terms. A comparison with another product is not used as a requirement or as a justification.

### 8.4 Users

Users are described by the tasks they perform and the support they need. The documentation does not describe users by presumed skill or presumed lack of skill, and it does not treat ordinary activity, such as opening documents or joining a wireless network, as a user error.

### 8.5 Completeness of statements

1. Product documentation states decisions and verified facts. It does not present a conjecture as a product fact.
2. A real limitation is stated plainly, with its scope. Limitations are not omitted to make the product appear more complete.
3. Marketing language, superlatives, and slogans are not used.

### 8.6 Language

All documentation and code comments are written in English.

## 9. Terminology

[KOS-REF-01](glossary.md) is the authority for terms. A term defined there is used with that meaning in every document. Manual page references use the form `name(section)`, for example `pkg_add(1)`.

## 10. Cross-references

Documents are cited by identifier and section number, for example "KOS-ARC-06, section 4". Requirements and decisions are cited by identifier. Section numbers within a document are stable across PATCH versions.

## 11. Change control

1. A change to an Approved document is proposed through the project's RFC process or, for an architectural decision, through a new ADR that supersedes the earlier one.
2. A change that affects scope, a major requirement, compatibility, a security boundary, or release timing requires project-owner approval.
3. Each change updates the document version and the change history in `CHANGELOG.md` (section 2.2).

## 12. Consistency checks and generated files

1. The consistency checks of the documentation set are programs in the directory `docs/tools/` of the repository. One command runs all of them: `sh docs/tools/check.sh`. It changes no file. It is run before a change of a document is committed, and the workflow that publishes the book runs it before the build ([KOS-OPS-02](../operations/ci.md), section 3.2).
2. The parts of the documentation set in the table are generated. They are not edited by hand. After a change of the input, the generator is run again. The command of item 1 fails when a generated part differs from the output of its generator.

| Generated part | Generator in `docs/tools/` | Input |
|---|---|---|
| `SUMMARY.md`, and the document map of `index.md` | `gen_nav.py` | The titles of the documents |
| The source register, [KOS-REF-02](sources.md) | `srcrefs.py register` | The header of the register and the master list of the sources, both in `docs/tools/`; the source references in the documents; the result file of VT-039 |
| The link definitions of the source references at the end of each document | `srcrefs.py links` | The source references in the document |
| Section 6 of KOS-REQ-05, the traceability matrix | `build_acceptance.py` | The requirement records, and the verification items of KOS-REQ-05 and KOS-OPS-03 |

3. A source is added as a row of the master list, together with the first claim that cites it (section 7).

<!-- source-links -->
[S-RFC2119]: sources.md#s-rfc2119
[S-RFC8174]: sources.md#s-rfc8174
