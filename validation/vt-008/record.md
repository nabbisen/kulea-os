# VT-008 Release upgrade rehearsal

| Item | Value |
|---|---|
| Task | VT-008 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3.2) |
| RFC and Handoff | [RFC 005](../../rfcs/accepted/005-updates-upgrade-repository-offline-packages.md); [H-005-05](../../rfcs/handoffs/005-updates-upgrade-repository-offline-packages/H-005-05-release-upgrade-rehearsal.md) |
| Date | 2026-12-29 to 2026-12-30. The clock of the guests reads UTC. |
| Releases | OpenBSD 7.9 with its base patches, upgraded to OpenBSD 8.0, amd64 |
| Carried out by | The developer role |
| State | Complete. Every row has a result. Reviewed and accepted on 2026-12-30; the decisions are in section 11 |
| Result | Partly confirmed |

## 1. Question

Can a kulea OS system of the release before the baseline release, with the deviations of the project and packages of the project, be upgraded with the unmodified `sysupgrade(8)` and completed without input by a script of the project (steps U1 to U9 of [KOS-ARC-06](../../docs/src/architecture/packages-updates.md), section 5.3)? What does the upgrade change, what does the completion have to do, and how much room, data, and time does it need?

## 2. Result

| Row | Case | Result | In one line |
|---|---|---|---|
| K-1 | keys of 7.9 in the verified 8.0 system | Shown | `/etc/signify` of the installed 8.0 guest holds `openbsd-79-{base,pkg,syspatch,fw}.pub`, equal to the files of the verified `base80.tgz` |
| K-2 | inputs of 7.9, verified before use | Shown | 346 files, 2,524,545,946 bytes, every one verified in an 8.0 guest with the keys of row K-1 |
| K-3 | keys of the installed 7.9 | Shown | `/etc/signify` holds `openbsd-80-{base,pkg,syspatch,fw}.pub` before and after the base patches |
| P-1 | the system of 7.9 before the deviations | Shown | 77 of 77 base patches and the profile's packages; 249 packages. **The installed records name no signer** |
| P-2 | the deviations on 7.9, mode `install` then `check` | Shown, with test content | Every entry that the script handles was made, and `check` reports each |
| P-3 | reference `/etc/pf.conf` of the two releases | Shown | The `etc` sets of 7.9 and 8.0 hold the same file |
| U-1 | prerequisites of the upgrade | Shown | `/usr` at 41 % in the reading of this job (47 % in another, after another time since the start; the limit is 90 %); 8.4 GiB free in `/home`, 2.0 GiB in `/usr/local` |
| U-2 | `sysupgrade -n -R 8.0` as a daemon runs it | Shown | Status 0; 14 requests, 832,028,762 bytes; prepares the next start. Besides it, a log and `/bsd` changed. A computer that wants firmware was not exercised |
| U-3 | the list of 8.0 cannot be retrieved | Shown | Status 1 with `-R` and without it; without `-R` it takes the 7.9 list and refuses it as older |
| U-4 | the start of the completion script appended | Shown | Appended after the one line of `sysupgrade`; with `-k` the file does not exist |
| U-5 | the restart into the upgrade environment | Shown | It ran `/bsd.upgrade` without input, installed the sets, and restarted by itself; nothing was asked |
| U-6 | the order at the first start of 8.0 | Shown | `sysmerge -b`, the network daemons, `rc.firsttime`, the package services, `rc.local`, `xenodm`; `fw_update` and the check for patches took two seconds at most; the mails of all four outputs went to the first account |
| U-7 | the new base system with the completion held back | Shown, a finding | The session of the desktop starts and the test daemon runs on 7.9 packages; a dry update of the packages fails, the real one does not (U-8) |
| U-8 | step U6, the official packages | Shown, findings | With every file of the path present: status 0; 245 replaced, 1 added, 5 kept, none without a version in 8.0. 13 packages stay that a new installation does not have. **With one file missing, 108 packages that a run replaces were left** |
| U-9 | step U7, the kulea packages | Shown, a finding | 80.0.0 and 0.2.0 installed, signed by the key of the series 80. The running test daemon **stays the old program** until it is restarted |
| U-10 | steps U8 and U9 | Shown, findings | Complete; the next run was scheduled before the first change and removed at the end. 5 packages carry no signer and pass only by a rule of the prototype |
| U-11 | the whole sequence from the state "Armed" | Shown | Completed with no key pressed and no action by hand; the sign-in screen 161 s after the start |
| U-12 | the base conformance test on the result | **Shown not to hold** | The test does not pass: 39 differences, 11 of them without a rule; 68,607 objects without a result. 88 files and directories of 7.9 stay |
| U-13 | keys, base patches, the session | Shown | The keys of 72 to 81 of OpenBSD and the test keys of 80 and 81; the test key of 79 is removed. `syspatch -c` names 35 patches. The session starts |
| M-1 | the report of `sysmerge -b` with DEV-09 | Shown | On the console and in the mail of the first account; `/etc/pf.conf` is not named, also not when its reference is changed (that part is a made case) |
| M-2 | the same without `/etc/sysmerge.ignore` | Shown | The reference is the same in 7.9 and 8.0, so nothing is reported; with a changed reference (made) the file is pending on every run, also after step U8 has replaced it |
| M-3 | DEV-01 to DEV-09 through the upgrade | Shown, a finding | Every entry behaves as KOS-ARC-02, section 6.3, states, except that the old keys of OpenBSD stay (what DEV-09 does is seen in the made case only) |
| M-4 | a file that an administrator changed and 8.0 changes too | Shown | `sshd_config` is left, reported by every run, and recorded by path only |
| M-5 | a custom ruleset with a changed default | Shown | Kept, and recorded by the apply script and the completion script |
| E-1 | the encrypted guest | Shown | Installed without input; one CRYPTO volume holds every filesystem and the swap space |
| E-2 | the sequence of U-11 on the encrypted guest | Shown | Completes. The boot loader asks the passphrase at the first start and again at the restart; the upgrade environment asks nothing |
| E-3 | the rows U-12 and U-13 on the result | U-12 **Shown not to hold**; U-13 Shown | The same differences as without encryption and 3 more objects without a rule; keys, patches, and session as in U-13 |
| S-1 | the space that the upgrade needs | Shown, without the upgrade environment | Section 2.11; what `/` and `/usr` hold while the upgrade environment writes is not measured |
| S-2 | `/home` too small for the sets | Shown | Status 1 with the file that could not be written; a part of the sets stays; after space is freed a second run succeeds |
| S-3 | `/usr` above 90 % | Shown | Refused before any request; nothing is made |
| S-4 | no room in `/usr/local` for step U6 | Shown, a finding | The script records `pending official-packages`, not the lack of room; after space is freed a second run completes |
| I-1 | no network at the first start | Shown | The script records `pending network` after 60 s and the start goes on; the next start with network completes |
| I-2 | power removed while a set is retrieved | Shown | Nothing is armed; a second run succeeds and retrieves every file again |
| I-3, step U6 | power removed during the official packages | **Shown not to hold** | Did not reach `complete` in the two starts observed: `pkg_add` fails on damaged package records |
| I-3, step U7 | power removed during the kulea packages | Shown | Continued to `complete` without input; one run, at the most favourable point |
| I-4 | step U4 did not take place | Shown | 7.9 starts; the script records `not-upgraded` and changes nothing; the retrieved sets are gone |
| T-1 | the working time of the rehearsal | Shown | About 16 hours from the start to the record; an estimate of 6 to 8 hours for a second rehearsal with these files |

### 2.1 Inputs of OpenBSD 7.9 (rows K-1, K-2)

**Keys of 7.9 (K-1, [`k1`](./evidence/k1/)).** The installed and verified 8.0 holds `openbsd-79-base.pub`, `-pkg`, `-syspatch`, and `-fw` in `/etc/signify`, each equal to the file of the verified `base80.tgz`. No key of 7.9 was taken from elsewhere.

**The inputs (K-2).** The list and its size were written before the retrieval: [`inputs-list.txt`](./evidence/inputs-list.txt), 334 files, 2,450,223,026 bytes. Twelve packages were added after the retrieval had begun, 74,322,920 bytes, listed in [`inputs-list-added.txt`](./evidence/inputs-list-added.txt). [`inputs.txt`](./evidence/inputs.txt) names every file with its size, its SHA-256, and the result. The command of the verification and its output are in [`k2`](./evidence/k2/) and, for the files added later, in [`k2-added`](./evidence/k2-added/), [`k2-python`](./evidence/k2-python/), [`k2-deno`](./evidence/k2-deno/), and [`k2-libudev`](./evidence/k2-libudev/).

**The packages of 7.9 ask for more than the packages of 8.0.** `mpv` of 7.9 needs `yt-dlp`, which needs further packages down to `deno`; the system of VT-015 on 8.0 holds none of them. The twelve added packages are this chain. What becomes of them in the upgrade is the subject of row U-8.

### 2.2 The system before the upgrade (rows K-3, P-1, P-3)

**The guest `vt008-p`** was installed from `install79.img`, verified against its signed list, without any input ([`install-p/first-start.txt`](./evidence/install-p/first-start.txt): release, filesystems, and disklabel of the automatic layout on a disk of 40 GiB; that file also holds a mistyped command of the procedure (`echoo`) with its error, a mistyped title, and an empty section). One change serves the rig: the agent of the task and the line of `/etc/rc.local` that starts it. The guest has no default route and is given none ([`p1/routes.txt`](./evidence/p1/routes.txt)).

**Keys (K-3).** The installed 7.9 already holds the four public keys of OpenBSD 8.0 ([`p1/signify-installed.txt`](./evidence/p1/signify-installed.txt)), so the upgrade of the base system needs no key from elsewhere.

**Base patches and packages (P-1).** `syspatch` installed the 77 patches of 7.9 in one run and relinked the kernel ([`p1/syspatch-1.out`](./evidence/p1/syspatch-1.out)). The check before it, `syspatch -c`, asked for the signed list and for every one of the 77 patch archives, 97,913,910 bytes received in 78 requests ([`p1/syspatch-check-1.net`](./evidence/p1/syspatch-check-1.net)). `pkg_add` installed `xfce mousepad py3-atspi firefox-esr mpv vlc parole xfce4-power-manager xfce4-xkb` under the names that 8.0 uses; no name of the profile had to be replaced. The files of the profile of VT-015 were unpacked below `/`; its service settings are left to the apply script.

Against the list of packages of VT-015 on 8.0: **13 packages exist only on 7.9** (the `yt-dlp` chain of section 2.1 and `libnettle`), one only on 8.0 (`nettle`), 114 have another version (the two `lua` packages counted one each), and 122 have the same name. The versions that differ are listed at the end of [`inputs-list.txt`](./evidence/inputs-list.txt), which gives 115 lines: it also pairs `nettle` of 8.0 with `libnettle` of 7.9.

Space used after P-1, in KiB ([`p1/df-profile.txt`](./evidence/p1/df-profile.txt)):

| Filesystem | Used | Available |
|---|---|---|
| `/` | 134,836 | 824,116 |
| `/usr` | 1,578,120 | 2,289,884 |
| `/usr/X11R6` | 277,708 | 681,244 |
| `/usr/src` | 2 | 2,419,548 |
| `/usr/obj` | 2 | 8,700,036 |
| `/tmp` | 86 | 2,079,562 |
| `/usr/local` | 2,549,564 | 2,100,054 |
| `/var` | 114,116 | 3,152,712 |
| `/home` | 18 | 8,879,988 |

**Reference ruleset (P-3, [`p3`](./evidence/p3/reference-pf.txt)).** The `/etc/pf.conf` of `/var/sysmerge/etc.tgz` is the same file in 7.9 and in 8.0. A changed `/etc/pf.conf` of the project therefore does not by itself become a pending change in this upgrade; row M-2 produces that case (a made case).

### 2.3 The deviations on 7.9 (row P-2)

The test packages `kulea-test-config-79.0.0` and `kulea-test-daemon-0.1.0` installed on 7.9 from the repository of the series 79, after the job had placed the public test key of that series in `/etc/signify`, where the installer of the product would place it ([`keys`](./evidence/keys/), [`sign79`](./evidence/sign79/), [`build80`](./evidence/build80/); the lines with checksums are left out). The daemon was built on 7.9, as root, on a copy of the guest before its base patches and its packages ([`build79`](./evidence/build79/)), and signed on the build guest; the configuration package was built on the guest of 8.0. Then the apply script of the package ran in the mode `install` and in the mode `check` ([`p2`](./evidence/p2/)); both ended with status 0, and the result below is what the files held before and after. The mode `check` printed one line for each entry, and each says that the entry is in place: the file present, the service enabled or disabled, the key in `/etc/signify`, the hook that of the package, the password of `root` disabled ([`p2/apply-check.out`](./evidence/p2/apply-check.out)).

| Entry | What mode `install` did | Test content in place of the product's |
|---|---|---|
| DEV-01 `/etc/pf.conf` | Replaced, because the file was the ruleset of the release; mode 0600. Not loaded, by the script: it checks the file with `pfctl -nf` and has no command that loads it | A test ruleset: the rules of the default ruleset of the release, with its first line, under a comment of this task |
| DEV-02 services | `sshd` set off (the installer had already set `sshd_flags=NO`); `apmd`, `messagebus`, `xenodm`, and the test daemon enabled; the flags of `xenodm` set | The test daemon stands for the Privileged Helper; `hotplugd` is not enabled; `apmd` gets no flags |
| DEV-03 `/etc/login.conf.d/kulea` | Installed | The limits of KOS-SEC-03, section 2.2 |
| DEV-04 `/etc/doas.conf` | Installed, mode 0640 | |
| DEV-05 keys | Not by the script: the sample files of the package. The key of 79 was there before, that of 80 came with the package | Test keys |
| DEV-06, DEV-07 hooks | Not by the script: the sample files of the package | Scripts that only write a line |
| DEV-08 root password | Disabled with `usermod -p`, **on the condition** that an account of the group `wheel` other than `root` has a password field that does not begin with `*`; here `tester` | |
| DEV-09 `/etc/sysmerge.ignore` | Created with the line `/etc/pf.conf`, because the file was absent | |
| Interface files | `/etc/hostname.vio0` existed, written by the installer with `inet autoconf` and `inet6 autoconf`: content kept, mode 0640. The only Ethernet interface attached was `vio0` | |

The service rules of rule 3 of KOS-ARC-08, section 6.3, are left out of the prototype.

**The mode of an existing interface file.** The script gave the file of the installer the mode 0640. Two documents say different things here: KOS-ARC-05, section 3.5, step 5, gives such a file "the specified mode", while KOS-ARC-08, section 6.4, speaks of missing files only. The script followed the first in that it handled the file. It set 0640, the mode that the file had ([`p2/state-before.txt`](./evidence/p2/state-before.txt)), and not the mode 0600 that KOS-ARC-07, section 4.2, specifies. This belongs to the contradiction between the two about which script writes these files and disables the password of `root` (DEV-08); the apply script did both, the password under the condition named above, at a time when the administrator account `tester` existed.

**What 7.9 records of a signature.** All 252 installed packages have a line `@digital-signature` with a date, and **none has a line `@signer`** ([`p2/signature-record.txt`](./evidence/p2/signature-record.txt)). The signer name is in the installed record of 8.0 (VT-007, O-17). A check of signers therefore cannot tell on 7.9 which key signed an installed package.

### 2.4 The prototypes

The apply script and the completion script are [`source/kulea-test-config/kulea-apply`](./source/kulea-test-config/kulea-apply) and [`kulea-upgrade`](./source/kulea-test-config/kulea-upgrade); the head of each states the choices made where the documents leave a matter open. The test ports are in [`ports/`](./ports/). Each choice is a finding:

| Choice of the prototype | What the documents leave open | Consequence |
|---|---|---|
| It waits 60 s for a route, at each of its two starts in one completion (the script of the series before and, after step U7, that of the target): the bound is twice 60 s | The length of the "bounded time" (KOS-ARC-06, section 5.4, item 3) | 16 |
| A file of the package of the series before names the repository of the target series | Nothing: KOS-ARC-06, section 6.2, items 2 and 4, gives the path in one file with the release as an expansion of `pkg_add(1)`. The prototype does otherwise, and the path of the documents was not run in an upgrade | 17 |
| "The ruleset of the baseline release" is the `/etc/pf.conf` of `/var/sysmerge/etc.tgz` | Which file that is | 18 |
| The mode `update` applies no entry of a file that is not in the record. A service that is not in the record it sets and records, as rule 5 says | An entry that is new in a version cannot be told from one that was never applied (the table of the modes and rule 6 of KOS-ARC-08, section 6.3) | 19 |
| "The default changed" means: the present content is not the last of the list of earlier defaults | What it means (rule 4) | 19 |
| A ruleset that the script replaces is checked with `pfctl -nf` and not loaded; it takes effect at the next start | For the mode `install`, whether it is loaded. For the mode `update` nothing: rule 3 of KOS-ARC-08, section 6.3, replaces through the sequence of section 4.2, which activates the change. The prototype does less than the rule | 20 |
| An administrator account is an account other than `root` that the line of the group `wheel` in `/etc/group` names, whose password field is not empty and does not begin with `*` | What the account is | 21 |
| The consistency check is `pkg_check -n -x`, judged by two patterns in its text (a checksum that does not match, the word `missing`) and not by its status | Which lines of the output count; that the output and not the status is read, KOS-ARC-06, section 10.2, item 1, already says | 22 |
| The report names one default path, the present one | Rule 4 asks for "the paths of both default copies": the prototype does less than the rule | 19 |

### 2.5 Before the restart (rows U-1 to U-4)

**Prerequisites (U-1, [`u2/job.txt`](./evidence/u2/job.txt)).** `/usr` is at 41 %; `/home` has 8,879,988 KiB free and `/usr/local` 2,099,564 KiB. The use of `/usr` depends on the moment after the start at which it is read: the same job on another copy read 47 % ([`u2h/job.txt`](./evidence/u2h/job.txt)).

**Step U2 (U-2, [`u2`](./evidence/u2/)).** `sysupgrade -n -R 8.0`, without a terminal, ended with status 0 after 5.9 s (the rig: the source is on the host) and wrote nothing to standard error. It retrieved the signed list, `BUILDINFO`, `INSTALL.amd64`, and eleven sets and kernels: 14 requests, 832,028,762 bytes received as the capture in the guest counts them, with the HTTP headers. The capture loses packets in some runs, so that a figure can be too small (the run of [`u4k`](./evidence/u4k/) counts 830,902,602). It left:

| Path | Owner and mode | Content |
|---|---|---|
| `/home/_sysupgrade` | `root`, 0755 | the files retrieved, each of `root` and 0644: 813,152 KiB, 832,027,164 bytes |
| `/bsd.upgrade` | `root`, 0700 | the installation kernel of 8.0 |
| `/auto_upgrade.conf` | `root`, 0644 | the three answers for the upgrade environment |
| `/etc/rc.firsttime` | `root`, 0644 | one line that removes the retrieved files |

20 paths differ ([`u2/paths-u2-a-u2-b.txt`](./evidence/u2/paths-u2-a-u2-b.txt)): these, `/var/log/messages`, and `/bsd`. The change of `/bsd` is the relinking of the kernel after the start of the guest and also appears in the run of U-3. The call of `fw_update` that `sysupgrade` makes, run again by itself without a route to its host, printed `add none; update none` with status 0 after 0.1 s; whether a system with a driver that wants firmware would wait is not determined.

**The local copy lacked `INSTALL.amd64` of 8.0** when row U-4 ran first: `sysupgrade` asks for it with the sets and ends when it cannot get it ([`u4k-first`](./evidence/u4k-first/)). It was added, verified against the signed list ([`inputs-80.txt`](./evidence/inputs-80.txt)). A medium or mirror of the product must hold it.

**Step U2 at a console** (design item 8 of H-005-01; [`cs`](./evidence/cs/)). The test user ran `sysupgrade -n -R 8.0` through `doas` at the text console, under `script(1)`, on a snapshot of `vt008-p`. That it was this user, `doas`, and the text console is what the procedure does ([`65-again.py`](./65-again.py)); the stored files show the head and the end that `script(1)` writes, and here the progress meters at the width of that console. Against the run without a terminal: status 0 in both; the same lines of output, on one stream, with progress meters as wide as the terminal; the same files with the same sizes; 14 requests.

**The list of 8.0 is not there (U-3, [`u3`](./evidence/u3/)).** With `-R 8.0`: status 1, `Error retrieving …/8.0/amd64/SHA256.sig: 404 Not Found`, and an empty `/home/_sysupgrade/SHA256.sig` stays. Without `-R`: the tool goes on to the list of 7.9, verifies it, and ends with status 1, `Downloaded release is older than installed system`; `BUILDINFO` and `SHA256` of 7.9 stay. Neither run made `/bsd.upgrade`, `/auto_upgrade.conf`, or `/etc/rc.firsttime`.

**Step U3 (U-4, [`u4k`](./evidence/u4k/)).** After `sysupgrade`, the state file (`target 8.0`, the repository of the series 80, `step armed`) was written and the line of the completion script was appended to `/etc/rc.firsttime` ([`u4k/u4k-rc.firsttime.txt`](./evidence/u4k/u4k-rc.firsttime.txt)). With `-k`, `sysupgrade` writes no `/etc/rc.firsttime`; a script that appends to the file creates it.

### 2.6 The restart and the first start (rows U-5 to U-7)

The guests of these rows are copies of the state before the restart, in the variant in which **the line of the completion script was not appended** ([`job-u2h.sh`](./job-u2h.sh)). It cannot be taken out later, because every start of an armed disk runs the upgrade.

**The upgrade environment (U-5).** The boot loader started `/bsd.upgrade` by itself. The installer of 8.0 checked the file systems, took its answers from `/auto_upgrade.conf`, among them `Continue without verification = yes` for the sets that `sysupgrade` had verified, installed them, ran `fw_update` (`add none; update none`), relinked the kernel, and restarted. **No key was pressed and nothing was asked.** The machine restarted 56 s after its start, and the sign-in screen stood 83 s after it (rig figures, [`u5/times.txt`](./evidence/u5/times.txt); the screen at the end of the environment: [`u5/upgrade-environment-end.png`](./evidence/u5/upgrade-environment-end.png); the installer's own log: in [`after/after-mail.txt`](./evidence/after/after-mail.txt)). After the first start `/bsd.upgrade` does not exist ([`after/after-files.txt`](./evidence/after/after-files.txt)); its mode between the upgrade environment and that start was not read.

**The first start (U-6).** The order on the console ([`u5/first-start.png`](./evidence/u5/first-start.png)) is that of `/etc/rc`: `rc.sysmerge` (`sysmerge -b`), the network daemons, `rc.firsttime`; after it come the package services, `rc.local`, and `xenodm` (observed in the start that ran the upgrade, below). `rc.firsttime` held the line of `sysupgrade`, which removed the retrieved files, and the lines that the installer appended: `fw_update` and a check for patches, which named 35 patches of 8.0 (the stored mail shows 30: the filter for lines that describe the processor also matched `032_sysvmin`, and left that line out). Nothing of it is left afterwards ([`after/after-files.txt`](./evidence/after/after-files.txt)).

**Where the outputs arrive.** `/etc/rc` shows them on the console and mails them to `root`, and the installer of 7.9 had written `/root/.forward` with the name of the account that it set up: the response file, the log of the upgrade, the output of `rc.sysmerge`, and that of `rc.firsttime` **arrived in the mailbox of the first user** (the whole mails in [`after/after-mail.txt`](./evidence/after/after-mail.txt); `/root/.forward` in [`m1/job.txt`](./evidence/m1/job.txt)), not in one that an administrator or a service of the product reads. The report of `sysmerge -b` names one unhandled file, `/etc/ssl/cert.pem`, and five updated ones; `/etc/pf.conf` is not in it.

**Read in the start that ran the upgrade** ([`r`](./evidence/r/)). A copy in the state "Armed" was started once more with the second disk of the rig, so that a job read the system as soon as `/etc/rc` of that start had ended. The second disk was in the machine during the upgrade environment too. On the console the lines of the completion script are followed by the two lines of the installer: `fw_update: add none; update none`, then the check for base patches ([`r/console-after-completion.png`](./evidence/r/console-after-completion.png)). The state `complete` was written at 01:50:36 and the test daemon, which `/etc/rc` starts after `rc.firsttime`, at 01:50:37 ([`r/r-start.txt`](./evidence/r/r-start.txt), [`r/r-process-starts.txt`](./evidence/r/r-process-starts.txt)): **`fw_update` and the check for base patches together took two seconds at most** in this guest, which has no firmware to add.

**The order behind `rc.firsttime`** ([`r2`](./evidence/r2/)) was read from the console in the start of the upgrade of one more copy, on which a line at the head of `/etc/rc.local` prints that the file runs: after the lines of the installer come `starting package daemons: messagebus kulea_test_daemon.`, then `VT-008: /etc/rc.local runs`, then `starting local daemons: apmd cron xenodm.` ([`r2/console-of-the-start.png`](./evidence/r2/console-of-the-start.png)). The list of the 35 base patches to install is on the screen before them. (The line of the agent in [`r/r-process-starts.txt`](./evidence/r/r-process-starts.txt) is of a later process of the agent and does not show when `rc.local` ran.)

**The system with the packages of 7.9 (U-7, [`u7`](./evidence/u7/)).** The running release is 8.0. The test daemon runs. `xenodm` shows the sign-in screen, and after sign-in `xfce4-session` of the account and the programs of the session run; the panel appears. The session log holds warnings, among them `gst-plugin-scanner: /usr/lib/libLLVM.so.10.0: undefined symbol 'getexecpath'`; it is not compared with a session on 7.9. `mousepad --version` of 7.9 runs. `pkg_info` lists 252 packages. `/etc/signify` holds the keys of 72 to 81 of OpenBSD and the test keys of 79 and 80.

**A dry run of the update fails.** `pkg_add -n -u` ended with status 1 after 20.4 s, with 48 lines of the form `Can't install … because of libraries` in its error output, then `Couldn't install` with the whole set of the desktop, `glib2-2.88.4` among it. **The real run of row U-8 does not fail**, and the dry run, repeated with the local copy completed (section 2.7), failed as before, with no file of the path missing. A dry run does not predict the update here; KOS-ARC-06, section 4.2, already does not take it at its word.

**The local copy was not complete for the upgrade.** The first dry run asked for 18 files of 8.0 that the local copy lacked: 13 packages of the release, which were added from the signed list of the release, and 5 updated packages that **the mirror had built again** since the list of the local copy was retrieved, so that they did not agree with it. These 5 were verified against the list that the mirror serves now, whose signature was verified with the package key of 8.0 ([`inputs-80.txt`](./evidence/inputs-80.txt)). The first run is [`u7-first`](./evidence/u7-first/); the checks of the five, against the list of the local copy and then against that of the mirror, are in [`k2-stable80/check.txt`](./evidence/k2-stable80/check.txt). The figures above are of the run after the additions.

### 2.7 The completion (rows U-8 to U-10)

The guest of these rows is a copy of the state after the restart with the completion held back (section 2.6). The completion script was started once, by hand in the place of `/etc/rc.firsttime`: as root, in the login class `daemon`, without a terminal. A watcher beside it kept the state file, the lines of `/etc/rc.firsttime`, and the space of every file system, at each change of the state and once a second ([`job-u8.sh`](./job-u8.sh), [`u8`](./evidence/u8/)). Step U8 and U9 are run by the script of the series 80, which step U7 installed. The run ended with status 0 and the state `complete`. Step U8 and U9 read nothing again that step U7 had not read: the gate of step U9 is the list that steps U6 and U7 wrote.

**Duration (rig figures).** 73 s for the whole script; the stored runs that completed lie between 72.8 and 83.5 s. In the run of the evidence: U6 about 55 s; U7 and U8 together about 3 s; U9, mostly `pkg_check`, about 17 s. The durations of the steps come from the times of the state changes and are accurate to a few seconds.

**Requests.** 401 requests, 723,058,752 bytes ([`u8/u8-run.net`](./evidence/u8/u8-run.net)). By order, step U6 made 388 of them, 720,449,064 bytes; step U7 made 13, 2,609,688 bytes: 4 to the repository of the series 80, 17,655 bytes, and 9 to the path of the release, which it asks again.

**Space**, in KiB. The largest value is the largest of the samples, taken once a second.

| File system | Before | After | Largest |
|---|---|---|---|
| `/usr/local` | 2,550,054 | 3,018,672 | 3,150,862 (600,808 over the value before) |
| `/var` | 18,534 | 18,874 | 18,894 |
| `/home` | 20 | 20 | 20 |
| `/usr` | 1,937,550 | 1,694,734 | 1,937,550 |
| `/` | 101,196 | 133,884 | 133,886 |

The changes of `/usr` and `/` happened in the first seconds of the run, in the same sample as the first change of `/usr/local` ([`u8/u8-space.txt`](./evidence/u8/u8-space.txt)). They are not attributed to the script; what made them was not looked into.

**The official packages (U-8).** 252 packages were installed before (250 official, 2 of kulea) and 253 afterwards. Of the 250 official ones, 134 were replaced under a new version, 111 were replaced under the same name, and 5 were not replaced: `hicolor-icon-theme-0.18`, `mozilla-dicts-en-GB-1.3p1`, `p5-MIME-Base32-1.303p0`, `p5-Regexp-IPv6-0.03p0`, `poppler-data-0.4.12`. 1 package was added (`nettle`). **No package of the profile is without a version in 8.0**, so nothing remains to be named. The path "no version in the target" was met by no true case. 246 packages carry the signer `openbsd-80-pkg` afterwards.

**An upgraded system keeps packages that a new installation does not have.** Against the list of VT-015 on 8.0 ([`packages-packages-after.txt`](../vt-015/evidence/packages-packages-after.txt)), no name of that list is absent, and 14 official packages are present beside it. 13 of them a new installation does not have: the twelve of the chain of `yt-dlp` (section 2.1: `yt-dlp` itself, `deno`, `libudev-openbsd`, and nine `py3-` packages) and `libnettle`, beside the new `nettle`. `pkg_add -u` updated each of them and removed none. The fourteenth is `json-c`, the third package between the 249 of row P-1 and the 252 after the deviations: it is a dependency of the test daemon and belongs to the test, not to the upgrade.

**At a console**, `pkg_add -u` was compared by VT-007 (row K-2, observation O-18: progress meters, and no question also without `-I`); it was not run again here.

**The kulea packages (U-9).** `kulea-test-config-80.0.0` and `kulea-test-daemon-0.2.0` were installed by `pkg_add` from the repository of the series 80, with the key of that series that the package of the series 79 had brought; both carry `kuleatest-80-pkg`. **The test daemon that runs is still the program of 0.1.0**: the same process before and after, and the file that it executes is no longer the installed one ([`u8/u8-daemon.txt`](./evidence/u8/u8-daemon.txt)). `pkg_add` did not restart it (one daemon, one run; KOS-ARC-06 says the same of a daemon). In the sequence from `/etc/rc.firsttime` the services of packages start after the script: in the start that ran the upgrade, the test daemon executed the installed program of 0.2.0 ([`r/r-daemon.txt`](./evidence/r/r-daemon.txt), section 2.8). After the completed upgrade, `pkg_add -n -u` ends with status 1 and `Couldn't find updates` for the two packages of kulea ([`u8/u8-dry.out`](./evidence/u8/u8-dry.out)), the outcome that KOS-ARC-06, section 6.3, item 4, states.

**Configuration, check, and record (U-10).**

- **The next run.** The script added its line to `/etc/rc.firsttime` within the first seconds, before `/usr/local` changed, and the line was gone when the state was `complete`.
- **The state file** read `armed`, `official-done`, `config-done`, `complete` at the changes that the watcher saw. `kulea-done` lasted less than the interval of the watcher; the output of the script names it ([`u8/u8-run.out`](./evidence/u8/u8-run.out)).
- **The apply script in the mode `update` runs twice**: at the end of the update of the package in step U7, as [KOS-ARC-08](../../docs/src/architecture/configuration.md), section 6.2, item 4, asks, and again in step U8. The first run replaced the default in `/etc/pf.conf`; the second found every entry in place. The ruleset of the series 80 is therefore in the file before step U8 begins. **The ruleset of the target series therefore reaches the system in step U7, through the package, and not in step U8** (KOS-ARC-06, section 5.5, item 2).
- **`sysmerge -b`** left one file unhandled, `/etc/ssl/cert.pem`. Nobody had edited it in this guest, while section 5.5, item 3, of KOS-ARC-06 reads the list as files that an administrator edited. **Why it is listed.** Base patch 040 of 7.9 replaces `/etc/ssl/cert.pem` and not the reference copy that `sysmerge` compares with, so the installed file counts as one that was changed: on 7.9, before the upgrade, it already differed from the reference of the set of 7.9 ([`mread/m-before-reference.txt`](./evidence/mread/m-before-reference.txt)). The upgraded system keeps the file of the base patch of 7.9. Read from the files of the local copy ([`55-cert.py`](./55-cert.py), [`cert/bundles.txt`](./evidence/cert/bundles.txt)):

| File | Revision in line 1 | Size in bytes | Certificates |
|---|---|---|---|
| `/etc/ssl/cert.pem` in the set `etc` of 7.9 | 1.34 | 362,668 | 144 |
| the same file in base patch 040 of 7.9 | 1.34, unchanged | 321,374 | 126 |
| in the set `etc` of 8.0 | 1.36 | 301,214 | 120 |
| in base patch 005 of 8.0 | 1.37 | 321,373 | 126 |

The files of the two base patches differ in their first line only, so **the upgraded system keeps exactly the certificates of a system of 8.0 with its base patches**. The bundle of the set of 8.0 is the older one: against the patched files it holds three certificates more (`emSign ECC Root CA - G3`, `emSign ECC Root CA - C3`, `emSign Root CA - C1`) and nine fewer (six whose names begin with `EM` or `emSign`, three of `InCommon`). A comment in the patched files, dated 2026-10-20, says that intermediate certificates of eMudhra were added as anchors after the root `emSign ECC Root CA - G3` was removed. Had `sysmerge` replaced the file, the system would have gone back to the bundle of the release until base patch 005 is installed, which the completion script does not do (KOS-ARC-06, section 5.4, item 7). OpenBSD has since changed this in its development branch, as read in its source and not observed here: revision 1.237 of `sysmerge.sh` (2026-10-27) adds `/etc/ssl/cert.pem` to the files that `sysmerge` leaves out, and revision 1.82 of its manual page names it ([`judgements.txt`](../vt-039/judgements.txt) of VT-039).

**The consequence for the product:** in step U8 the list of files that an administrator edited named a file that nobody had edited. The product must not tell a user that they changed a file which a base patch changed.

**`sysmerge -b` at a console** ([`cm`](./evidence/cm/)). On a snapshot of `vt008-hu`, on which step U8 had not run, `sysmerge -b` was run without a terminal and then by the test user through `doas` at the text console, under `script(1)`, as [`65-again.py`](./65-again.py) does it. No difference: status 0 and the same one line in both.
- **The check.** `pkg_check -n` ended with status 0 and printed nothing.
- **The signer check.** 5 packages carry no signer: the installed records of 7.9 name none (row P-1), and `pkg_add` replaces a package only when it differs. **Step U9 as section 5.4, item 6, of KOS-ARC-06 writes it does not pass.** What the prototype passes is wider: a package with no signer record **or with the signer of the release before**, when the path of the target holds the same name **or holds no package of its stem**. Step U9 does not test this again; it reads the list that steps U6 and U7 wrote. The prototype also cannot tell "the path holds no package of this stem" from a listing of the path that could not be retrieved: it drops the error of that listing, and the package then passes as one without a version in the target. No run met this case.

**One missing file leaves half of the system behind** ([`u8-short`](./evidence/u8-short/)). In an earlier run one file of the release was absent from the path (`py3-urllib3-1.26.20p0`, a version that 7.9 and 8.0 share); the service answered 404. `pkg_add -u` joins the packages that depend on each other into one set, and the set failed as a whole: 113 of 251 official packages carried no signer afterwards, 5 of which no run replaces, so **108 packages were left at 7.9**; status 1. No message of `pkg_add` says that a file could not be retrieved: the messages speak of libraries, the name of the missing file stands in the last two lines among 108 names, and the file was found in the log of the service. The script kept the state at `armed` with `pending official-packages`. Whether a system in that condition starts and signs in was not tried here.

That run also shows that **the rule for packages without a signer cannot find a rebuild that was left**. 111 packages have the same name in 7.9 and 8.0 and differ. The script of that run listed 46 packages as explained; 40 of them were rebuilt packages that were left (5 are those that no run replaces, and `gtk+4`, listed wrongly, had a newer name). It gave up only because 67 others had a newer name. A system on which only rebuilt packages of unchanged name were left would pass step U9 with this prototype. A check that rests on the signer and the name is not enough for an upgrade from 7.9.

**Defects of the prototype found on the way.** They are corrected, and the states were built again after each.

1. A function was named `stop`, which `ksh(1)` holds as an alias. The script did not parse and did nothing ([`u8-defect`](./evidence/u8-defect/): `syntax error` at its line 86, status 1). **A completion script that fails before it schedules itself is not run again**, and nothing tells the user. That is concluded: in this run the script was started by hand, and `/etc/rc` removes `/etc/rc.firsttime` after its one run. The job that builds the packages now has the shell of the guest read the scripts.
2. The name of a package was used as a pattern, so that `+` in `gtk+3` and `gtk+4` matched nothing: such a package, when left, was listed as having no version in the target, and passed. The list of the run in [`u8-short`](./evidence/u8-short/) shows the two wrong lines.

**Which script and which states the evidence is of.** The states were built three times: with the first script, after defect 1, and after defect 2.

| Evidence | Build of the state | Completion script |
|---|---|---|
| `u2`, `u2h`, `u3`, `u4k`, `u4k-first`, `u5`, `after` | first | the first, with defect 1; it did not run |
| `u7`, `u7-first` | second (`u7`), first (`u7-first`) | installed, did not run |
| `u8-defect` | first | the first; it did not parse |
| `u8-short` | second | a version with defect 1 corrected and defect 2 not; it is in no commit |
| `p2`, `build80`; `u8`, `u11-start`, `u11`, `mread`, the rows M, E, S, I, and every later directory | third | the version in [`source/`](./source/) |

**The local copy** lacked two more files of the release, `py3-cryptodomex-3.23.0` and `py3-urllib3-1.26.20p0`; both were added from the signed list of the release ([`inputs-80.txt`](./evidence/inputs-80.txt)). A medium or mirror of the product must hold every package of its set, also those whose version does not change between the releases.

### 2.8 The whole sequence (rows U-11 and U-13)

**The run (U-11).** A copy of the guest in the state "Armed" (rows U-2 to U-4, with the line of the completion script appended) was started once. No key was pressed and nothing was done from outside ([`60-boot.py`](./60-boot.py)). The machine restarted once, and the screen came to rest at the sign-in screen ([`u11-start/sign-in-screen.png`](./evidence/u11-start/sign-in-screen.png)). The console showed the completion at work ([`u11-start/completion-on-console.png`](./evidence/u11-start/completion-on-console.png)); the capture holds output of `pkg_add` only, and the lines of the script are read in the mail that the start sends ([`u11/job.txt`](./evidence/u11/job.txt)). **No action by hand was needed that the steps of KOS-ARC-06, section 5.3, do not name.** Two settings of the test are in the guest from the start: the address that the script waits for in place of a default route, and `/etc/installurl`, which names the service of the rig.

**Duration by step** (rig figures, from the start of the machine, [`u11-start/times.txt`](./evidence/u11-start/times.txt), the request times in [`u11-start/service.log`](./evidence/u11-start/service.log), and the times of the files that the steps wrote, [`u11/u11-times.txt`](./evidence/u11/u11-times.txt); accurate to a few seconds).

| Part | From | To | Duration |
|---|---|---|---|
| The upgrade environment (U4) and the restart | 0 s | 58 s | 58 s |
| The start of 8.0 to the first request of the completion: `sysmerge -b`, the network daemons | 58 s | 82 s | 24 s |
| U6, the official packages | 82 s | 138 s | 56 s |
| U7 and U8 | 138 s | 140 s | 2 s |
| U9, mostly `pkg_check` | 140 s | 156 s | 16 s |
| The rest of `rc.firsttime`, the services of packages, `xenodm` | 156 s | 161 s | 5 s |

**Afterwards** ([`u11`](./evidence/u11/)), read **after a power-off and a new start**, in which the three things last named are true of themselves: the state is `complete`; `/bsd.upgrade`, `/etc/rc.firsttime`, and `/etc/rc.sysmerge` do not exist and `/home/_sysupgrade` is empty; 253 packages with the same signers as in row U-8; no service failed. **The test daemon runs the program of 0.2.0**: it is started after the completion script, and the file that it executes is the installed one. The output of the script arrived in the mailbox of the first user, as that of `rc.firsttime`.

**Read in the start that ran the upgrade** ([`r`](./evidence/r/), section 2.6): the state is `complete`; the test daemon executes the program file that is installed, that of 0.2.0; `rcctl ls failed` names nothing; `/etc/rc.firsttime`, `/etc/rc.sysmerge`, and `/bsd.upgrade` do not exist and `/home/_sysupgrade` is empty.

**The base conformance test (U-12, [`u12`](./evidence/u12/)).** The measurement of VT-027 and the check of VT-044, the files of those tasks with the sets of 8.0, on the guest of row U-11 ([`70-measure.py`](./70-measure.py), [`75-u12.py`](./75-u12.py)). The password of `root` is disabled on this guest, so the session signs in as the test user, takes a shell with `doas`, and stops the agent of the task, which holds the serial port. **The test does not pass.**

- **Paths of the reference:** 39 differences, 28 explained by a rule and 11 not ([`u12/differences.txt`](./evidence/u12/differences.txt)): `/bsd.sp`, `/etc/group`, `/etc/master.passwd`, `/etc/passwd`, `/etc/pwd.db`, `/etc/spwd.db`, `/etc/pf.conf` (DEV-01; the deviation list of the test has no entry), `/etc/ssl/cert.pem` (section 2.7), `/var/log/secure` (the line of `doas`), `/var/mail/root`, `/var/sysmerge/etcsum`.
- **Objects that the reference does not hold:** 69,947, of which 68,607 without a result, most of them the files of the packages ([`u12/by-directory.txt`](./evidence/u12/by-directory.txt); outside the package trees, [`u12/objects.txt`](./evidence/u12/objects.txt)). Devices below `/dev` that the test user owns are an effect of the sign-in of this session.
- **The upgrade leaves files of the previous release:** 88 objects below `/usr` and `/etc/signify` that 7.9 held already, that no set of 8.0 holds, and that no rule explains ([`u12/left-from-before.txt`](./evidence/u12/left-from-before.txt)): 37 below `/usr/include`, 22 below `/usr/share`, 14 below `/usr/X11R6`, 10 below `/usr/lib`, 1 below `/usr/sbin`, and the four keys of OpenBSD 7.2.

No rule was written for any of them.

**Keys (U-13).** `/etc/signify` holds the four keys of each release of OpenBSD from 72 to 81 and the test package keys of the series 80 and 81. **The test key of the series 79 is gone**: the update of the package removed the copy that was equal to its own, as [KOS-SEC-06](../../docs/src/security/supply-chain.md), section 3.1, item 3, describes. The row of the Handoff names that key among those to look for. The keys of 72 come from the system of 7.9; the upgrade leaves them.

**Base patches and session (U-13).** `syspatch -c` with the service of the rig ended with status 0 and names the 35 patches of 8.0 that the path of the rig holds. After the sign-in of the test user, `xfce4-session`, `xfwm4`, the panel, the desktop, and the file manager run ([`u11/u13-processes.txt`](./evidence/u11/u13-processes.txt)). The session log holds warnings ([`u11/u13-session-errors.txt`](./evidence/u11/u13-session-errors.txt)); they are not compared with a session of a new installation of 8.0.

**At a console**, `syspatch -c` was compared by VT-007 (row M-3, observation O-36); it was not run again here.

### 2.9 The configuration merge (rows M-1 to M-5)

Each case starts from the state "Armed" with the completion held back, restarts once, and is then read, merged, and completed by one job on a snapshot ([`job-m.sh`](./job-m.sh)): the report of the first `sysmerge -b`, a second run of `sysmerge -b`, the completion script, and `sysmerge -b` once more. The state before the upgrade was read on the guest of 7.9 ([`mread`](./evidence/mread/)). For M-2 the ignore file was removed, and for M-4 and M-5 the two files were changed, before the arming ([`job-m2arm.sh`](./job-m2arm.sh), [`job-m45arm.sh`](./job-m45arm.sh)).

**The made case.** The reference `/etc/pf.conf` is the same file in 7.9 and in 8.0 (row P-3), so by the source `sysmerge` does not compare it in this upgrade, with or without DEV-09. For M-1 and M-2 a second case is therefore **made**: after the first start, the installed `/var/sysmerge/etc.tgz` is replaced by a copy whose `/etc/pf.conf` has one added line and a CVS Id of a higher revision, as a change by OpenBSD would have, and whose sum file names it. Only `sysmerge` reads that file afterwards. Then `sysmerge -b` runs twice, the completion script once, and `sysmerge -b` again ([`job-mmade.sh`](./job-mmade.sh)).

**The report (M-1).** The report of the first start is shown on the console and mailed to `root`, and arrives in the mailbox of the first account. It is plain text, one line for each action: `===> Updating /etc/…` for a file that it replaced, `---- /etc/… unhandled, re-run sysmerge to merge the new version` for one that it left. The mail of the run of M-1 is stored filtered to the lines of the report ([`m1/m-mail.txt`](./evidence/m1/m-mail.txt)); a whole mail of a first start is in [`after/after-mail.txt`](./evidence/after/after-mail.txt). No file of the system holds the report: the completion script keeps only the report of its own run in step U8. The new version of a file that was left lies in a directory `/tmp/sysmerge.XXXXXXXXXX` with a random name.

| Case | `/etc/pf.conf` | Reported by the first start, the second run, after U8 | Evidence |
|---|---|---|---|
| M-1: DEV-09 in place | The ruleset of the series 79 through the first start; the ruleset of the series 80 after the completion | no, no, no | [`m1`](./evidence/m1/) |
| M-1 made: DEV-09 in place, changed reference | The same | made runs: no, no; after U8: no | [`m1-made`](./evidence/m1-made/) |
| M-2: without `/etc/sysmerge.ignore` | The same | no, no, no | [`m2`](./evidence/m2/) |
| M-2 made: without it, changed reference | The same | made runs: **yes, yes**; after U8 had replaced the file: **yes**, and recorded in `upgrade-unmerged` | [`m2-made`](./evidence/m2-made/) |

DEV-09 does what [KOS-ARC-02](../../docs/src/architecture/openbsd-integration.md), section 6.3, says: in the made case, without it a changed reference stayed pending on every run, also after the product had replaced the file. By the source, not observed: `sysmerge` first compares the CVS Id lines, and drops a new reference whose line equals that of the installed file without comparing the two (`sysmerge.sh`, function `sm_run`). The test ruleset keeps the line of the release.

**The deviations (M-3).** Read on 7.9 before the upgrade, after the first start of 8.0, and after step U8 ([`mread`](./evidence/mread/), [`m1`](./evidence/m1/)). Of the files read, the first start changed only `/etc/ssh/sshd_config` and `/etc/login.conf`, which the `etc` set of 8.0 changes and no one had edited.

| Entry | After the first start | After step U8 | Against KOS-ARC-02, section 6.3 |
|---|---|---|---|
| DEV-01 `/etc/pf.conf` | unchanged | the default of the series 80 (replaced in step U7 by the package update, section 2.7) | as stated |
| DEV-02 `/etc/rc.conf.local`, services, flags of `xenodm` | unchanged | unchanged | as stated |
| DEV-03 `/etc/login.conf.d/kulea` | unchanged | unchanged | as stated |
| DEV-04 `/etc/doas.conf` | unchanged | unchanged | as stated |
| DEV-05 keys | unchanged | the test key of 79 removed, that of 81 added | as stated for the kulea keys. For the keys of OpenBSD, "replaced by those of the new release" is not what happens: the keys of 72 to 80 stay, and that of 81 is added (row U-13) |
| DEV-06, DEV-07 hooks | unchanged | unchanged | as stated |
| DEV-08 password field of `root` | unchanged | unchanged | as stated; `sysmerge` added the account `_rtrd` |
| DEV-09 `/etc/sysmerge.ignore` | unchanged | unchanged | as stated (M-1 made) |
| `/etc/hostname.vio0` | unchanged | unchanged | — |

**A file that an administrator changed (M-4).** `/etc/ssh/sshd_config`: 8.0 changes it (the unchanged system got it replaced, row U-6), and it is a file that an administrator commonly edits. One line was added before the upgrade (`MaxAuthTries 4`). The first start left it and reported it; the second run reported it again, and so did the run of step U8. By the source, a pending file is compared again by every run until it is merged. The file in use stays that of 7.9 with the added line, without the changes of 8.0. The completion script records the path in `upgrade-unmerged`; it records no reason and no new version ([`m45`](./evidence/m45/)).

**A custom ruleset (M-5).** One rule was added to `/etc/pf.conf` before the upgrade (`block out proto tcp to port 25`). The file is kept through the first start, the package update, and step U8. `sysmerge` does not name it (DEV-09). The completion script records it: `REPORT DEV-01 /etc/pf.conf /usr/local/share/kulea/defaults/pf.conf`, and the path in `upgrade-unmerged`. The kept file lacks the change that the default of the series 80 brings; the record of completion is the only place that says so ([`m45`](./evidence/m45/)).

**One refused connection stops step U6.** In two of the runs (the first of M-2 made, [`m2-made-refused`](./evidence/m2-made-refused/), and the first of M-4 and M-5, [`m45-refused`](./evidence/m45-refused/)) the service of the rig refused one connection during the update; why is not determined, and the runs were repeated. `pkg_add` ended with status 1 and recorded **partial installations** for the set that the one package belonged to; the script kept the state at `armed` with `pending official-packages`. That its line stayed in `/etc/rc.firsttime` was not read in these runs; it follows from the script. Whether a second run repairs a partial installation was not tried; rows S-4 and I-3 show a second run after two other causes.

### 2.10 The encrypted guest (rows E-1 to E-3)

**Installation (E-1).** `vt008-e` was installed from `install79.img` without any input, with the response file of VT-032 and two lines more ([`10-install.py`](./10-install.py)): `Encrypt the root disk = passphrase` and `New passphrase = rig-disk-passphrase`. The passphrase is test data. The installed system asks it at its first start ([`e1/passphrase-installed.png`](./evidence/e1/passphrase-installed.png)). The disk of 40 GiB holds an EFI system partition of 260 MiB and one partition of type `RAID`, on which `softraid0` has a volume of discipline `CRYPTO`; every filesystem of the automatic layout and the swap space are in the label of that volume ([`e1/disks.txt`](./evidence/e1/disks.txt)). The jobs of rows K-3 and P then ran on it as on `vt008-p`, and ended without problems ([`e-p1`](./evidence/e-p1/), [`e-p2`](./evidence/e-p2/)).

**Before the restart.** A copy of the guest was brought into the state "Armed" as for row U-11. `sysupgrade` retrieved the same 14 files ([`e2`](./evidence/e2/)).

**The sequence (E-2, [`e-start`](./evidence/e-start/)).** The copy was started once. Nothing was done from outside except to type the passphrase. The upgrade completed, the state is `complete`, and the sign-in screen stood at the end.

| Start | The passphrase | By |
|---|---|---|
| The first start after arming, before the boot loader switches to `/bsd.upgrade` | asked ([`e-start/passphrase-first-start.png`](./evidence/e-start/passphrase-first-start.png)) | the boot loader |
| The upgrade environment | not asked; it takes its answers from `/auto_upgrade.conf` as in row U-5 ([`e-start/upgrade-environment-end.png`](./evidence/e-start/upgrade-environment-end.png)). That its kernel finds the volume already attached is the explanation, not an observation | |
| The restart out of the upgrade environment, the first start of 8.0 | asked again ([`e-start/passphrase-after-upgrade.png`](./evidence/e-start/passphrase-after-upgrade.png)) | the boot loader |

**An upgrade of an encrypted system therefore needs a person at the machine twice**, the second time some minutes after the first. Between the second prompt and the answer the new release is installed and the completion has not run; a prompt left unanswered for long was not observed. The two captures of the prompt are the same bytes, since the boot loader shows the same screen: the second was told from the first by the restart of the virtual machine between them.

**Duration by step** (rig figures, [`e-start/times.txt`](./evidence/e-start/times.txt)). The figures of this run are from the clock of the guest and the times of files; they are accurate to about 20 s. Each column is one run, and the two are **not a measurement of the cost of the encryption**.

| Part | Encrypted guest | For comparison, row U-11 |
|---|---|---|
| The upgrade environment and the restart, with the first passphrase | 139 s | 58 s |
| The second passphrase, the start of 8.0 to the first package of the completion | 92 s | 24 s |
| U6, the official packages | 101 s | 56 s |
| U7 and U8 | 4 s | 2 s |
| U9 | 46 s | 16 s |

The request logs of this guest are stored without their times.

**The base conformance test on the encrypted guest (E-3, the part of row U-12; [`e3`](./evidence/e3/)).** **The test does not pass.** The same 39 differences and the same 11 without a rule; 68,610 objects without a result of 69,946. Three of them are objects that a rule accepts on the guest without encryption and none here: `/dev/rootdisk` (D-3: the device is 4:256, the rule makes 4:0) and `/dev/rrootdisk` (D-4: 13:256), because the rules of VT-044 take the root disk for `sd0`, and `/etc/fstab` (rule I-2), for which the summary gives no reason. The sum is one lower than without encryption because the mail daemon held one object fewer in its spool at the measurement (rules P-9 and P-10: 7 against 8). The same 88 objects of 7.9 stay.

**On the result (E-3, the part of row U-13; [`e13`](./evidence/e13/)).** The files of the upgrade, the state, the packages with their signers, the lists that the completion script recorded, and the files in `/etc/signify` are the same as on the guest without encryption. `syspatch -c` names the same 35 patches, and the session of the desktop starts with the same programs. That the test daemon runs the program of 0.2.0, that no service failed, and that `/etc/rc.firsttime` is absent were read after a power-off and a new start.

### 2.11 Space and refusals (rows S-1 to S-4)

**The space (S-1),** on the guest without encryption, in KiB of 1,024 bytes. "Largest" is the largest value that was observed; all are rig values of this system and working set, not requirements of the product.

| File system | Before (U-1) | Largest | When the largest was observed | After (state `complete`) |
|---|---|---|---|---|
| `/home`, with `_sysupgrade` in it | 18 | 813,172 | after step U2 | 20 |
| of this `/home/_sysupgrade` | 0 (not there) | 813,152 | after step U2 | 0 (empty) |
| `/` | 102,116 (one reading; it depends on the moment after the start) | 139,272 | after step U2 | 133,884 |
| `/usr` | 1,563,596 | 1,937,550 | after the first start, before the completion | 1,694,734 |
| `/usr/local` | 2,550,054 | 3,150,862 | during step U6 | 3,018,672 |
| `/var` | 114,232 | 114,232 | before | 18,874 |

The samples are: before and after step U2 ([`u2/u1-df.txt`](./evidence/u2/u1-df.txt), [`u2/u2-df.txt`](./evidence/u2/u2-df.txt)), and before, once a second during, and after the completion ([`u8`](./evidence/u8/)). **Nothing was sampled while the upgrade environment wrote**, so `/` and `/usr` may have held more than the table says. `/usr/local` needed 600,808 KiB more than before at its largest, and 468,618 KiB more at the end. `/home` needed 813,154 KiB (the 813,172 in use less the 18 that it held).

**A full download file system (S-2, [`s2`](./evidence/s2/)).** `/home` was filled until 303,876 KiB were free. `sysupgrade -n -R 8.0` ended with status 1 after 1.4 s: `sysupgrade: Writing base80.tgz: No space left on device`. It left `BUILDINFO`, `INSTALL.amd64`, `SHA256`, and the first 310,902,784 bytes of `base80.tgz` in `/home/_sysupgrade`, with `/home` at 100 %, and no `/bsd.upgrade`, `/auto_upgrade.conf`, or `/etc/rc.firsttime`, so nothing is armed (a start in that state was not made). After the filling file was removed, a second run ended with status 0. It kept `INSTALL.amd64` and retrieved 13 files, `base80.tgz` among them, 831,983,771 bytes. Paths that differ after the refused run: [`s2/paths-s2-a-s2-b.txt`](./evidence/s2/paths-s2-a-s2-b.txt).

**`/usr` above the limit (S-3, [`s3`](./evidence/s3/)).** With `/usr` at 92 %, `sysupgrade` ended with status 1 at once: `sysupgrade: /usr appears too small. See sysupgrade(8) manpage about PRUNING.` It made no request and made no directory. The two paths that differ are the relinking of the kernel after the start of the guest ([`s3/paths-s3-a-s3-b.txt`](./evidence/s3/paths-s3-a-s3-b.txt)). The message speaks of the size of `/usr`, not of what fills it.

**No room in `/usr/local` for step U6 (S-4, [`s4`](./evidence/s4/)).** On a copy of the state after the first start, with the completion held back, `/usr/local` was filled until 152,988 KiB were free, and the completion script was started once. `pkg_add` installed what fitted and ended with status 1; for the rest it printed `Error: /dev/sd0h on /usr/local is not large enough (…)` and further lines that speak of libraries. The script ended with status 1 after 54 s, recorded `step armed` and `pending official-packages`, printed `packages are left behind`, and kept its line in `/etc/rc.firsttime`. 137 packages carried the signer of the new release and 69 were named as left with a newer version; no partial installation was recorded; 79,384 KiB were free. **The system is then a mixture of the packages of two releases**, and the state does not say why. After the filling file was removed, a second run ended with status 0 and `complete` after 73 s. The two runs received 345,695,088 and 517,443,928 bytes, against 723,058,752 bytes in one run without the lack of room. The paths that the refused run changed: [`s4/paths-s4-a-s4-b.txt`](./evidence/s4/paths-s4-a-s4-b.txt).

### 2.12 Interruptions (rows I-1 to I-4)

Each case is compared by paths with the state that an uninterrupted run leaves, read by the same job ([`job-iread.sh`](./job-iread.sh), [`85-paths.py`](./85-paths.py)). The points of I-2 and I-3 are a fixed list; **a point outside the list is not covered**. A removal of power is the end of the virtual machine on a raw disk image, as in VT-007, section 14.1; it does not model the write cache of a drive.

**No network at the first start (I-1, [`i1`](./evidence/i1/)).** An armed guest was started once with the link of its network card down (`60-boot.py … nolink`). The script waited 60 s, recorded `step armed` and `pending network`, kept its line in `/etc/rc.firsttime`, and the start went on to the sign-in screen ([`i1/sign-in-without-network.png`](./evidence/i1/sign-in-without-network.png)). The next start, the second, with network, ran the script again and it completed without input ([`i1/i-mail.txt`](./evidence/i1/i-mail.txt); the requests of that start, [`i1/next-start-requests.log`](./evidence/i1/next-start-requests.log)). The paths that differ from the uninterrupted run ([`i1/paths.txt`](./evidence/i1/paths.txt)) are package records, logs, the mail queue, relinked programs and libraries, and files with random content. **The other lines of the first start are not repeated.** That the check for firmware and for base patches ran while there was no network is concluded from their place behind the script's line; their output of that start is not stored.

**The completion script at a console** (design item 8 of H-005-01; [`cu`](./evidence/cu/)). This is the path that KOS-ARC-06, section 5.6, gives a user whose session does not start. A new copy was brought to the state of this row after its first start, `pending network`, by a start with the link down. In its next start the link was down until the job began, and the state read `pending network` before the run ([`cu/c-upgrade-before.txt`](./evidence/cu/c-upgrade-before.txt)); then, with the link up, the test user ran `/usr/local/libexec/kulea/kulea-upgrade` through `doas` at the text console, under `script(1)`, as [`65-again.py`](./65-again.py) does it. Against row U-8, run without a terminal: **status 0 and the state `complete` in both**, 253 packages with the same count for each signer, and the same lines of the script and of the apply script. The lines in which `pkg_add` reports how it merges its update sets differ; two runs without a terminal were not compared in that respect. No progress meter is drawn in either. `/etc/rc.firsttime` no longer exists afterwards.

**Power removed during step U2 (I-2, [`i2`](./evidence/i2/)),** at the request for `comp80.tgz`, after `base80.tgz` and the kernels had been sent ([`i2/point.txt`](./evidence/i2/point.txt)). The next start is one of 7.9 with no `/bsd.upgrade`, `/auto_upgrade.conf`, or `/etc/rc.firsttime`. `/home/_sysupgrade` holds the lists, `base80.tgz` and the three kernels with their full sizes, and an empty `comp80.tgz` ([`i2/i2-after-cut.txt`](./evidence/i2/i2-after-cut.txt)). A second run ended with status 0 and **retrieved all 14 files again**, 832,028,761 bytes. By its source `sysupgrade` keeps a file only when its checksum agrees with the list; that the data of the files had not reached the disk is an inference. Every file of the first run had arrived within about a minute before the cut, so that no set could have been on the disk for long. [KOS-ARC-06](../../docs/src/architecture/packages-updates.md), section 5.6, says that step U2 keeps the sets that match; in this one run none did. Besides the files of step U2, the cut left files in `lost+found` of `/usr` and of `/var` and a temporary file of the relinking of the kernel ([`i2/paths.txt`](./evidence/i2/paths.txt)).

**Power removed during step U6 (I-3),** at the 150th request below `packages/amd64` of the path of 8.0, of which a whole run has 333 ([`i3u6`](./evidence/i3u6/)). The case was run twice with the same outcome; the files are of the second run, which kept more. The package at the point differs between the runs, since the order of `pkg_add` does ([`i3u6/point.txt`](./evidence/i3u6/point.txt)).

- The next start checked and repaired the file systems and reached the sign-in screen without input. `messagebus` failed to start. A session was not tried. The capture of the check of the file systems, [`i3u6/file-system-check.png`](./evidence/i3u6/file-system-check.png), is of the **first** run; the second run holds no capture of it. In VT-007, at the same kind of point, the check of the file systems stopped and waited for a person in some repetitions (O-38, O-53); here both starts went on by themselves.
- The script ran step U6 again. `pkg_add` ended with status 1 after warnings of its own and `Can't locate object method "compare" via package "OpenBSD::PackageName::Stem"`. The state stayed `armed` with `pending official-packages`. The following start, that of the job that read the state, gave the same ([`i3u6/i-mail-full.txt`](./evidence/i3u6/i-mail-full.txt)). Two starts were observed, in the run that was kept.
- `pkg_check -n` reports 54 package records without a package name, 1 with a bad packing list, 3 whose name does not match, and 1,291 lines of a file whose checksum does not agree ([`i3u6/i-pkg_check-summary.txt`](./evidence/i3u6/i-pkg_check-summary.txt)). Of the 252 records, 6 carry the signer of 8.0 and 246 none; no record of 7.9 ever has a signer, so this is the number of packages not yet replaced or read, not of damaged ones.

**The script did not reach `complete`.** It is concluded, not observed, that no later start will: what the script needs is a package database that `pkg_add` can read, and nothing in the start repairs it. No repair was tried. This is the damage that VT-007 found for a loss of power during an update of packages (sections 13 to 17; KOS-ARC-06, section 10.5), here at the step of the upgrade that replaces 245 packages.

**Power removed during step U7 (I-3),** at the first request for a package of the series 80 ([`i3u7/point.txt`](./evidence/i3u7/point.txt)). The next start resumed after `official-done` and reached `complete` without input ([`i3u7`](./evidence/i3u7/)). This is one run, at the first request of the series 80, just after the `sync` of the script: the most favourable point of that step.

**What an interrupted first start loses (I-3, both).** `/etc/rc.firsttime` is removed when it has run; the script schedules only itself again. The lines behind it (the installer's mail of the log of the upgrade and of the response file, `fw_update`, the check for base patches) **never run**: `/var/log/ai.log.*` and `/var/log/upgrade.resp.*` stay ([`i3u7/paths.txt`](./evidence/i3u7/paths.txt)).

**Step U4 did not take place (I-4, [`i4-arm`](./evidence/i4-arm/), [`i4`](./evidence/i4/)).** An armed guest of 7.9 got `chmod u-x /bsd.upgrade` before its restart. 7.9 started. `rc.firsttime` ran the line of `sysupgrade`, which **removed the retrieved sets**, and the script, which recorded `not-upgraded`, removed its line, and changed nothing else. `/auto_upgrade.conf`, `/bsd.upgrade`, an empty `/home/_sysupgrade`, and the state file stay; the 252 packages are those of before. A new attempt would, by the source, retrieve everything again; none was made ([`i4/paths.txt`](./evidence/i4/paths.txt), against the state before arming).

### 2.13 Working time (row T-1)

The hours are elapsed hours of the developer role from the start of a part to its report, on 2026-12-29 and 2026-12-30, and include the waiting for guests.

| Part | Rows | Hours |
|---|---|---|
| 1 | K-1, the input list of K-2, the means of installation | 0.8 |
| 2 | K-2, K-3, P-1 to P-3, the two prototypes, the test packages | 1.1 |
| 3 | U-1 to U-7 | 0.4 |
| 4 | U-8 to U-13, M-1 to M-5 | 9.3 |
| 5 | E-1 to E-3 | 2.4 |
| 6 | S-1 to S-4, I-1 to I-4, T-1, the record | 1.6 |

The work after the review of the record (its corrections and the runs added then) is not in these figures.

**A second rehearsal with the files of this task** is estimated at 6 to 8 hours. The runs that count took about 3.5 hours of running time of the guests; the files of 7.9 and 8.0 have to be retrieved and verified (about 2.5 GB), the three series of test keys made and the packages built, and each result read. Part 4 is the measure of what the estimate does not hold: defects of the prototype and of the procedure that were found on the way cost more than half of its time. A new release brings changes of the deviations, of the package set, and of the tools that no estimate from this run covers.

### 2.14 The steps and the outcomes

**The steps U2 to U9** (KOS-ARC-06, section 5.3). Rig figures; they are not requirements of the product. Data is what the guest received. The column without encryption draws on three runs (rows U-2, U-8, and U-11), the encrypted one on the run of row E-2 and on the run that armed it. The end of step U5 is the first request of the completion without encryption and the first package that it wrote with encryption. The words of the column Result are those of the rows.

| Step | Result | Without encryption: duration, data | Encrypted: duration, data |
|---|---|---|---|
| U2 `sysupgrade -n -R 8.0` | Shown | 5.9 s; 832,028,762 bytes | 15.8 s; 832,028,760 bytes |
| U3 the line in `/etc/rc.firsttime` | Shown | not timed; none | not timed; none |
| U4 the upgrade environment and the restart | Shown | 58 s; none | 139 s with the passphrase; none |
| U5 the first start until the completion reaches its first package | Shown | 24 s; none | 92 s with the passphrase; none |
| U6 official packages | Shown, findings; **Shown not to hold** after a loss of power (I-3) | 56 s; 720,449,064 bytes in 388 requests (row U-8) | 101 s; the same files, bytes not captured |
| U7 kulea packages | Shown, a finding | U7 and U8 together 2 s; 2,609,688 bytes in 13 requests (row U-8) | 4 s; the same files |
| U8 configuration | Shown, findings | with U7; none | with U7; none |
| U9 check and record | Shown, findings | 16 s; none | 46 s; none |

**The outcomes of `sysupgrade -n`** (H-005-01, design item 7). "Installed" means here that the upgrade is staged.

| Outcome | Status | What marks it | Told apart by status and text |
|---|---|---|---|
| Installed, restart required | 0 | "Verifying sets.", then "Will upgrade on next reboot" (U-2) | yes; the two outcomes are one for this command |
| Nothing to install | — | not observed | — |
| Failed, nothing changed: list not there | 1 | "Error retrieving …/SHA256.sig: 404 Not Found"; an empty `SHA256.sig` stays (U-3) | yes |
| Failed, nothing changed: only an older list | 1 | "Downloaded release is older than installed system" (U-3) | yes |
| Failed, nothing changed: `/usr` too full | 1 | "sysupgrade: /usr appears too small. …" (S-3) | yes |
| Failed, part retrieved: no room for the sets | 1 | "sysupgrade: Writing base80.tgz: No space left on device" (S-2) | yes |
| Failed, part retrieved: power | none | files in `/home/_sysupgrade`, no `/bsd.upgrade` (I-2) | by the files only |

In every failed line but the last no part of the installed system was changed. After the loss of power, `lost+found` of two file systems and a temporary file of the relinking were left (I-2). The status 1 alone does not say which line it is.

**The outcomes of the completion script.** The texts are those of the prototype. **Run from `/etc/rc.firsttime`, its status is read by nothing**; what tells a person is the console, a mail, and the state file. A status marked with * is read from the script and was not observed, since nothing kept it in that run.

| Outcome | Status | What marks it | Told apart |
|---|---|---|---|
| Installed | 0 | "complete"; state `complete` | yes |
| Nothing to install | 0 * | by the script: no output when the state is `complete` or `not-upgraded`; not observed | **no**, not from a run that did not happen |
| Failed, nothing changed: the upgrade did not take place | **0** * | "the upgrade to 8.0 did not take place; nothing was changed"; state `not-upgraded` (I-4) | by the text, not by the status |
| Failed, nothing changed: no network | 1 * | "no route to … after 60 s"; `pending network` (I-1) | yes |
| Failed, part installed: no room, a refused connection, a missing file | 1 | "packages are left behind"; `pending official-packages` (S-4, 2.9, U-8) | **no**: one text for three causes |
| Failed, part installed: a `quirks` record that is old or cannot be read | 1 * | "quirks is not of the target"; `pending official-packages` (I-3) | from the line above yes; that the records are damaged only in the output of `pkg_add` |
| Restart required | 0 | **nothing**: a running service keeps its old program, and no line says so (U-9) | **no** |

## 3. Environment

The host is that of the record of [VT-032](../vt-032/record.md), section 3. The processor model is not published. Every run of a guest ran under [`guard.py`](../vt-027/guard.py), one guest at a time. The guests have no default route and no name service; every source is the service of the rig with files of the local copy.

| Guest | What it is | State, SHA-256 of image and variable store |
|---|---|---|
| `vt008-p` | 7.9 with all base patches, the profile, the test packages, and the deviations | `a89fa7661abf4974d43d8d74596c5842eaeb04440feb56e0a5ebbfa252d27bee`, `f16bfdd0decd42b4722bdb5dfed8c283aee0ad1edb3f5bda15c2203bd15b3b3e` |
| `vt008-a` | `vt008-p` armed, with the line of the completion script | `bc3695bbdecb5176a6d14363078daa474642c0f1043b021be608c1b77c9f8519`, `d7b49d1ea76a9ccc9f6ee4b74ea4d7133f05eafca281aeccd192c7a81e701951` |
| `vt008-h` | `vt008-p` armed, without that line | `e4eead0ec1ff9f2b1bd7b2762ead3e82a9e982075b067abd4365aa9cf23507b5`, `d7b49d1ea76a9ccc9f6ee4b74ea4d7133f05eafca281aeccd192c7a81e701951` |
| `vt008-e` | as `vt008-p`, installed with disk encryption | `caf5a8053dec2bb41e292693dc81c8414578725693fe1d43c8d3541d7909aaf2`, `0889af45401a8042d4d38e83a0b181138e51a5177cf7b1c93dd98eab2e6611f7` |
| `vt008-b` | build guest of 8.0, a copy of `vt032-build`; it holds the private test keys and is deleted when the Handoff is closed | `b45b882f5771609aab27a0debe3a5faa1505e67fd3055d68f85aafae89b9a030`, `29d93748be86e359e9e356f8d99371fc2db3140b46af92ec5d4c720a807860e7` |
| `vt008-b9` | build guest of 7.9, a copy of `vt008-p` before its base patches, its packages, and its deviations | `8c0ab0512d937541a9de1cdec30a56e453bdcb1a99d52f7d38b70cf3c8bcf50d`, `8b1c8cf1bd79a267e7604fccb56c702f58bd26101135ba70351c6c2c7532330c` |

The other guests are copies of these for one group of rows, among them `vt008-hu` (`vt008-h` after the start that ran the upgrade, the completion held back). Accounts and passphrase (test data): `root` with `rig-root-password`, `tester` with `rig-user-password`, the disk passphrase `rig-disk-passphrase`. After the deviations are applied the password of `root` is disabled (DEV-08).

The conditions of a command are those of H-005-01, design items 4 to 6, as in the record of [VT-007](../vt-007/record.md), section 3.2.

At the closing, the public test keys and the signed test packages in the work area are deleted with the guests.

## 4. Artifacts

| Path | What it is |
|---|---|
| [`source/`](./source/), [`ports/`](./ports/) | the two prototypes and the test ports |
| [`10-install.py`](./10-install.py), [`setup-guest.sh`](./setup-guest.sh), [`agent.sh`](./agent.sh) | installation and preparation of a guest |
| [`20-inputs.sh`](./20-inputs.sh), [`21-list.py`](./21-list.py), [`32-serve.py`](./32-serve.py), [`40-build.py`](./40-build.py) | inputs, their lists, what the service offers, the test packages |
| [`30-guests.py`](./30-guests.py), [`common.py`](./common.py), `job-*.sh` | the guests, their states, what the host files share, and the jobs of the rows |
| [`50-evidence.py`](./50-evidence.py), [`85-paths.py`](./85-paths.py) | evidence of a run; paths that differ between two measurements |
| [`60-boot.py`](./60-boot.py), [`80-interrupt.py`](./80-interrupt.py) | a start watched by the screen; a removal of power |
| [`70-measure.py`](./70-measure.py), [`75-u12.py`](./75-u12.py) | the measurement of VT-044 on these guests and its summary |
| [`55-cert.py`](./55-cert.py), [`65-again.py`](./65-again.py) | the certificate bundles; the start read again and the runs at the console |
| [`evidence/`](./evidence/) | one directory for a run or a row |

The keys, packages, sets, disk images, and measurements stay in the work area.

## 5. Procedure

All commands from the top of the repository; `python3 -I -B validation/vt-008/…`, a run of a guest through `guard.py`. `job` and `stage` of `30-guests.py` take the limit of the run in seconds as their last argument; the table leaves it out.

| Rows | Commands |
|---|---|
| K | `20-inputs.sh list`, `add`, `fetch`, `accept`; `30-guests.py make-b`; `job vt008-b k1`, `k2`. For the files of 8.0 that the local copy lacked ([`inputs-80.txt`](./evidence/inputs-80.txt)): `22-packages.sh missing` of VT-032; `20-inputs.sh add80`, `stable80`, `record80` |
| P | `10-install.py vt008-p 79`; `30-guests.py record`, `setup`, `copy vt008-p vt008-b9`; `job vt008-b keys`, `sign79`, `p3`; `stage vt008-b9 build79`; `stage vt008-b build`; `40-build.py`; `32-serve.py`; `stage vt008-p p1`, `p2` |
| U-1 to U-7 | `30-guests.py job vt008-p u3`, `u4k`; `copy` and `stage … u2` or `u2h`; `60-boot.py … 1 3600`; `30-guests.py job … after`, `u7` |
| U-8 to U-13 | `30-guests.py stage … u8`; `60-boot.py` on an armed copy; `30-guests.py job … u11`; `70-measure.py`; `70-judge.py` of VT-044; `75-u12.py` |
| M | `30-guests.py stage … m2arm`, `m45arm`; `60-boot.py`; `30-guests.py job … mread`, `m`, `mmade` |
| E | `10-install.py vt008-e 79 encrypt`; then as above, `60-boot.py … encrypted` |
| S | `30-guests.py job vt008-p s2`, `s3`; `job vt008-hu s4` |
| I | `60-boot.py … nolink`; `30-guests.py stage … i4arm`; `80-interrupt.py i2`, `i3u6`, `i3u7`; `30-guests.py job … iread` |
| U-6, U-9, U-11 read again | `65-again.py start`; `30-guests.py copy vt008-p vt008-r2`, `stage vt008-r2 rcl`, `u2`; `65-again.py start vt008-r2` |
| the runs at the console | `65-again.py console vt008-p cs`; `console vt008-hu cm`; `30-guests.py copy vt008-a vt008-c1`; `60-boot.py vt008-c1 c1 1 3600 nolink`; `65-again.py console vt008-c1 cu nolink` |
| every run | `50-evidence.py NAME RUN`; `85-paths.py`; `55-cert.py` |

**Files of evidence that no committed file writes:** the screen captures (copied from the directory of a run); the three `times.txt` (written by hand from the log of the rig, the requests, and the times of files in the guest); the three `point.txt` (the line of the log of the rig that names the point of the cut); `i3u6/i-pkg_check-summary.txt` (counts of the lines of the output by kind); `install-p/first-start.txt` (the serial log of that start); `e1/disks.txt` (lines of the output of the job of row K-3 on that guest); `i1/next-start-requests.log` (the log of the requests of that start).

## 6. Observations

They are with their rows, in sections 2.1 to 2.14.

## 7. Differences from the Handoff

1. **The wait for the network** of the completion script waits for a route to the address of the service in place of a default route, which the guests do not have. A file of the test turns this on.
2. **The made case** of rows M-1 and M-2 (section 2.9).
3. Rows M-4 and M-5 share one guest.
4. **The states were built three times**, after two defects of the completion script (section 2.7, with the table of which evidence is of which).
5. **The local copy was completed three times**, during rows U-4, U-7, and U-8. Five packages that the mirror had built again did not enter it; they were verified against the list that the mirror serves and offered beside it (section 2.6).
6. **The signed lists of 7.9 and `install79.img` were also verified on the host**, with the keys of 7.9 from the verified sources of 8.0, besides the verification in the guest.
7. **Priority of retrievals** (section 10, item 4): the retrieval of the 334 files of 7.9 ran at the lowest processor and disk priority; the later retrievals of added files, of 7.9 and in part of 8.0, ran without that.
8. **Files of the rig and of earlier tasks:** [`agent.sh`](./agent.sh) is a changed copy of the file of VT-015, and functions of the rig are replaced at run time ([`common.py`](./common.py), [`70-measure.py`](./70-measure.py), [`60-boot.py`](./60-boot.py), [`65-again.py`](./65-again.py)). No file of the rig or of an earlier task is changed.
9. **More armed states than one for each guest** (rows U-7, M, and I-4).
10. Twelve packages were listed after the retrieval had begun; the data of steps U6 and U7 were not captured on the encrypted guest; the watcher did not see the state `kulea-done`; the console of the upgrade environment is in chosen captures only.
11. **Request logs stored without their times:** those of the encrypted guest, of the rows I, of `after`, `keys`, `mread`, `p3`, `s2`, and `s4`, of the failed runs stored as evidence except `u8-short` and `m45-refused`, and of the runs added after the review (`r`, `r2`, `cs`, `cm`, `cu`). The durations of the encrypted guest are from its own clock.
12. Row I-3 at step U6 was run twice, the second time with a job that keeps more.
13. The output of `pkg_check` of row I-3 is stored as a summary: it holds bytes of damaged files.
14. The list of paths that differ of row I-3 at step U6 is condensed: with 33,565 paths it exceeds the size that a file may have. The paths outside `/usr/local` and `/var/db/pkg` are listed, those inside are counted by directory; the whole list is in the work area.
15. **A contradiction of the Handoff** (design item 3), an error of the Handoff and not of the run: it asks for the packages of the profile as VT-015 lists them and says that no application of ADR-0030 is installed. That list holds `firefox-esr`, `mpv`, `vlc`, and `parole`. The list was followed.
16. **The runs added after the review.** The read in the start of the upgrade had the second disk of the rig in the machine during the upgrade environment (row U-6). The first run of `sysmerge -b` at the console did not take place: a letter of the account name was typed twice, the sign-in failed, and the run ended at its limit of 1800 s. It was repeated. The order of `rc.local` was read on one more copy, `vt008-r2`, a copy of `vt008-p` with one line added to `/etc/rc.local` and then armed.

## 8. Limits

- A virtual machine with one disk, firmware, and network adapter; no hardware, and no firmware package that has to be retrieved.
- One run for a case, except where a section says otherwise. Durations are rig values under conditions that differ from run to run.
- A removal of power is the end of the virtual machine; the write cache of a drive is not modelled. Points outside the fixed list are not covered, among them the upgrade environment (VT-006).
- What `/` and `/usr` hold while the upgrade environment writes is not measured.
- Two test packages stand for the packages of kulea OS; the package set is the profile of VT-015.
- After the loss of power in step U6 no session was tried and no repair. The recovery after an interrupted release upgrade is established by VT-006.
- The sessions of the upgraded system are not compared with those of a new installation.

## 9. Proposed consequences

A number that is not used was withdrawn.

| No. | For | Proposal |
|---|---|---|
| 1 | KOS-ARC-06, sections 5.6 and 10.5; FR-UPD-013 | "Every state has a transition toward completion that needs no manual repair" does not hold after a loss of power in step U6. State what the product offers then (row I-3; VT-007, sections 13 to 17) |
| 2 | KOS-ARC-06, section 5.4, item 6 | No unchanged package of an upgraded 7.9 carries a signer of the target series, so the check as written cannot pass; a check by signer and name passes a system whose rebuilt packages were left. State a rule that can be met and that finds them (U-8, U-10) |
| 3 | KOS-ARC-06, section 5.4, item 2 | The start of the completion script must not depend on the script having run so far: one that fails before it schedules itself is, by `/etc/rc`, not run again (section 2.7, defect 1; concluded) |
| 4 | KOS-ARC-06, section 5.4, item 2 | An interrupted first start loses every line behind the script's, among them `fw_update` of the new release; without network they are, by their place in the file, run once and not repeated. Say who does that work then (I-1, concluded; I-3) |
| 5 | KOS-ARC-06, section 5.6; KOS-ARC-08, section 3 | Record why a step is pending: no room, a failed retrieval, and a missing file give one state (rows S-4, U-8, M-2, M-4) |
| 6 | KOS-ARC-06, section 5.2 | `/usr/local` needed 600,808 KiB at its largest for this working set, and `pkg_add` fails part way when it lacks it: the helper's check before arming must use a figure with room to spare. `/home` needed 813,154 KiB (S-1, S-4) |
| 7 | KOS-ARC-06, section 5.6, first line | After a loss of power in step U2 no retrieved set was kept (one run, I-2) |
| 8 | KOS-ARC-06, section 5.6, fourth line | When U4 does not take place, the line of `sysupgrade` removes the sets, and `/bsd.upgrade` and `/auto_upgrade.conf` stay. A new attempt retrieves again; say whether the script removes the two files (I-4) |
| 9 | KOS-ARC-06, sections 4.5 and 5.4 | A service that runs during the package step keeps its old program. In the start of the upgrade the services of packages start after the script, so that the new program runs (U-6, U-11); where the script is run in a running system, as section 5.6 lets the user do, it does not (U-9). Say that the script restarts the service, or that its result asks for a restart |
| 10 | KOS-ARC-06, section 5.2 | The section already announces a passphrase prompt at each restart. Add, for the user guide to come, that behind the second prompt the new release is installed and the completion waits (E-2) |
| 11 | KOS-ARC-06, section 5.5, item 4 | The record of a file that was not merged holds its path only; the new version lies in a directory in `/tmp` with a random name. Say that the script keeps the new version (M-1, M-4) |
| 12 | KOS-ARC-06, section 5.4 | The reports of the upgrade arrive as mail in the mailbox of the first account. Say where the product reads them (U-6) |
| 13 | KOS-ARC-02, section 6.3, DEV-05 | The keys of earlier releases of OpenBSD stay after an upgrade; "replaced" is not what happens (M-3) |
| 14 | KOS-ARC-06, section 5.2, and the mirror of the product | An upgrade needs every package of its set, also those whose version does not change, and `INSTALL.amd64` of the target release: one missing file left 108 packages behind (U-4, U-8) |
| 16 | KOS-ARC-06, section 5.4, item 3 | State the length of the wait for the network, and that it applies at each of the two starts of the script (I-1) |
| 17 | KOS-ARC-06, section 5.4, item 4, and section 6.2, items 2 and 4 | The documents give the repository as one path with the release as an expansion. The prototype named the target series in a file of its own, so the path of the documents was not run in an upgrade: whether it leads the script of the series before to the packages of the target is open (U-9) |
| 18 | KOS-ARC-08, section 6.4, DEV-01 | Name the file that is "the ruleset of the baseline release" (P-2) |
| 19 | KOS-ARC-08, section 6.3 | Say how the mode `update` knows a new entry from one never applied, what "the default changed in this version" means, and keep or change "the paths of both default copies" (row M-5) |
| 20 | KOS-ARC-08, sections 6.3 and 6.4 | For the mode `update`, rule 3 replaces through the sequence of section 4.2, which activates the change; the prototype does not load. For the mode `install`, say whether a replaced ruleset is loaded (P-2, U-10) |
| 21 | KOS-ARC-08, section 6.4, DEV-08; KOS-ARC-05, section 3.5, step 6 | The first says "when an administrator account exists", the second "the account that the installer created". Define the account whose existence permits disabling the password of `root` (P-2) |
| 22 | KOS-ARC-06, section 10.2, item 1 | The item reads the output and not the status. Say which lines of the output count (U-10) |
| 23 | KOS-ARC-06, section 5.5, item 3 | The list of files that `sysmerge` leaves is not the list of files that an administrator edited: a file that a base patch changed is in it (rows U-10, M-1) |
| 24 | KOS-ARC-06, section 5.4 | An upgraded system keeps packages that a new installation of the target does not have; say whether they are named to the user or removed (row U-8) |
| 25 | KOS-ARC-06, section 5.5, item 2 | The ruleset of the target series reaches the system in step U7, through the package, not in step U8 (U-10) |
| 26 | ADR-0017, section 6, item 6 | In this upgrade the pending state of `/etc/pf.conf` did not arise without DEV-09, because its reference is the same in both releases; in the made case with a changed reference it arose and stayed. Proposed: the entry is kept, since the absence here says nothing about a release that changes the file (M-1, M-2) |
| 27 | KOS-ARC-06, section 5.6 | The prototype ends with status 0 when the upgrade did not take place (by its code; the status of that run was not kept). The section names no status: say what a caller reads (I-4) |
| 29 | KOS-ARC-02, section 5, step 8; ADR-0002, section 8, item 2 | The base conformance test does not pass on the upgraded system: it has no rules for the objects of packages and deviations, it takes the root disk for `sd0`, and it reports 88 files of the previous release. Say what "passes on the upgraded systems" means (U-12, E-3) |

## 10. Coverage

| Subject of KOS-PMG-04 and of the Handoff | Rows | Open |
|---|---|---|
| Inputs and keys of the previous release | K-1 to K-3 | |
| A completed upgrade without and with disk encryption | P-1 to P-3, U-1 to U-13, E-1 to E-3 | the upgrade environment as it stands (VT-006) |
| `sysmerge` for each entry of the deviation register; its report | M-1 to M-5 | |
| The package update, and the state between the restart and its end | U-7 to U-9 | |
| The completion script at the first start | U-10, U-11 | |
| Elapsed time and free space, a full download file system | S-1 to S-4, U-11, E-2 | the space during the upgrade environment |
| Refusals and interruptions | I-1 to I-4, U-3, S-3 | VT-006: the recovery after the loss of power in step U6; a loss of power between the end of step U2 and the restart (KOS-ARC-06, section 5.6, second line), which no row covers; a loss of power in the upgrade environment |
| Working time | T-1 | |

## 11. Decisions

The choices that the prototypes make where the documents leave a matter open are stated in the head of each ([`kulea-upgrade`](./source/kulea-test-config/kulea-upgrade), [`kulea-apply`](./source/kulea-test-config/kulea-apply)). None of them is a decision of the product.

The architecture role reviewed the proposed consequences on 2026-12-30, and version 0.20.0 of the project enters the result in the documents. No decision on the design of the product is among them (RFC 005, section 3): what stays open is listed as the matters 8, 10, and 14 of KOS-PMG-02, section 7, for gate G1.

In the table, "Taken" means that the document now says what the proposal asks. "Recorded" means that the document states the finding and that the question stays open. "No change" is followed by its reason.

| Proposed consequence | Result |
|---|---|
| 1 | Recorded: KOS-ARC-06, sections 5.6, 10.5, and 11, and KOS-SEC-04, section 6.7. FR-UPD-013 is not changed. What the product offers is matter 8. The recovery after an interrupted upgrade is the subject of VT-006 |
| 2, 3, 4, 5, 12, 24 | Recorded: KOS-ARC-06, section 5.4. Open: matter 14 |
| 6 | Taken: KOS-ARC-06, section 5.2, and the header of ADR-0013 |
| 7, 8 | Recorded: KOS-ARC-06, section 5.6. Whether the script removes the two files is left to the specification of the completion script |
| 9 | Recorded: KOS-ARC-06, section 5.4. Open: matter 10 |
| 10 | Taken: KOS-ARC-06, section 5.2 |
| 11 | Recorded: KOS-ARC-06, section 5.5. Open: matter 14 |
| 13 | Taken: KOS-ARC-02, section 6.3 |
| 14 | Taken: KOS-ARC-06, sections 5.3 and 5.4 |
| 16 | Recorded: KOS-ARC-06, section 5.4. The length of the wait is a point of the specification of the completion script |
| 17 | No change. The path of the documents was not run in an upgrade; the next rehearsal runs it |
| 18, 19, 20, 22, 27 | No change with this version. They are points of the specification of the apply script, of the completion script, and of the helper, which are written with those components; the validation report (BL-010) lists them |
| 21 | Recorded: KOS-ARC-08, section 6.4. Open: matter 14. With this version KOS-ARC-05, section 3.5, says that the apply script, which the site script runs, writes the interface files and disables the password of `root` |
| 23, 25 | Taken: KOS-ARC-06, section 5.5, and KOS-ARC-08, section 6.6 |
| 26 | Recorded: the header of ADR-0017. The entry DEV-09 stays in the register, and gate G1 decides it with the ADR |
| 29 | Recorded: KOS-ARC-02, section 5, and the headers of ADR-0001 and ADR-0002. Open: matter 14 |
