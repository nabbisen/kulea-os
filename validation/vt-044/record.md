# VT-044 Objects outside the file sets

| Item | Value |
|---|---|
| Task | VT-044 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3.6) |
| RFC and Handoff | [RFC 002](../../rfcs/accepted/002-objects-outside-the-file-sets.md); of [RFC 001](../../rfcs/accepted/001-validation-environment-and-baseline-facts.md) the sections 5.1, 5.2 and 7; [H-002-01](../../rfcs/handoffs/002-objects-outside-the-file-sets/H-002-01-objects-outside-the-file-sets.md) |
| Date | 2026-12-11 (runs and record) |
| Baseline release | OpenBSD 8.0, amd64. State A: as released, after the first start. State B: with the 35 binary patches of its errata, installed by `syspatch(8)` (the states of VT-027). |
| Carried out by | The developer role |
| State | In progress. The work packages of the Handoff are done; one question to the architecture role is open (section 7, item 1), and the review follows. |
| Result | Partly confirmed, with findings. Every object of state A that no file set holds has a result from a rule written from the release sources: 1,348 and 1,349 objects in two starts. None is "not explained". In state B, 1,454 of 1,455 have a result: 1,417 by rules and 37 as members of installed patches. The one object without a result is `/etc/installurl`, which the procedure of VT-027 changed to reach the mirror of the rig; no program of the release writes it. 1,253 device nodes equal what `MAKEDEV` makes in an empty directory, and 9 have rules. The five additions of RFC 002, section 5.5, each fail the procedure. The comparison of VT-027 alone passes all of them. Two starts of state A differ in one directory of the mail queue, because two processes of `smtpd(8)` race. |

## 1. Question

KOS-PMG-04 states the exit evidence of the task as follows.

> A procedure that judges every object of an installed system that no official file set and no installed base patch contains. An object in a directory of the base system is assigned to the mechanism of the baseline release that writes it, with the place in the release sources, or to an entry of the deviation register, or it is reported. A statement of which directories the procedure treats as directories of the base system, and how it treats the others (packages, system state, user data). The result on a standard installation of the baseline release after the first start and after all base patches, with no object reported. A demonstration that a program added to a directory of the base system fails the base conformance test of VT-027.

RFC 002 and the Handoff H-002-01 ask for one result for every object that the reference list of VT-027 does not hold:

- a rule of a mechanism of the release, with its source lines in `release/src`;
- a member of an installed patch;
- an entry of the deviation list;
- or "not explained", which fails the procedure.

## 2. Result

The procedure exists, and one command gives every object its result: `70-judge.py`. It runs the comparison of VT-027 unchanged for the paths of the reference, and then judges every other object. The guest measures and the host judges: the guest receives no rule and no reference.

1. **State A.** The measurements A3-1 and A4-1 of two new starts hold 1,348 and 1,349 objects outside the sets. Every one has a result by a rule, and none is "not explained". By mechanism, for A4-1:
   - 1,253 by `MAKEDEV`
   - 44 by the start script
   - 24 by the installer
   - 19 by running programs
   - 6 by the kernel relinking
   - 2 at a sign-in
   - 1 by the library relinking
2. **State B.** The measurement B3-1 holds 1,455 objects outside the sets.
   - 1,417 have a result by a rule; 71 of these are written by `syspatch`.
   - 37 are members of installed patches and equal the member of the newest patch that holds them: 35 signature files and the two files of `dbupdate`.
   - 1 is "not explained": `/etc/installurl`. The procedure of VT-027 wrote it (O-13 of VT-027), not a program of the release. The question of how to register it is open (section 7, item 1).
3. **Device nodes.** `MAKEDEV` of the installed system made 1,254 objects in an empty directory of the guest. 1,253 objects of `/dev` are as it made them. None that it made is missing from `/dev`. 9 objects of `/dev` are not as it made them, and each has a rule: `ttyC0` after a sign-in, the two nodes of the root disk, and six sockets and lock files of running programs.
4. **Repeatability.** Two starts of state B have the same objects, with the same results and rules. Every content that differs has a writer that writes at every start. Two starts of state A differ in one object: a directory below `/var/spool/smtpd/purge` (O-16). Its rule explains it, but WP-7 requires the same objects, so the comparison of the starts of A fails.
5. **Detection.** Run D2 made five additions in a guest of state A. The procedure reported each as "not explained" and failed. So did each addition alone on a copy of a measurement, an object in the directory of each pattern that its mechanism does not write, and a deviation entry that matches no object. A deviation entry for the added file in `/etc` turned that file into a deviation; the others still failed.
6. **Content.** Of the 87 objects of state A outside `/dev`, 23 are directories and sockets. The content of 27 files equals a text that the host derives from the sources and the response file, a file of the sets, or another measured file. 13 keys are checked through the answers of the guest, and 5 files by their form. The content of 19 is not checked. State B adds 35 rollback archives whose content is not checked. Section 8 lists them with the reasons.

## 3. Environment

| Item | Value |
|---|---|
| Host, tools | As in the record of VT-027, section 3: QEMU 11.1.4 with KVM, `signify` of the host, Python 3.14.10 with the standard library only. The processor model of the host is not published. |
| Guest | The guests `vt027-a` and `vt027-b` of VT-027, started with snapshot, so that no write reaches their images. The guest definition is that of [`30-guest.sh`](../vt-032/30-guest.sh) at the commit of `validation/vt-032/` that the run used (below). |
| Rig | Every run of this task used `validation/vt-032/` at commit `2dfad6c`, without changes ([`evidence/runs.txt`](./evidence/runs.txt)). At that commit the guest has the display device `VGA,vgamem_mb=4` and the audio device `usb-audio`. The runs of VT-027 on 2026-12-09 had `VGA` and `intel-hda` with `hda-duplex` (O-17). |
| Resource rules | Every guest run ran under [`guard.py`](../vt-027/guard.py) of VT-027 and ended with status 0. The resource rules of the project owner were kept. The figures of the guard stay in the work area. |
| Rights | The account that ran the work, without administrator rights |

## 4. Artifacts

No OpenBSD artifact was retrieved for this task. It uses:

| Artifact | Place | Verification |
|---|---|---|
| Reference list of VT-027, 26,549 paths, and the content of the archives of `/etc` | `reference/vt027-a.txt`, `reference/vt027-a-etc/` of the work area | Made and verified by `20-reference.py` of VT-027 ([VT-027 record](../vt-027/record.md), section 4) |
| Measurements of VT-027: A1-1, A2-1, B1-1, B2-1, and the 35 patch measurements | `measurements/` of the work area | Accepted by `55-extract.py` of VT-027 |
| Release sources of OpenBSD 8.0 | `release/src` of the work area | Extracted and verified in [VT-039](../vt-039/record.md), section 4. Where a rule derives a text from a file of the sets (`etc/rc.conf`, a script of `etc/rc.d`, `etc/mtree`, the base key in `etc/signify`), the procedure first checks that the file of `release/src` has the SHA-256 that the reference states for the installed file. |
| `SHA256.sig` and `BUILDINFO` of `8.0/amd64` | the local copy of VT-032 | `70-judge.py` runs `signify -C` of `BUILDINFO` against `SHA256.sig`, with the base key that the sets install, before it reads either. |
| Test accounts | | As in VT-027: `root` and `tester`. No file of this task holds a password. |

## 5. Procedure

Every command is run from the top directory of the repository, by an account without administrator rights. Guest runs run under the guard of VT-027. Programs that read a measurement run with `python3 -I`.

| Step | Command | What it does |
|---|---|---|
| 1 (WP-1) | `python3 -I validation/vt-044/10-inventory.py [--evidence NAME] [MEASUREMENT...]` | Counts the objects that the reference does not hold, by directory and type. Fails unless A1-1 has 1,348 and B1-1 has 1,455. |
| 2 (WP-4, WP-5) | `python3 -I validation/vt-027/guard.py RUN -- python3 validation/vt-044/50-session.py [--before PROGRAM] GUEST RUN LABEL` | Starts the guest with snapshot. Optionally runs a program of the guest first, then measures with `measure.pl` of VT-027 (label `LABEL-1`). Then it runs [`guest-makedev.sh`](./guest-makedev.sh), measures the directory that `MAKEDEV` filled (label `LABEL-dev`), and runs [`guest-answers.sh`](./guest-answers.sh). Every program goes to the guest with its SHA-256, which the host compares. |
| 3 | `python3 -I validation/vt-027/55-extract.py RUN` | Checks and stores the measurements of the run (VT-027, unchanged). |
| 4 | `python3 -I validation/vt-044/55-answers.py RUN LABEL` | Checks and stores the answers of the guest in the work area. |
| 5 (WP-3 to WP-6) | `python3 -I validation/vt-044/70-judge.py [options] STATE REFERENCE MEASUREMENT` | The one command: gives every object of the measurement one result. Exit status 1 when an object is "not explained", when a deviation entry matches no object, or when the comparison of VT-027 fails. |
| 6 (WP-2) | `python3 -I validation/vt-044/20-areas.py [--evidence NAME] JUDGMENT...` | The list of areas, with the objects that each covers. |
| 7 (WP-3) | `python3 -I validation/vt-044/30-mtree.py [--evidence NAME] JUDGMENT...` | Compares the objects outside the sets with the `mtree(8)` specifications of the release. |
| 8 (WP-7) | `python3 -I validation/vt-044/75-starts.py [--evidence NAME] STATE J1 M1 J2 M2` | Compares the judgments of two starts. |
| 9 (WP-8) | `python3 -I validation/vt-044/80-demonstrate.py [--evidence NAME]` | Judges run D2 and the changed copies, and checks each result. |
| 10 | `python3 -I validation/vt-044/95-runs.py [--evidence NAME]` | Lists the runs and their measurements, with the comparison of VT-027 for each. |
| 11 | `sh validation/vt-044/98-evidence.sh` | Runs steps 1 and 5 to 10 on the stored measurements and writes the evidence. No guest. |
| 12 | `sh validation/vt-032/90-check.sh` | Checks the files under `validation/` before a commit. |

The options of `70-judge.py`: `--other` (the other start, for the comparison of VT-027), `--patches` (the patch measurements of VT-027), `--makedev` (the measurement of `MAKEDEV`), `--answers` and `--answers-measurement` (the answers of the guest, and the measurement of the same session, which binds them), `--rules`, `--areas`, `--deviations`, `--response` (the response file of the installation), `--reference-etc`, and `--evidence NAME`.

The runs of the record:

| Run | State | Command (after `guard.py`) | Content |
|---|---|---|---|
| `vt044-a1` | A | `50-session.py vt027-a vt044-a1 A3` | A3-1 and the answers. The measurement of `MAKEDEV` did not take place: `perl` refused the option of the call (section 7, item 3). |
| `vt044-a2` | A | `50-session.py vt027-a vt044-a2 A4` | A4-1, A4-dev, and the answers |
| `vt044-b1` | B | `50-session.py vt027-b vt044-b1 B3` | B3-1, B3-dev, and the answers |
| `vt044-d2` | A, changed | `50-session.py --before guest-additions.sh vt027-a vt044-d2 D2` | [`guest-additions.sh`](./guest-additions.sh) makes the additions; then D2-1, D2-dev, and the answers |

**The files.**

- [`rules.txt`](./rules.txt) holds the rules, [`areas.txt`](./areas.txt) the list of areas, and [`deviations.txt`](./deviations.txt) the deviation list, which is empty.
- [`guest-makedev.sh`](./guest-makedev.sh) runs `MAKEDEV all sd0 sd1`, the calls of the installer for this guest, in a new empty directory below `/tmp`, and removes the directory after the measurement.
- [`guest-answers.sh`](./guest-answers.sh) reports what only a tool of the guest can compute, without a secret: for each host key its type and size, the SHA-256 of the public key that the tool derives from the private key, and the SHA-256 of the public key file; the curve or size of the keys of `iked` and `isakmpd`; the form of `soii.key`; the identifier of the disk label, which `/etc/fstab` names. The answers stay in the work area. The host compares them; the guest judges nothing.

**The judgment.** For an object that the reference does not hold, in this order:

1. The list of areas must cover its directory; otherwise "not explained".
2. With patch measurements: when an installed patch holds the path, the object must equal the member of the newest such patch. The patch decides alone.
3. The rules, in the order of `rules.txt`: the first rule that names the path, or whose pattern matches it, and whose checks all pass gives "mechanism".
4. The deviation list. An entry names every attribute of the object.
5. Otherwise "not explained". With a measurement of `MAKEDEV`, an object that it made and that the measurement lacks is "not explained" as well.

**Design rules, as the procedure enforces them.** `70-judge.py` refuses its rules before it judges:

- a rule without a mechanism, or with a type, mode, owner or group that is neither a value nor a named check;
- a rule whose source is not a file of `release/src`;
- a rule whose literal path is held by the reference;
- a pattern that could reach into a closed area;
- "not checked" for an object other than a file, or without a note that says why.

A pattern is a function of the program that computes the set of paths that its mechanism writes, from the naming rule of the sources and from the reference or the measurement, for example the numbers of the ACPI tables or the accounts of `master.passwd`. It matches no other path. A pattern whose function returns a path outside the directories of the rule stops the procedure.

## 6. Observations

### 6.1 Runs and counts

| No | Observation | Evidence |
|---|---|---|
| O-1 | The stored measurements A1-1 and B1-1 of VT-027 hold 1,348 and 1,455 objects that the reference does not hold. These are the counts of the record of VT-027. | [`evidence/inventory.txt`](./evidence/inventory.txt) |
| O-2 | `55-extract.py` of VT-027 accepted every measurement of the runs `vt044-a2`, `vt044-b1` and `vt044-d2`, and A3-1 of `vt044-a1`. For each, the line count and the SHA-256 that the guest reported agree with the received lines. | [`evidence/runs.txt`](./evidence/runs.txt) |
| O-3 | The comparison of VT-027, unchanged, on the new measurements: A3-1, A4-1 and D2-1 have 35 differences, all explained; B3-1 has 140, all explained. These are the results of the record of VT-027. | [`evidence/runs.txt`](./evidence/runs.txt), section 1 of each judgment |
| O-4 | A3-1 holds 1,348 objects outside the sets and A4-1 holds 1,349. The extra object of A4-1 is `/var/spool/smtpd/purge/529151791` (O-16). B3-1 holds 1,455. | [`evidence/inventory.txt`](./evidence/inventory.txt) |
| O-5 | Every guest run was started by the guard after its checks had passed, and ended with status 0. | Work area, `runs/` |

### 6.2 Results

| No | Observation | Evidence |
|---|---|---|
| O-6 | State A, A4-1: 1,349 objects, all "mechanism". D-1 accepted 1,253 objects, R-16 9 (eight ACPI tables and `headers`), R-23 6 run files, P-9 3 directories of the queue, and each other rule one object. K-2, Y-1 and Y-2, rules of `syspatch`, accepted none. A3-1: 1,348 objects, all "mechanism", with the same rules except P-10. | [`evidence/judgment-A4.txt`](./evidence/judgment-A4.txt), [`evidence/judgment-A3.txt`](./evidence/judgment-A3.txt) |
| O-7 | State B, B3-1: 1,417 "mechanism", 37 "patch member", 1 "not explained". The 71 objects of `syspatch` are 35 directories `/var/syspatch/80-NNN_name` (Y-1), 35 archives `rollback.tgz` (Y-2), and the kernel working directory `GENERIC.MP` with the owner and mode that `install -D` gives it (K-2). I-5, K-1 and P-10 accepted none. The measurement B2-1 of VT-027, judged the same way, has the same results. | [`evidence/judgment-B3.txt`](./evidence/judgment-B3.txt), [`evidence/judgment-B2.txt`](./evidence/judgment-B2.txt) |
| O-8 | In state B, `/etc/installurl` is 30 bytes, mode 0644, root:wheel. Rule I-5 requires the text that the installer writes, which state A has (36 bytes). The comparison reports "I-5: the content is not the text installurl that the host derives", and the object is "not explained". | [`evidence/judgment-B3.txt`](./evidence/judgment-B3.txt) |
| O-9 | Each of the nine files of the installer whose content follows from the response file and the sources equals the text that the host derives: `/etc/fstab`, `hostname.vio0`, `hosts`, `installurl` (state A), `myname`, `rc.conf.local`, `resolv.conf`, `/root/.forward`, and `/var/db/kernel.SHA256`. `/etc/fstab` follows from the automatic layout of `install.sub` and the identifier of the disk label, which the guest reports. `installed.SHA256` equals the signed list of the local copy without the lines of the installation images, and `installed.BUILDINFO` equals `BUILDINFO`. | Rules I-2 to I-9, I-23, I-24, K-7 |
| O-10 | The six files of the home directory of `tester` equal the files of `/etc/skel` in the reference. The lease of `dhcpleased`, the header of `/var/log/pflog`, and every run file of `/var/run/rc.d` equal the text that the host derives from the sources and the configuration of the guest. | Rules I-11 to I-16, P-7, P-11, R-23 |
| O-11 | For every host key of `sshd`, the guest reported the type and size that `make_keys` of `etc/rc` makes, and the public key file equals the public key that `ssh-keygen -y` derives from the private key. The keys of `isakmpd` (RSA, 2048 bits) and `iked` (prime256v1) are as `etc/rc` makes them, and their public files equal the derived public keys. `soii.key` is one line of 32 hexadecimal digits. | Rules R-2 to R-14; answers in the work area |
| O-12 | Every attribute that the `mtree(8)` specifications of the release state for an object outside the sets agrees with the measured object: 20 objects in each state, among them `/etc/fstab`, the host keys, `/var/db/host.random`, `kvm_bsd.db` and `/var/run/utmp`. | [`evidence/mtree.txt`](./evidence/mtree.txt) |

### 6.3 Device nodes (WP-4)

| No | Observation | Evidence |
|---|---|---|
| O-13 | `MAKEDEV all sd0 sd1` in an empty directory of the guest made 1,254 objects. The measurements A4-dev, B3-dev and D2-dev of three runs have the same lines. | [`evidence/runs.txt`](./evidence/runs.txt), section 4 of the judgments |
| O-14 | In A4-1 and B3-1, 1,253 objects of `/dev` are as `MAKEDEV` made them, in type, mode, owner, group, link target and device numbers. None that it made is missing. Nine are not as it made them, each with a rule:<br>- `/dev/ttyC0`: group 4 instead of 0, after the sign-in of root on the console (D-2)<br>- `/dev/rootdisk` (b 4:0) and `/dev/rrootdisk` (c 13:0), which `rootdisk_nodes` of `etc/rc` makes for the root disk (D-3, D-4)<br>- `/dev/log`, a socket of `syslogd` (D-5)<br>- the lock files and sockets of `dhcpleased`, `slaacd` and `resolvd` (D-6 to D-10) | Section 4 of [`evidence/judgment-A4.txt`](./evidence/judgment-A4.txt) and [`evidence/judgment-B3.txt`](./evidence/judgment-B3.txt) |
| O-15 | The devices of `/etc/fbtab` for the console of root, other than `ttyC0`, are as `MAKEDEV` made them: the sign-in of root changed only the group of the terminal. | Section 4 of the judgments |

### 6.4 Two starts (WP-7)

| No | Observation | Evidence |
|---|---|---|
| O-16 | State A, A3-1 and A4-1: one object is in one start only, `/var/spool/smtpd/purge/529151791` (directory, 0700, owner 103, group 0). Its writer, from the sources: at every start, the queue process of `smtpd` renames its directory `temporary` to `purge/` and a random 32-bit number (`queue_backend.c:130-138`, `util.c:283-312`). The parent process calls `purge_task` once at the start (`smtpd.c:1109`). That task removes the content of `purge` only when it finds something there (`smtpd.c:1244-1290`). So the moved directory remains until the next start when the queue process renames after the parent has looked. Rule P-10 explains the object. No other object has another result, rule, type, mode, owner or group. | [`evidence/starts-A.txt`](./evidence/starts-A.txt) |
| O-17 | State B, B3-1 and B2-1: the same objects, with the same results and rules. 12 objects differ in content, each with a writer that writes at every start: the two seed files, `bsd`, `gap.link`, `lorder` and `relink.log` of the kernel working directory, `kernel.SHA256`, `dmesg.boot`, `syslog.pid`, `utmp`, and two ACPI files, `DSDT.2` and `headers`. The ACPI tables of the runs of VT-027 (A1-1, A2-1, B1-1, B2-1) are equal in size (`DSDT.2` 8,452 bytes), and so are those of the runs of this task (A3-1, A4-1, B3-1: 8,435 bytes). The two sets of runs had different guest definitions (section 3). Which of the two changed devices changes the table was not determined. | [`evidence/starts-B.txt`](./evidence/starts-B.txt) |
| O-18 | State A: 10 objects differ in content, the same as in O-17 without the two ACPI files. | [`evidence/starts-A.txt`](./evidence/starts-A.txt) |

### 6.5 Detection (WP-8)

| No | Observation | Evidence |
|---|---|---|
| O-19 | In run D2 the guest made the five additions of RFC 002, section 5.5, before the measurement: `/usr/bin/vt044-setuid` (a copy of `/bin/ls`, mode 4555); `/etc/vt044-added.conf`; mode 0666 for `/dev/sd0a`; `/dev/vt044-disk` (b 4:0, the numbers of `sd0a`); `/usr/local/bin/vt044-tool`; mode 0644 for `/etc/ssh/ssh_host_ed25519_key`. Its output ends with status 0. | `runs/vt044-d2/serial.log` of the work area; [`evidence/demonstration.txt`](./evidence/demonstration.txt) |
| O-20 | The comparison of VT-027 alone gave 35 differences for D2-1, all explained, and passed. None of the additions is a path of the reference with a changed attribute. | [`evidence/runs.txt`](./evidence/runs.txt) |
| O-21 | The judgment of D2-1 ended with status 1, with eight objects "not explained": the six objects of the five additions; `/etc/ssh/ssh_host_ed25519_key.pub`; and `/tmp/rig.sh`. The public key file fails because `ssh-keygen -y` refuses a private key that others can read (`usr.bin/ssh/authfile.c:81-102`), so the guest derived no public key. `/tmp/rig.sh` is the program of the rig that delivered `guest-additions.sh` before the measurement; in the other runs, the rig delivers its programs after the measurement. | [`evidence/demonstration.txt`](./evidence/demonstration.txt) |
| O-22 | Each addition alone, on a copy of A4-1 with that one record (the key from D2-1), ended with status 1 and exactly that object "not explained", together with its public key file for the key. | [`evidence/demonstration.txt`](./evidence/demonstration.txt) |
| O-23 | For each pattern rule, an object in its directory that its mechanism does not write ended with status 1 and exactly that object "not explained": `/dev/vt044-node` (D-1); `/var/db/acpi/vt044`, and `XXXX.12` after a gap in the numbers, which makes every table fail (R-16); `/var/run/rc.d/vt044`, and `sshd`, which the configuration does not start (R-23); `/tmp/run/user/4242`, with no such account (S-1); `queue/xy` (P-9); `purge/4294967296` (P-10); `/var/syspatch/80-036_vt044` (Y-1); `80-001_ppp/vt044.tgz` (Y-2). The copies of state B also hold `/etc/installurl` (O-8). | [`evidence/demonstration.txt`](./evidence/demonstration.txt) |
| O-24 | With a deviation list that registers `/etc/vt044-added.conf` with all its attributes, the judgment of D2-1 reported that file as a deviation, the seven others "not explained", and ended with status 1. A deviation list with an entry for a path that no object has ended with status 1, and the output names the entry. | [`evidence/demonstration.txt`](./evidence/demonstration.txt) |
| O-25 | The copies, their notes, and the deviation lists of O-22 to O-24 are made by `80-demonstrate.py` in `vt044-copies/` of the work area, with names that say they are copies. | [`evidence/demonstration.txt`](./evidence/demonstration.txt) |

### 6.6 Patches (WP-6)

| No | Observation | Evidence |
|---|---|---|
| O-26 | The 35 installed patches have 192 member paths (files and links), with the newest patch for each path. 108 are held by the reference and judged by the comparison of VT-027. 37 are not, and each equals its member: 35 signature files `/var/syspatch/80-NNN_name/*.patch.sig` and the two files of `dbupdate` of patch 005 (`/usr/sbin/dbupdate`, `/usr/share/man/man8/dbupdate.8`). 47 are not installed: they lie in the relinking directory of `GENERIC`, the kernel that does not run, and `syspatch.sh:48-53` skips them. | Section 3 of [`evidence/judgment-B3.txt`](./evidence/judgment-B3.txt) |
| O-27 | What `syspatch` writes below `/var/syspatch`, from `usr.sbin/syspatch/syspatch.sh`: for each patch a directory `80-NNN_name`, through `install -d` (line 46) and `install -D` of the signature file (148-161), which gives the directory mode 0755 and the owner and group of the file (`xinstall.c:596-617`); the signature file, a member of the patch; and `rollback.tgz`, a `tar` archive of the files that the patch replaces (115-134). The procedure checks the directories against the installed patches (Y-1), the signature files as patch members, and the archives by name, type, mode, owner and group only (Y-2). | Rules Y-1, Y-2 |

### 6.7 Areas (WP-2)

The list of areas, [`areas.txt`](./areas.txt). "tree" covers the directory and everything below it; "directory" only the objects directly in it. In a **closed** area an object that no set holds passes only as a patch member or by a rule of its exact path, and no pattern may reach into it. In an area of **rules** each object needs a rule or a deviation entry. **devices** is `/dev`: the nodes of `MAKEDEV`, and rules for the others. A directory that no area covers is "not explained".

| Directory | Scope | Treatment | Reason |
|---|---|---|---|
| `/` | directory | closed | The kernels of the sets lie here (/bsd, /bsd.rd, /bsd.sp): programs. The start script adds only /bsd.booted (etc/rc:455), which has a rule of its own path. |
| `/bin` | tree | closed | Programs of the base set. |
| `/sbin` | tree | closed | Programs of the base set, some with set-user-ID. |
| `/usr` | directory | rules | The directories of the sets and of the installer: install.sub makes /usr/obj, /usr/src, /usr/xobj (distrib/miniroot/install.sub:2973-2981); each needs a rule. |
| `/usr/bin` | tree | closed | Programs of the base set, some with set-user-ID. |
| `/usr/sbin` | tree | closed | Programs of the base set; a patch adds /usr/sbin/dbupdate (member of patch 005_dbupdate). |
| `/usr/lib` | tree | closed | Libraries; the library relinking replaces files that the sets hold (VT-027). |
| `/usr/libexec` | tree | closed | Programs and the dynamic linker; the library relinking leaves /usr/libexec/ld.so.save (etc/rc:228), which has a rule of its own path. |
| `/usr/libdata` | tree | closed | Shared data of programs (perl modules and others). |
| `/usr/include` | tree | closed | Header files of the comp set. |
| `/usr/share` | tree | closed | Shared data and manual pages; the relinking kits below /usr/share/relink; the kernel relinking leaves files beside its products, each with a rule of its own path (RFC 002, section 5.1). |
| `/usr/games` | tree | closed | Programs of the game set. |
| `/usr/mdec` | tree | closed | Boot programs. |
| `/usr/X11R6` | tree | closed | Programs, libraries, and data of the X sets. |
| `/usr/local` | tree | closed | The sets hold only directories here (RFC 002, section 5.4: package files are non-goal 1). Section 9 of the record proposes how package files could be assigned. |
| `/usr/obj` | tree | rules | Build directory that install.sub makes (distrib/miniroot/install.sub:2973-2981); empty after the installation. |
| `/usr/src` | tree | rules | Source directory that install.sub makes (distrib/miniroot/install.sub:2973-2981); empty after the installation. |
| `/usr/xobj` | tree | rules | Build directory that install.sub makes (distrib/miniroot/install.sub:2973-2981); empty after the installation. |
| `/etc` | tree | rules | Configuration, keys, and seeds that the installer and the start script write (RFC 002, section 5.4). |
| `/root` | tree | rules | The home directory of root; the installer writes .forward (RFC 002, section 5.4). |
| `/home` | tree | rules | The home directory of the user of the response file, from the skeleton directory of the sets (RFC 002, section 5.4). |
| `/var` | tree | rules | State of the system: databases, logs, mail, spools, run files (RFC 002, section 5.4). |
| `/tmp` | tree | rules | Directories and sockets that the start script and the running programs make (RFC 002, section 5.4). |
| `/altroot` | tree | rules | Empty directory of the sets for a copy of the root file system. |
| `/mnt` | tree | rules | Empty directory of the sets for mounts. |
| `/dev` | tree | devices | The nodes that MAKEDEV makes (distrib/miniroot/install.sub:2958-2965), the nodes that a sign-in or the start script changes or adds, and the lock files and sockets of running programs (RFC 002, section 5.4). |

| No | Observation | Evidence |
|---|---|---|
| O-28 | The 26 areas cover every object outside the sets of A3-1, A4-1, B3-1 and B2-1. Objects outside the sets lie in four closed areas: `/` (the root directory and `/bsd.booted`), `/usr/libexec` (`ld.so.save`), `/usr/share` (the kernel working directory `GENERIC.MP`, and in state B the manual page of `dbupdate`), and `/usr/sbin` in state B (`dbupdate`). Each passes by a rule of its exact path or as a patch member. | [`evidence/areas.txt`](./evidence/areas.txt) |

### 6.8 The rules

The rules of [`rules.txt`](./rules.txt), in the order in which they are tried. Each names its mechanism, one path or a pattern, the four attributes as a value or as a named check, the checks of the content, and its source lines in `release/src`. The note of each rule in `rules.txt` says what the source shows. Checks named in the table: `makedev` (as `MAKEDEV` made it), `uid-in-name` and `gid-of-uid-in-name` (the account in the name of the directory), `group-of-directory`, `patch-directory` (as `install -D` of `syspatch` makes it); `text:NAME` (equal to the text that the host derives), `same-as-reference:PATH`, `same-as-measured:PATH`, `size=N`, `record-size:N`, `pid-file`, `ssh-host-key:TYPE`, `openssl-key:NAME`, `soii-key`, `rootdisk:b\|c`.

| Id | Mechanism | Path | Type, mode, owner, group | Content | Source in `release/src` |
|---|---|---|---|---|---|
| D-1 | MAKEDEV | pattern `makedev` | makedev makedev makedev makedev | makedev | `distrib/miniroot/install.sub:2958-2965`, `etc/etc.amd64/MAKEDEV:625-639` |
| D-2 | sign-in | `/dev/ttyC0` | c 0600 0 4 | makedev | `libexec/getty/main.c:233-234`, `usr.bin/login/login.c:670-673`, `usr.bin/login/login.c:117` |
| D-3 | start script | `/dev/rootdisk` | b 0600 0 0 | rootdisk:b | `etc/rc:310-331`, `etc/rc:459` |
| D-4 | start script | `/dev/rrootdisk` | c 0600 0 0 | rootdisk:c | `etc/rc:310-331`, `etc/rc:459` |
| D-5 | running program | `/dev/log` | s 0666 0 0 | - | `usr.sbin/syslogd/syslogd.c:401`, `usr.sbin/syslogd/syslogd.c:560`, `usr.sbin/syslogd/syslogd.c:3133-3180`, `etc/rc.d/syslogd:11-13` |
| D-6 | running program | `/dev/dhcpleased.lock` | f 0600 0 0 | size=0 | `sbin/dhcpleased/dhcpleased.h:21`, `sbin/dhcpleased/dhcpleased.c:222` |
| D-7 | running program | `/dev/dhcpleased.sock` | s 0660 0 0 | - | `sbin/dhcpleased/dhcpleased.h:23`, `sbin/dhcpleased/control.c:84-95` |
| D-8 | running program | `/dev/slaacd.lock` | f 0600 0 0 | size=0 | `sbin/slaacd/slaacd.h:21`, `sbin/slaacd/slaacd.c:184` |
| D-9 | running program | `/dev/slaacd.sock` | s 0660 0 0 | - | `sbin/slaacd/slaacd.h:22`, `sbin/slaacd/control.c:85-95` |
| D-10 | running program | `/dev/resolvd.lock` | f 0600 0 0 | size=0 | `sbin/resolvd/resolvd.c:46`, `sbin/resolvd/resolvd.c:195` |
| I-1 | installer | `/` | d 0755 0 0 | - | `sbin/newfs/mkfs.c:73`, `sbin/newfs/mkfs.c:851-855`, `distrib/miniroot/install.sub:528-541` |
| I-2 | installer | `/etc/fstab` | f 0644 0 0 | text:fstab | `distrib/miniroot/install.sub:496-504`, `distrib/miniroot/install.sub:3254-3296`, `distrib/miniroot/install.sub:3392-3394` |
| I-3 | installer | `/etc/hostname.vio0` | f 0640 0 0 | text:hostname-if | `distrib/miniroot/install.sub:1101-1108`, `distrib/miniroot/install.sub:1234-1241`, `distrib/miniroot/install.sub:1423-1428`, `distrib/miniroot/install.sub:3392-3394` |
| I-4 | installer | `/etc/hosts` | f 0644 0 0 | text:hosts | `distrib/miniroot/install.sub:3371-3387` |
| I-5 | installer | `/etc/installurl` | f 0644 0 0 | text:installurl | `distrib/miniroot/install.sub:2952-2956` |
| I-6 | installer | `/etc/myname` | f 0644 0 0 | text:myname | `distrib/miniroot/install.sub:3364`, `distrib/miniroot/install.sub:3392-3394` |
| I-7 | installer | `/etc/rc.conf.local` | f 0644 0 0 | text:rc-conf-local | `distrib/miniroot/install.sub:2864-2867`, `distrib/miniroot/install.sub:2880-2882` |
| I-8 | installer | `/etc/resolv.conf` | f 0644 0 0 | text:resolv-conf | `distrib/miniroot/install.sub:947-949`, `distrib/miniroot/install.sub:3395` |
| I-9 | installer | `/root/.forward` | f 0644 0 0 | text:root-forward | `distrib/miniroot/install.sub:3409` |
| I-10 | installer | `/home/tester` | d 0755 1000 1000 | - | `distrib/miniroot/install.sub:3402-3416` |
| I-11 | installer | `/home/tester/.Xdefaults` | f 0644 1000 1000 | same-as-reference:/etc/skel/.Xdefaults | `distrib/miniroot/install.sub:3412-3416` |
| I-12 | installer | `/home/tester/.cshrc` | f 0644 1000 1000 | same-as-reference:/etc/skel/.cshrc | `distrib/miniroot/install.sub:3412-3416` |
| I-13 | installer | `/home/tester/.cvsrc` | f 0644 1000 1000 | same-as-reference:/etc/skel/.cvsrc | `distrib/miniroot/install.sub:3412-3416` |
| I-14 | installer | `/home/tester/.login` | f 0644 1000 1000 | same-as-reference:/etc/skel/.login | `distrib/miniroot/install.sub:3412-3416` |
| I-15 | installer | `/home/tester/.mailrc` | f 0644 1000 1000 | same-as-reference:/etc/skel/.mailrc | `distrib/miniroot/install.sub:3412-3416` |
| I-16 | installer | `/home/tester/.profile` | f 0644 1000 1000 | same-as-reference:/etc/skel/.profile | `distrib/miniroot/install.sub:3412-3416` |
| I-17 | installer | `/home/tester/.ssh` | d 0700 1000 1000 | - | `distrib/miniroot/install.sub:3412-3416` |
| I-18 | installer | `/home/tester/.ssh/authorized_keys` | f 0600 1000 1000 | same-as-reference:/etc/skel/.ssh/authorized_keys | `distrib/miniroot/install.sub:3412-3416`, `distrib/miniroot/install.sub:3420-3422` |
| I-19 | installer | `/var/mail/tester` | f 0600 1000 1000 | not checked | `distrib/miniroot/install.sub:3414-3416`, `distrib/miniroot/install.sub:3409` |
| I-20 | installer | `/usr/obj` | d 0770 21 21 | - | `distrib/miniroot/install.sub:2973-2981` |
| I-21 | installer | `/usr/xobj` | d 0770 21 21 | - | `distrib/miniroot/install.sub:2973-2981` |
| I-22 | installer | `/usr/src` | d 0775 0 9 | - | `distrib/miniroot/install.sub:2973-2981` |
| I-23 | installer | `/var/db/installed.BUILDINFO` | f 0644 0 0 | text:installed-buildinfo | `distrib/miniroot/install.sub:1831-1832` |
| I-24 | installer | `/var/db/installed.SHA256` | f 0644 0 0 | text:installed-sha256 | `distrib/miniroot/install.sub:1860-1865`, `distrib/amd64/iso/Makefile:52-53` |
| R-1 | start script | `/bsd.booted` | f 0700 0 0 | not checked | `etc/rc:454-455` |
| R-2 | start script | `/etc/isakmpd/private/local.key` | f 0600 0 0 | openssl-key:isakmpd | `etc/rc:129-147` |
| R-3 | start script | `/etc/isakmpd/local.pub` | f 0644 0 0 | openssl-key:isakmpd | `etc/rc:129-147` |
| R-4 | start script | `/etc/iked/private/local.key` | f 0600 0 0 | openssl-key:iked | `etc/rc:129-131`, `etc/rc:148-159` |
| R-5 | start script | `/etc/iked/local.pub` | f 0644 0 0 | openssl-key:iked | `etc/rc:129-131`, `etc/rc:148-159` |
| R-6 | start script | `/etc/ssh/ssh_host_ecdsa_key` | f 0600 0 0 | ssh-host-key:ecdsa | `etc/rc:160-167`, `usr.bin/ssh/ssh-keygen.c:1029-1129`, `usr.bin/ssh/authfile.c:47-55` |
| R-7 | start script | `/etc/ssh/ssh_host_ecdsa_key.pub` | f 0644 0 0 | ssh-host-key:ecdsa | `etc/rc:160-167`, `usr.bin/ssh/ssh-keygen.c:1029-1129` |
| R-8 | start script | `/etc/ssh/ssh_host_ed25519_key` | f 0600 0 0 | ssh-host-key:ed25519 | `etc/rc:160-167`, `usr.bin/ssh/ssh-keygen.c:1029-1129`, `usr.bin/ssh/authfile.c:47-55` |
| R-9 | start script | `/etc/ssh/ssh_host_ed25519_key.pub` | f 0644 0 0 | ssh-host-key:ed25519 | `etc/rc:160-167`, `usr.bin/ssh/ssh-keygen.c:1029-1129` |
| R-10 | start script | `/etc/ssh/ssh_host_mldsa44_ed25519_key` | f 0600 0 0 | ssh-host-key:mldsa44_ed25519 | `etc/rc:160-167`, `usr.bin/ssh/ssh-keygen.c:1029-1129`, `usr.bin/ssh/authfile.c:47-55` |
| R-11 | start script | `/etc/ssh/ssh_host_mldsa44_ed25519_key.pub` | f 0644 0 0 | ssh-host-key:mldsa44_ed25519 | `etc/rc:160-167`, `usr.bin/ssh/ssh-keygen.c:1029-1129` |
| R-12 | start script | `/etc/ssh/ssh_host_rsa_key` | f 0600 0 0 | ssh-host-key:rsa | `etc/rc:160-167`, `usr.bin/ssh/ssh-keygen.c:1029-1129`, `usr.bin/ssh/authfile.c:47-55` |
| R-13 | start script | `/etc/ssh/ssh_host_rsa_key.pub` | f 0644 0 0 | ssh-host-key:rsa | `etc/rc:160-167`, `usr.bin/ssh/ssh-keygen.c:1029-1129` |
| R-14 | start script | `/etc/soii.key` | f 0600 0 0 | soii-key | `etc/rc:170-173` |
| R-15 | library relinking | `/usr/libexec/ld.so.save` | f 0444 0 7 | not checked | `etc/rc:204-229` |
| R-16 | start script | pattern `acpi-tables` | f 0644 0 0 | not checked | `etc/rc:607-609`, `usr.sbin/acpidump/acpidump.c:368-375`, `usr.sbin/acpidump/acpidump.c:601`, `usr.sbin/acpidump/acpidump.c:638` |
| R-17 | start script | `/var/db/kvm_bsd.db` | f 0640 0 2 | not checked | `etc/rc:598`, `usr.sbin/kvm_mkdb/kvm_mkdb.c:76-79`, `usr.sbin/kvm_mkdb/kvm_mkdb.c:187-195`, `usr.sbin/kvm_mkdb/kvm_mkdb.c:212` |
| R-18 | start script | `/var/run/dev.db` | f 0644 0 0 | not checked | `etc/rc:599`, `usr.sbin/dev_mkdb/dev_mkdb.c:96-97`, `usr.sbin/dev_mkdb/dev_mkdb.c:140` |
| R-19 | start script | `/var/run/dmesg.boot` | f 0644 0 0 | not checked | `etc/rc:569` |
| R-20 | start script | `/var/run/ld.so.hints` | f 0444 0 0 | not checked | `etc/rc:659-663`, `libexec/ld.so/ldconfig/ldconfig.c:384-389` |
| R-21 | start script | `/var/run/utmp` | f 0664 0 45 | record-size:304 | `etc/rc:565`, `lib/libutil/login.c:50`, `include/utmp.h:62-67` |
| R-22 | start script | `/var/run/rc.d` | d 0755 0 0 | - | `etc/rc.d/rc.subr:113-114`, `etc/rc.d/rc.subr:356-357` |
| R-23 | start script | pattern `rc-runfiles` | f 0644 0 0 | text:rc-runfile | `etc/rc.d/rc.subr:113-128`, `etc/rc.d/rc.subr:271`, `etc/rc.d/rc.subr:356-400` |
| R-24 | start script | `/tmp/.ICE-unix` | d 1777 0 0 | - | `etc/rc:631` |
| R-25 | start script | `/tmp/.X11-unix` | d 1777 0 0 | - | `etc/rc:631` |
| R-26 | start script | `/tmp/run` | d 0755 0 0 | - | `etc/rc:634` |
| R-27 | start script | `/tmp/run/user` | d 0755 0 0 | - | `etc/rc:634` |
| R-28 | start script | `/tmp/vi.recover` | d 1777 0 0 | - | `etc/rc:666`, `usr.bin/vi/build/recover:21-22` |
| R-29 | start script | `/etc/random.seed` | f 0600 0 0 | size=512 | `etc/rc:77-89`, `etc/rc:549`, `distrib/miniroot/install.sub:2920-2930`, `distrib/miniroot/install.sub:3061` |
| R-30 | start script | `/var/db/host.random` | f 0600 0 0 | size=65536 | `etc/rc:77-89`, `etc/rc:549`, `distrib/miniroot/install.sub:2920-2930`, `distrib/miniroot/install.sub:3061` |
| S-1 | sign-in | pattern `xdg-rundir` | d 0700 uid-in-name gid-of-uid-in-name | - | `lib/libc/gen/login_cap.c:574-606`, `lib/libc/gen/login_cap.c:728` |
| P-1 | running program | `/tmp/sndio` | d 0755 0 0 | - | `lib/libsndio/amsg.h:25-26`, `usr.bin/sndiod/listen.c:86-113` |
| P-2 | running program | `/tmp/sndio/sock0` | s 0666 0 0 | - | `lib/libsndio/amsg.h:25-26`, `usr.bin/sndiod/listen.c:86-90`, `usr.bin/sndiod/listen.c:137-147` |
| P-3 | running program | `/var/run/cron.sock` | s 0660 0 66 | - | `usr.sbin/cron/pathnames.h:30`, `usr.sbin/cron/cron.c:444-479` |
| P-4 | running program | `/var/run/ntpd.sock` | s 0660 0 0 | - | `usr.sbin/ntpd/ntpd.h:42`, `usr.sbin/ntpd/control.c:90-100` |
| P-5 | running program | `/var/run/smtpd.sock` | s 0666 0 0 | - | `usr.sbin/smtpd/smtpd.h:56`, `usr.sbin/smtpd/control.c:180-190` |
| P-6 | running program | `/var/run/syslog.pid` | f 0644 0 0 | pid-file | `usr.sbin/syslogd/syslogd.c:750-758`, `sys/sys/proc.h:503` |
| P-7 | running program | `/var/log/pflog` | f 0600 0 0 | text:pflog-header | `sbin/pflogd/privsep.c:200-202`, `sbin/pflogd/pflogd.c:383-395`, `sbin/pflogd/pflogd.h:22`, `lib/libpcap/pcap.h:46-47`, `sys/net/bpf.h:200` |
| P-8 | running program | `/var/db/ntpd.drift` | f 0644 0 0 | size=0 | `usr.sbin/ntpd/ntpd.h:41`, `usr.sbin/ntpd/ntpd.c:568-575` |
| P-9 | running program | pattern `smtpd-buckets` | d 0700 103 0 | - | `usr.sbin/smtpd/queue_fs.c:139-148`, `usr.sbin/smtpd/queue_fs.c:529-535` |
| P-10 | running program | pattern `smtpd-purge` | d 0700 103 0 | - | `usr.sbin/smtpd/smtpd.c:719`, `usr.sbin/smtpd/smtpd.c:799`, `usr.sbin/smtpd/queue_backend.c:130-138`, `usr.sbin/smtpd/queue_fs.c:636-638`, `usr.sbin/smtpd/util.c:283-312`, `usr.sbin/smtpd/smtpd.c:1109`, `usr.sbin/smtpd/smtpd.c:1244-1290` |
| P-11 | running program | `/var/db/dhcpleased/vio0` | f 0644 0 0 | text:dhcp-lease | `sbin/dhcpleased/dhcpleased.h:28-34`, `sbin/dhcpleased/dhcpleased.c:926-960`, `distrib/miniroot/install.sub:3358-3361` |
| K-1 | kernel relinking | `/usr/share/relink/kernel/GENERIC.MP` | d 0755 0 0 | - | `distrib/miniroot/install.sub:3036-3040`, `bin/pax/file_subs.c:650-662` |
| K-2 | syspatch | `/usr/share/relink/kernel/GENERIC.MP` | d 0755 patch-directory patch-directory | - | `usr.sbin/syspatch/syspatch.sh:148-161`, `usr.bin/xinstall/xinstall.c:176-185`, `usr.bin/xinstall/xinstall.c:596-617` |
| K-3 | kernel relinking | `/usr/share/relink/kernel/GENERIC.MP/bsd` | f 0770 0 group-of-directory | same-as-measured:/bsd | `usr.sbin/config/mkmakefile.c:511-521`, `sys/arch/amd64/conf/Makefile.amd64:139-144`, `sys/arch/amd64/conf/Makefile.amd64:370-371`, `libexec/reorder_kernel/reorder_kernel.sh:67-70` |
| K-4 | kernel relinking | `/usr/share/relink/kernel/GENERIC.MP/gap.link` | f 0660 0 0 | not checked | `sys/arch/amd64/conf/Makefile.amd64:207-213`, `sys/conf/makegap.sh:15`, `sys/conf/makegap.sh:27-69`, `usr.sbin/config/mkmakefile.c:511-521` |
| K-5 | kernel relinking | `/usr/share/relink/kernel/GENERIC.MP/lorder` | f 0660 0 0 | not checked | `sys/arch/amd64/conf/Makefile.amd64:139-144`, `usr.sbin/config/mkmakefile.c:511-521` |
| K-6 | kernel relinking | `/usr/share/relink/kernel/GENERIC.MP/relink.log` | f 0644 0 0 | not checked | `libexec/reorder_kernel/reorder_kernel.sh:26`, `libexec/reorder_kernel/reorder_kernel.sh:38-41`, `libexec/reorder_kernel/reorder_kernel.sh:73-74` |
| K-7 | kernel relinking | `/var/db/kernel.SHA256` | f 0600 0 0 | text:kernel-sha256 | `distrib/miniroot/install.sub:2999`, `sys/arch/amd64/conf/Makefile.amd64:370-371`, `libexec/reorder_kernel/reorder_kernel.sh:55-70` |
| Y-1 | syspatch | pattern `syspatch-dirs` | d 0755 patch-directory patch-directory | - | `usr.sbin/syspatch/syspatch.sh:46`, `usr.sbin/syspatch/syspatch.sh:291`, `usr.sbin/syspatch/syspatch.sh:302`, `usr.sbin/syspatch/syspatch.sh:148-161`, `usr.bin/xinstall/xinstall.c:176-185`, `usr.bin/xinstall/xinstall.c:596-617` |
| Y-2 | syspatch | pattern `syspatch-rollback` | f 0644 0 0 | not checked | `usr.sbin/syspatch/syspatch.sh:20`, `usr.sbin/syspatch/syspatch.sh:115-134` |

## 7. Differences

1. **Question 01: `/etc/installurl` in state B.** Stop condition 2 of the Handoff: the object has no writer in the release sources. The deviation list is the means for it, but an entry pins the content by its SHA-256, and section 6 of the Handoff forbids an evidence file with a checksum of a file that no set holds. The question went to the architecture role with three options. Until the answer, the deviation list is empty, and state B has one object "not explained".
2. **Two starts of state A** do not have the same objects (O-16). The rule P-10 explains the extra object, and `75-starts.py` still fails on it. The check was not changed. The finding goes to the review.
3. **Run `vt044-a1`.** The call of `measure.pl` for the measurement of `MAKEDEV` passed the option `--tree` without a preceding `--`. `perl -e` took the option as its own and refused it. `50-session.py` was corrected to pass `-- --tree` and to wait for the begin marker. The measurement A3-1 and the answers of the run are valid; the run was repeated as `vt044-a2` for WP-4.
4. **The answers of `vt044-a1`** lack the identifier of the disk label, which was added to `guest-answers.sh` after that run. A3-1 is judged with the answers of `vt044-a2`. The procedure binds an answer to one measured file: it accepts the answer for `/etc/fstab` only when the measured `/etc/fstab` has the same record in both measurements.
5. **Two starts of state B** are B3-1 of this task and B2-1 of VT-027, made with different guest definitions (O-17). The Handoff asks for one session per state; a second start of B with the rig of this task was not made.

## 8. Limits

1. **Content not checked.** The content of these objects is not checked: 19 in state A, and 35 more in state B. The procedure checks their path, type, mode, owner and group. The evidence does not show their size, which proves nothing for them, and which for `dmesg.boot` and the mail of the first start depends on the machine:

   | Object | Rule | Why the content is not checked |
   |---|---|---|
   | `/bsd.booted` | R-1 | A relinked kernel of an earlier start |
   | `/usr/libexec/ld.so.save` | R-15 | The dynamic linker of an earlier relinking |
   | `/var/db/acpi/*.N` and `headers` (9 objects) | R-16 | The tables of the firmware of the virtual machine; only the names and their numbers are checked |
   | `/var/db/kvm_bsd.db` | R-17 | A database of the symbols of the running kernel |
   | `/var/run/dev.db` | R-18 | A hash database of `/dev`; `/dev` itself is checked against `MAKEDEV` |
   | `/var/run/dmesg.boot` | R-19 | It describes the machine; it never leaves the work area |
   | `/var/run/ld.so.hints` | R-20 | A binary table of the libraries |
   | `/var/mail/tester` | I-19 | The mail of the installation and later mail of the system |
   | `gap.link`, `lorder`, `relink.log` of `GENERIC.MP` | K-4 to K-6 | Random values of the relinking |
   | `/var/syspatch/80-NNN_name/rollback.tgz` (35 objects in state B) | Y-2 | Compressed archives with times of the installation |

2. **Content checked by form only.** The two random seeds by their size (512 and 65,536 bytes). The keys by type, size, and the agreement of the public key file with the private key, as the guest reports them. `soii.key` by its form. The lock files of `/dev` and `ntpd.drift` by size 0. `utmp` by its record size, and the process files by their form.
3. **`ntpd.drift`** is accepted only empty. The guests have no network, so `ntpd` never writes a value. On a system with a network the rule P-8 fails.
4. **Accounts.** The directory `/tmp/run/user/UID` is accepted for every account of the measured `master.passwd`, also when that account did not sign in.
5. **One installation.** The rules were written for the installation of the response file of VT-032: one disk, the automatic layout, one interface with DHCP, one user. Another layout, another interface, or other answers to the installer write other objects.
6. **No package and no firmware.** No guest has a package, and `fw_update` installed no firmware. `/usr/local` is closed (section 9.4).
7. **The demonstration** shows that the five additions and the objects of O-23 fail. It does not show that every possible addition fails. Each pattern was tested with the objects of O-23 only.
8. **`/etc/installurl`** in state B is open (section 7, item 1).

## 9. Proposed consequences

### 9.1 KOS-ARC-02, section 3.2

1. **Property 3** says that the test does not yet judge an object that no file set and no installed patch contains, and that until VT-044 is complete it does not show the absence of such a file. Proposed: "The test judges every object that no file set and no installed patch contains, with a rule of a mechanism of the baseline release, as a member of an installed patch, or as an entry of the deviation register (record of VT-044). A program, a file, or a device node that the project or an attacker adds to a directory of the base system fails the test."
2. **The test is two programs.** The comparison of VT-027 alone passes the five additions (O-20). The base conformance test is the comparison of VT-027 together with the judgment of VT-044, and the text should name both. The same holds for the exit evidence of VT-044 in KOS-PMG-04, which speaks of "the base conformance test of VT-027".
3. **The table of mechanisms.** Proposed additions:
   - **Device nodes**, a new row: the installation script runs `MAKEDEV` for all devices and for each disk (`install.sub:2958-2965`). The start script makes the nodes of the root disk (`etc/rc:310-331`). A sign-in changes the owner and group of the terminal and of the devices of `/etc/fbtab`. Running programs make sockets and lock files in `/dev`.
   - **Start script**: also the host keys of `sshd`, `isakmpd` and `iked`, and `soii.key` (`make_keys`); `/bsd.booted`; `utmp`; the databases `kvm_bsd.db`, `dev.db` and `ld.so.hints`; the ACPI tables in `/var/db/acpi`; the directories of `/tmp`; and the run files of `rc.subr` in `/var/run/rc.d`.
   - **Library relinking**: also `/usr/libexec/ld.so.save`.
   - **Installer output**: also the home directory of the user from the skeleton directory, the mail file of the user, `/root/.forward`, and the directories `/usr/obj`, `/usr/xobj` and `/usr/src`.
   - **Programs at run time**: also the sockets of `syslogd`, `sndiod`, `cron`, `ntpd` and `smtpd`, the process file of `syslogd`, `/var/db/ntpd.drift`, `/var/log/pflog`, the queue directories of `smtpd`, and the lease of `dhcpleased`, which the installer moves into the installed system.
   - **Base patches**: below `/var/syspatch`, a directory, a signature file and a rollback archive for each installed patch. `syspatch` does not install the members that lie in the relinking directory of the kernel that does not run.
4. **Section 6.1, rule 6**, names the base conformance test (VT-027). Proposed: "(VT-027 and VT-044)".

### 9.2 ADR-0001, header

RFC 002, section 14, assigns the result of VT-044 to the header of ADR-0001. Proposed after the review: state A confirmed; state B confirmed when the answer to section 7, item 1, registers or otherwise settles `/etc/installurl`.

### 9.3 The procedure

1. **The mail queue of `smtpd`.** The directory of O-16 makes two starts differ in their objects. Either the procedure accepts objects of one start only when their rule names a writer of every start, or the record of the architecture role states that this one directory is expected.
2. **The guest definition** changed the ACPI tables between VT-027 and this task (O-17). The rule R-16 does not check their content, so the test passes. A test that compares two starts should use one rig commit for both.
3. **A test system that is changed by its procedure**, as state B by `60-patch.py`, needs a registered deviation, or the procedure should restore the file it changed.

### 9.4 Packages (WP-9): a design that was not tried

No guest of this task has a package. This is how the files of installed packages could be judged. It was not tried.

1. **Source of the facts.** `pkg_add(1)` keeps a packing list for each installed package in `/var/db/pkg/NAME/+CONTENTS` (`usr.sbin/pkg_add/OpenBSD/Paths.pm:63`). For each file it records the path below the prefix (`@cwd`), its SHA-256 in base64 (`@sha`, `PackingElement.pm:745-756`, `md5.pm`) and its size (`@size`). It records the mode, owner and group where they are not the defaults (`@mode`, `@owner`, `@group`); files that the package copies from an example at installation (`@sample`) and files that it may create later (`@extra`); scripts of `rc.d` (`@rcscript`); new accounts and groups (`@newuser`, `@newgroup`); and the signer and signature of the package (`@signer`, `@digital-signature`).
2. **Measurement.** The guest reports the packing lists as text, as it reports the account files today. The host reads them as untrusted text.
3. **Trust.** A packing list in the guest proves nothing by itself. The host takes the packing list of each package from the signed package file of the local copy, after it has verified the signature with the package key of the release (`etc/signify/openbsd-80-pkg.pub`). It compares that list with the reported one, and uses only the signed one.
4. **Judgment.** A new treatment of an area, "packages": an object below `/usr/local` passes only as a file of the signed list of an installed package, with its size, SHA-256, mode, owner and group; or as a `@sample` file, whose content may differ by a decision of the administrator but whose path, owner and mode are fixed; or as an `@extra` path. Objects that packages place elsewhere (`/etc/rc.d`, `/var`) and the accounts they add need rules of the same kind.
5. **What it needs.** The package files of the local copy and their signatures, with one guest that has packages; the semantics of each element of the packing list from `PackingElement.pm`, written as rules; and a decision of the architecture role on what a changed `@sample` file is: system state of the administrator (KOS-ARC-02, section 6.1, rule 4) or a deviation.
