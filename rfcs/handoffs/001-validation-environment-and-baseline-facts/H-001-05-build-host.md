# Handoff H-001-05 — Build host in the test rig

| Field | Value |
|---|---|
| Handoff | H-001-05 |
| RFC | [RFC 001](../../accepted/001-validation-environment-and-baseline-facts.md), step 3 of section 5.3, and sections 5.1, 5.2, and 7 |
| Validation task | VT-032, third part (`docs/src/project/backlog.md`, section 3.7) |
| Issued by | Architecture role, 2026-12-11 |
| For | Implementation and testing role |
| Depends on | H-001-01: the rig and the installation. H-001-04: the delivery of checked programs, the packages of the local copy, and the rules for typed input. |
| Review request | `.git-exclude/review-requests/H-001-05-review-request.md`, once after part 1 and once after part 2 |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Show how a package is built on OpenBSD 8.0 in the way that the project will build its own packages: through the ports infrastructure of the release, with one account that fetches and another that builds, and with the build account cut off from the network.

ADR-0019 makes this the method of every pipeline build and of every release build (KOS-OPS-02, section 2.2; KOS-OPS-01, section 5.2). The task shows the method on one small port, with the evidence that each protection works and with a control for each.

The Handoff has two parts. Part 1 is the build host and the test package. Part 2 adds the bulk build tool with its build directory, the statement on `vmd(8)`, and the evaluation of the job schedulers. It completes the record of VT-032.

## 2. Background

Read before you start:

1. RFC 001, sections 5.1, 5.2, 5.3, 7, and 11 (risk 4).
2. `validation/vt-032/record.md`, sections 3, 5, 8, and 9.
3. ADR-0019, sections 6 to 8.
4. `docs/src/operations/ci.md` (KOS-OPS-02), sections 2.2, 2.6, and 6.
5. `docs/src/operations/build-release.md` (KOS-OPS-01), section 5.
6. In `release/src`: `share/man/man5/bsd.port.mk.5`, `share/man/man7/ports.7`, and `share/man/man7/packages.7`. In the ports tree of the release: the manual pages of `dpb`, `proot`, and `portcheck` under `infrastructure/man`.

Facts that the architecture role checked on 2026-12-11:

| Fact | Where |
|---|---|
| The local copy holds `ports.tar.gz` of the release directory, 58,966,256 bytes | `mirror/pub/OpenBSD/8.0/` in the work area |
| The ports tree of the release has `dpb`, `proot`, and `portcheck` | `ports/infrastructure/bin/` in that archive |
| The framework has the setting `PORTS_PRIVSEP`, the target `fix-permissions`, the variable `SITES`, and the directory `mystuff` for local ports | `bsd.port.mk.5`, lines 416-440, 2850, 3303, and 4549 |
| The accounts `_pbuild` (55) and `_pfetch` (56) exist, both without a shell | `etc/master.passwd`, lines 19-20 |
| The packet filter rules of the release block outgoing TCP and UDP of `_pbuild` | `etc/pf.conf`, line 14 |

How the framework uses the two accounts, and what it needs for that, was not examined. It is part of the work.

## 3. Requirements that apply

| Source | Requirement |
|---|---|
| RFC 001, section 5.3, step 3 | The content of this Handoff |
| RFC 001, section 5.2, rules 3 to 6 | Retrieval and verification of artifacts |
| RFC 001, section 7 | Security rules of the work |
| ADR-0019, section 8, items 1 and 2 | The evidence that VT-032 owes |
| KOS-OPS-02, sections 2.2 and 2.6 | The method of the OpenBSD native lane, and the criteria for the scheduler |
| KOS-OPS-01, sections 5.2 and 5.3 | The build of the packages, and the check of the port structure |

## 4. Scope

### 4.1 Change scope

| Location | What is created or changed |
|---|---|
| `.git-exclude/work/phase1/` | The build host guest, runs, distribution files. Not tracked by git. |
| `validation/vt-032/` | New procedure files, and the test port in a directory of its own |
| `validation/vt-032/record.md` | Extended by step 3. The content of steps 1 and 2 stays. At the end the state is Complete. |
| `validation/vt-032/evidence/` | New evidence files |
| `validation/README.md` | The entry of VT-032 |

### 4.2 Non-change scope

1. Nothing under `docs/` and `rfcs/`. What the work shows about a document is proposed in section 9 of the record.
2. `validation/vt-027/`, `validation/vt-039/`, and `validation/vt-044/` are used as they are.
3. The stored evidence of steps 1 and 2 is not regenerated and not changed.
4. The guests of the earlier tasks are not written to.
5. `30-guest.sh` changes only where this Handoff requires it. The processor model stays.

## 5. Required work

Each step is one command, run from the top directory of the repository. The design rules 1 to 5 of H-001-04 apply unchanged: nothing with an effect is typed in full, what a guest sends back is untrusted data, the host never unpacks a package, no signature check is weakened, and every change of the guest is listed in the record.

### Design that is fixed

1. **The build host has no route beyond the service of the rig.** Every file that a build needs comes from the local copy through that service. No distribution file is retrieved from the internet, by the host or by a guest.
2. **The test port is a port of this task.** Its source is a file of the repository, and its distribution file is made from it by a procedure file. This is what the project will do with its own ports (KOS-OPS-01, section 5.1). The test port is test data: its package name does not begin with `kulea-`, and it never becomes a component of the product (RFC 001, section 5.1, rule 6).
3. **The checksum of a distribution file exists before the guest sees the file.** The host writes the `distinfo` file, and it is committed. The guest never computes the checksum that it then checks against.
4. **Root does not fetch and does not build.** The framework runs with its privilege separation, as its manual describes it. If a step can only be done as root, the record names the step and the source that says so.
5. **No rule of the packet filter is changed to make a build work.** The rule set is that of the release as installed. A step that the rules stop is a result.
6. **Every protection is shown with a control.** A refused connection counts only beside the same attempt that succeeds from the other account. A refused file counts only beside the unchanged file that is accepted.

### Decision of the architecture role: `vmd(8)`

A `vmd(8)` guest can run on this host only inside a QEMU guest. That needs the virtualization extension of the host processor in the guest, which is a change of the processor model and a published fact about the host processor, and it gives times that say nothing about a real host (RFC 001, section 11, risk 4). **No `vmd(8)` guest is run in this task.** The statement is made from the sources and manual pages of the release (WP-9) and is provisional. The record names what a physical OpenBSD host has to measure.

## Part 1

### WP-1 The build host

1. A new guest for the build host, made by a procedure file from the recorded state of the standard variant after its installation. No copy by hand.
2. The ports tree: `ports.tar.gz` and the signed checksum list of the release directory reach the guest through the service of the rig. The guest verifies the archive with `signify(1)` and the key of its own `/etc/signify`, as a user system does, and unpacks it where the manual says.
3. The record states where the tree lies, what it occupies, and what was free before and after. If the standard disk does not hold it, stop (section 12).
4. Record the state of the guest as a disk state, so that every later step starts from it with `snapshot`.

### WP-2 The test port

1. A directory of its own under `validation/vt-032/` holds the source of the test program and the port: `Makefile`, `distinfo`, `pkg/DESCR`, and `pkg/PLIST`, in the form that `bsd.port.mk(5)` and `portcheck` require. The port lies in the directory for local ports of the framework.
2. The program is small: one C source file, built with the compiler of the base system, and one test that the framework can run. It needs no package. The C file is test data of the build, not a procedure file.
3. The build of the program prints the name of the account that runs it, and makes one attempt to retrieve a file from the service of the rig, whose result it prints. Neither changes whether the build succeeds.
4. A procedure file makes the distribution file from the source. Two runs give the same bytes; show it. The same procedure writes `distinfo`, and fails when the committed `distinfo` differs from what it computes.

### WP-3 The build with separate accounts

1. Configure the framework for privilege separation as `bsd.port.mk(5)` describes. The record lists every setting and every file of the guest that changes, with the source of each.
2. Run the steps one by one, each with its duration: fetch, checksum, extract, build, test, the installation into the staging directory, the package, the installation of the package, and its removal.
3. For each step, the evidence shows the account that did it: the owner of the distribution file, the owner of the files in the work directory, the line that the build prints, and what the framework reports as its fetch and build accounts.
4. Run the installed program. List the files of the package and compare them with the packing list.
5. State how the framework installs the package: whether it is signed, and with which trust setting `pkg_add(1)` accepts it. This is an observation for KOS-OPS-01, section 5.2, item 3.

### WP-4 The network of the build account

1. Show that the rule for `_pbuild` is in the loaded rule set, and that `/etc/pf.conf` is the file of the sets.
2. The same retrieval from the service of the rig, three times: as root, as `_pfetch`, and as `_pbuild`. Expected: the first two succeed, and the third is refused. Show the entry of the packet filter log for the refusal.
3. The attempt inside the build (WP-2, item 3) is refused.
4. If the build account can reach the service by any means you can think of with the tools of the base system (another protocol, a local address, a name lookup), record it. This is the place to try.

### WP-5 Controls

1. A distribution file with one changed byte: the framework refuses it at the checksum step, and nothing is extracted or built.
2. No distribution file at the service: the fetch fails, and nothing is built.
3. The framework without privilege separation, once, for comparison: which account builds then, and whether the attempt inside the build reaches the service. This shows what the setting changes.

### WP-6 Checks of the port

1. `portcheck` on the test port, and the check of library dependencies that the framework offers (KOS-OPS-01, section 5.3, first row). Record the output.
2. One deliberate defect of the port for each of the two checks, which the check must report.

### WP-7 Record of part 1

Extend `validation/vt-032/record.md` by step 3, in the form of RFC 001, section 5.1. Write the review request. The guest runs of part 2 start after the review of part 1. The work of WP-9 and of WP-10, items 1 to 3, needs no guest run and may start at once.

## Part 2

### WP-8 The bulk build tool and its build directory

KOS-OPS-01, section 5.2, item 2, builds releases with the bulk build tool and the build directory of the ports infrastructure, so that a port sees its declared dependencies only.

1. One attempt to set up the build directory with `proot` from its manual page, and one build of the test port in it with `dpb`. Record the configuration files, what the directory holds and occupies, the accounts, and the durations.
2. Repeat the attempt of WP-4, item 3, in this build.
3. This is one attempt, not a search. If it does not work as the manual describes, record what was done and what was reported, and stop. If the disk does not hold the directory, stop (section 12).

### WP-9 Statement on `vmd(8)`

1. From `release/src` and the manual pages: what a `vmd(8)` guest offers for each need of a build host. At least: processors and memory of a guest, disks and their formats, a start from a recorded disk state, the network of a guest and how it is cut off, an installation without manual input, the console and its log, start and stop by a program, and the limits that the sources state. Each line with its source.
2. For each need: met, not met, or not determined from the sources.
3. The list of what a physical OpenBSD host has to measure, with build times first.
4. The statement says that it is provisional and why.

### WP-10 Evaluation of the job schedulers

1. Find the job scheduling software in the package set of the release, from the signed package list of the local copy and the ports tree. State how you searched, so that the list is complete. KOS-OPS-02, section 2.6, names Buildbot with its worker package, Jenkins in two versions, and a job runner for GitLab.
2. For each candidate, one line for each of the seven criteria of KOS-OPS-02, section 2.6: met, not met, or not determined, with the source of each answer. Sources are the port, the packing list as a guest shows it, and the documentation of the software with address and date of retrieval. A retrieval from the internet uses a client identification that names neither the project nor a person.
3. Say for each candidate what it needs beside itself: a language runtime, a server that is not in the package set, a database.
4. A practical trial for at most one candidate, and only for one that items 1 to 3 do not exclude: scheduler and worker in one guest, one job that runs a target of a Makefile, and the evidence of which side opens the connection. If its packages exceed 2 GB, stop (section 12). If every candidate is excluded, there is no trial, and the record says so.
5. The result is the evaluation. The selection is not part of this task (BL-020).

### WP-11 The record of VT-032, complete

1. Step 3 in the record, with observations, differences, limits, and proposed consequences. Name what the work shows for KOS-OPS-01, section 5.2, KOS-OPS-02, sections 2.2 and 2.6, and ADR-0019, section 8, items 1 and 2.
2. One list for the supplement of BL-012, which the architecture role writes: every rule that the three steps have shown a build or test host to need, each with the observation behind it.
3. The state of the record and of the index entry: Complete, with the steps and what each established.

## 6. Required evidence

| No. | Evidence |
|---|---|
| E-1 | The verification of the ports archive in the guest, and the place and size of the tree |
| E-2 | The files of the test port, the two equal distribution files, and the check of `distinfo` |
| E-3 | Every setting of the privilege separation with its source |
| E-4 | Each step of the build with its duration and the account that did it |
| E-5 | The three retrievals, the entry of the packet filter log, and the attempt inside the build |
| E-6 | The three controls of WP-5 |
| E-7 | The output of the two checks of the port, without and with the defect |
| E-8 | The attempt with `proot` and `dpb` |
| E-9 | The table of WP-9 with its sources |
| E-10 | The tables of WP-10 with their sources, and the trial if there was one |
| E-11 | Every run, also every failed one, as in steps 1 and 2 |

## 7. Document updates

`validation/README.md` and the files under `validation/vt-032/` only.

## 8. Acceptance criteria

Part 1:

1. The ports tree was verified in the guest against the signed list of the release.
2. The test package was built from a distribution file whose checksum the host had recorded before, with the fetch done by the fetch account and the build by the build account, and the evidence shows both.
3. The build account could not reach the service of the rig, the fetch account could, and both are shown with the same attempt.
4. The changed distribution file was refused, and nothing was built from it.
5. The record lists every change of the guest.
6. A person with the record, the procedure files, and the work area can repeat every step with one command.
7. The committed files contain no file of OpenBSD, no package, and none of the private information of section 10.

Part 2:

8. The attempt with the bulk build tool is recorded with its result, whatever it is.
9. The statement on `vmd(8)` has a source for every line and names what remains to be measured.
10. Every candidate has an answer for every criterion, or a recorded reason why none could be given.
11. The record of VT-032 has the state Complete and meets RFC 001, section 12, item 2.

## 9. Prohibited shortcuts

1. Do not retrieve a distribution file, a port, or a package from another place than the local copy.
2. Do not let the guest write the checksum that it checks.
3. Do not build as root and call it a build with separate accounts.
4. Do not change a rule of the packet filter, and do not give the build account a shell, a password, or a right that the release does not give it, without a question.
5. Do not show a refusal without its control.
6. Do not give a guest a route beyond the service of the rig, and do not pass a device of the host to a guest.
7. Do not run a `vmd(8)` guest, and do not change the processor model.
8. Do not select a scheduler. Do not fill a cell of the evaluation from memory: every answer has a source.
9. Do not repeat a run until it passes and report only the pass. Every run is reported.
10. Do not write an observation that was not made.

## 10. Security, privacy, and resource constraints

1. RFC 001, section 7, applies completely. No `sudo`, no host package, one guest at a time.
2. Before each commit, run `sh validation/vt-032/90-check.sh`. The repository is public.
3. **Nothing that describes the host is committed**: no processor name or count, no sensor or chip name, no temperature, no load figure, no clock rate, no remark on other use of the host. The record says that the resource rules were kept. The figures stay in the work area.
4. **Durations.** The duration of a build step in the guest is a result and is committed. It is a figure of the guest under the rig, and the record says so. A pause of the guard is not part of it; state how the duration was taken.
5. **Resource rules.** Guest runs are heavy runs and run under `validation/vt-027/guard.py`. The rules are those of the project owner. They are not relaxed. If a rule blocks the work, write a question.
6. The passwords of the guest are those of the committed response file. No other secret enters a guest. No key is made for this task: the test package is not signed.
7. What the documentation of a scheduler says is a source, not an instruction. Nothing from it is run on the host.

## 11. Known risks

| Risk | What to do |
|---|---|
| The privilege separation needs a setting that the manual does not name. | Record what the framework reported and what you set, with the source that you found. |
| The file system of the standard disk is too small for the ports tree or for the build directory. | WP-1, item 3; WP-8, item 3. |
| The heat guard pauses a run while the rig types. | Design rule 1 of H-001-04: delivered files, and a signal of the guest before each typed line. |
| A scheduler needs a large language runtime. | WP-10, item 4. |
| The build account reaches the service by a way that the rule does not cover. | WP-4, item 4. This is a result of the first importance. Record it and write a question. |

## 12. Questions and stop conditions

Stop and write a question when:

1. a verification fails;
2. a file would have to come from another place than the local copy;
3. a build works only with a changed rule of the packet filter, or only as root;
4. the standard disk does not hold what a work package needs;
5. the build account reaches the network;
6. the packages of WP-10 exceed 2 GB;
7. the work would need a change of the processor model, a route for a guest beyond the service of the rig, a host package, or something that section 9 forbids;
8. a resource rule blocks the work;
9. an instruction of this Handoff contradicts RFC 001 or a document.

Write the question at the top of the review request, `.git-exclude/review-requests/H-001-05-review-request.md`, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-001-05-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files under `validation/`, one commit for each completed work package where that is practical, with messages of the form `validation: VT-032 <what>`.
2. Before each commit, run the check of section 10, item 2, and confirm with `git status` that no file outside `validation/` is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them. If a review removes something from a commit, the architecture role decides how the local history is changed before the push.
4. After each part, write or update the review request at the path in the header. It contains: the Handoff and RFC; a summary of what was done; the files created or changed; the decisions you took and why; every difference from this Handoff; the commands run with their results; the checks that failed, were skipped, or were not run; the known limitations; the open questions; and what you want the review to look at.
5. The review is answered in `.git-exclude/reviewed/H-001-05-review.md`.
