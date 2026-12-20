# Handoff H-003-04 — Login class and resource limits (VT-014)

| Field | Value |
|---|---|
| Handoff | H-003-04 |
| RFC | [RFC 003](../../accepted/003-desktop-session-toolkit-and-privilege.md), sections 5.2, 5.5, 5.6, 5.7, and 7; of [RFC 001](../../done/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2, and 7 |
| Validation task | VT-014 ([KOS-PMG-04](../../../docs/src/project/backlog.md), section 3.3) |
| Issued by | Architecture role, 2026-12-19 |
| For | Implementation and testing role |
| Depends on | H-003-02: the guest with the default service set (`vt015-d`), the prototype of the profile, and the procedure files of VT-015 |
| Review request | `.git-exclude/review-requests/H-003-04-review-request.md` |

Paths that begin with `.git-exclude/` are in the working copy of the project team. They are not part of the repository.

## 1. Purpose

Show on OpenBSD 8.0, in the test rig, that a login class supplied in `/etc/login.conf.d` governs a session that `xenodm(1)` starts, and measure the resource limits that the default browser and an office suite need under a stated workload. The result is the evidence for the limits of the class `kulea` (ADR-0028, section 6, rule 6).

## 2. Background

1. The account that the installer creates has the class `staff`. On amd64 the class `default` sets the data size of a process to 1536 MB, the processes to 128 (256 at most), the open files to 512 (1024 at most), and the stack to 4 MB. `staff` raises the upper limit of the data size to infinity and the processes to 256 (512 at most).
2. The documents state from sources that `xenodm(1)` applies the class of the account, and that a class file in `/etc/login.conf.d` takes precedence over the same class in `/etc/login.conf`. Neither has been observed.
3. The documents use the term "reference workload" (ADR-0013, ADR-0028, KOS-ARC-05, and the entries of VT-004 and VT-014) and define it nowhere. This Handoff defines one (WP-2). After the review the architecture role proposes it for the documents, and VT-004 uses the same one.
4. ADR-0030 proposes Firefox ESR as the browser and has not selected the office suite. This task uses LibreOffice, the candidate with the largest packages. That is evidence for the limits and no selection.
5. A limit of the class is one bound. The kernel has bounds for the whole system (`kern.maxfiles`, `kern.maxproc`, `kern.maxthread`), which a desktop session may reach first.

## 3. Requirements that apply

- RFC 003, section 5.2 (one result for every row), 5.5 (inputs), 5.6 (the reference workload), 5.7 (measurements), and 7.
- ADR-0028, section 6, rule 6, and section 8, item 1; ADR-0011, section 8, item 6; KOS-ARC-04, section 4.3; KOS-ARC-02, deviation DEV-03; KOS-SEC-03, section 2.
- The supplement of BL-012, `.git-exclude/rules/project-instructions-openbsd-hosts.md`.

## 4. Scope

### 4.1 Change scope

1. The new directory `validation/vt-014/`: the record, the procedure files, the class files, the generator of the workload content, and the evidence.
2. One row for VT-014 in `validation/README.md`.

### 4.2 Non-change scope

No file under `docs/`. No file of another validation task: the procedure files of the rig and of VT-015 are imported. No recorded state of an earlier task is written to.

## 5. Required work

### Design that is fixed

1. **`/etc/login.conf` is not changed.** It has the checksum of the file set before and after every run. The one exception is row C-3, in the snapshot of its run.
2. **A class file names its source.** In the rows of group C the class `kulea` has values that neither `default` nor `staff` has, so that a limit read in the session can come from that file alone.
3. **A limit is read where it acts**: in a process of the session, both the current and the upper value. What `userinfo(8)` or the password file says about the account is no evidence for the session.
4. **The workload is the one of WP-2**, complete and unchanged for every run. Its content is made by a program of the task with stated parameters. Nothing comes from the network.
5. **Measured, then proposed, then confirmed.** The limits are measured with a class that does not limit. The record proposes values and states the rule by which it derived them. A run with the proposed class shows that the workload reaches no limit. The architecture role decides the values.
6. **The rows are those of WP-3.** Do not add a row, and do not leave one out.

### WP-1 Packages and the guest

Add LibreOffice with its dependencies to the local copy, by the procedure of the rig; the packages are verified in the guest by `pkg_add(1)`. State the list with sizes. A new image on the base of `vt015-d`, with the packages and the content of WP-2. Record its disk state. The rows run from that state, on a snapshot.

The test account is changed from `staff` to the class of a row with `usermod(8)`, which is what the site script of the installation will do (ADR-0028, section 6, rule 6).

### WP-2 The reference workload

A default session of the Xfce profile with the default service set, in the standard variant of the guest (4096 MB of memory, 2 processors, a display of 1360 by 768).

| Program | Open in it |
|---|---|
| Firefox ESR, one window | Eight tabs of local files: four pages of text with 20 images each (1280 by 720); two pages whose script builds a table of 20,000 rows and sorts an array of 1,000,000 numbers every 10 s; one page that plays a video of 1280 by 720 with sound in a loop; one PDF file of 100 pages in the viewer of the browser |
| LibreOffice | One text document of 100 pages with 20 images, and one spreadsheet of 20,000 rows and 20 columns with one column of formulas and one chart |
| The file manager | The home directory, with a folder of 1,000 files |
| The text editor of the profile | One text file of 1 MB |
| A terminal | One shell |
| `mpv` | One sound file in a loop, without a window |

**Activity.** When everything is open, 20 minutes. Every 30 s the host performs one step of a fixed cycle of four: the next tab of the browser and five pages down; one changed cell in the spreadsheet; five pages down in the text document; a change of the folder in the file manager.

**Readings.** Every 30 s, by a job of root, with the moment of each: for every process of the test account its data size, its resident size, and its open files; the number of processes and of threads of the account; `kern.nfiles`, `kern.nprocs`, and `kern.nthreads`; memory and swap in use; the use of `/tmp`.

The record states the workload completely: the parameters of the generator, the sizes and checksums of the files, the format of the video and of the sound, and the versions of the programs. Where an element cannot be made as written (a format that the browser does not play without a further package), state the replacement and why.

### WP-3 The rows

**The class and the session**

| Row | What is shown | Asked by |
|---|---|---|
| C-1 | A class `kulea` in `/etc/login.conf.d/kulea`, with `/etc/login.conf` unchanged, governs a session that `xenodm(1)` starts for an account of that class: the current and the upper values, read in a process of the session, are those of the file | ADR-0028 §8.1; ADR-0011 §8.6; KOS-ARC-04 §4.3 |
| C-2 | The same in the fallback session, and in a program that a start entry of the session runs | KOS-ARC-04 §4.3 |
| C-3 | With a class of the same name added to `/etc/login.conf` in the snapshot of the run, the file in `/etc/login.conf.d` decides | KOS-ARC-02, DEV-03 |
| C-4 | The class takes its authentication styles and its password hashing from `default`: the sign-in at the sign-in screen and the unlock of the screen locker work, and a password that is set under the class has the same scheme and cost as one set under `default`. The record states scheme and cost, and no part of a hash | ADR-0028 §6, rule 6; KOS-SEC-03 §2 |
| C-5 | The same class governs a sign-in on the text console | ADR-0028 §6, rule 6 |

**The limits under the workload**

| Row | What is shown | Asked by |
|---|---|---|
| W-1 | The workload with the limits of the class `default`: whether it runs to its end, which limit is reached first, and what the user is shown when it is reached | ADR-0028 §8.1 |
| W-2 | The same with the class `staff`, which is the class of the installer | ADR-0028 §8.1 |
| W-3 | The peaks under the workload with a class that does not limit, in at least three runs, with the range: for each resource of a class (data size, stack, processes, open files) the highest value of a process or of the account, and the program that holds it | ADR-0028 §8.1 |
| W-4 | The values that the record proposes for the class `kulea`, with the rule of their derivation; and the workload in three runs with that class, in which no limit is reached | ADR-0028 §6, rule 6 |
| W-5 | With one limit set just below its measured peak, for the data size and for the open files: what fails, and what the user is shown | ADR-0028 §8.1 |
| K-1 | The peaks of `kern.nfiles`, `kern.nprocs`, and `kern.nthreads` under the workload against `kern.maxfiles`, `kern.maxproc`, and `kern.maxthread` of the release | KOS-ARC-02 |

The readings of memory, swap, and `/tmp` are recorded with W-3 for VT-004. This task proposes no minimum size.

### WP-4 The record

`validation/vt-014/record.md`, in the form of RFC 001, section 5.1, with the coverage table of WP-3 and the complete statement of the workload. The proposed consequences name the statement of a document and the correction; a bound of the kernel that the workload comes near is one of them.

## 6. Required evidence

| Evidence | Content |
|---|---|
| For each row | The commands or the test program with their output |
| The class files | Each file that a row used, as installed |
| The generator of the workload | The program, its parameters, and the list of the files with sizes and checksums. The generated files are not committed |
| The readings of W-3 and K-1 | As text files, one line for each moment |
| The record | Coverage table, the workload, observations, differences, limits, proposed consequences |

## 7. Document updates

None by this Handoff. The architecture role decides the proposed consequences and changes the documents.

## 8. Acceptance criteria

1. Every row of WP-3 has one result of RFC 003, section 5.2, and each that is not "Shown" names what is missing or what was tried.
2. The workload is stated so that another person can make it again from the record and the committed files.
3. The measurements state runs, range, and method, and every reading names its moment.
4. `/etc/login.conf` has the checksum of the file set at the points that the record names.
5. `sh validation/vt-032/90-check.sh` passes; the evidence of VT-032 and `sh validation/vt-044/98-evidence.sh` give the results that they gave before; the recorded states of earlier tasks are unchanged.

## 9. Prohibited shortcuts

1. Do not raise a limit of the kernel or of a class to make a run pass. A limit that is reached is a result.
2. Do not shorten or lighten the workload for a row. A run that the heat guard pauses takes longer; it is not changed.
3. Do not relax the confinement of the browser.
4. Do not report the peak of one run as a typical value.
5. Do not give the guest a network or a file of the host that is not an input of RFC 003, section 5.5.

## 10. Security, privacy, and resource constraints

1. `sh validation/vt-032/90-check.sh` before each commit. Output of the kernel holds a clock rate of the host: such a line is not copied.
2. Every run of a guest goes through the heat guard, at the lowest priority. The resource rules are not relaxed. One guest at a time. This workload is the heaviest of the guests so far: expect pauses, and plan the runs for them.
3. Every wait has an end, stated in the procedure before the run. A run that passes it is stopped and recorded; it is repeated once at most, and only for a cause of the rig. A guest that stops answering is stopped at once and reported.
4. Figures of the host stay in the work area. The figures of this task are those of the guest.
5. Accounts and passwords of the guest are test data and are stated in the record. No hash of a password is committed.
6. **The work can be stopped within two hours** (project owner, 2026-12-16). A stopping point at least every two hours: what is done is in the work area or committed, and a short note at the top of the review request says where the work stands. The state of a series of runs (the list, the results, the log of the waiter) is kept in the work area, not under `/tmp`, and one command starts the series again and skips the runs that have a result. No single wait is longer than two hours. A run that a reboot of the host cuts off is deleted and run again; that is not a repeat.

## 11. Known risks

1. **The packages of the office suite are large.** The retrieval and the installation take time; plan the stages from recorded states.
2. **A pause of the guard stops the guest**, so the clock of the guest and the period of the workload differ from the clock of the host. The period and the moments are those of the guest.
3. **The first start of each program is slower and larger** than a later one. Each run starts from the recorded state, so every run is a first start, and the record says so.
4. **Threads may count as processes** for a limit, or may not. The readings hold both numbers, and W-5 shows what the limit counts.
5. **The video may not play** without a package that the guest does not hold. WP-2 allows a stated replacement.

## 12. Questions and stop conditions

Stop and write a question when:

1. a class file in `/etc/login.conf.d` does not govern the session (C-1): report it at once; it contradicts a fact of ADR-0028 and of ADR-0011;
2. the workload cannot be made or does not run to its end with a class that does not limit;
3. a row needs a change of a file of the rig, a package that the mirror does not hold, or anything of the host;
4. a guest stops answering;
5. an instruction of this Handoff contradicts RFC 003, RFC 001, or a document. Check the fixed design against ADR-0028 and KOS-ARC-04 before the first run, and ask at once if they differ.

Write the question at the top of the review request, with: what you were doing, what you found, the options you see, and what you need. The answer is a numbered section of `.git-exclude/reviewed/H-003-04-review.md`. Continue only with work that does not depend on the answer.

## 13. Commit, review, and push

1. Commit only files of section 4.1, with messages of the form `validation: VT-014 <what>`. The class files and the generator are a commit of their own, before the first run that uses them.
2. Before each commit, run the check of section 10, item 1, and confirm with `git status` that no other file is staged.
3. **Do not push.** The architecture role reviews the local commits and pushes after it has accepted them.
4. Write the review request at the path in the header: a summary, the files, the decisions you took and why, every difference from this Handoff, the commands with their results, and what you want the review to look at.
5. The review is answered in `.git-exclude/reviewed/H-003-04-review.md`.
6. **Report in parts**, each at the top of the review request, and go on without waiting unless a part holds a question: Part 1 after WP-1, WP-2, and the rows C-1 to C-5; Part 2 after W-1, W-2, W-3, and K-1, with the proposed values; Part 3 after W-4 and W-5, with the record complete.
7. Delete files by name. `git clean` is not used in the shared working tree.

## 14. Additions after the reviews

Parts 1 to 3 are reviewed and accepted (2026-12-20). This section adds what the reviews found. It changes no result.

### 14.1 Row W-6: the pages of the workload from several sites

The pages of the workload are local files. The browser then holds all eight tabs in few processes, and one of them carries the whole data size. Pages from several sites can be held in one process for each site, which changes the two values that matter most for the class: the number of processes and the data size of one process. The workload of section 5 does not show which of the two the browser does. That is a gap of this Handoff, not of the work. Row W-6 closes it with a short run, not with the workload of twenty minutes.

| Row | Statement to examine | Source |
|---|---|---|
| W-6 | With the web files of the workload served by `httpd(8)` of the guest under one host name for each tab, and a class that does not limit: the number of processes of the browser and of the account, the highest data size of one process, the sum of the data sizes of the processes of the browser, and the highest descriptor number, with 8 tabs and with 16 tabs, beside the same readings of the runs with local files | ADR-0028 §6, rule 6 |

1. **The service.** In the snapshot of the run, the job copies the web files of the workload below the document root of `httpd(8)` of the base system, lets it listen on the loopback address of the guest only, and adds the names `site01.test` to `site16.test` for that address to `/etc/hosts`. No package is added, and nothing leaves the guest.
2. **The runs.** Two runs with the class `kulea-open`: one with the eight pages of the workload, each from its own name; one with 16 tabs, the same eight pages twice, each tab from its own name. The other programs of the workload are not opened. The host starts the video as before.
3. **The readings.** Those of `readings.sh`, every 30 s for ten minutes of the guest clock after the last tab is open. No cycle of activity.
4. **What the record states.** For each run the readings of the row, and for the browser the number of its processes at each moment. Beside them the same readings of `w3-1` to `w3-3`. In plain words: whether the number of processes of the browser grows with the number of sites, and by how much for each site. If the browser does not load a page from the service, that is reported with what it shows, and the row is then Not determined.
5. **One run each.** A single run is a statement about that run (RFC 003, section 5.7).
6. **Report as Part 4**, at the top of the review request, with the record complete: section 16 of the record names the limit that this row answers, and the proposal of section 12 says what the row changes in it, if anything.

### 14.2 Rules that the reviews added

1. No file under `validation/` names a number of processors or threads of the host, or a rule that ties a number to them.
2. A program of the host outside RFC 001, section 5.1, rule 7, is asked for in the review request before the first run that depends on it, also when it is already installed. For this task the use of `ffmpeg`, Pillow, and `soffice` for the content of the workload is accepted; the record states it.
