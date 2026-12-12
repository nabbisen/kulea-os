# Handoff H-001-06 — Absences that the documents take from the whole trees

| Field | Value |
|---|---|
| Handoff | H-001-06 |
| RFC | [RFC 001](../../accepted/001-validation-environment-and-baseline-facts.md), sections 5.1, 5.2, 5.4, and 12 |
| Validation task | VT-039, addition (`validation/vt-039/record.md`, section 8, item 7, and section 9.3, C-16) |
| Issued by | Architecture role, 2026-12-12 |
| For | Implementation and testing role |
| Depends on | H-001-02: the record of VT-039 and the verified sources of the release in the work area |
| Review request | `.git-exclude/review-requests/H-001-06-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Close the last consequence of the three records of RFC 001 that is not decided: C-16 of the record of VT-039. RFC 001 moves to `done/` when it is closed (section 12, item 5).

## 2. Background

The documents say in many places that something does not exist in OpenBSD: a driver, a framework, a port. For such a statement they cite one of two entries of the source register, [S-SRC-TREE] or [S-PORTS-TREE], which stand for a search of a whole tree. The entries record no search terms. VT-039 searched nine of these absences in the release; the others were not searched (record of VT-039, section 8, item 7). One statement of this kind was wrong: the kernels of OpenBSD 8.0 contain read-only NTFS code.

A statement that something is absent carries decisions: the choice of the toolkit, of the installer design, of the hardware scope. It must be checkable by another person. That needs the terms that were searched, the place, and the result.

## 3. Requirements that apply

- RFC 001, section 5.1 (form of a record, rules 5 to 7), section 5.2 (verified inputs), and section 7.
- KOS-REF-03, section 11: this Handoff changes no document. It proposes.
- `docs/src/reference/sources.md` is generated. Do not edit it.

## 4. Scope

### 4.1 Change scope

Files under `validation/vt-039/` only: one new procedure file, new evidence files, and additions to the record.

### 4.2 Non-change scope

No file under `docs/`. No file of another validation task. No download: every input is already in the work area and verified. No guest and no heavy run.

## 5. Required work

### Design that is fixed

1. **The terms are written before the search.** The file of the terms is committed before the first search runs, so that a term cannot be fitted to a result. A term that is added later is marked as added, with the reason.
2. **A search proves that it can find.** For each place that is searched, the procedure first searches one term that is known to exist there, and fails when it does not find it.
3. **A hit is not a verdict.** A term can occur in a comment, in a list of other systems, or in a name that means something else. Every hit is read and judged, with the line.
4. **Archives are data.** The ports tree is read from the verified archive of the local copy by a program, with `python3 -I`. It is not unpacked into the repository.

### WP-1 The statements

List every place in `docs/src` that cites [S-SRC-TREE] or [S-PORTS-TREE]: file, line, and the statement. For each, say whether it states an absence, and of what. A citation that supports a presence is listed and marked; VT-039 has judged those. Output: `evidence/absences.txt`.

Check the list against a count that a second command gives, and state both numbers.

### WP-2 The terms

For each absence, write the search terms and the place: the names by which the thing would appear (a driver name, a manual page, a kernel option, a port name or category, a library name), and for each term what a hit would mean. Use at least two independent terms for an absence where two exist. Mark the nine absences that VT-039 has searched, with their terms as they were used. Output: `absences-terms.txt`, committed before WP-3 starts.

### WP-3 The search

One procedure file, `60-absences.py`, which reads the terms and searches:

- the sources of the release, `release/src` of the work area;
- the ports tree of the release, from the verified archive;
- for a port, also the signed list of the packages of the release, where the local copy holds it.

It writes, for each term, the place, the number of hits, and each hit with file and line (for a term with many hits: the count, and the first twenty). It runs the control of design rule 2 first.

### WP-4 The judgement

For each absence one result, in the words of the record of VT-039: **holds** (no hit, or every hit judged as not the thing), **does not hold** (the thing exists in the release, with the lines), or **not determined** (with the reason). A statement that the release only partly contradicts is "does not hold", with what exists.

### WP-5 The record

Add to `validation/vt-039/record.md`:

1. a section with the procedure, the counts, and the results, in the form of the existing sections;
2. the limits: what a text search cannot show (a driver under another name, code that is present and disabled, a function of a larger port);
3. the proposed consequences: for each statement that does not hold, the document, the statement, and the correction; and the text for the two register entries, with the terms and the result, which the architecture role enters when it generates the register.

The state of the record stays Complete; the header names this addition with its date.

## 6. Required evidence

| Evidence | Content |
|---|---|
| `evidence/absences.txt` | Every citation, with its classification |
| `absences-terms.txt` | The terms, committed before the search |
| `evidence/absences-results.txt` | Every term with place, count, and hits; the controls |
| The record | Procedure, results, limits, proposed consequences |

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every citation of the two entries in `docs/src` is in the list, and the two counts agree.
2. Every absence has terms, a search with a control, and one result.
3. The history shows the terms committed before the results.
4. Every result "holds" with hits names each hit and why it is not the thing.
5. Every result "does not hold" names the lines of the release and the statements of the documents that it touches.
6. `sh validation/vt-032/90-check.sh` passes, and the earlier evidence of VT-039 is unchanged.

## 9. Prohibited shortcuts

1. Do not drop a term because it gives hits.
2. Do not judge a hit by its file name alone.
3. Do not search the development trees in place of the release, and do not update, pull, or check out any local OpenBSD tree.
4. Do not correct a document, and do not edit the register.
5. Do not take the answer from memory or from the network. The release in the work area decides.

## 10. Security, privacy, and resource constraints

1. Inputs are the verified files of the work area. Read archives as data, with `python3 -I -B`, from a script that lies outside the directory of the data.
2. Before each commit: `sh validation/vt-032/90-check.sh`.
3. A search of a whole tree reads many files. Run it at the lowest priority, and keep the resource rules.
4. Nothing of the host is committed.

## 11. Known risks

1. **A term that is too narrow** finds nothing and proves nothing. Design rule 2 and the second term reduce this; the limits state the rest.
2. **Many hits** for a common word. Choose terms that name the thing, and say so when none exists.
3. **A statement that mixes an absence with a judgement** ("no suitable framework"). Separate the two: the search decides the absence; the judgement stays with the document and is named as such.

## 12. Questions and stop conditions

Stop and write a question when:

1. an absence does not hold and a requirement or a decision of an ADR rests on it: report it at once, and continue with the others;
2. an input is missing from the work area or fails its verification;
3. a statement cannot be classified;
4. an instruction of this Handoff contradicts RFC 001 or a document.

Write the question at the top of the review request, `.git-exclude/review-requests/H-001-06-review-request.md`, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-001-06-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files under `validation/vt-039/`, with messages of the form `validation: VT-039 <what>`. The terms are a commit of their own, before the results.
2. Before each commit, run the check of section 10, item 2, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. The review is answered in `.git-exclude/reviewed/H-001-06-review.md`.

[S-SRC-TREE]: ../../../docs/src/reference/sources.md#s-src-tree
[S-PORTS-TREE]: ../../../docs/src/reference/sources.md#s-ports-tree
