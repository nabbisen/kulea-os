# RFC 004 — Publication of the documentation and its consistency checks

**Status.** Implemented
**Tracks.** Backlog item BL-004 (KOS-PMG-04, section 4.1): publication setup for the documentation set, with the mdBook build and the consistency checks of the baseline.
**Touches.** A new directory `.github/workflows/`, a new directory `docs/tools/`, `docs/book.toml`, `README.md`, and the documents of section 14.

## 1. Summary

The documentation in `docs/src` is published as a book on GitHub Pages, which the project owner has configured for the repository. A workflow of GitHub Actions builds the book from the trunk and publishes it. The programs that check the documentation set, which are kept outside the repository today, are added to it, and the workflow runs them before it publishes.

## 2. Motivation

1. The documentation is the specification of the project, and a reader has to build it to read it as a book.
2. The consistency checks run on one workstation, from files that the repository does not hold. No other person can run them, and the public repository does not show that they pass. BL-004 is needed before the documents change at gate G1 (`rfcs/README.md`).
3. Three files of the documentation set are generated. Nothing in the repository says by what, and nothing prevents an edit by hand.

## 3. Goals and non-goals

Goals:

1. Every push to the trunk that changes the documentation publishes the book, and only when the checks pass.
2. The checks and the generators are in the repository, with one command that runs all of them.
3. The workflow uses nothing that is not fixed by a checksum or by a commit identifier.

Non-goals:

1. The documentation check of the merge gate (KOS-OPS-02, section 3.2). That check runs on the project's own OpenBSD hosts, which are built in Phase 2. This RFC publishes; it gates no change.
2. A user guide, translations, and the documentation pipeline of VT-043.
3. A site of the project, a domain of its own, and the publication of anything outside `docs/src`.

## 4. Scope

In scope: the workflow, the programs of section 5.2, the settings of the book that publication needs, and the statement of the generated files.

Out of scope: every change of the content of a document, apart from section 14.

## 5. Design

### 5.1 The workflow

One file, `.github/workflows/docs.yml`.

1. **Trigger.** A push to `main` that changes `docs/`, `docs/tools/`, or the workflow file, and a start by hand. No pull request trigger, no schedule.
2. **Permissions.** Read access to the content for the build job. The deployment job alone has the two permissions that GitHub Pages requires. No secret of the repository is used.
3. **Actions.** Only actions that GitHub maintains for checkout and for Pages. Each is named by its full commit identifier, with the version in a comment.
4. **mdBook.** The release file of one fixed version, the version that the checks were developed with. Its SHA-256 checksum is written in the workflow and verified before the file is unpacked. No package manager and no build from a registry.
5. **Steps.** Checkout; the checks of section 5.2; the build of the book; the upload; the deployment. A failed check ends the run before the build, and the published book stays as it was.
6. **Python.** The checks use the Python 3 of the runner and its standard library only.
7. **One run at a time.** A newer run replaces a run that waits.

### 5.2 The checks and the generators

They move from the unversioned work area to `docs/tools/`. They are Python 3 programs that use the standard library only.

| Program | Function |
|---|---|
| Structure and editorial check | Headers, section numbers, status values, and the wording rules of KOS-REF-03 |
| Cross-reference check | Every identifier and every link between documents resolves |
| Source reference check | Every source that is cited is in the register, and the reverse |
| Acceptance check | Every requirement of priority P1 has its acceptance item |
| Generators | `SUMMARY.md`, the source register, and section 6 of the acceptance document |
| Master list of the sources | The list from which the source register is generated and against which the source reference check compares. It is a text file, not a program |

1. One entry point, `sh docs/tools/check.sh`, runs the checks and reports each result. It changes no file.
2. The workflow fails when a generated file differs from the output of its generator.
3. Before they are committed, the programs are read for private information of the workstation and for paths of the work area, and the publication check of the rig is run on them.
4. A program that serves the research of the baseline only, and not its maintenance, is not moved.
5. The programs name paths of the unversioned work area today. In the repository they name paths under `docs/` only.

### 5.3 Settings of the book

`docs/book.toml` states the address of the published book, so that its error page and its links work under the path of the repository. A link from each page to its source file is added.

### 5.4 What the published book states

The first page of the book already states the version of the project and that no software has been released. The book is built from the trunk, so it shows the newest committed state and not a release. The row of the documentation baseline on the first page says so.

## 6. Compatibility and migration

None. The local build of the book stays as it is.

## 7. Security

1. **A workflow runs code of other parties on a machine of GitHub.** Rule 3 of section 5.1 fixes every action to a commit, and rule 4 fixes mdBook to a checksum. An update of either is a reviewed change of the workflow file.
2. **The workflow can publish.** It runs for pushes to `main` only, and only the architecture role and the project owner push there. It does not run for a pull request, so a change from outside cannot start it with the permissions of the repository.
3. **Nothing private is published.** The book holds `docs/src` only, which is already public. The programs of section 5.2 are checked before their first commit (section 5.2, item 3).
4. **No secret.** The workflow needs none, and none is created.
5. **Dependence on one service.** GitHub hosts the repository, runs the workflow, and serves the book. The book can be built anywhere with mdBook, and the repository is a complete copy. This RFC adds no dependence for the product.

## 8. Operation

The architecture role reads the result of the workflow after each push that changes the documentation, and reports a failed run to the project owner. A failed run publishes nothing.

## 9. Verification

1. A run on the trunk publishes the book, and its first page shows the version of `CHANGELOG.md`.
2. A trial change with a broken cross-reference, on a branch and started by hand, ends at the checks and publishes nothing. The branch is deleted.
3. A trial with a changed checksum of mdBook ends before the build.
4. `sh docs/tools/check.sh` gives the same results on the workstation as the unversioned programs give for the same tree.

## 10. Alternatives

| Alternative | Why not |
|---|---|
| Build the book on the workstation and push it to a branch | The built book enters the history with every change, and nothing shows that the checks ran |
| Publish without the checks, and add them later | The published book would not be tied to the checks, and BL-004 names both |
| Wait for the project's own job hosts | They are built in Phase 2. The documents change at gate G1 before that |

## 11. Risks and open questions

| No. | Risk or question | Effect | Handling |
|---|---|---|---|
| 1 | The source of GitHub Pages | The design needs the source "GitHub Actions" | Settled: the project owner selected "GitHub Actions" (2026-12-16) |
| 2 | KOS-OPS-02 names the project's own OpenBSD hosts for the documentation check of the merge gate | A reader takes the workflow for that check | Non-goal 1; one sentence in KOS-OPS-02 (section 14) |
| 3 | The programs were written for one workstation | They may assume its paths or its Python version | Section 9, item 4; the Python version of the runner is recorded |
| 4 | The search index of the book is about 10 MB | Slow first search for a reader | Recorded; reduced only if the project owner asks |
| 5 | The amount of work is not estimated | No date | Small: no guest, no rig. The architecture role reports after the first run |

## 12. Acceptance criteria

1. The book is served at the address of the repository on GitHub Pages and shows the documents of the trunk.
2. The workflow names every action by a commit identifier and verifies mdBook by a checksum.
3. The three trials of section 9 gave the results stated there.
4. `docs/tools/` holds the programs of section 5.2 with one entry point, and the committed files contain no private information.
5. KOS-REF-03 names the generated files and their generators.

## 13. Work breakdown

One unit, carried out by the architecture role: it needs no guest and no rig, and it does not touch the files of the development team. The project owner reviews the workflow file before its first push. No Handoff.

## 14. Effect on documents and releases

| Document | Change |
|---|---|
| KOS-REF-03 | The generated files, their generators, and the entry point of the checks |
| KOS-OPS-02, section 3.2 | One sentence: the publication workflow is not the documentation check of the merge gate |
| KOS-PMG-04, BL-004 | Done |
| `README.md` | The address of the published book |
| `rfcs/README.md` | The state of this RFC; BL-004 leaves the planned work |
| `ROADMAP.md`, `CHANGELOG.md` | One version |

## History

| Date | Change |
|---|---|
| 2026-12-19 | Proposed. |
| 2026-12-19 | Accepted by the project owner. Moved to `accepted/`. |
| 2026-12-19 | Section 5.2, as carried out. The patterns that name projects of the early drafts are not part of the published check; the architecture role runs them locally. The matrix generator writes section 6 of the acceptance document only, and the helper that linked identifiers in the whole document is not moved. One generator reads a file outside `docs/`: `validation/vt-039/evidence/results.txt`. |
| 2026-12-19 | Section 5.3, as carried out. `docs/book.toml` states the path of the site. The link from each page to its source file is not added: mdBook labels it "Suggest an edit", and the contribution policy (BL-005) does not exist yet. It is added with BL-005. The project owner was told before the review of the workflow. |
| 2026-12-19 | Section 9, results. Item 1: the first run on the trunk published the book at `https://nabbisen.github.io/kulea-os/`; its first page shows the version of `CHANGELOG.md`. Item 2: a run on a branch with a broken cross-reference ended at the checks. Item 3: a run on a branch with a changed checksum ended at the verification of mdBook. Neither run built or published, and both branches are deleted. Item 4: the four checks give the same output as the unversioned programs on the same tree. The runner has Python 3.12.3 (risk 3). The search index is about 10 MB (risk 4). |
| 2026-12-19 | Implemented, with version 0.11.0 of the project (section 14). The project owner reviewed the workflow file before its first push. Moved to `done/`. |
