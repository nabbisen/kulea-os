# Handoff H-001-02 — Re-verification of release facts (VT-039)

| Field | Value |
|---|---|
| Handoff | H-001-02 |
| RFC | [RFC 001](../../accepted/001-validation-environment-and-baseline-facts.md), section 5.4, and sections 5.1 and 5.2 |
| Validation task | VT-039 (`docs/src/project/backlog.md`, section 3) |
| Issued by | Architecture role |
| For | The role that carries out the foundation work. On the instruction of the project owner of 2026-12-09 this is the architecture role, with a review by a reader who did not do the work. |
| Depends on | H-001-01: the verified source archives in the work area, and an installed guest |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Establish, for every fact that the documentation took from a development tree of OpenBSD, whether it holds for the OpenBSD 8.0 release.

The result is a validation record with one result for each entry in scope. It changes no document. The architecture role corrects the documents from the reviewed record.

## 2. Background

The documentation baseline was written from the development branches of the OpenBSD source and ports trees, as they were shortly after the 8.0 release, and from a later state of Xenocara. The source register, KOS-REF-02, states this limit (section 3, limits 1 and 2) and assigns the check to VT-039. Until the check is done, every statement that cites an entry of sections 5, 6, or 7 of the register is a statement about a development tree.

Read before you start:

1. RFC 001, sections 5.1, 5.2, 5.4, and 7.
2. `docs/src/reference/sources.md`, sections 2 and 3, and the form of the entries in sections 5, 6, and 7.
3. `docs/src/project/backlog.md`, the row of VT-039.
4. `validation/vt-032/record.md`, sections 5 and 8, for the rig.

## 3. Requirements that apply

| Source | Requirement |
|---|---|
| RFC 001, section 5.4 | Scope, method, and the four results |
| RFC 001, section 5.1 | Form and rules of the validation record |
| RFC 001, section 5.2, rule 5 | A source archive is verified before it is used |
| RFC 001, section 7 | Security rules of the work |
| KOS-REF-02, section 2, rule 4 | The column "Claims supported" is what an entry covers. It is the claim that is judged. |

## 4. Scope

### 4.1 Change scope

| Location | What is created |
|---|---|
| `.git-exclude/work/phase1/release/` | The extracted source archives of the release. Not tracked by git. |
| `validation/vt-039/record.md` | The record of VT-039 |
| `validation/vt-039/` | The procedure files, the table of results, and the evidence that the record cites |
| `validation/README.md` | The entry of VT-039 |

### 4.2 Non-change scope

1. Nothing under `docs/` and `rfcs/`. A statement that does not hold is reported in section 9 of the record.
2. The trees under `.git-exclude/projects/` are read only. Nothing in them is updated, pulled, or checked out.
3. The procedure files of `validation/vt-032/` are used as they are. A change that this work needs in them is a difference and is stated.
4. No file of the extracted archives is built or executed.

## 5. Required work

### WP-1 Release sources

1. Verify `src.tar.gz`, `sys.tar.gz`, `xenocara.tar.gz`, and `ports.tar.gz` of the local copy against the signed checksum list again, and extract them into the work area. Record the size and SHA-256 of each archive.
2. Extract without the owner and the modes of the archive, and refuse members whose path leaves the target directory.
3. Treat the extracted files as data. Procedure files read them. Nothing in them is run.

### WP-2 Inventory

1. From sections 5, 6, and 7 of KOS-REF-02, make a table with one row for each entry: the identifier, the section, and every file or directory that the entry cites.
2. A procedure file derives the cited locations from the text of the entry. Where the text does not name a location that the procedure can resolve, the location is assigned by hand in a file of its own, so that every hand assignment can be reviewed.
3. The count of entries equals the count in the register. A difference from the 254 entries that RFC 001 names is stated.

### WP-3 Comparison

1. For each cited file, compare the file of the development tree that was read (src `9720849d`, ports `0d297332`) with the file of the release archive. A cited directory is compared file by file.
2. Result for a file: identical; differs; absent from the release; or absent from the development tree. The last is a defect of the register entry and is reported.
3. Xenocara was read from a public conversion and is not in the working copy. Its entries are therefore not compared. Their claims are judged directly on the files of the release archive (WP-4).

### WP-4 Judgement

1. An entry whose files are all identical has the result **identical**.
2. For every other entry, read the cited files in the release version and judge each claim of the column "Claims supported" against them. The result is **differs, claim holds**; **differs, claim does not hold**; or **absent from the release**.
3. Where an entry supports several claims and only some hold, the result is "does not hold", and the record states which claims.
4. For every claim that does not hold, name the documents that cite the entry and the statements in them that rest on the claim.
5. A judgement states the file and the lines of the release on which it rests. A quotation is short.

### WP-5 Named facts

Answer each fact that VT-039 names in KOS-PMG-04, by name, with its evidence: the facts about the installation script; the console scripts of `xenodm`; the ownership and mode of the video device nodes; the group that a console session receives; the port files of the default browser; the requests of the installation script to the mirror list host; the default `ntpd.conf`; the names by which `glxinfo` reports software rendering; and the options of the X tools that the qualification uses.

### WP-6 Observation on an installed system

Observe on an installed guest of H-001-01, started with writes that do not reach the disk image: the ownership and mode of the video device nodes, the group that a session on the console receives, and the content of the default `ntpd.conf`. Compare each with what the sources of the release say.

### WP-7 Record

Write `validation/vt-039/record.md` in the form of RFC 001, section 5.1, and the entry in `validation/README.md`. The table of results is a text file beside the record, with one row for each entry.

## 6. Required evidence

| No. | Evidence | File |
|---|---|---|
| E-1 | Verification of the four archives, with size and SHA-256 | Text file |
| E-2 | Inventory: every entry in scope with its cited locations, and the hand assignments | Text files |
| E-3 | Result of the comparison for each cited file | Text file |
| E-4 | Result for each entry, with the basis of each judgement | Text file, and record, section 6 |
| E-5 | Answer for each named fact | Record, section 6 |
| E-6 | Output of the installed guest for the three observed facts | Text file |

## 7. Document updates

`validation/README.md` and the files under `validation/vt-039/` only.

## 8. Acceptance criteria

1. Every entry of sections 5, 6, and 7 of KOS-REF-02 has exactly one result, and the counts of the four results add up to the count of the entries.
2. Every result other than "identical" names the file and lines of the release on which it rests.
3. Every named fact of VT-039 has an answer.
4. Every claim that does not hold is listed in section 9 of the record with the documents and statements that rest on it.
5. A person with the record, the procedure files, and the work area of H-001-01 can repeat the comparison with one command per step.
6. The committed files contain no source file of OpenBSD, no archive, and none of the private information named in RFC 001, section 5.1, rule 5.

## 9. Prohibited shortcuts

1. Do not give the result "identical" to an entry whose files were not compared.
2. Do not judge a claim from memory or from the development tree. The release file decides.
3. Do not skip an entry because its location is hard to resolve. Resolve it by hand and say so.
4. Do not correct the register or a document as part of this work.
5. Do not build or run anything from the extracted archives.
6. Do not copy source files of OpenBSD into the repository. Quote the lines that a judgement needs.
7. Do not write an observation that was not made.

## 10. Security and compatibility constraints

1. RFC 001, section 7, applies completely.
2. The archives are verified immediately before extraction.
3. Programs that read the extracted files run without the directory of those files in their search paths.
4. Before each commit, the check of `validation/vt-032/90-check.sh` is run.

## 11. Known risks

| Risk | What to do |
|---|---|
| An entry cites a location in words, not as a path. | Assign it by hand (WP-2). |
| Many files differ in ways that do not touch the claim, such as revision lines. | The claim is judged, not the file. State the kind of difference. |
| A claim cannot be judged from the release sources alone, because it describes behavior. | Give the result on the text of the source, and state the limit. Behavior is the subject of other validation tasks. |
| The number of differing entries is large. | The work is complete only when all are judged. Report progress by section. |

## 12. Questions and stop conditions

Stop and report when: a verification fails; an instruction of this Handoff contradicts RFC 001; or a judgement would need a decision on the design.

## 13. Commit, push, and review

1. Commit only files under `validation/`, with messages of the form `validation: VT-039 <what>`.
2. Before a push, run the check of section 10, item 4, and confirm that no file outside `validation/` is staged.
3. Before the first push, a reader who did not do the work reviews the record, the procedure files, and the table of results.
