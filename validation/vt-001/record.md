# VT-001 Installer prototype: the installation script in a changed root

| Item | Value |
|---|---|
| Task | VT-001 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3.1) |
| RFC and Handoff | [RFC 006](../../rfcs/accepted/006-installation-and-storage.md); [H-006-01](../../rfcs/handoffs/006-installation-and-storage/H-006-01-installer-prototype.md) |
| Date | 2026-12-30 to 2027-01-01. The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64, no base patch |
| Carried out by | The developer role |
| State | Complete |
| Result | Partly confirmed. With the file tree unchanged the script cannot complete. With one name of the tree replaced it installs a disk without and with disk encryption. |

## 1. Question

Does the installation script of OpenBSD 8.0, unchanged, install a disk when it runs in a changed root under the standard kernel of a running system, with a response file on a memory filesystem, without and with disk encryption? The record is the evidence that [ADR-0012](../../docs/src/adr/0012-installation-architecture.md), section 8, items 1 to 8, asks of VT-001.

## 2. Result

Two statements, which are kept apart.

**With the file tree unchanged, the script cannot complete (shown).** It makes the device nodes of the disk with `MAKEDEV`, which calls `mknod(8)`, and the kernel refuses `mknod(2)` for a device node to every process whose root directory was changed. The script ends at the choice of the root disk, with status 1, without its completion marker, without a message, and before anything is written to the target (sections 6.1 and 6.2).

**With one name of the tree replaced, the script completes** (the project owner decided on 2026-12-30 that this is tried). `sbin/mknod` is a stand-in that passes each call to the prototype outside the changed root, which makes the node there. Nothing else of the tree is changed. So it installs a disk without and with disk encryption, returns to its caller, and the installed system starts and the account signs in; the result differs from a system of the standard installer only in the classes of KOS-ARC-02, section 3.2; and after a failure in each phase that was tried a second run on the same disk completes. Two things do not hold as the design states them. An encrypted system whose volume is detached at the release, as S9 of KOS-ARC-05 has it, does not start by itself (O-16); it does start when the volume stays assembled until the restart, which design item 8 of the Handoff now says (O-33). And the file tree is not unchanged. A further result is one that the design provides for and that the runs confirm as needed: started while a `softraid(4)` volume on another disk is assembled, the script installs without encryption and reports success (row E-4).

**Every result below that names "stand-in" in the column "Tree" was observed with that replacement.** It is a difference from the Handoff and from ADR-0012, alternative C1, "the unmodified installer file tree" (section 7).

The words of a result are those of RFC 003, section 5.2.

| Row | Tree | Result | In one line |
|---|---|---|---|
| T-1 | unchanged | Shown | `bsd.rd` verifies against the signed list; its RAM disk image is copied with its device nodes |
| T-2 | stand-in | Shown | what differs after a run, and by what (O-4a) |
| T-3 | unchanged | Shown | nodes of one disk only, no `kill`; two directories and the five variables of the profile are made in its place |
| A-1 | stand-in | Shown | `sbin/mknod` alone differs from the image; its 75 other names are unchanged |
| A-2 | stand-in | Shown | the calls work from inside; a refused request makes nothing |
| A-3 | stand-in | Shown | 15 requests without encryption, 17 with it, all accepted |
| A-4 | stand-in | Shown | `/dev` of each installed system is that of the reference installation |
| N-1 | unchanged | Shown not to hold | the script ends with status 1 before it writes; no marker |
| N-1 | stand-in | Shown | status 0, marker, returns to the caller, nothing restarts |
| N-2 | stand-in | Shown | the steps and their durations, values of the rig |
| N-3 | stand-in | Shown | the 28 questions of section 6.5 are all answered by the file; the X Window System question is not asked |
| N-4 | stand-in | Shown | the site set comes after the other sets; `install.site` runs |
| N-5 | stand-in | Shown | no filesystem outside the changed root and no other disk is written; the host name and the keyboard encoding of the running system change and stay |
| N-6 | stand-in | Shown | no other disk is written; the host name of the running system changes |
| N-7 | stand-in | Shown | swap and filesystems are left in use by the script; the prototype releases them |
| N-8 | stand-in | Shown | the read-back holds; the system starts without input and the account signs in |
| E-1 | unchanged | Shown not to hold | as N-1 |
| E-1 | stand-in | Shown | the passphrase reaches `bioctl(8)` on standard input |
| E-2, released with a detach | stand-in | Shown | the volume stays assembled when the script has ended; the release as design item 8 was first issued detaches it |
| E-2, the volume left assembled | stand-in | Shown | after a completed installation the release leaves it assembled and says so; the memory filesystem is then unmounted by force (O-34) |
| E-3, released with a detach | stand-in | Shown not to hold | the system does not start by itself; with `boot sr0a:/bsd` typed it starts with the passphrase and with no other |
| E-3, the volume left assembled | stand-in | Shown | the system starts from its own disk: it asks for the passphrase, refuses a wrong one, starts with the right one, and the account signs in |
| E-4 | stand-in | Shown | the prototype refuses; started all the same, the script asks nothing about encryption, and with the volume on another disk it installs without encryption and reports success; the read-back does not hold |
| E-5 | stand-in | Shown | the volume with a passphrase is not assembled at the start and the installation completes; the volume with a key disk is assembled, and the prototype refuses |
| C-1 | standard installer | Shown | two reference installations; four answers differ |
| C-2 | stand-in | Shown | 35 differences each, all of class mechanism, none unexplained |
| C-3 | stand-in | Shown | ten files differ: identifiers, random data, the relinked kernel and its checksum, one number |
| C-4 | stand-in | Shown | the same interfaces; the script writes no interface file |
| V-1 | stand-in | Shown | the script stops at verification; no file of a set is on the target |
| V-2 | stand-in | Shown | the run stops before the script is started, by the check of the prototype; what the script does with such a list is not observed |
| F-1 to F-5 | stand-in | Shown | no marker, the step named, released by the prototype alone, a second run completes and starts; the release had to be corrected first (O-24) |
| S-1 | stand-in | Shown | no password or passphrase found outside the memory filesystem of the tree |
| S-2 | stand-in | Shown | `<provided>` in place of each |
| O-1 | stand-in | Shown | the exit status and the report tell the outcomes apart, with the limit stated in section 6.6 |

For the items of ADR-0012, section 8:

| Item | Result |
|---|---|
| 1, the file tree is that of `bsd.rd` | Shown not to hold as worded: one file is replaced (rows A-1, T-1, T-2) |
| 2, both installations complete and start | Shown, with the volume left assembled after a completed installation, as design item 8 now says; released with a detach, the encrypted system does not start by itself (row E-3) |
| 3, comparison with the standard installer | Shown (rows C-2, C-3) |
| 4, assumptions of the script; other filesystems and a second disk | Shown (rows N-5, N-6) |
| 5, marker values | Shown (rows S-1, S-2) |
| 6, changed set and signature file | Shown, with the limit of row V-2 |
| 7, a failure in each phase | Shown (rows F-1 to F-5) |
| 8, an assembled volume | Shown (row E-4) |

Every row whose tree is "stand-in" is observed with the replacement of section 2. It says nothing about the unchanged tree.

## 3. Environment

### 3.1 Host and guest

The host is that of the record of [VT-032](../vt-032/record.md), section 3, with QEMU 11.2.0 and the same firmware image. The processor model is not published. Every run of a guest ran under [`guard.py`](../vt-027/guard.py), one guest at a time.

The environment guest `vt001-env` is OpenBSD 8.0 as [`40-install.py`](../vt-032/40-install.py) installs it, with 4,096 MB of memory, the standard kernel `GENERIC.MP#84`, no package, and the network of the rig, which has no route. [`10-guest.py`](./10-guest.py) added the agent of this task. Its recorded state:

| File | SHA-256 |
|---|---|
| `vt001-env.qcow2` | `6a7c37e761dbffafddbc2e5bb103bd7f4c444cdd1694f68504da06a07c714609` |
| `vt001-env.vars.fd` | `bca0aaf635f404890a61d805f1ea51f55a48214ff4488cefccbc295b03152039` |

The running system differs from the installation environment of the design in that its root filesystem is a disk that is written to, and in that it runs a network configuration and daemons of an installed system.

### 3.2 The disks of a run

| Device | What | State before a run |
|---|---|---|
| `sd0` | the environment guest | an overlay on its recorded state |
| `sd1` | the target, 40 GB | blank, or, where a row says so, a copy of the target that another run left |
| `sd2` | the source of the sets: an FFS filesystem with `8.0/amd64` | an overlay on `source.qcow2`, SHA-256 `7461503e962aa761780844b172093016de6e796c157faaa6ef817e5ec0f658e9`, or on a changed copy of it |
| `sd3` | the further disk that no answer names: a disklabel, a filesystem, four files | an overlay on `further.qcow2`, SHA-256 `5ee492af172934cba81468ada81119992ffcfc7a2700ee07c59a213a5e79a5ff` |
| `sd4` | the transfer disk of the rig | made for the run |

One option was added to [`30-guest.sh`](../vt-032/30-guest.sh), `further-disks`, which attaches `DISK-third.qcow2` and, when they exist, `-fourth` and `-fifth`, as `second-disk` attaches the second. The command line of the rig for the other options is unchanged. After a run the host compares `sd2`, `sd3`, and `sd1` as whole disks with their state before it (`qemu-img compare`).

The changed copies of the source are made by [`25-variants.py`](./25-variants.py): one byte in the middle of `base80.tgz` or of `SHA256.sig`, `SHA256.sig` removed, and a test site set whose `install.site` ends with 1, or sleeps 120 s and ends with 0.

### 3.3 The conditions of a run

A job of an agent runs the prototype as `rc.d(8)` runs a daemon (`su -fl -c daemon -s /bin/sh root -c "COMMAND"`), without a terminal, standard input from `/dev/null`; one run without encryption was also made at a console. Around the invocation:

- the measurement of [VT-027](../vt-027/record.md) of every local filesystem of the guest, before and after; the list of the paths that differ is in the evidence;
- the packets of the network interface, captured; the evidence states their number and lists those that are not with the service of the rig;
- `ktrace(1)` with `-i -t xX` on the invocation, which records the argument vector and the environment of every `execve(2)` of the prototype and its descendants; [`trace.pl`](./trace.pl) searches the records for the marker values and lists the argument vectors;
- in a run as a daemon, at each step that the prototype names, a search of every regular file of the changed root (not of the filesystems mounted below it) for the marker values and the hash.

The files of the job are on a memory filesystem, which the measurement does not walk. A run ends after 7,200 s of the clock of the rig at the latest; the prototype itself does not end a running script.

### 3.4 Test values

The values are test data. Host name `vt001`; account `vt001user`, full name "VT001 Test User". The root password of the response files is the bcrypt hash `$2b$09$bqX16OdMT4A4iC4gKpmufeGE7zIPAFkatGdF97ydE7uaFLaLgJPBK` of the test password of the rig, so that the job can sign in; KOS-ARC-05, section 3.4, item 3, names 13 asterisks (section 7). Marker values: account password `vt001-password-marker-Zw4`, its bcrypt hash `$2b$09$Mrdlt6nij.s3ht1WqN7cyOVEgf0BeF7ubNYLDa7YYhswMITFqhcRa`, made by `encrypt -b 9` in the guest ([`job-tree.sh`](./job-tree.sh)); disk passphrase `vt001-passphrase-marker-Kq7`. The response files are [`response/plain.conf`](./response/plain.conf) and [`response/encrypt.conf`](./response/encrypt.conf), the layout template [`response/template`](./response/template).

## 4. Artifacts

| What | Where stated |
|---|---|
| `bsd.rd` of 8.0 amd64, 4,897,648 bytes, SHA-256 `40cddcb7a5f4320588c4ec7f49ae28702e400fe49c8c78d94f40ddf76e1e45ce`, verified in the guest against the signed list | row T-1, [`evidence/tree/t1.txt`](./evidence/tree/t1.txt) |
| The other files of the set directory on the source disk, each verified in the guest | [`evidence/disks/disks.txt`](./evidence/disks/disks.txt) |
| The test site set, built in the guest from [`site/install.site`](./site/install.site) | the same file |
| The prototype [`prototype/backend.sh`](./prototype/backend.sh) and the stand-in [`prototype/mknod-standin.sh`](./prototype/mknod-standin.sh), SHA-256 `c52f022fbec0f2f16f1162444da4a168cf4ef3e59bf9c1872b89b1487224df2c` | rows A-1, A-2 |

Nothing was retrieved. The source files that are named as read are those of the local copy of VT-032.

## 5. Procedure

On the host, in this order, each guest run under the heat guard (`python3 -I -B validation/vt-027/guard.py LABEL -- COMMAND`); [`35-failures.py`](./35-failures.py) calls the guard itself.

```
python3 -I -B validation/vt-032/40-install.py vt001-env
python3 -I -B validation/vt-001/10-guest.py record
python3 -I -B validation/vt-001/10-guest.py setup
python3 -I -B validation/vt-001/20-disks.py

# the tree unchanged
python3 -I -B validation/vt-001/30-run.py tree
python3 -I -B validation/vt-001/30-run.py run plain-2 plain daemon
python3 -I -B validation/vt-001/30-run.py run encrypt-2 encrypt daemon
python3 -I -B validation/vt-001/30-run.py run control-1 plain control 10

# the stand-in: rows A, N, E
python3 -I -B validation/vt-001/30-run.py standin
python3 -I -B validation/vt-001/30-run.py run standin-plain-3 plain daemon standin
python3 -I -B validation/vt-001/30-run.py run standin-console-1 plain console standin
python3 -I -B validation/vt-001/30-run.py run standin-encrypt-2 encrypt daemon standin
python3 -I -B validation/vt-001/30-run.py search standin-plain-3       # and standin-encrypt-2
python3 -I -B validation/vt-001/30-run.py start standin-plain-3
python3 -I -B validation/vt-001/30-run.py start standin-encrypt-2 sr0

# the volume left assembled for the restart: rows E-2, E-3 (section 6.13)
python3 -I -B validation/vt-001/30-run.py run encrypt-kept-2 encrypt daemon standin
python3 -I -B validation/vt-001/30-run.py start encrypt-kept-2

# the reference installations and the comparisons: rows C, A-4
python3 -I -B validation/vt-001/70-reference.py plain                  # and encrypt
python3 -I -B validation/vt-001/30-run.py start ref-plain              # and ref-encrypt
python3 -I -B validation/vt-001/30-run.py inspect standin-plain-3 installed   # and the other three
python3 -I -B validation/vt-001/80-compare.py files standin-plain-3 ref-plain
python3 -I -B validation/vt-001/80-compare.py measure standin-plain-3
python3 -I -B validation/vt-001/80-compare.py measure ref-plain
python3 -I -B validation/vt-001/80-compare.py compare standin-plain-3 ref-plain
python3 -I -B validation/vt-001/80-compare.py compare ref-plain standin-plain-3
#   the same for the encrypted pair, with "sr0" for the measurement of the run
#   and "passphrase" for that of the reference
python3 -I -B validation/vt-001/80-compare.py paths ref-plain ref-encrypt standin-plain-3 standin-encrypt-2

# refusals and failures: rows V, F
python3 -I -B validation/vt-001/25-variants.py set-byte   # sig-byte, sig-absent, site-fail, site-slow
python3 -I -B validation/vt-001/30-run.py run v-set plain daemon standin source=set-byte
python3 -I -B validation/vt-001/30-run.py run v-sig plain daemon standin source=sig-byte
python3 -I -B validation/vt-001/30-run.py run v-nosig plain daemon standin source=sig-absent
python3 -I -B validation/vt-001/30-run.py left v-set
# v-set-b and "left v-set-b": the same, after the release was corrected
python3 -I -B validation/vt-001/35-failures.py
python3 -I -B validation/vt-001/35-failures.py f-extract-b f-extract-plain-b

# an assembled volume, and a volume of an earlier installation: rows E-4, E-5
python3 -I -B validation/vt-001/30-run.py run e4-refuse encrypt daemon standin target=standin-encrypt-2 assemble=yes
python3 -I -B validation/vt-001/30-run.py run e4-anyway encrypt daemon standin target=standin-encrypt-2 assemble=yes anyway=yes
python3 -I -B validation/vt-001/30-run.py left e4-anyway
python3 -I -B validation/vt-001/30-run.py run e4-other encrypt daemon standin further=standin-encrypt-2/target assemble=further anyway=yes
python3 -I -B validation/vt-001/30-run.py run e5-passphrase encrypt daemon standin target=ref-encrypt
python3 -I -B validation/vt-001/30-run.py volume e5-make          # a volume with a key disk
python3 -I -B validation/vt-001/30-run.py run e5-keydisk encrypt daemon standin target=e5-make further=e5-make
python3 -I -B validation/vt-001/65-sectors.py e5-keydisk/env-second e5-make/env-second      # sectors that the run changed
python3 -I -B validation/vt-001/65-sectors.py e4-other/env-fourth standin-encrypt-2/env-second

# a keyboard layout other than the default: row N-5
python3 -I -B validation/vt-001/30-run.py run n5-layout plain daemon standin response=plain-de

python3 -I -B validation/vt-001/60-durations.py RUN...
python3 -I -B validation/vt-001/50-evidence.py NAME RUN [LABEL] [brief]
```

The head of each file states its use. `install` of the prototype checks the target, prepares the changed root, places the response file and the template in `/tmp/vt001` of the tree, starts the script (`chroot TREE /install -af /tmp/vt001/response`, in a session of its own) with the variables of the profile of the RAM disk, names the steps from the output, answers the requests of the stand-in, and then removes the files with answers, reads back, and releases the disk.

A run of the series whose result is stored is not repeated by the commands above under the same name; the evidence names the runs.

The stored copies of what the runs returned hold no times of steps, no durations of an invocation, and no figures from which one follows ([`50-evidence.py`](./50-evidence.py)); the table of section 6.6 is made from the runs in the work area.

## 6. Observations

### 6.1 The file tree (rows T-1 to T-3, A-1, A-2)

Evidence: [`evidence/tree/`](./evidence/tree/), [`evidence/standin/`](./evidence/standin/).

- **O-1.** `bsd.rd` is 4,897,648 bytes, compressed; `gzip -dc` gives a kernel of 11,005,898 bytes; `rdsetroot -x` takes from it a RAM disk image of 3,768,320 bytes. The image is mounted through `vnd(4)` read-only and copied with `pax -rw -pe` into a memory filesystem of 128 MB. No line differs between the list of the image and the list of the copy, device numbers included (`t2.txt`).
- **O-2.** The image holds 24 directories, 118 regular files, 6 symbolic links, 40 block and 70 character devices (`image.list`), and no program `kill`. The prototype adds the directories `/tmp/ai` and `/tmp/i`, and for a run the directory `/tmp/vt001` with the response file and the template.
- **O-3.** Inside the changed root the variables of the profile give `8.0`, `80`, `amd64`; `bioctl softraid0` ends with 0 without a volume; `ftp` reads a `file:///` path of the tree; `mount` lists every filesystem of the running system with its path outside (`t3.txt`).
- **O-4.** The tree has the nodes of `sd0` and of no other SCSI disk. Inside the changed root, `sh MAKEDEV sd1` in `/dev` prints `mknod: sd1a: Invalid argument` and the same for every node, and ends with status 1. The same call on the same directory from outside the changed root succeeds. Called again inside, with the nodes now there, it leaves them removed (`t3.txt`).
- **A-1.** With the stand-in, one object of the copy differs from the image: `sbin/mknod`. The file that had that name had 76 names; 75 remain, unchanged, and nothing was written through the removed name. Beside it the prototype adds `/tmp/ai`, `/tmp/i`, `/tmp/vt001`, and `/tmp/vt001/mknod` (`a1.txt`).
- **A-2.** With the stand-in, the call of O-4 prints nothing, ends with 0, and the nodes exist; a second call does the same. A request from `/tmp`, one with an absolute name, and one with `..` in a name are each refused, with a line that names it; the stand-in ends with 1, and nothing is made. A request from `/mnt/dev` of the tree is accepted (`a2.txt`, `serve.txt`, `nodes.txt`).
- **O-4a (row T-2). The tree after a run**, `tree-after.list` against `image.list` of `standin-plain` and `standin-encrypt`, listed when the script has ended and the files with answers are removed:

  | Differs | By what |
  |---|---|
  | `sbin/mknod` is another file; the 75 other names of the old file show a link count of 75 and their old content | the prototype (the stand-in) |
  | the nodes of `sd0` are gone; nodes of `sd1` to `sd4`, and with encryption of `sd5`, are there | the script (`MAKEDEV`, through the stand-in) |
  | `/tmp/ai`, `/tmp/i`, `/tmp/vt001`, `/tmp/vt001/mknod` | the prototype |
  | `/tmp/ai/ai.done`; `/tmp/h`; `/tmp/SHA256`, `/tmp/SHA256.sig`; `/tmp/i/fstab.sd1` (encrypted: `fstab.sd5`), `fstab.shadow`, `install.resp`, `parts.sd2`, `update` | the script |
  | `/var/run/dmesg.boot` | the script |
  | the link count of `/mnt` | it shows the root filesystem of the target, which is mounted there until the release |

  No other line differs.
- **O-4b (row T-3). In place of the profile of the RAM disk** (`dot.profile` revision 1.52, read), the prototype creates `/tmp/ai` and `/tmp/i` with the same modes and sets `VNAME`, `VERSION`, `ARCH`, `OBSD`, and `PATH` to the values of the profile, and `HOME` and `TERM`. It does not do the rest of what the profile does before the script: remount the root filesystem for writing (the tree is a memory filesystem and can be written), replace `/etc/rc`, start `resolvd`, `dhcpleased`, and `slaacd`, and set the terminal. It starts `/install` itself, not the menu of the profile.

**How a request is passed (a choice of the prototype).** The stand-in writes its working directory and arguments into a file in `/tmp/vt001/mknod` of the tree, waits at most 60 s for the answer, prints the output that the answer holds, and ends with its status. The prototype reads the requests five times a second while the script runs. When no answer comes, the stand-in prints `mknod stand-in: no answer to the request` and fails. The prototype accepts a request only from `/dev` or `/mnt/dev` of the tree or below, with no argument that is absolute, holds `..`, or leads out of that directory.

### 6.2 The unchanged tree (rows N-1, E-1 without the stand-in)

Evidence: [`evidence/run-plain/`](./evidence/run-plain/), [`evidence/run-encrypt/`](./evidence/run-encrypt/), and [`evidence/run-control/`](./evidence/run-control/), where the same job waits and starts no script.

- **O-5.** The script copies the response file, reads the answers from it, and after "Which disk is the root disk? ... sd1" ends with status 1. It prints no message (`script.out`, `script.err`). The marker is absent, nothing restarts, and the prototype goes on (`report.txt`). The same with encryption selected, which the script asks about only later.
- **O-6.** The source says why (read, not stored): `get_rootinfo` runs `make_dev $_dkdev || exit` (`install.sub` revision 1.1292, line 2466); `make_dev` succeeds only when `MAKEDEV` prints nothing (line 289); `MAKEDEV` writes one command line that runs `rm -f` on the nodes before `mknod`; `domknodat` in `sys/kern/vfs_syscalls.c` (revision 1.388, lines 1537 to 1540) returns `EINVAL` when the process has a changed root. The manual page says so too: `mknod(2)` (revision 1.21), the second `EINVAL` of its errors, "The process is running within an alternate root directory, as created by chroot(2)". O-4 shows the two effects in the guest. Nodes made beforehand do not help, because `MAKEDEV` removes them first.
- **O-7.** After the script nothing of the target was mounted, in use as swap, or assembled. The prototype overwrote and removed the response file, the template, `/tmp/ai/ai.conf`, and **`/tmp/ai/ai.conf.tmp`, a further file with lines of the response file that the script leaves** (`release.txt`). Read, not stored: `_autorespond` moves `/tmp/ai/ai.conf` to `/tmp/ai/ai.conf.tmp` and writes the lines that are left back (`install.sub`, lines 741 to 749), and never removes the second file.

### 6.3 The runs with the stand-in (rows A-3, N-1, N-2, N-7, E-1, E-2)

Evidence: [`evidence/standin-plain/`](./evidence/standin-plain/), [`evidence/standin-console/`](./evidence/standin-console/), [`evidence/standin-encrypt/`](./evidence/standin-encrypt/).

- **O-8.** As a daemon without encryption, at a console without encryption, and as a daemon with encryption, the script ends with status 0, its completion marker exists, it returns to the prototype, nothing restarts, the read-back holds, and the disk is released (`report.txt`). The durations are in section 6.6.
- **O-9 (row A-3).** Every request is accepted and ends with status 0 (`nodes.txt`):

  | Call of the script | Where | Nodes without encryption | With encryption |
  |---|---|---|---|
  | `MAKEDEV wskbd0` | `/dev` | 1 | 1 |
  | `MAKEDEV sd0` to `sd4`, one disk a call, `sd1` and `sd2` more than once | `/dev` | 8 calls, 32 each | 9 calls, 32 each |
  | `MAKEDEV all`, in the installed system | `/mnt/dev` | 1,246 | 1,246 |
  | `MAKEDEV sd0` to `sd4`, and `sd5` with encryption | `/mnt/dev` | 5 calls, 32 each | 6 calls, 32 each |
  | All | | 15 requests: 257 in `/dev`, 1,406 in `/mnt/dev` | 17 requests: 289 and 1,438 |

- **O-10 (rows N-7, E-2).** When the script has ended, it leaves the six filesystems of the layout mounted and the swap partition of the target in use; with encryption the volume stays assembled (`state.txt`, "after the script ended"). The prototype overwrites and removes the response file, `ai.conf`, `ai.conf.tmp`, the template, and `/tmp/i/disklabel.auto` (a copy of the template), removes the swap through the device node of the changed root, which is the one that added it, unmounts the six filesystems inside the changed root, and unmounts the memory filesystem. In the runs of this section it also detached the volume with `bioctl -d`, as design item 8 was first issued; afterwards only the swap of the environment guest was in use and no volume was assembled (`release.txt`, `state.txt`). What it does with the volume since the item was changed is in section 6.13.
- **O-11.** In some runs the memory filesystem of the tree was busy at the first try to unmount it. In one run the prototype printed the holder: `grep`, the search of the tree for marker values that the job of this task runs at each step, which can overlap the release. The prototype tries once more after 30 s. For the other such runs nothing printed the holder; that the cause was the same is an inference. Evidence of one such run: [`evidence/standin-encrypt-busy/`](./evidence/standin-encrypt-busy/).
- **O-12 (rows E-1).** `bioctl(8)` is run as `bioctl -Cforce -cC -lsd1a -s softraid0` (`execs.txt`): the passphrase is not in the argument vector, and no record of an argument vector or of an environment holds it (`trace.txt`). With `-s` it is read from standard input. Read, not stored: `encrypt_root` pipes it there with `print -r --`, a builtin of the shell (`install.sub`, from line 3121).
- **O-13 (row E-1).** The disklabel of `sd1` holds `a`, RAID, 40,700 MB, and `i`, the EFI system partition, 260 MB. The disklabel of the volume holds `a` `b` `d` `e` `f` `g` `h` as the template names them and a further `i`, an MSDOS partition of 260 MB: the script partitions the volume with a GUID partition table and an EFI system partition of its own (`readback.txt`).

### 6.4 What the script assumes (row N-5)

One table for both runs. "Outside" is the environment guest.

| Point | What the script does | Inside the changed root | Outside it | Result |
|---|---|---|---|---|
| Device nodes | `MAKEDEV` for the keyboard, each disk, the volume, and all of the installed system | the nodes are made through the stand-in; the nodes of `sd0` that the image holds are removed after use | nothing; the prototype makes the nodes below the tree | Shown, with the stand-in; without it the script ends (section 6.2) |
| Unmount of all filesystems | `umount -af` at its start (`execs.txt`) | nothing | no filesystem is missing afterwards (`state.txt`) | Shown |
| Host name | `hostname vt001`, then `hostname vt001.my.domain` | | **`rig.my.domain` becomes `vt001.my.domain` and stays** (`state.txt`) | Shown |
| Fixed paths | `/tmp/ai`, `/tmp/i`, `/tmp/SHA256*`, `/var/run`, `/mnt` | files are written there (`tree-after.list`) | without encryption no path differs; with it `/var/log/messages` alone, for the lines of the kernel on the volume (`paths.txt`) | Shown |
| Messages of the running kernel | writes `/var/run/dmesg.boot` from them, reads the keyboard and the console from it | it asks for the keyboard layout and for the console `com0`, chooses `bsd.mp`, and **does not ask about the X Window System** | read only | Shown |
| Network interfaces | `ifconfig` | lists `vio0` and `vlan0` of the running system; answered `done` | no packet but with the service of the rig, which is the job's (`network.txt`) | Shown |
| Disks | `hw.disknames` | **lists every disk of the running system and proposes `sd0`, its own root disk, as the default** | nothing written to any other disk | Shown |
| Keyboard encoding of the console | `kbd -l`; with a layout other than `default` also `kbd -q de`, and `/tmp/i/kbdtype` is moved to `/mnt/etc/` ([`keyboard-execs.txt`](./evidence/n5-layout/keyboard-execs.txt)) | with `de`, `/etc/kbdtype` of the target | with `default` nothing; **with `de` the encoding of the console of the running system changes from `us` to `de` and stays** ([`outside.txt`](./evidence/n5-layout/outside.txt)); no path differs (`paths.txt` of `n5-layout`) | Shown |
| Loopback interface | `ifconfig lo0 inet 127.0.0.1/8` (`execs.txt`) | | nothing: the interface has the address already, and its list of addresses is the same before and after (`outside.txt` of `e4-anyway`) | Shown |
| Ends the processes of its unprivileged accounts | `doas -u _sndio kill -9 -1` and `_file`, after each use (`execs.txt`) | the tree holds no program `kill` | the processes of the running system are the same before and after (`processes-before.txt`, `processes-after.txt`) | Shown: nothing is ended. That a tree with that program would end them is read and not shown |
| Swap partition of the target | `swapctl -a` | | the running system takes `sd1b`, or `sd5b`, into use, and keeps it until the release (`state.txt`) | Shown |
| Encryption when a volume is assembled | `encrypt_root` returns without a question when any `softraid(4)` volume is assembled | **the target is installed without encryption, with status 0 and the marker, when the volume is on another disk** (O-28) | the volume is not written | Shown |
| Random pool, firmware, relinking, boot loader | `dd` to `/mnt/etc/random.seed` and `/mnt/var/db/host.random`, `fw_update`, relinking, `installboot -cr /mnt sd1` | write to the target only; `fw_update` adds nothing, no network | **no entry is written to the boot variables of the firmware** (`host-disks.txt`): `installboot(8)` leaves them at a securelevel above 0, without a message (read, `efi_bootmgr.c`, `efi_bootmgr_setup`); the guest runs at 1 | Shown |
| The date | | not set: no network, no `rdate` call | nothing | Shown |

Two effects that are of the kernel and not of the script (`state.txt`): what the script mounts is recorded under the inside names (`/mnt`, `/mnt/usr`), which outside read as paths of the running system, so that only `umount` inside the changed root takes them; the swap is recorded under the node of the tree.

### 6.5 The questions (row N-3)

In the form that entry UI-01 can keep: the question as the script prints it, without its default; the answer taken; the row of the table of KOS-ARC-05, section 3.4, item 3. All were matched by a line of the response file, and none was answered by a default. "E" marks a question asked only with encryption.

| Question | Answer | Row of the table |
|---|---|---|
| `Choose your keyboard layout ('?' or 'L' for list)` | `default` | Keyboard layout |
| `System hostname? (short form, e.g. 'foo')` | `vt001` | Host name |
| `Network interface to configure? (name, lladdr, '?', or 'done')` | `done` | Network interface to configure |
| `DNS domain name? (e.g. 'example.com')` | `my.domain` | DNS |
| `DNS nameservers? (IP address list or 'none')` | `none` | DNS |
| `Password for root account?` | printed as `<provided>` | Password for the root account |
| `Public ssh key for root account?` | `none` | Public SSH keys |
| `Start sshd(8) by default?` | `no` | Start of `sshd(8)` |
| `Do you want the X Window System to be started by xenodm(1)?` | `no` | Start of X by `xenodm(1)` |
| `Change the default console to com0?` | `no` | Change of the default console |
| `Setup a user? (enter a lower-case loginname, or 'no')` | `vt001user` | User to set up |
| `Full name for user vt001user?` | `VT001 Test User` | User to set up |
| `Password for user vt001user?` | printed as `<provided>` | User to set up |
| `Public ssh key for user vt001user` | `none` | Public SSH keys |
| `Which disk is the root disk? ('?' for details)` | `sd1` | Root disk |
| `Encrypt the root disk with a (p)assphrase or (k)eydisk?` | `no`, or `p` | Encryption of the root disk |
| `New passphrase?` (E) | printed as `<provided>` | Encryption of the root disk |
| `Use (W)hole disk MBR, whole disk (G)PT or (E)dit?` | `gpt`; with E asked for the disk and for the volume | Partition table |
| `URL to autopartitioning template for disklabel?` | `file:///tmp/vt001/template` | Template |
| `Which disk do you wish to initialize? (or 'done')` | `done` | Further disks |
| `Location of sets? (disk http nfs or 'done')` | `disk`, later `done` | Location of the sets |
| `Is the disk partition already mounted?` | `no` | Location of the sets |
| `Which disk contains the install media? (or 'done')` | `sd2` | Location of the sets |
| `Pathname to the sets? (or 'done')` | `8.0/amd64` | Location of the sets |
| `Set name(s)? (or 'abort' or 'done')` | `+site80.tgz`, then `done` | Set names |
| `Checksum test for site80.tgz failed. Continue anyway?` | `yes` | Checksum and verification of the site set |
| `Unverified sets: site80.tgz. Continue without verification?` | `yes` | Checksum and verification of the site set |
| `What timezone are you in? ('?' for list)` | `UTC` | Time zone |

The answer log of the script (`answers.txt`) holds neither the keyboard layout, with `default` or with `de`, nor any password or passphrase. Lines of the response file that no question used (`unused.txt`): the question on the X Window System (**not asked**, as item 4 of section 3.4 expects); the text of the partition question with "(O)penBSD area" (a disk that already carries a partition: the second runs of section 6.10, made on the disk of a failed run, were asked it and took `gpt`); and the question which partition of `sd2` holds the sets, which is not asked when the disk has one. No question was asked that the table does not hold.

### 6.6 Steps and outcomes (rows N-2, O-1)

The prototype names a step when the text of the second column appears in the output. The durations are from the step to the next one, as the job saw them once a second; they are **values of the rig** and no requirement of the product.

| Step | Begins with | Without encryption, s (5 runs) | With encryption, s (10 runs) |
|---|---|---|---|
| questions | `System hostname?` | 2 | 2 |
| volume | `Configuring the crypto chunk` | not in these runs | 1 to 2 |
| partitioning | `Use (W)hole disk` | 0 to 1 | 1 to 2 |
| filesystems | `URL to autopartitioning template` | 1 to 3 | 1 to 2 |
| sets | `Let's install the sets!` | 0 to 1 | 1 to 2 |
| verification | `Verifying ` | 2 to 4 | 2 to 3 |
| extract, `bsd` | `Installing bsd` | 0 to 1 | 1 to 3 |
| extract, `bsd.mp` | `Installing bsd.mp` | 0 to 1 | 1 to 2 |
| extract, `bsd.rd` | `Installing bsd.rd` | 0 to 2 | 1 to 2 |
| extract, `base80.tgz` | as the others | 2 to 4 | 4 to 8 |
| extract, `comp80.tgz` |  | 2 to 3 | 3 to 5 |
| extract, `man80.tgz` |  | 0 to 1 | 1 to 3 |
| extract, `game80.tgz` |  | 0 to 3 | 1 to 2 |
| extract, `xbase80.tgz` |  | 1 to 2 | 1 to 3 |
| extract, `xshare80.tgz` |  | 0 to 1 | 1 |
| extract, `xfont80.tgz` |  | 0 to 2 | 0 to 2 |
| extract, `xserv80.tgz` |  | 0 to 1 | 1 to 3 |
| extract, `site80.tgz` |  | 0 to 1 | 1 to 2 |
| extract, `BUILDINFO` |  | 0 to 2 | 1 to 4 |
| configuration | `Saving configuration files` | 0 to 2 | 1 to 2 |
| devices | `Making all device nodes` | 1 to 2 | 1 to 2 |
| bootloader | `Making all device nodes... done.` | 1 to 2 | 1 to 2 |
| relink | `Relinking to create unique kernel` | 10 to 18 | 18 to 30 |
| sitescript | `Relinking to create unique kernel... done.` | 1 | 1 to 2 |
| end | `CONGRATULATIONS!` | 1 to 30 | 0 to 2 |
| Whole invocation |  | 44 to 78 | 60 to 61 |

Made with [`60-durations.py`](./60-durations.py). Without encryption: the runs `standin-plain` (three) and the second runs `f-extract-plain-2` and `f-extract-plain-b-2`. With encryption: `standin-encrypt` (two), `standin-console-1`, which was encrypted, and the other second runs of section 6.10. A value is good to about two seconds. A value that a pause of the heat guard touched is left out. The step "end" holds the read-back and the release, and in one run without encryption the wait of O-11.

The outcomes of a run as the prototype sees them (row O-1). The last column names stored runs.

| Outcome | Exit status of the prototype | Marker | What it prints, and `report.txt` | Seen in |
|---|---|---|---|---|
| completed | 0 | present | "outcome: completed", "read-back: holds" | the stand-in runs |
| refused before the script was started | 2 | | "backend: refused: ..." | row E-4 |
| failed before the script was started | 1 | | a line "backend: ..." on standard error, no report | `v-sig`, `v-nosig` |
| ended without the marker, nothing written to the target | 3 | absent | "ended without the completion marker", "target written: no", the step | the runs with the unchanged tree; the target is still blank |
| ended without the marker, the target written in part | 3 | absent | the same outcome, "target written: yes, in whole or in part", the step | `v-set-b`, `f-site-fail` |
| stopped on request | 4 | absent | "stopped on request", "exit status of the script: 143", the step, "target written" | the other runs of section 6.10 |
| marker present, the read-back does not hold | 5 | present | "marker present, read-back does not hold" | `e4-other` |

The exit status tells these apart, but not whether the target was written: status 3 holds both, and the line "target written" tells them apart. That line comes from the steps that the prototype saw in the output, and not from the disk. Status 1 also stands for any failure of the prototype itself: in the runs of section 6.10 and 6.9 that were made before the release was corrected, the report said "stopped on request" or "ended without the completion marker" while the status was 1, and in the first attempt of section 6.13 it said "completed".

### 6.7 The installed systems (rows N-4, N-8, E-3, C-4)

Evidence: [`evidence/inspect-plain-installed/`](./evidence/inspect-plain-installed/), [`evidence/inspect-encrypt-installed/`](./evidence/inspect-encrypt-installed/), [`evidence/inspect-plain/`](./evidence/inspect-plain/) (after the first start), and the screens in [`evidence/start-plain/`](./evidence/start-plain/), [`evidence/start-encrypt/`](./evidence/start-encrypt/), [`evidence/start-diag-keep-volume/`](./evidence/start-diag-keep-volume/), [`evidence/start-encrypt-kept/`](./evidence/start-encrypt-kept/).

- **O-14 (row N-4).** `site80.tgz` is extracted after every other set; after it only `BUILDINFO`, which is not a set (`steps.txt`). The installed system holds `/root/vt001-site.txt` with one line, "vt001 install.site ran", and `/install.site` stays in it (`system.txt`). The two answers for the site set matched its two questions and no other.
- **O-15 (row N-8).** The read-back holds: the mounted filesystems are those of the template with their sizes, and with encryption the root filesystem is on a CRYPTO volume whose chunk is `sd1a` (`readback.txt`). The plain system starts without input to the login prompt, and the account of the run signs in. It has `root` and `vt001user` in `wheel`, the time zone `UTC`, `/etc/myname` `vt001.my.domain`, no `/etc/hostname.*`. Its first start runs `/etc/rc.firsttime`: `fw_update`, `syspatch -c`, which fails without a network ("cdn.openbsd.org: no address associated with name"), and the mail of the answer log to `root` (`system.txt`, `5-signed-in.png` of `start-diag-keep-volume`).
- **O-16 (row E-3). The encrypted system, released with a detach, does not start by itself.** The boot loader lists `sr0` without the mark of a bootable volume, asks for no passphrase, and stops at its prompt. With `boot sr0a:/bsd` typed there, it asks for the passphrase, refuses a wrong one, and starts with the right one; nothing starts in 120 s without input (`evidence/start-encrypt/`). The cause is the release: on `bioctl -d` the kernel sets the flags of the volume to "no automatic assembly" alone (read, `sys/dev/softraid.c` 1.440, `sr_ioctl_deleteraid`, lines 3639 to 3641), which clears the "bootable" flag that `installboot(8)` had set. No other way to detach keeps it (read, the same file): an attach changes only the flag "no automatic assembly" (lines 3491 to 3495), and "bootable" is set by the request of `installboot(8)` alone (line 3797). The reference installation, which is not detached, starts by itself (`evidence/start-reference-encrypt/`); so did a run of the diagnosis in which the prototype left the volume assembled, against design item 8 as first issued (`evidence/diag-keep-volume/`, `evidence/start-diag-keep-volume/`): `sr0*`, the passphrase prompt at once, the same three answers. Design item 8 was then changed, and the prototype with it (section 6.13).
- **O-17 (row C-4).** The environment guest and each installed system at its first start attach `lo0`, `vio0`, `enc0`, `pflog0` (`env-interfaces.txt`, the screens). The script wrote no `/etc/hostname.*`, because no interface was configured; `vio0` of the installed systems is not up.

### 6.8 The comparison with the standard installer (rows C-1 to C-3, A-4)

- **C-1.** Two reference installations by the installer of the release, from the same sets and the same template, with the response files of the runs and four answers that could not be the same (`DIFFERENT` in [`70-reference.py`](./70-reference.py)): the root disk is `sd0` there; the template is read from `/tmp/template` of the RAM disk; the sets are on `sd1`; and the question which partition of `sd1` holds them. The script was started with `-af` in the shell of the installer, after the interface used to fetch the two files was taken down. The script ended with status 0 in both. The stored disks were made by a version of the procedure that then waited for the machine to power off, which the installer kernel does not do after `halt -p`; the run ended with that wait, after "syncing disks... done".
- **C-2.** The base conformance comparison of VT-027, unchanged, with no rule and no entry of a deviation list added, of each result and of each reference with the file sets: 35 differences each, **all of class mechanism, none unexplained**, and the same 35 paths and rules in the four ([`evidence/compare/`](./evidence/compare/)). One other line differs: the reference with encryption has 27,896 objects, 1,348 of which no set contains, in 32 directories; the other three have 27,894, 1,346, and 31. The four measurements differ in nine paths, all of them directories of the mail queue of `smtpd(8)` below `/var/spool/smtpd/queue/` and, in that reference only, two below `/var/spool/smtpd/purge/`; their names differ from one installation to the other ([`measured-paths.txt`](./evidence/compare/measured-paths.txt)). The measurement was made after the first start and one sign-in. The installations configure no interface; for the retrieval of the measuring program the address of the rig was given to `vio0` of the running system, which writes no file of the measured disk.
- **C-3.** Each result against its reference, both as installed and never started, file by file: 26,579 objects each, no attribute differs, and one name differs on each side, `/var/log/install.resp.NNNN`, whose number is of the run. Ten files differ in content ([`evidence/files-plain/`](./evidence/files-plain/), [`evidence/files-encrypt/`](./evidence/files-encrypt/)):

  | File | What differs |
  |---|---|
  | `/etc/fstab` | the identifier of the disklabel (DUID) |
  | `/etc/random.seed`, `/var/db/host.random` | random data (not shown) |
  | `/etc/rc.firsttime` | the number in the name of the answer log |
  | `/bsd`, `/usr/share/relink/kernel/GENERIC.MP/bsd`, `gap.link`, `gap.o`, `lorder` | the kernel, relinked in a random order |
  | `/var/db/kernel.SHA256` | the checksum of that kernel |

- **A-4.** The list of `/dev` of each installed system, with type, mode, owner, group, and numbers, is the same as that of its reference, 1,256 lines, without and with encryption (`dev.list` of the four `inspect` directories).

### 6.9 Refusals (rows V-1, V-2)

Evidence: [`evidence/v-set-b/`](./evidence/v-set-b/), [`evidence/left-v-set-b/`](./evidence/left-v-set-b/), [`evidence/v-sig/`](./evidence/v-sig/), [`evidence/v-nosig/`](./evidence/v-nosig/).

- **O-18 (row V-1, one byte of `base80.tgz`).** The script verifies `SHA256.sig` and each set before it extracts any. At `base80.tgz` it prints `Checksum test for base80.tgz failed. Continue anyway? [no] no` and ends with status 1: the marker is absent, the last step is "verification", the target is reported as written. A copy of the target shows disklabel and filesystems **with no regular file on any of them**, and an EFI system partition that is not yet formatted (`left.txt`). Nothing of a set was extracted, `bsd` included, which had verified. The prototype ends with status 3 and releases the disk (`report.txt`, `release.txt`). The run is a repeat: the first one, `evidence/v-set/` and `evidence/left-v-set/`, was made before the release was corrected (O-24); the script ended there in the same way and the prototype with status 1.
- **O-19 (row V-2, `SHA256.sig` changed, and absent).** The prototype's own comparison of `bsd.rd` fails ("signature verification failed", or "can't open SHA256.sig"), and it ends with status 1 before the changed root exists. The target is still blank, no path differs (`invocation.txt`, `host-disks.txt`, `paths.txt`). **What the script itself does with such a list is not observed:** the prototype does not reach it. A list that changes after the prototype has read it is not covered.

### 6.10 A failure in each phase (rows F-1 to F-5)

Procedure: [`35-failures.py`](./35-failures.py). For each case, on one target: the run that fails; a job that lists what the target holds, on a copy of it in another environment guest (`left`); a second run on the target as the failed run left it, in a freshly started environment guest; and a start of the result from that disk alone. Evidence: `evidence/CASE/`, `evidence/left-CASE/`, `evidence/CASE-2/`, and `evidence/start-CASE-2/`, with the names of the cases of the table. Every case selects encryption but `f-extract-plain`.

- **O-20. How each phase was met.** A request to stop is sent at the moment the prototype names the step. `phase-execs.txt` of a run holds the calls of the programs that work on the disk.

  | Case | How the run was made to fail | Step reported | Called by then, of the disk programs |
  |---|---|---|---|
  | `f-partitioning` | request at "partitioning" | partitioning | `bioctl -cC`; the volume holds no partition |
  | `f-volume` | request at "volume" | volume | `bioctl -cC`; it had not made the volume (`release.txt`, `left.txt`) |
  | `f-extract-b` | request at "extract, `base80.tgz`" | the same | one `tar`, into `/mnt` |
  | `f-extract-plain-b` | the same, without encryption | the same | the same |
  | `f-site-stop` | request at "sitescript", `install.site` sleeping | sitescript | `installboot`, 11 `tar`, `/install.site`, `sleep 120` |
  | `f-site-fail` | `install.site` ends with 1 | sitescript | `installboot`, 11 `tar`, `/install.site` |
  | `f-bootloader` | request at "bootloader" | bootloader | `installboot`; it had not made the filesystem of the EFI system partition |

- **O-21 (what the prototype reports).** In every case the completion marker is absent, the step is named, and the target is reported as written. After a request the script ends with status 143 and the prototype reports "stopped on request" with status 4; with the failing `install.site` the script ends with 1 and the prototype reports "ended without the completion marker" with status 3 (`report.txt`, `invocation.txt`). No process of the script is left (`processes-before.txt`, `processes-after.txt`: the differences are processes of the job and of the guest).
- **O-22 (what is left on the target).** From `left.txt`, with the volume, where there is one, attached there with the test passphrase. The job was corrected during the task: it first called `bioctl -c C` without looking for a volume, and made one on the copy of `f-volume`. That listing was repeated; the other listings of encrypted cases are of volumes that the run had made (their `release.txt` shows the detach). In the listings of `f-site-stop`, `f-site-fail`, and `f-bootloader` the job could not unmount the root filesystem after it had counted it ("Device busy") and ended with status 1:

  | Case | Left on the target |
  |---|---|
  | `f-partitioning` | a GUID partition table, `a` of type RAID, an EFI system partition that is not formatted; a volume with no partition |
  | `f-volume` | a GUID partition table, `a` of type RAID that holds no metadata of `softraid(4)`, so no volume had been made; an EFI system partition that is not formatted |
  | `f-extract-b` | the whole layout with its filesystems; in the root filesystem `bsd`, `bsd.mp`, `bsd.rd`, one regular file below `/usr`; the EFI system partition is not formatted |
  | `f-extract-plain-b` | the same, on the disk itself |
  | `f-site-stop`, `f-site-fail` | the sets, the account, the boot files in the EFI system partition; `/install.site` |
  | `f-bootloader` | the sets and the account; the EFI system partition is not formatted |

  None of these is a usable system by the state of the design: the run did not complete (KOS-ARC-05, section 3.3, F2). Whether a disk as `f-site-stop` or `f-site-fail` left it starts was not tried.
- **O-23 (the release).** In each case the prototype alone leaves nothing of the target mounted, in use as swap, or assembled, and removes the files with answers (`release.txt`, `disks-after.txt`). The source of the sets and the further disk are unchanged in every run (`host-disks.txt`). Of the paths of the environment guest, `/var/log/messages` differs after the runs with encryption; after `f-extract-plain` the logs of `cron` and of the mail differ too (`paths.txt`).
- **O-24. A defect of the prototype, found by these cases and corrected.** The cases of the extraction were first run with a release that unmounted only the filesystems of the target. The script then has the source of the sets mounted on `/mnt2` of the changed root. The memory filesystem of the tree stayed busy, the prototype ended with status 1, and its report said "stopped on request" and "disk released: yes" (`evidence/f-extract/`, `evidence/f-extract-plain/`; row V-1 met the same, section 6.9). The release now also unmounts what the script has mounted beside the target (`release.txt` of the two `-b` cases: "mounted by the script: /mnt2 of the changed root: umount"), and the cases ran again. The first runs are kept.
- **O-25 (the second run and the start).** On each of the targets above a second run completes with status 0, the read-back holds, and the disk is released. It takes the partition table question in its "(O)penBSD area" form with `gpt` (section 6.5). Each result starts from its own disk to the sign-in of the account (`5-signed-in.png`); the encrypted ones with `boot sr0a:/bsd` typed (O-16). No action on the target was taken between the failed run and the second one. The second runs were released as design item 8 was first issued, with a detach (section 7, item 17); this is why `boot sr0a:/bsd` was typed.

### 6.11 An assembled volume, and a volume of an earlier installation (rows E-4, E-5)

A volume is made or attached by the job before the run; the prototype neither attaches nor detaches a volume that it did not make.

- **O-26 (row E-4, the prototype).** With the volume of an earlier installation on `sd1a` attached and encryption selected, the prototype refuses with status 2, "a softraid volume is assembled: the script would not ask for the encryption". It ends before it takes the file tree; no path of the environment guest differs ([`evidence/e4-refuse/`](./evidence/e4-refuse/)).
- **O-27 (row E-4, the script started all the same, the volume on the target).** The script does not ask about encryption (`unused.txt`). It takes `sd1` for the root disk, **writes a new GUID partition table on `sd1` while the volume on it is assembled** ("Setting OpenBSD GPT partition to whole sd1...done."), and then fails: "disklabel: DIOCWDINFO: Device busy", "Autopartitioning failed.", status 1, no marker. The new table has the partitions where the old one had them, and the volume, attached again, holds the files of the earlier installation (`evidence/left-e4-anyway/`). Evidence: [`evidence/e4-anyway/`](./evidence/e4-anyway/).
- **O-28 (row E-4, the script started all the same, the volume on another disk).** `sd3` of this run is a copy of an installed encrypted target, and the volume on `sd3a` is attached; `sd1` is blank. The response file selects encryption. **The script does not ask about encryption, installs `sd1` without it, creates its completion marker, and ends with status 0**, with "CONGRATULATIONS!". Its only trace of the selection is the unused lines of the response file. The read-back does not hold, "sd1 is no softraid volume", and the prototype ends with status 5 ([`evidence/e4-other/`](./evidence/e4-other/): `script.out`, `readback.txt`, `unused.txt`). No call of the script writes to `sd3` or to the volume on it (`phase-execs.txt`), and of `sd3` nothing was written but the metadata of the volume, which the attach by the job writes (`further-written.txt`).
- **O-29 (row E-5, a volume with a passphrase).** `sd1` of this run is a copy of the target of the reference installation with encryption, made by the standard installer and never detached. When the environment guest has started with it, **no volume is assembled** (`state-before.txt`). The installation with encryption selected completes, the read-back holds, and the disk is released ([`evidence/e5-passphrase/`](./evidence/e5-passphrase/)). The script sees a disk with a partition table and takes the question in its "(O)penBSD area" form with `gpt`.
- **O-30 (row E-5, a volume with a key disk).** The volume of this case was made by a job on a blank target and on the further disk, with `bioctl -c C -k sd3a -l sd1a`, and not by an installation ([`volume.txt`](./evidence/e5-make/volume.txt)). When the environment guest has started with both disks, **the volume is assembled** (`sd5`, CRYPTO, the key disk on `sd3a`), with no action of the job (`disks-before.txt`). The installation with encryption selected does not begin: the prototype refuses with status 2, before it takes the file tree, and no path of the environment guest differs ([`evidence/e5-keydisk/`](./evidence/e5-keydisk/)). The further disk is unchanged. On the target one sector differs, in the metadata of the volume, which the guest had assembled ([`target-written.txt`](./evidence/e5-keydisk/target-written.txt)). What the script does with such a state was not run with a key disk; with an assembled volume on the target, O-27.

### 6.12 The marker values (rows S-1, S-2)

- **O-31 (row S-1).** In the runs without and with encryption ([`markers.txt`](./evidence/standin-encrypt/markers.txt) of each):

  | Searched | Account password | Disk passphrase | Hash of the account password |
  |---|---|---|---|
  | Target disk as a whole (encrypted: as the disk is) | 0 | 0 | without encryption 4 occurrences; with it 0 |
  | Source of the sets, further disk | 0 | 0 | 0 |
  | Argument vectors and environments of every process (`trace.txt`) | none | none | none |
  | Answer log, captured output | not found | not found | not found |
  | Files of the changed root, at each step | not found | with encryption in `/tmp/vt001/response` from "questions" to "relink", and in `/tmp/ai/ai.conf` and `ai.conf.tmp` at "questions" | in `/tmp/vt001/response` from "questions" to "relink" |
  | The installed system, file by file | | | `/etc/master.passwd`, `/etc/spwd.db` (25,292 files searched, `hash-files.txt`) |

  The search of the tree does not see the filesystems mounted below it, nor a file that exists only between two steps. A record of `ktrace(1)` can be missed by a process that leaves the trace; none is known. A value that is not found was not found by these means. After the release the files with answers are overwritten and removed (`release.txt`); the memory of the guest is not searched.
- **O-32 (row S-2).** For the two passwords and for the passphrase the script prints `<provided>`; its answer log holds no password or passphrase line (`script.out`, `answers.txt`).

### 6.13 The volume left assembled for the restart (rows E-2, E-3)

One run with encryption, as a daemon, with the stand-in, after design item 8 was changed (section 7, item 17), and a start of its result from that disk alone, without `sr0`. Evidence: [`evidence/standin-encrypt-kept/`](./evidence/standin-encrypt-kept/), [`evidence/start-encrypt-kept/`](./evidence/start-encrypt-kept/), and of a first attempt [`evidence/standin-encrypt-kept-busy/`](./evidence/standin-encrypt-kept-busy/).

- **O-33 (rows E-2, E-3).** The script ends with status 0, the read-back holds, and the prototype ends with status 0. The release overwrites and removes the files with answers, removes the swap partition from use, unmounts the six filesystems, and leaves the volume assembled (`release.txt`); afterwards no filesystem of the volume is mounted, its swap partition is not in use, and the volume is online (`disks-after.txt`). The report says "disk released: yes" and "volume left assembled for the restart: sd5" (`report.txt`). The environment guest is then shut down. The installed system starts from its own disk: the boot loader lists `sr0*` and asks for the passphrase at once, nothing starts in 120 s without input, a wrong passphrase is refused, the right one starts the system, and the account signs in (`start-encrypt-kept/`). Nothing but the passphrase was typed at the boot loader.
- **O-34. While the volume is assembled, the memory filesystem of the tree can stay busy.** In the first attempt both tries to unmount it failed, and the prototype ended with status 1, although its report said "outcome: completed" and "disk released: yes" (`standin-encrypt-kept-busy/invocation.txt`). At the first try the job's search held a file (O-11); the output names no holder for the second. The run of the diagnosis had failed to unmount it too (`diag-keep-volume/invocation.txt`); that the cause was the same is an inference. The cause, read in `sys/kern/vfs_subr.c` 1.335 and not shown by a trial of its own: the kernel holds the chunk of an assembled volume open through a vnode that belongs to no filesystem; when a device node of the same device is looked up afterwards, `checkalias()` (from line 562) moves that vnode into the filesystem of the node, and the unmount counts it as busy unless it is forced (`vflush_vnode()`, from line 940). The prototype lists the whole changed root after the script, which looks up every node in it. The prototype was changed: after the two tries it forces the unmount (`umount -f`), only when it has left a volume assembled, and only when `fstat(1)` shows no process with a file of the tree. By the same source a forced unmount takes the vnode out of the filesystem and leaves the device open. In the run of O-33 both tries failed, the forced unmount succeeded, and the volume stayed online (`standin-encrypt-kept/invocation.txt`, `disks-after.txt`). The job of the runs gave the first attempt status 0: it judges by the line "outcome" of the report, and not by the status of the prototype.

## 7. Differences from the Handoff

From the Handoff and from section 2 of its review:

1. **One name of the tree is replaced.** `sbin/mknod` is a stand-in, by the project owner's decision of 2026-12-30. The Handoff's design item 3 says that the prototype changes no file of the tree, ADR-0012, alternative C1, names "the unmodified installer file tree", and section 8, item 1, of that document asks that the files that are added are listed. Every result observed with it says so.
2. The rows of the runs with the unchanged tree stopped the task under section 12, item 1, before the decision. Their evidence stays under their own names.
3. The root password of the response files is a hash of the rig's test password, and not the 13 asterisks of KOS-ARC-05, section 3.4, item 3 (section 3.4).
4. The request to stop is sent by the prototype to itself, with SIGTERM, when it has named the step that the job gives it in `VT001_STOP_AT`. It then goes the way of any request. A further variable exists for row E-4 only: `VT001_ANYWAY`. The diagnosis of O-16 used another, which left a volume assembled against design item 8 as first issued; it is removed, and the prototype now does that after every completed installation.
5. So that the request arrives in the site script, the test site set of that case sleeps 120 s before it ends with 0.
6. **The release of the prototype was corrected during the task** (section 6.9 and 6.10). The runs before the correction are kept; the cases that it concerns were run again.
7. The second runs of section 6.10 were each made in a freshly started environment guest, on the target disk as the failed run left it.
8. For the measurement of row C-2 the address of the rig was given to `vio0` of the measured system (row C-2, section 6.8). The reference disks were made before the procedure was changed to wait for `halt` and not for a power-off.
9. The job of the runs searches the changed root at each step. It can hold the memory filesystem at the moment of the release (O-11).
10. The environment guest was installed twice. The first installation was complete, and the run of the rig failed at its last line, which the guest received with a letter doubled.
11. The first runs of the script with the unchanged tree had a placeholder where the password hash belongs. They were repeated; the evidence is of the repeats. For those runs the packets of the network were not captured.
12. The agent of this task ([`agent.sh`](./agent.sh)) finds the transfer disk of the rig by its content, because the guest has several disks.
13. For row N-5 one run takes a response file that names a keyboard layout ([`response/plain-de.conf`](./response/plain-de.conf)). The job records the addresses of `lo0` and the keyboard encoding before and after the script (`outside.txt`, in the runs from row E-4 on) and restores the encoding.
14. For rows E-4 and E-5 the job attaches a volume before the run, on the target or on the further disk, or a job makes a volume with a key disk. The volume of the key-disk case is empty.
15. The first attempt at the key-disk case counts for nothing: the job that was to make the volume failed, because the further disk still had its old disklabel, and the run that followed had a disk without a volume. Its disks are kept in the work area under other names.
16. A run on a copy of a disk made later in the task compares the target with that disk, and `host-disks.txt` says so. The earlier ones, the second runs of section 6.10 among them, compare it with a blank disk: their line "target: written" says nothing about the run.
17. **Design item 8 was changed during the task** (section 3 of the review of H-006-01). After a completed installation, that is, when the marker exists and the read-back holds, the release leaves the volume assembled for the restart; after every other outcome it detaches it. Every run with encryption that was made before, the second runs of section 6.10 among them, was released as the item was first issued: a completed installation ended with a detach, and `boot sr0a:/bsd` was typed at the start of its result (O-16). Those runs were not made again; the changed item is shown by the run of section 6.13.

Where the prototype does what KOS-ARC-05, section 3.4, does not say (findings):

1. It replaces `sbin/mknod` and serves the calls outside the changed root, over files in `/tmp/vt001/mknod` of the tree: a second way across the boundary of the changed root, which the root processes of the script can write to. The prototype checks the working directory and every argument (section 6.1).
2. It places the response file and the template in a directory of its own, `/tmp/vt001`, of the tree.
3. It sets `HOME=/` and `TERM=vt220` beside the variables of the profile.
4. It removes a third file with answers, `/tmp/ai/ai.conf.tmp` (O-7), and the copy of the template `/tmp/i/disklabel.auto`.
5. It keeps a copy of the template outside the tree for the read-back; the template holds no secret.
6. It starts the script as a process group of its own, to end it with its child processes.
7. It refuses a changed or absent signed list itself, when it verifies `bsd.rd`, before the script is started (O-19).
8. It unmounts what the script had left mounted beside the target, which was the source of the sets (section 6.10).
9. After a completed installation it leaves the volume assembled, where S9 of KOS-ARC-05, section 3.3, detaches it (O-16, O-33), and it then unmounts the memory filesystem by force (O-34).

## 8. Limits

- One release, one architecture, one virtual machine as the environment; a root filesystem that is written to (section 3.1).
- Each case was run once or a few times. A duration is of the rig and of so many runs as the table names.
- The rows F-1 to F-5 are a fixed list of phases. **A point outside the list is not covered, and a loss of power is not among them** (VT-006).
- The changed set was one file and one byte of it; a changed list was tried in one place.
- Not tried: anything that section 9 of the Handoff excludes beyond the one name; hardware of any kind. One keyboard layout other than the default was tried, in one run.
- That the node calls fail because of the changed root is shown by O-4 for `MAKEDEV`; that no other way exists inside the changed root rests on the source of the kernel.

Two other ways to run the unchanged script, **read and not tried**:

- **In an environment whose own root is the file tree**, without a changed root. `umount(8)` with `-a` unmounts all filesystems except the root, and `-f` forces it (`umount.8`, revision 1.17), and the script runs `umount -af` before anything else (`install.sub`, line 3598). That takes every filesystem except the root, among them the memory filesystems in which an environment on a medium that is not written to keeps what changes, and the one that the script works in. The way could exist only where the root filesystem is a disk that is written to. `vt001-env` has such a root, so a trial there would not show it.
- **The stock `bsd.rd` under `vmd(8)`** with the target disk given to it. `vmd(8)` accepts only a regular file as a disk (`vmd.c`, revision 1.185, lines 1560 to 1563; `config.c`, revision 1.84, line 348, asks it for every disk). A virtual machine of `vmd(8)` cannot be given the target disk.

## 9. Proposed consequences

Each section was read in its present state.

| Section | Present text, in short | What was observed | Proposed consequence |
|---|---|---|---|
| ADR-0012, section 6, rule 3; section 8, item 1; KOS-ARC-05, section 3.4, introduction and item 1 | No file of the tree is changed; the script and its programs are unchanged | The unchanged script cannot make device nodes in a changed root (section 6.2) | Either the back end replaces `sbin/mknod` and makes the nodes outside, and both documents say so and state the check of the requests, or another way to run the script is found (section 8, two ways read and not tried), or the outcome of rule 12 is taken. Rule 12 names a change of the installation script and not of a program of the tree: the decision is the owner's |
| ADR-0012, section 1, fact 7 | The script creates device nodes in `/dev` | It cannot, under a changed root: `mknod(2)` returns `EINVAL` | Add the fact |
| KOS-ARC-05, section 3.3, S9 | The back end releases the disk after a completed installation, and detaches the volume | The detach clears the flag by which the boot loader starts from the volume: the installed system does not start by itself (O-16) | S9 keeps the volume assembled after a completed installation and releases the filesystems and the swap partition only; the restart ends the volume. F2 keeps the detach. There is no way to detach and keep the flag (O-16). S9 then discards the memory filesystem by force: while the volume is assembled, a device node of its chunk can keep the filesystem busy (O-34) |
| KOS-ARC-05, section 3.3, S9 and F2 | The release removes the swap partition from use, unmounts the filesystems of the target, detaches the volume, discards the memory filesystem | After a run that ends in the sets, the script has the filesystem with the sets mounted inside the changed root, and the memory filesystem cannot be discarded with it (sections 6.9, 6.10) | Add: and unmounts what else the script has mounted there |
| KOS-ARC-05, section 3.4, item 8; ADR-0012, section 6, rule 8 | The response file and the template, both copies | The script leaves a further copy of answers, `ai.conf.tmp`, and a copy of the template | Name the files: the response file, `ai.conf`, `ai.conf.tmp`, the template, `disklabel.auto` |
| KOS-ARC-05, section 3.4, item 9 | Lists the assumptions; none changes a filesystem outside the changed root or another disk | No filesystem and no other disk is written. The host name of the running system changes and stays, and so does the keyboard encoding of its console when the plan names a layout; the script lists every disk and proposes the first | Add that the two changes stay, that the script lists every disk, and that the response file names the disk. Say whether the back end restores the two values |
| KOS-ARC-05, section 6.1, and the text below the table; KOS-ARC-02, UI-09 | `installboot(8)`, as the script calls it, records a boot entry | At a securelevel above 0 it writes none, without a message (section 6.4) | Say under which securelevel the environment runs. If it is 1, the installation leaves no boot entry, and a computer finds the disk only by the removable-media path, `efi/BOOT/BOOTX64.EFI`, which the script writes (`left.txt` of `f-site-fail`); this was not examined on real firmware, and whether another level can be used was not examined |
| KOS-ARC-05, section 5.5, first paragraph; ADR-0013, section 6, rule 11 | The script skips the encryption step without an error when a volume is assembled; therefore the precondition of S7 and the read-back of S9 | It does, and more: with the volume on the target it writes a new partition table under the assembled volume and fails (O-27); with the volume on another disk it installs without encryption, with status 0 and the marker (O-28) | Keep both checks and record the two effects. The precondition is what protects the target's partition table; the read-back comes after the data are written |
| KOS-ARC-05, section 5.5, last sentence | Whether a volume of an earlier installation is assembled at the start is established by VT-001 | With a passphrase it is not, and the installation on that disk completes (O-29). With a key disk that is attached it is, and the prototype refuses (O-30) | Replace the sentence with the two observations |
| KOS-ARC-05, section 10.2 and section 11, item 17 | A computer with an assembled volume is installed through the standard installer path | That path runs the same script: by its source the installer asks nothing about encryption there either (observed only unattended, O-28) | The procedure of section 10.2 says that the volume is detached, or the key disk removed, before the installation, and that the absence of the question on encryption means that the disk will not be encrypted |
| KOS-ARC-02, UI-02 | Effects on the running system | Also: the ends of processes (`doas ... kill`), which did nothing because the tree has no `kill`; the names under which the mounts are recorded; the swap under the node of the tree | Add them |

## 10. Decisions

The choices that the prototype makes where the documents leave a matter open are stated in its head ([`prototype/backend.sh`](./prototype/backend.sh)) and in section 7. None of them is a decision of the product.

The architecture role reviewed the proposed consequences of section 9 on 2027-01-01, and version 0.21.0 of the project enters the result in the documents. No decision on the design of the product is among them (RFC 006, section 3): what stays open is listed as the matters 15 and 16 of KOS-PMG-02, section 7, for gate G2.

In the table, "Taken" means that the document now says what the proposal asks. "Recorded" means that the document states the finding and that the question stays open. "No change" is followed by its reason. The rows are those of section 9, in their order.

| Row of section 9 | Result |
|---|---|
| 1, the file tree is not unchanged | Recorded: the header of ADR-0012; KOS-ARC-05, section 1 and section 3.4, item 10; KOS-SEC-03, section 7; KOS-SEC-04, section 6.2, assumption A6. Open: matter 15, which holds the three ways of the proposal. The text of ADR-0012 stays as it was proposed until that matter is decided |
| 2, fact 7 of ADR-0012 | Recorded in the same places. Matter 15 names the fact among the text of ADR-0012 that is decided with it |
| 3, the volume after a completed installation | Taken: KOS-ARC-05, section 3.3, states S9 and S10; KOS-SEC-04, section 6.2. The forced unmount of the memory filesystem is recorded in KOS-ARC-05, section 3.4, item 8, and is open with matter 15 |
| 4, what else the script has mounted | Taken: KOS-ARC-05, section 3.3, state F2; KOS-SEC-04, section 6.2 |
| 5, the files with answers | Taken: KOS-ARC-05, section 3.4, item 8. Rule 8 of ADR-0012 stays as it was proposed, and matter 15 names it |
| 6, the assumptions of the script | Taken: KOS-ARC-05, section 3.4, item 9. Whether the back end restores the host name and the keyboard encoding of the environment is not decided: matter 15 |
| 7, the boot entry | Recorded: KOS-ARC-05, sections 6.1, 7.4, and 11; KOS-ARC-02, entry UI-09. Open: matter 16 |
| 8, both checks against an omitted encryption | Taken: KOS-ARC-05, section 5.5; the header of ADR-0013 |
| 9, a volume of an earlier installation | Taken: KOS-ARC-05, section 5.5 |
| 10, the standard installer path beside an assembled volume | Taken, except for the detach: KOS-ARC-05, sections 10.2 and 11. The procedure does not tell the user to detach a volume, because a detach clears the mark by which a system on that volume starts (O-16) |
| 11, the effects on the running system | Taken for the attempt to end processes, and the entry now names the device nodes as well: KOS-ARC-02, entry UI-02. No change for the names of the mounts and for the swap: they are effects of the kernel that concern the release of the disk, and section 6.4 of this record states them |
