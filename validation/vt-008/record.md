# VT-008 Release upgrade rehearsal

| Item | Value |
|---|---|
| Task | VT-008 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3.2) |
| RFC and Handoff | [RFC 005](../../rfcs/accepted/005-updates-upgrade-repository-offline-packages.md); [H-005-05](../../rfcs/handoffs/005-updates-upgrade-repository-offline-packages/H-005-05-release-upgrade-rehearsal.md) |
| Date | From 2026-12-29. The clock of the guests reads UTC. |
| Releases | OpenBSD 7.9 with its base patches, upgraded to OpenBSD 8.0, amd64 |
| Carried out by | The developer role |
| State | **In progress.** Rows without a result are not yet run |
| Result | None yet |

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
| U-1 | prerequisites of the upgrade | Shown | `/usr` at 41 % of the limit of 90 %; 8.4 GiB free in `/home`, 2.0 GiB in `/usr/local` |
| U-2 | `sysupgrade -n -R 8.0` as a daemon runs it | Shown | Status 0; 14 requests, 832,028,762 bytes; prepares the next start, changes nothing of the installed system |
| U-3 | the list of 8.0 cannot be retrieved | Shown | Status 1 with `-R` and without it; without `-R` it takes the 7.9 list and refuses it as older |
| U-4 | the start of the completion script appended | Shown | Appended after the one line of `sysupgrade`; with `-k` the file does not exist |
| U-5 | the restart into the upgrade environment | Shown | It ran `/bsd.upgrade` without input, installed the sets, and restarted by itself; nothing was asked |
| U-6 | the order at the first start of 8.0 | Shown | `sysmerge -b`, then the network daemons, then `rc.firsttime`; the mails of all four went to the first account |
| U-7 | the new base system with the completion held back | Shown, a finding | The session of the desktop starts and the test daemon runs on 7.9 packages; a dry update of the packages fails, the real one does not (U-8) |
| U-8 | step U6, the official packages | Shown, a finding | With every file of the path present: status 0; 245 replaced, 1 added, 5 kept, none without a version in 8.0. **With one file missing, 113 of 251 stayed at 7.9** |
| U-9 | step U7, the kulea packages | Shown, a finding | 80.0.0 and 0.2.0 installed, signed by the key of the series 80. The running test daemon **stays the old program** until it is restarted |
| U-10 | steps U8 and U9 | Shown, findings | Complete; the next run was scheduled before the first change and removed at the end. 5 packages carry no signer and pass only by a rule of the prototype |

### 2.1 Inputs of OpenBSD 7.9 (rows K-1, K-2)

The list and its size were written before the retrieval: [`inputs-list.txt`](./evidence/inputs-list.txt), 334 files, 2,450,223,026 bytes. Twelve packages were added after it, 74,322,920 bytes, listed in [`inputs-list-added.txt`](./evidence/inputs-list-added.txt). [`inputs.txt`](./evidence/inputs.txt) names every file with its size, its SHA-256, and the result.

**The packages of 7.9 ask for more than the packages of 8.0.** `mpv` of 7.9 needs `yt-dlp`, which needs further packages down to `deno`; the system of VT-015 on 8.0 holds none of them. The twelve added packages are this chain. What becomes of them in the upgrade is the subject of row U-8.

### 2.2 The system before the upgrade (rows K-3, P-1, P-3)

**The guest `vt008-p`** was installed from `install79.img`, verified against its signed list, without any input ([`install-p/first-start.txt`](./evidence/install-p/first-start.txt): release, filesystems, and disklabel of the automatic layout on a disk of 40 GiB). One change serves the rig: the agent of the task and the line of `/etc/rc.local` that starts it. The guest has no default route and is given none ([`p1/routes.txt`](./evidence/p1/routes.txt)).

**Keys (K-3).** The installed 7.9 already holds the four public keys of OpenBSD 8.0 ([`p1/signify-installed.txt`](./evidence/p1/signify-installed.txt)), so the upgrade of the base system needs no key from elsewhere.

**Base patches and packages (P-1).** `syspatch` installed the 77 patches of 7.9 in one run and relinked the kernel ([`p1/syspatch-1.out`](./evidence/p1/syspatch-1.out)). `pkg_add` installed `xfce mousepad py3-atspi firefox-esr mpv vlc parole xfce4-power-manager xfce4-xkb` under the names that 8.0 uses; no name of the profile had to be replaced. The files of the profile of VT-015 were unpacked below `/`; its service settings are left to the apply script.

Against the list of packages of VT-015 on 8.0: **13 packages exist only on 7.9** (the `yt-dlp` chain of section 2.1 and `libnettle`), one only on 8.0 (`nettle`), 113 have another version, and 122 have the same name.

Space used after P-1, in KiB ([`p1/df-profile.txt`](./evidence/p1/df-profile.txt)):

| Filesystem | Used | Available |
|---|---|---|
| `/` | 134,836 | 824,116 |
| `/usr` | 1,578,120 | 2,289,884 |
| `/usr/local` | 2,549,564 | 2,100,054 |
| `/var` | 114,116 | 3,152,712 |
| `/home` | 18 | 8,879,988 |

**Reference ruleset (P-3).** The `/etc/pf.conf` of `/var/sysmerge/etc.tgz` is the same file in 7.9 and in 8.0. A changed `/etc/pf.conf` of the project therefore does not by itself become a pending change in this upgrade; row M-2 produces that case.

### 2.3 The deviations on 7.9 (row P-2)

The test packages `kulea-test-config-79.0.0` and `kulea-test-daemon-0.1.0` installed on 7.9 from the repository of the series 79, after the job had placed the public test key of that series in `/etc/signify`, where the installer of the product would place it. The daemon was built on 7.9 ([`build79`](./evidence/build79/)) and signed on the build guest. Then the apply script of the package ran in the mode `install` and in the mode `check` ([`p2`](./evidence/p2/)); both ended with status 0, and the result below is what the files held before and after.

| Entry | What mode `install` did | Test content in place of the product's |
|---|---|---|
| DEV-01 `/etc/pf.conf` | Replaced, because the file was the ruleset of the release; mode 0600. Not loaded | A test ruleset: the rules of the default ruleset of the release, with its first line, under a comment of this task |
| DEV-02 services | `sshd` set off (the installer had already set `sshd_flags=NO`); `apmd`, `messagebus`, `xenodm`, and the test daemon enabled; the flags of `xenodm` set | The test daemon stands for the Privileged Helper; `hotplugd` is not enabled; `apmd` gets no flags |
| DEV-03 `/etc/login.conf.d/kulea` | Installed | The limits of KOS-SEC-03, section 2.2 |
| DEV-04 `/etc/doas.conf` | Installed, mode 0640 | |
| DEV-05 keys | Not by the script: the sample files of the package. The key of 79 was there before, that of 80 came with the package | Test keys |
| DEV-06, DEV-07 hooks | Not by the script: the sample files of the package | Scripts that only write a line |
| DEV-08 root password | Disabled with `usermod -p`, **on the condition** that an account of the group `wheel` other than `root` has a password field that does not begin with `*`; here `tester` | |
| DEV-09 `/etc/sysmerge.ignore` | Created with the line `/etc/pf.conf`, because the file was absent | |
| Interface files | `/etc/hostname.vio0` existed, written by the installer with `inet autoconf` and `inet6 autoconf`: content kept, mode 0640. The only Ethernet interface attached was `vio0` | |

The service rules of rule 3 of KOS-ARC-08, section 6.3, are left out of the prototype.

**What 7.9 records of a signature.** All 252 installed packages have a line `@digital-signature` with a date, and **none has a line `@signer`** ([`p2/signature-record.txt`](./evidence/p2/signature-record.txt)). The signer name is in the installed record of 8.0 (VT-007, O-17). A check of signers therefore cannot tell on 7.9 which key signed an installed package.

### 2.4 The prototypes

The apply script and the completion script are [`source/kulea-test-config/kulea-apply`](./source/kulea-test-config/kulea-apply) and [`kulea-upgrade`](./source/kulea-test-config/kulea-upgrade); the head of each states the choices made where the documents leave a matter open. The test ports are in [`ports/`](./ports/).

### 2.5 Before the restart (rows U-1 to U-4)

**Prerequisites (U-1, [`u2/job.txt`](./evidence/u2/job.txt)).** `/usr` is at 41 %; `/home` has 8,879,988 KiB free and `/usr/local` 2,099,564 KiB.

**Step U2 (U-2, [`u2`](./evidence/u2/)).** `sysupgrade -n -R 8.0`, without a terminal, ended with status 0 after 5.9 s (the rig: the source is on the host) and wrote nothing to standard error. It retrieved the signed list, `BUILDINFO`, `INSTALL.amd64`, and twelve sets and kernels, 832,028,762 bytes. It left:

| Path | Owner and mode | Content |
|---|---|---|
| `/home/_sysupgrade` | `root`, 0755 | the files retrieved, each 0644, about 813 MB |
| `/bsd.upgrade` | `root`, 0700 | the installation kernel of 8.0 |
| `/auto_upgrade.conf` | `root`, 0644 | the three answers for the upgrade environment |
| `/etc/rc.firsttime` | `root`, 0644 | one line that removes the retrieved files |

20 paths differ ([`u2/paths-u2-a-u2-b.txt`](./evidence/u2/paths-u2-a-u2-b.txt)): these, `/var/log/messages`, and `/bsd`. The change of `/bsd` is the relinking of the kernel after the start of the guest and also appears in the run of U-3. The call of `fw_update` that `sysupgrade` makes, run again by itself without a route to its host, printed `add none; update none` with status 0 after 0.1 s; whether a system with a driver that wants firmware would wait is not determined.

**The local copy lacked `INSTALL.amd64` of 8.0** when row U-4 ran first: `sysupgrade` asks for it with the sets and ends when it cannot get it. It was added, verified against the signed list ([`inputs-80.txt`](./evidence/inputs-80.txt)). A medium or mirror of the product must hold it.

**The list of 8.0 is not there (U-3, [`u3`](./evidence/u3/)).** With `-R 8.0`: status 1, `Error retrieving …/8.0/amd64/SHA256.sig: 404 Not Found`, and an empty `/home/_sysupgrade/SHA256.sig` stays. Without `-R`: the tool goes on to the list of 7.9, verifies it, and ends with status 1, `Downloaded release is older than installed system`; `BUILDINFO` and `SHA256` of 7.9 stay. Neither run made `/bsd.upgrade`, `/auto_upgrade.conf`, or `/etc/rc.firsttime`.

**Step U3 (U-4, [`u4k`](./evidence/u4k/)).** After `sysupgrade`, the state file (`target 8.0`, the repository of the series 80, `step armed`) was written and the line of the completion script was appended to `/etc/rc.firsttime`. With `-k`, `sysupgrade` writes no `/etc/rc.firsttime`; a script that appends to the file creates it.

### 2.6 The restart and the first start (rows U-5 to U-7)

The guests of these rows are copies of the state before the restart, in the variant in which **the line of the completion script was not appended** ([`job-u2h.sh`](./job-u2h.sh)). It cannot be taken out later, because every start of an armed disk runs the upgrade.

**The upgrade environment (U-5).** The boot loader started `/bsd.upgrade` by itself. The installer of 8.0 checked the file systems, took its answers from `/auto_upgrade.conf`, among them `Continue without verification = yes` for the sets that `sysupgrade` had verified, installed them, ran `fw_update` (`add none; update none`), relinked the kernel, and restarted. **No key was pressed and nothing was asked.** The machine restarted 56 s after its start, and the sign-in screen stood 83 s after it (rig figures, [`u5/times.txt`](./evidence/u5/times.txt); the screen at the end of the environment: [`u5/upgrade-environment-end.png`](./evidence/u5/upgrade-environment-end.png); the installer's own log: in [`after/after-mail.txt`](./evidence/after/after-mail.txt)).

**The first start (U-6).** The order on the console ([`u5/first-start.png`](./evidence/u5/first-start.png)) is that of `/etc/rc`: `rc.sysmerge` (`sysmerge -b`), the network daemons, `rc.firsttime`; after it, by the source, the package services, `rc.local`, and `xenodm` among the last. `rc.firsttime` held the line of `sysupgrade`, which removed the retrieved files, and the lines that the installer appended: `fw_update` and a check for patches, which named 30 patches of 8.0. Nothing of it is left afterwards ([`after/after-files.txt`](./evidence/after/after-files.txt)).

**Where the outputs arrive.** `/etc/rc` mails them to `root`, and the installer had made `root` an alias of the account that it set up: the response file, the log of the upgrade, the output of `rc.sysmerge`, and that of `rc.firsttime` **arrived in the mailbox of the first user**, not in one that an administrator or a service of the product reads. The report of `sysmerge -b` names one unhandled file, `/etc/ssl/cert.pem`, and five updated ones; `/etc/pf.conf` is not in it.

**The system with the packages of 7.9 (U-7, [`u7`](./evidence/u7/)).** The running release is 8.0. The test daemon runs. `xenodm` shows the sign-in screen, and after sign-in `xfce4-session` of the account and the programs of the session run; the panel appears. The session log holds warnings, among them `gst-plugin-scanner: /usr/lib/libLLVM.so.10.0: undefined symbol 'getexecpath'`; it is not compared with a session on 7.9. `mousepad --version` of 7.9 runs. `pkg_info` lists 252 packages. `/etc/signify` holds the keys of 72 to 81 of OpenBSD and the test keys of 79 and 80.

**A dry run of the update fails.** `pkg_add -n -u` ended with status 1 after 19 s: `Can't install … because of libraries` for 47 packages or sets, then `Couldn't install` with the whole set of the desktop, `glib2-2.88.4` among it. **The real run of row U-8 does not fail**, and the dry run, repeated with the local copy completed (section 2.7), failed as before, with no file of the path missing. A dry run does not predict the update here.

**The local copy was not complete for the upgrade.** The first dry run asked for 18 files of 8.0 that the local copy lacked: 13 packages of the release, which were added from the signed list of the release, and 5 updated packages that **the mirror had built again** since the list of the local copy was retrieved, so that they did not agree with it. These 5 were verified against the list that the mirror serves now, whose signature was verified with the package key of 8.0 ([`inputs-80.txt`](./evidence/inputs-80.txt)). The figures above are of the run after the additions.

### 2.7 The completion (rows U-8 to U-10)

The guest of these rows is a copy of the state after the restart with the completion held back (section 2.6). The completion script was started once, by hand in the place of `/etc/rc.firsttime`: as root, in the login class `daemon`, without a terminal. A watcher beside it kept the state file, the lines of `/etc/rc.firsttime`, and the space of every file system, at each change of the state and once a second ([`job-u8.sh`](./job-u8.sh), [`u8`](./evidence/u8/)). Step U8 and U9 are run by the script of the series 80, which step U7 installed. The run ended with status 0 and the state `complete`.

**Duration (rig figures).** 73 s for the whole script (three passing runs: 73 to 79 s). In the run of the evidence: U6 about 55 s; U7 and U8 together about 3 s; U9, mostly `pkg_check`, about 17 s. The durations of the steps come from the times of the state changes and are accurate to a few seconds.

**Requests.** 401 requests, 723,058,752 bytes ([`u8/u8-run.net`](./evidence/u8/u8-run.net)): step U6 from the path of the release 397 requests and 723,041,097 bytes; step U7 from the repository of the series 80 4 requests and 17,655 bytes.

**Space**, in KiB. The largest value is the largest of the samples, taken once a second.

| File system | Before | After | Largest |
|---|---|---|---|
| `/usr/local` | 2,550,054 | 3,018,672 | 3,150,862 (600,808 over the value before) |
| `/var` | 18,534 | 18,874 | 18,894 |
| `/home` | 20 | 20 | 20 |
| `/usr` | 1,937,550 | 1,694,734 | 1,937,550 |
| `/` | 101,196 | 133,884 | 133,886 |

The changes of `/usr` and `/` happened in the first seconds of the run, before the first write to `/usr/local`. They are not attributed to the script; what made them was not looked into.

**The official packages (U-8).** 252 packages were installed before (250 official, 2 of kulea) and 253 afterwards. Of the 250 official ones, 134 were replaced under a new version, 111 were replaced under the same name, and 5 were not replaced: `hicolor-icon-theme-0.18`, `mozilla-dicts-en-GB-1.3p1`, `p5-MIME-Base32-1.303p0`, `p5-Regexp-IPv6-0.03p0`, `poppler-data-0.4.12`. 1 package was added (`nettle`). **No package of the profile is without a version in 8.0**, so nothing remains to be named. 246 packages carry the signer `openbsd-80-pkg` afterwards.

**The kulea packages (U-9).** `kulea-test-config-80.0.0` and `kulea-test-daemon-0.2.0` were installed by `pkg_add` from the repository of the series 80, with the key of that series that the package of the series 79 had brought; both carry `kuleatest-80-pkg`. **The test daemon that runs is still the program of 0.1.0**: the same process before and after, and the file that it executes is no longer the installed one ([`u8/u8-daemon.txt`](./evidence/u8/u8-daemon.txt)). `pkg_add` restarts no service. In the sequence from `/etc/rc.firsttime` the services of packages start after the script; row U-11 looks at that.

**Configuration, check, and record (U-10).**

- **The next run.** The script added its line to `/etc/rc.firsttime` within the first seconds, before `/usr/local` changed, and the line was gone when the state was `complete`.
- **The state file** read `armed`, `official-done`, `config-done`, `complete` at the changes that the watcher saw. `kulea-done` lasted less than the interval of the watcher; the output of the script names it ([`u8/u8-run.out`](./evidence/u8/u8-run.out)).
- **The apply script in the mode `update` runs twice**: at the end of the update of the package in step U7, as [KOS-ARC-08](../../docs/src/architecture/configuration.md), section 6.2, item 4, asks, and again in step U8. The first run replaced the default in `/etc/pf.conf`; the second found every entry in place. The ruleset of the series 80 is therefore in the file before step U8 begins.
- **`sysmerge -b`** left one file unhandled, `/etc/ssl/cert.pem`. Nobody had edited it in this guest, while section 5.5, item 3, of KOS-ARC-06 reads the list as files that an administrator edited. Why it is listed is not determined here; it is looked at with the rows M.
- **The check.** `pkg_check -n` ended with status 0 and printed nothing.
- **The signer check.** 5 packages carry no signer: the installed records of 7.9 name none (row P-1), and `pkg_add` replaces a package only when it differs. **Step U9 as section 5.4, item 6, of KOS-ARC-06 writes it does not pass.** The prototype passes a package without a signer when the path of 8.0 holds the same name.

**One missing file leaves half of the system behind** ([`u8-short`](./evidence/u8-short/)). In an earlier run one file of the release was absent from the path (`py3-urllib3-1.26.20p0`, a version that 7.9 and 8.0 share); the service answered 404. `pkg_add -u` joins the packages that depend on each other into one set, and the set failed as a whole: **113 of 251 official packages stayed at 7.9**, status 1. No message of `pkg_add` names the missing file; the messages speak of libraries, and the file was found in the log of the service. The script kept the state at `armed` with `pending official-packages` and left its line in `/etc/rc.firsttime`. Whether a system in that condition starts and signs in was not tried here.

That run also shows that **the rule for packages without a signer cannot find a rebuild that was left**. 111 packages have the same name in 7.9 and 8.0 and differ. The script of that run listed 46 packages as explained, 41 of them left behind (the other 5 are those that no run replaces); it gave up only because 67 others had a newer name. A system on which only rebuilt packages of unchanged name were left would pass step U9 with this prototype. A check that rests on the signer and the name is not enough for an upgrade from 7.9.

**Defects of the prototype found on the way.** They are corrected, and the states were built again after each.

1. A function was named `stop`, which `ksh(1)` holds as an alias. The script did not parse and did nothing. **A completion script that fails before it schedules itself is not run again**, because the start removes `/etc/rc.firsttime` after its one run, and nothing tells the user. The job that builds the packages now has the shell of the guest read the scripts.
2. The name of a package was used as a pattern, so that `+` in `gtk+3` and `gtk+4` matched nothing: such a package, when left, was listed as having no version in the target, and passed. The list of the run in [`u8-short`](./evidence/u8-short/) shows the two wrong lines.

**Which states carry which rows.** Rows U-1 to U-7 were observed on states built before these corrections; the completion script did not run in them. Rows U-8 to U-10 are observed on the states built afterwards.

**The local copy** lacked two more files of the release, `py3-cryptodomex-3.23.0` and `py3-urllib3-1.26.20p0`; both were added from the signed list of the release ([`inputs-80.txt`](./evidence/inputs-80.txt)). A medium or mirror of the product must hold every package of its set, also those whose version does not change between the releases.
