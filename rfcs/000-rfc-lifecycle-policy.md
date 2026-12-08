# RFC 000: RFC Lifecycle Policy

| Field | Value |
|---|---|
| Status | In effect |
| Date | 2026-12-08 |
| Maintained by | Architecture role |
| Changes decided by | Project owner |

## 1. Purpose

An RFC is the unit in which the kulea OS project plans one piece of work. It turns an item of the approved roadmap and backlog into a scope, a design at the depth the work needs, and acceptance criteria against which the result is reviewed.

This policy states when an RFC is required, what it contains, which states it passes through, who decides, and how its work is handed over and closed.

## 2. Place among the project records

| Record | Question it answers | Location |
|---|---|---|
| Documentation baseline | What is the product, and how does the project operate? | `docs/src` |
| Architecture Decision Record (ADR) | Which alternative was chosen for one architectural question, and why? | `docs/src/adr` |
| Roadmap and backlog | Which work exists, and in which order? | KOS-PMG-01, KOS-PMG-04 |
| RFC | How is one unit of that work carried out, and when is it done? | `rfcs/` |
| Validation record | What was observed in a validation task? | `validation/` |
| Changelog | What changed, and when? | `CHANGELOG.md` |

1. **The documentation baseline is the specification.** An RFC does not replace it. An RFC that changes the specification names every document and statement it changes, and those documents are updated as part of its work. Once the RFC is Implemented, the documents state the current specification, and the RFC is the record of how it came about.
2. **An RFC makes no architectural decision.** Where its work needs a choice between alternatives with architectural effect, the RFC proposes an ADR, and the ADR is decided under KOS-PMG-02.
3. **The roadmap exists once.** It is KOS-PMG-01. The index in [`README.md`](README.md) shows the state of the planned work. The repository has no separate roadmap file.

## 3. When an RFC is required

An RFC is required for:

1. every backlog item (`BL-NNN`) and every validation task (`VT-NNN`), alone or in a group that forms one theme;
2. every change to an Approved document that changes a requirement, a decision, or a specified interface.

No RFC is required for:

1. an editorial correction of a document, which is entered in the changelog;
2. the recording of a decision of the project owner, or of a result that an ADR or an RFC calls for;
3. an urgent correction of a security defect in released software, which follows KOS-OPS-05 and is documented afterwards.

## 4. States

| State | Meaning | Set by |
|---|---|---|
| Draft | Being written. Not a basis for work. | Architecture role |
| Proposed | Complete, and it passes the readiness check of section 7. Awaiting the decision of section 5. | Architecture role |
| Accepted | Approved for work. Developer Handoffs may be issued. | Section 5 |
| Implemented | Every criterion of section 9 is met. | Architecture role |
| Released | Its result is part of a published kulea OS release. Used only for RFCs with product content. | Architecture role, after the release approval of the project owner |
| Rejected | Declined. Kept as a record. | Section 5 |
| Deferred | Postponed without a decision on its content. The reason and the condition for its return are recorded. | Project owner |
| Superseded | Replaced by a later RFC, which the header names. | Architecture role |
| Withdrawn | Ended by its author before a decision, with the reason recorded. | Architecture role |

Every change of state is entered in the history table of the RFC with its date and reason, and in the index.

The completion of an RFC starts no release, no phase transition, and no change of version by itself. Those are separate decisions of the project owner.

## 5. Who decides

1. **The project owner decides** every RFC that does one of the following:
   - adds, removes, or changes the priority of a requirement;
   - changes the scope, a milestone, or the content or timing of a release;
   - breaks compatibility, changes a security boundary, or accepts a security risk;
   - proposes an ADR, or depends on an ADR that is not Accepted;
   - needs a resource that the project owner has not yet provided.
2. **The architecture role accepts** an RFC that only elaborates an approved backlog item within the approved documentation baseline and the Accepted ADRs. It reports each such acceptance to the project owner, who may reopen it.
3. The header of every RFC names which of the two applies and why.
4. A change of the scope or of the acceptance criteria of an Accepted RFC needs the same decision as its acceptance.

## 6. Content

An RFC is a file `rfcs/NNN-short-title.md`. The number has three digits, is assigned in sequence when the RFC is drafted, and is never reused. The number 000 is this policy.

The header states the number and title, the state, the date, the backlog items and validation tasks it covers, the related ADRs, the decision under section 5, and the documents it changes.

| Section | Content |
|---|---|
| 1. Summary | What the RFC delivers, in a few sentences. |
| 2. Motivation | The problem, and the roadmap or backlog item that it serves. |
| 3. Goals and non-goals | What the work achieves, and what it deliberately leaves out. |
| 4. Scope | What changes, what must not change, and the boundaries of the work. |
| 5. Design | Behavior that a user or another component can observe. Structure. Data, state, and lifecycle. Behavior on failure. For a validation task: the procedure and the environment. |
| 6. Compatibility and migration | Effects on existing installations, interfaces, and data. |
| 7. Security | Effects on the threat model, the trust boundaries, and the security controls. |
| 8. Operation | Effects on build, release, maintenance, and support. |
| 9. Verification | The tests and the evidence that the work must produce. |
| 10. Alternatives | The approaches that were considered and why they were not chosen. |
| 11. Risks and open questions | What can go wrong, and what is not yet known. |
| 12. Acceptance criteria | The conditions under which the RFC is Implemented. Each is checkable. |
| 13. Work breakdown | The Developer Handoffs, their order, and their dependencies. |
| 14. Effect on documents and releases | The documents to update, and what a release must contain or state. |
| History | Every change of state and every change after acceptance, with date and reason. |

A section that does not apply says so in one sentence. It is not removed.

## 7. Readiness check

An RFC becomes Proposed only when all of the following hold.

1. Every requirement and criterion in it can be tested or inspected.
2. Behavior on failure is defined.
3. The boundaries of responsibility between components and between roles are stated.
4. Effects on compatibility and on security are stated, or stated to be absent.
5. The work can be carried out and reviewed in steps.
6. No decision on the product or the architecture is left to the person who carries out the work.

## 8. Developer Handoffs and review

1. The architecture role issues one Developer Handoff for each unit of an Accepted RFC that can be carried out and reviewed on its own. A Handoff is identified as `H-NNN-NN`: the number of its RFC and a sequence number.
2. A Handoff states: purpose and background; the RFC and the requirements that apply; the change scope and the non-change scope; the required work; the required tests and evidence; the required document updates; the acceptance criteria; prohibited shortcuts; constraints on compatibility and security; known risks; and the form of the review request.
3. A Handoff never redefines its RFC. A question about the design that arises during the work goes back to the architecture role and is answered before the work continues. It is not settled in the implementation.
4. The work on a Handoff ends with a review request from the person who did it. The request states what was done, the files changed, the decisions taken, every difference from the Handoff, the tests run with their results, and the known limitations.
5. The architecture role reviews the result against the RFC, the Handoff, and the documentation baseline, and records one outcome: Approved, Conditionally Approved, Corrections Required, Design Revision Required, Requirements Clarification Required, or Decision of the Project Owner Required.
6. Handoffs, review requests, and review reports are working files of the project team. They are not part of this repository. The results of the work are: the changes, the tests, the validation records, and the updated documents.

## 9. Completion

An RFC is Implemented when:

1. every Handoff of the RFC has the review outcome Approved;
2. the evidence that section 9 of the RFC requires exists and has been reviewed;
3. the documents that the RFC names are updated, with their versions, and the changelog has its entry;
4. every acceptance criterion is met, or the project owner has decided on each one that is not;
5. the index is updated, and the architecture role has reviewed the roadmap for effects of the result.

A negative result of a validation task is a valid completion (KOS-PMG-04, section 2). It is reported to the project owner with the alternative that the related ADR names.

When no planned RFC remains, the architecture role reports this to the project owner, and the next work is planned together. The architecture role opens no new theme on its own.

## 10. Changes to this policy

The project owner decides changes to this policy. The architecture role proposes them.
