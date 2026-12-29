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

