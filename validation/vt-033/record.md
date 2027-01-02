# VT-033 Image assembly: a test installation image from verified inputs

| Item | Value |
|---|---|
| Task | VT-033 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3.7) |
| RFC and Handoff | [RFC 006](../../rfcs/accepted/006-installation-and-storage.md); [H-006-02](../../rfcs/handoffs/006-installation-and-storage/H-006-02-image-assembly.md) |
| Date | 2027-01-01 and 2027-01-02. The clock of the guest reads UTC. |
| Baseline release | OpenBSD 8.0, amd64, no base patch |
| Carried out by | The developer role |
| State | Complete, 2027-01-02 |
| Result | Confirmed, with findings, and with the limits of section 8. A test image of the form of KOS-ARC-05, section 2.1, is assembled with the tools of the base system from inputs that are each verified, each wrong input that was tried stopped the assembly, each check on the finished image except check 2 was seen to fail (section 6.4), and the image starts the installer of the release through UEFI and through legacy BIOS firmware. |

## 1. Question

Can an installation image of the form of [KOS-ARC-05](../../docs/src/architecture/install-boot-storage.md), section 2.1, be assembled on OpenBSD 8.0 with the tools of the base system alone, from inputs of which every one is verified, and does it start? The record is evidence for [KOS-OPS-01](../../docs/src/operations/build-release.md), sections 6.1 to 6.6. **The image of this task is a test image.** It holds a working set of packages (that of VT-010), test packages, test keys, and test files in the place of the release file, the notes, and the notices. It holds no installation environment: its environment filesystem holds the installer's kernel of the release, unchanged.

## 2. Result

**Confirmed, with findings.** An installation image of 2,751,987,712 bytes (2,624.5 MiB) was assembled on OpenBSD 8.0 with the base system alone, without compiling anything, from sets, official packages, and firmware verified against the keys of the assembly machine, test kulea packages verified against a test key, and test project content. Each refusal that was tried stopped the assembly before an image had its name. Each check on the finished image except check 2 was seen to fail: checks 1, 3 to 6, 8, and 9 and the coverage of the signatures on a copy that was changed for it, and check 7 on an image made from a changed input. The image starts the installer of the release through UEFI and legacy BIOS firmware, and a start writes nothing to it. **It is a test image of a working set of packages**; it holds no installation environment.

| Row | Subject | Result |
|---|---|---|
| M-1 | the assembly machine, its disks, the free space | Shown |
| M-2 | a start through legacy BIOS firmware in the rig | Shown |
| M-3 | the media specification, the tools, the need for `root` | Shown; no step was run without `root` |
| I-1 | the set directory | Shown |
| I-2 | the official packages | Shown |
| I-3 | the firmware directory | Shown |
| I-4 | the test kulea packages | Shown |
| I-5 | the package set against the specification | Shown |
| A-1 | image file, partitions, filesystems | Shown |
| A-2 | boot programs | Shown |
| A-3 | content filesystem and its checksum list | Shown |
| A-4 | the finished image and its sizes | Shown |
| A-5 | nothing compiled or built | Shown |
| A-6 | the closure, installed from the image | Shown |
| K-1 | check 1 | Shown |
| K-2 | check 2 | Shown |
| K-3 | check 3 | Shown |
| K-4 | check 4 | Shown |
| K-5 | check 5 | Shown |
| K-6 | checks 6 to 8 | Shown, as far as this image has their subject (the Handoff limits the row so); the installation environment (VT-002), the inventory, and the license mapping (KOS-OPS-06) are not there |
| R-1 | a file set changed | Shown |
| R-2 | the signed list changed, and absent | Shown |
| R-3 | four packages that must be refused | Shown |
| R-4 | firmware changed, list absent | Shown |
| R-5 | package missing, dependency missing | Shown |
| R-6 | the snapshot input | Shown |
| R-7 | an assembly ended | Shown |
| O-1 | the table of outcomes | Shown, with two limits (section 6.6) |
| S-1 | start through UEFI | Shown |
| S-2 | start through legacy BIOS | Shown |
| S-3 | the image after the UEFI start | Shown |
| S-4 | the image after the legacy BIOS start | Shown |

**The invocations of KOS-OPS-01, section 6.5, steps 1 and 6,** are in rows A-1 and A-2 (section 6.3), the sizes in the table of row A-4, the outcomes in section 6.6. What H-006-03 has to know is in section 10, and the proposed consequences in section 9.

## 3. Environment

### 3.1 Host and guests

The host is that of the record of [VT-032](../vt-032/record.md), section 3, with QEMU 11.2.0. The processor model is not published. Every run of a guest ran under [`guard.py`](../vt-027/guard.py), one guest at a time.

- `vt033-asm`, the assembly machine: OpenBSD 8.0 as [`40-install.py`](../vt-032/40-install.py) installs it, kernel `GENERIC.MP#84`, no package. The jobs that assemble take its network interface down first and store the routing table before and after ([`network.txt`](./evidence/good/network.txt)). The jobs run at securelevel 1 ([`securelevel.txt`](./evidence/good/securelevel.txt), read in the job of the assembly), at which `installboot(8)` writes no boot entry to the firmware (record of VT-001, section 6.4); the image is started by the path that firmware tries for any disk.
- `vt033-b`, the build guest: a copy of the build guest of VT-032, set up as [VT-009](../vt-009/record.md) sets up its own. It holds the private parts of the test keys, builds the test packages, and signs the checksum list of the project content. It never holds the image.

### 3.2 The disks of an assembly

| Device | What | State before a run |
|---|---|---|
| `sd0` | the assembly machine | an overlay on its recorded state |
| `sd1` | the inputs, 5 GiB: `release/` (the release directory of the local copy, `install80.img` among it for row A-1), `packages/`, `firmware/`, `kulea/`, `variants/` | an overlay on the disk that [`20-disks.py`](./20-disks.py) made from the verified local copy; each run of `prepare` copies the four files of the test content onto it, under `content/` ([`job-prepare.sh`](./job-prepare.sh)) |
| `sd2` | the work of the prototype, 12 GiB | blank |
| `sd3` | receives the finished image, for the host to take it out; no part of the assembly | blank, of the size of the image |

A run of the action `check` on a copy of a finished image has `sd0`, as `sd1` an overlay on the finished image of the case `good`, and as `sd2` a blank disk that takes the copy ([`job-check.sh`](./job-check.sh)). The run of row K-5 has `sd0` and, as `sd1`, an overlay on the same finished image ([`job-keys.sh`](./job-keys.sh)).

### 3.3 The conditions of a run

A job of an agent runs the prototype as `rc.d(8)` runs a daemon (`su -fl -c daemon -s /bin/sh root -c "COMMAND"`), without a terminal, with standard input from `/dev/null`. The job records the command, both outputs, and the exit status. The environment of such an invocation is `HOME=/root`, `LOGNAME=root`, `PATH=/usr/bin:/bin:/usr/sbin:/sbin:/usr/X11R6/bin:/usr/local/bin:/usr/local/sbin`, `PWD=/root`, `SHELL=/bin/sh`, `USER=root`, and no `TERM` ([`environment.out`](./evidence/good-console/environment.out)). An assembly has two invocations with a signature between them: `prepare` in `vt033-asm`, the signature of the list of the project content in `vt033-b`, and `assemble` in `vt033-asm` on the same disks. The actions `check` and `kernel` run as `prepare` does. From what is stored, [`70-evidence.py`](./70-evidence.py) removes, in the words of its head: the dates of `ls -l`, the line in which `dd` says how long it took, the first word of the identifier of a filesystem in the output of `dumpfs`, which is the time at which the filesystem was made, the time in a warning of a library, the first and last line of a transcript of `script`, and a line `bios0: vendor`.

**At the console** (one run each): `root` signed in at the text console and typed the invocations under `script(1)`: `prepare` and `assemble` in the case `good-console` ([`prepare.tty`](./evidence/good-console/prepare.tty), [`assemble.tty`](./evidence/good-console/assemble.tty)), `check` and `kernel` in the case `check-unchanged` ([`check-console.tty`](./evidence/check-unchanged/check-console.tty), [`kernel-console.tty`](./evidence/check-unchanged/kernel-console.tty)). The environment there has `TERM=vt220`, `SHELL=/bin/ksh`, another order of `PATH`, and besides these `MAIL`, `OLDPWD`, `XDG_RUNTIME_DIR`, and `_` ([`environment-console.tty`](./evidence/good-console/environment-console.tty)). Status 0 for each of the four, as without a terminal. The outputs differ in the line breaks of `newfs`, in the random identifier of the disklabel, in the random name of the directory of the prototype below `/tmp`, and in an empty last line.

### 3.4 Test keys and test values

All keys are test keys, made in `vt033-b`; no private part leaves it, and no key and no checksum of a key is stored here.

| Test key | Stands for |
|---|---|
| `kuleatest-80-pkg` | the package key of the series 8.0 |
| `kuleatest-80-media` | the media key of the series 8.0 |
| `kuleatest-81-pkg` | the package key of the following series |
| `kuleatest-81-media` | the media key of the following series |

The account passwords of the guests are test data: `rig-root-password` for `root`, `rig-user-password` for `tester`.

## 4. Artifacts

| What | Where stated |
|---|---|
| The prototype [`assemble.sh`](./assemble.sh) and the media specification [`media.spec`](./media.spec) | rows M-3, A-1 to A-3, K-1 to K-6 |
| The changes of a finished image that `check` is to notice, [`job-check.sh`](./job-check.sh) and [`30-run.py`](./30-run.py) | rows K-1 to K-6, O-1 |
| The readings of a finished image, outside the prototype: [`lib-read.sh`](./lib-read.sh) | rows A-1 to A-5, K-6 |
| The reading of the public keys on a finished image, outside the prototype: [`job-keys.sh`](./job-keys.sh) | row K-5 |
| The sources of the test content, [`content/`](./content/) | row A-3 |
| The copy of `vt033-asm`, the build guest, and the disk of the inputs | [`10-guest.py`](./10-guest.py), [`15-build.py`](./15-build.py), [`20-disks.py`](./20-disks.py) |
| The files of the local copy, each verified in the guest | the list of inputs of each assembly |
| Two files of the directory `snapshots/amd64` of `https://cdn.openbsd.org/pub/OpenBSD/`, retrieved once each on 2027-01-01: `SHA256.sig`, 2,144 bytes, SHA-256 `b7198db42d4bcc1ad99116ce8a6c72f770f7cc7f8b6f65481f885d21096aba1b`; `bsd.rd`, 4,957,867 bytes, SHA-256 `7dcc740a51425054fd26fc20ca9854bf1a13ee71243acaeae8f30256b17d3edc`; the sizes and checksums as the guest reads them are in [`r6.txt`](./evidence/snapshot/r6.txt) | row R-6 |

No file of OpenBSD, no package, no key, and no image is committed.

## 5. Procedure

```sh
python3 -I -B validation/vt-032/40-install.py vt033-asm
python3 -I -B validation/vt-033/10-guest.py record
python3 -I -B validation/vt-033/10-guest.py setup
python3 -I -B validation/vt-033/15-build.py make
python3 -I -B validation/vt-033/15-build.py setup
python3 -I -B validation/vt-033/15-build.py keys
python3 -I -B validation/vt-033/15-build.py build
python3 -I -B validation/vt-033/10-guest.py keys
python3 -I -B validation/vt-033/20-disks.py
sh validation/vt-033/60-snapshot.sh size
sh validation/vt-033/60-snapshot.sh retrieve
python3 -I -B validation/vt-033/30-run.py CASE...      # "30-run.py list" names the cases
python3 -I -B validation/vt-033/40-start.py release-bios
python3 -I -B validation/vt-033/40-start.py image-uefi IMAGE
python3 -I -B validation/vt-033/40-start.py image-bios IMAGE
python3 -I -B validation/vt-033/70-evidence.py
python3 -I -B validation/vt-033/80-durations.py RUN...      # RUN: a directory of the runs
```

Every command that runs a guest was given to `guard.py`. The waits are those of the procedure files: 2,400 s for `prepare`, 900 s for a signature, 3,600 s for `assemble`, for a run of `check` on a copy, for the closure, and for the reading of the keys, 900 s for the job of the snapshot, and 1,800 s for one command at the console; in a start, 600 s to the first question of the installer, 300 s for each command of its shell, 60 s for the machine to turn itself off, and 300 s for the halted system.

## 6. Observations

The words of a result are those of RFC 003, section 5.2. "The release image" is `install80.img` of the release.

### 6.1 The means (rows M-1 to M-3)

**M-1.** The disks are those of section 3.2. As `20-disks.py` made it, the disk of the inputs holds 357 files, and 3,050,062 KiB of it are used; its sets and its firmware were verified in the guest that made it ([`disks.txt`](./evidence/disks/disks.txt)), and every input is verified again in every assembly. At the end of the assembly of the case `good` the disk of the work had 2,694,266 KiB in use, of which the image file is 2,687,488 KiB: on that disk the assembly needed, apart from the inputs, the size of the image and 6,778 KiB (one run, [`assemble-left.txt`](./evidence/good/assemble-left.txt)). The prototype also writes below `/tmp`, on the disk of the assembly machine (the decompressed kernel, the boot files of the checks, the unpacked site set and kulea packages, and its lists); that space was not measured.

**M-2.** The virtual machine program of the host starts a guest through legacy BIOS firmware (SeaBIOS) with the files that it already holds, without a change to the host. A copy of the release image, started with the option `bios` of the rig, reaches the first question of the installer ([screen](./evidence/start-release-bios/first-question.png)). `halt -p` in the shell of the installer halts the system, and the machine does not turn itself off: the procedure takes [`halted.png`](./evidence/start-release-bios/halted.png) only then. It is the same under UEFI firmware (row S-3).

**M-3.** The specification is [`media.spec`](./media.spec): one keyword and one value on a line, `#` starts a comment. Once each: `release`, `architecture`, `version`, `image`, `esp-sectors`, `environment-MiB`, `content-MiB`, and the names of the four keys. Repeated: `set-file`, `package`, `firmware`. Besides the built-in commands of `sh(1)`, the prototype calls these tools of the base system. All ran on the assembly machine, which has no package.

| Step | Tools | Needs `root` |
|---|---|---|
| read the specification | `awk`, `wc`, `tr` | no |
| verify the set directory; kernel versions | `signify`, `gzip`, `what`, `sed`, `grep` | no |
| verify the packages and the firmware | `signify`, `basename`, `ls`, `grep` | no |
| the package set against the specification | `pkg_info -f`, `perl` with `OpenBSD::PackageName` and `OpenBSD::PkgSpec`, `sed`, `grep`, `cat`, `awk`, `basename` | no |
| project content: site set and lists | `rm`, `mkdir`, `install`, `tar`, `awk`, `find`, `sort`, `xargs`, `sha256`, `stat`, `sed`, `basename` | to give the files of the site set their owner |
| verify the signed list of the project content; compare the specification | `signify`, `find`, `sed`, `sort`, `diff`, `cmp` | no |
| boot programs from the base set | `rm`, `mkdir`, `tar` | no |
| image file and partitions | `dd`, `vnconfig`, `grep`, `head`, `fdisk`, `disklabel`, `awk`, `printf`, `cat` | `vnconfig`, and writing to the `vnd` device |
| filesystems | `newfs -t msdos`, `newfs -O 1` | the raw device |
| filling them | `mount`, `mkdir`, `cp`, `install`, `basename`, `umount` | `mount`, and the ownership of the files |
| boot programs on the image | `installboot`, `umount`, `vnconfig` | the raw device |
| checks of the finished image | `vnconfig`, `mount -r`, `signify`, `tar`, `cmp`, `find`, `sed`, `sort`, `diff`, `awk`, `cat`, `printf`, `ls`, `grep`, `stat`, `df`, `mkdir`, `basename`, `head`, `gzip`, `what`, `rm`, `umount` | `vnconfig` and `mount` |
| throughout | `mktemp`, `date`, `id`, `rm`, `mv` | no |

`root` is needed to configure the `vnd` device and write to it, to make the filesystems and mount them, to install the boot programs, and to give the files on the image and in the site set their owner. The verification of the inputs and the check of the package set need no privilege by what their tools do; **no step was run without `root`**. The prototype asks for `root` once, at its start.

### 6.2 The inputs and their verification (rows I-1 to I-5)

The output of the verifications is in [`prepare.out`](./evidence/good/prepare.out), and the list of inputs with size, checksum, and signer in [`inputs.txt`](./evidence/good/inputs.txt). The durations are in section 6.8.

**I-1.** `signify -C -p /etc/signify/openbsd-80-base.pub -x SHA256.sig` with the thirteen other files of the set directory as arguments: "Signature Verified" and `OK` for each. The key is the one in `/etc/signify` of the assembly machine, which was installed from the verified local copy. `SHA256.sig` is copied to the image unchanged (its checksum in the list of inputs is that of the file on the image, row A-5). The release directory of the local copy holds the release image `install80.img` too; it is no file of the set directory and is not on the test image.

**I-2.** Each official package is verified with `signify -Vz -p /etc/signify/openbsd-80-pkg.pub -x PACKAGE -m /dev/null`. With `-p`, no other key is taken. 334 packages, 1,432,187,417 bytes (1,365.8 MiB), each verified with `openbsd-80-pkg`.

**I-3.** `signify -C -p /etc/signify/openbsd-80-fw.pub -x SHA256.sig vmm-firmware-1.16.3p12.tgz`: verified. The list is copied to the image unchanged.

**I-4.** The three test kulea packages, built for this task in `vt033-b` and signed with the test package key of the series, each verify with `kuleatest-80-pkg`. The key that a package must verify with follows from its name: `kulea-` for the key of the series, every other name for the package key of OpenBSD.

**I-5.** The set is 337 packages for 29 names, with 919 dependencies. The prototype reads each packing list with `pkg_info -f` and decides with the version matching of the package tools (`OpenBSD::PkgSpec`): every name of the specification is met by exactly one package, every `@depend` is met by a package of the set, every package is reached from a name (a package that no name needs would be printed and not refused, section 8), and `quirks-7.228` is in the set with the package that it needs, `updatedb-0p0`.

**Both invocations verify.** `prepare` verifies every input, and `assemble` verifies the signed list of the project content, compares the specification with the one that this list covers, and then verifies the inputs again with the same function ([`assemble.out`](./evidence/good/assemble.out)). It reads the sets, the official packages, and the firmware from the inputs after that. The kulea packages that it puts on the image are not those files but the copies of the work directory, which the signed list of the project content covers. Between the two invocations the inputs lie unwatched (KOS-OPS-01, section 6.3).

### 6.3 The assembly (rows A-1 to A-6)

**A-1.** The invocations, as the prototype runs them:

```sh
dd if=/dev/zero of=NAME.part bs=512k count=5249
vnconfig -v NAME.part
fdisk -yi -l 5374976 -b 960 -f WORK/stage/usr/mdec/mbr vnd0   # the mbr of base80.tgz of the inputs
disklabel -R vnd0 TMP/label    # a file of the lines of a: 64 MiB and d: 2,560 MiB, 4.2BSD 2048 16384 1
newfs -t msdos /dev/rvnd0i
newfs -O 1 -m 0 -o space -i 524288 /dev/rvnd0a
newfs -O 1 -m 0 -o space -i 524288 /dev/rvnd0d
```

`WORK` is the work directory of the prototype, `TMP` its directory below `/tmp` ([`assemble.out`](./evidence/good/assemble.out)). The image, read with the same tools as the release image ([`a1.txt`](./evidence/good/a1.txt)):

| | Test image | Release image |
|---|---|---|
| Partition table | MBR: EFI system partition at sector 64, 960 sectors; OpenBSD partition (active) from sector 1024 | the same two partitions, at the same sectors |
| End of the OpenBSD partition | the end of the file | 960 sectors before the end of the file |
| EFI system partition | FAT, partition `i` | the same |
| OpenBSD partition | **two** FFS1 filesystems, `a` (environment) and `d` (content) | one, `a` |
| Filesystem parameters | 16,384 and 2,048 bytes, no reserved space, space optimization | the same |
| `duid` | random | random |

The two filesystems are what KOS-ARC-05, section 2.1, asks. **Finding:** the section names no partition letters. A trial with an earlier state of the prototype and of the specification, which no stored procedure makes, used an automatic allocation with two mount points (`disklabel -wAT-`) and gave the second filesystem the letter `b` ([`a1.txt`](./evidence/template-b/a1.txt)). By `disklabel(8)`, the `b` partition of the boot disk is by convention the swap partition, and the kernel takes partition `b` of the root disk as the swap device (`sys/kern/subr_disk.c`, revision 1.287, line 1596); both are read, not observed. The finding does not rest on the trial: no document names the letters. The prototype states the lines of the two partitions and leaves `b` free.

**A-2.** The invocations:

```sh
tar -xzf base80.tgz ./usr/mdec/mbr ./usr/mdec/biosboot ./usr/mdec/boot \
    ./usr/mdec/BOOTX64.EFI ./usr/mdec/BOOTIA32.EFI
fdisk ... -f mbr vnd0                                  # legacy BIOS: sector 0
cp BOOTX64.EFI BOOTIA32.EFI ESP/efi/boot/              # UEFI
echo "set image /bsd.rd" >ENV/etc/boot.conf
install -m 555 -o root -g wheel bsd.rd ENV/bsd.rd
installboot -v -r ENV vnd0 biosboot boot              # legacy BIOS: sector 1024 and ENV/boot
```

By its source (`usr.sbin/installboot/i386_installboot.c` of the release, where only a disk with a GPT leads to the EFI system partition) and its output, `installboot(8)` writes nothing to the EFI system partition of an MBR disk; the two files are copied, as the release does it. The files of the EFI system partition, `ENV/boot`, and `ENV/bsd.rd` have the checksums of the files of the base set and of the release that they come from ([`a2.txt`](./evidence/good/a2.txt)). The boot code of sector 0 equals `/usr/mdec/mbr` and that of the release image. The first sector of the OpenBSD partition differs from that of the release image in 2 bytes, at offsets 163 and 164; by its source, `installboot(8)` writes into that sector where `/boot` lies on the disk, which differs between the two images. The offsets were not matched to a symbol.

Two differences from the release image. First, by the makefile of the release (read, not observed), its `/boot` is stripped of a section with `objcopy(1)`; the prototype copies the file of the base set as it is, and the two files have different checksums. Second, the release image holds `bsd` and `bsd.rd` at the root of its filesystem, both with the checksum of `bsd.rd` ([`a1.txt`](./evidence/good/a1.txt)), and its `boot.conf` names the file in its set directory; the test image holds one copy, `/bsd.rd` of the environment filesystem, no `/bsd`, and its `boot.conf` names that copy.

**A-3.** The content filesystem is filled in this order: the set directory; the site set; the official packages; the test kulea packages; the firmware directory; the release file, the two other files of the project, the specification, and the list of inputs; then the signed checksum list. The specification as it was read is [`media-spec-on-image.txt`](./evidence/good/media-spec-on-image.txt), and the listing with sizes is [`a3-listing.txt`](./evidence/good/a3-listing.txt): 360 files in `8.0/amd64`, `8.0/packages/amd64`, `firmware/8.0`, and `kulea`.

The checksum list of the project content covers the site set, the three kulea packages, `kulea/inputs`, `kulea/media.spec`, `kulea/notice`, `kulea/release`, and `kulea/release-notes`, and is signed with `kuleatest-80-media`. Every other file is covered by a signature of OpenBSD: the sets by `SHA256.sig`, each official package by its own signature, the firmware by the list of its directory; the prototype compares the two sets of names with the regular files present and stops at a difference. **Finding:** KOS-OPS-01, section 6.5, has no step in which the list of the project content is made and signed, and the signature needs the media key, which the assembly machine must not hold. The prototype therefore has two invocations with the signature between them. Which official packages belong to the image is pinned only through `kulea/inputs`, which the list covers, and by name (section 8).

**A-4.** The image is 2,751,987,712 bytes (2,624.5 MiB): 4,375.5 MiB below the 7,000 MiB of NFR-PRF-003 ([`a4-sizes.txt`](./evidence/good/a4-sizes.txt)). Its SHA-256 is the same in the guest and on the host ([`outcome`](./evidence/good/outcome)). Two assemblies from one input do not give one image. In the stored readings of the cases `good`, [`good-2`](./evidence/good-2/), and `good-console` there differ the `duid` of the disklabel, the identifiers of the two filesystems, one count of free blocks and fragments of the content filesystem, and the size and the checksum of `site80.tgz`, which is packed anew each time; no two of the three gave one checksum of the image. The durations are in section 6.8.

| Partition | Size | Used | Free |
|---|---|---|---|
| EFI system partition | 960 sectors (480 KiB) | 292 KiB of 460 KiB | 168 KiB |
| environment, `a` | 64 MiB | 4,894 KiB of 65,470 KiB | 60,576 KiB |
| content, `d` | 2,560 MiB | 2,224,542 KiB of 2,620,366 KiB (85 %) | 395,824 KiB |

These are sizes of the working set and of the test content. The 360 files of the content filesystem are 2,271,514,901 bytes (2,166.3 MiB); the filesystem itself takes 6.1 MiB more.

**The sizes that the record proposes** for the test image that H-006-03 builds on:

| Partition | Proposed | Measured use | Margin |
|---|---|---|---|
| EFI system partition | 960 sectors, as the release | 292 KiB | 168 KiB |
| environment | not proposed: its content is the subject of VT-002 | 4,894 KiB with `bsd.rd` alone | |
| content | 2,560 MiB, a filesystem of 2,620,366 KiB | 2,224,542 KiB (2,172.4 MiB) | 395,824 KiB (386.5 MiB, 15 %) |

**The rule for the content partition:** the smallest multiple of 512 MiB that leaves at least 15 % of the partition free after the filling. The content of an image does not grow after the assembly; the margin is room for the packages of a later acquisition.

**A-5.** Every file of the three filesystems was compared by checksum with its origin ([`a5-origin.txt`](./evidence/good/a5-origin.txt)). Nothing was compiled, and no file of OpenBSD was built or changed. Of the files that are not copies of an input, each is made by a tool of the base system: `site80.tgz` (`tar`), `kulea/inputs` (`sh`, `stat`, `sha256`), `kulea/content.SHA256.sig` (`signify`, in the build guest), `etc/boot.conf` (`echo`); `kulea/media.spec` is the specification itself. Outside the filesystems, the partition table, the disklabel, the filesystems, and the boot sectors are written by `fdisk`, `disklabel`, `newfs`, and `installboot`.

**A-6.** On a copy of an installed guest with its network interface down, one run of `pkg_add -I -x` with the 29 names and `PKG_PATH` of the package directory of the image: 337 packages installed, and the list of installed packages equals the set ([`compare.txt`](./evidence/closure/compare.txt)). The status was 0, which is not the result. The standard error holds a warning of `useradd` on a home directory that does not exist and a warning of `ibus` that the engine of `anthy` failed to report itself while its cache was written.

### 6.4 The checks on the assembled image (rows K-1 to K-6)

`assemble` detaches the finished image, attaches it again, mounts the three filesystems read-only, checks, and only then gives the file its name ([`assemble.out`](./evidence/good/assemble.out)). The action `check SPEC IMAGE` makes the same checks with the same function on an image file, whatever its name, and names nothing. Checks 1, 2, 6, and 8 do not take the names that they expect from what the image happens to hold: those come from the specification, from the prototype itself, or, for check 8, from the list of inputs, which the signed list covers. Checks 3, 4, 5, and 7 and the coverage of the signatures look at what they find on the image (section 8).

- **K-1.** The thirteen files of the set directory that the specification names besides `SHA256.sig` verify against `SHA256.sig` on the image.
- **K-2.** The version string is read with `what(1)`, after `gzip -dc` for a compressed file, without a start: `OpenBSD 8.0 (GENERIC) #82`, `OpenBSD 8.0 (GENERIC.MP) #84`, `OpenBSD 8.0 (RAMDISK_CD) #79` for `bsd`, `bsd.mp`, and `bsd.rd`, each followed by the date of its build, and the last one again for `bsd.rd` of the environment filesystem. The rule accepts a string that begins `OpenBSD 8.0 (`.
- **K-3.** 337 packages verify, each with the key that its name requires.
- **K-4.** The firmware archive verifies against the list on the image.
- **K-5.** Check 5 of the prototype looks in the site set and in the kulea packages. The public keys elsewhere on the image were looked for outside the prototype ([`job-keys.sh`](./job-keys.sh), on an overlay of the finished image of the case `good`), by name: each name that ends in `.pub` or lies below `etc/signify`, in the listing of every file set of the set directory and of the archives that a set holds (one level), of each of the 337 packages, and of the firmware archive, in the RAM disk of each `bsd.rd`, and among the files of the three filesystems ([`archives.txt`](./evidence/k5-keys/archives.txt)). There are 46 such names, and each file equals the file of that name in `/etc/signify` of the assembly machine ([`keys.txt`](./evidence/k5-keys/keys.txt)): in `base80.tgz` the 36 keys of OpenBSD for the releases 7.3 to 8.1, in each of the two RAM disks the base key of 8.0, and in the site set and in one test package the four test keys. No official package, no other file set, and no file of the three filesystems has such a name. What the reading by name does not find is in section 8.
- **K-6.** *Check 6,* for the files that this image has: `bsd.rd` of the environment filesystem equals `bsd.rd` of the set directory; `boot` and the two files of the EFI system partition equal the files of `base80.tgz` of the set directory; `etc/boot.conf` is the text that the prototype writes; and the two filesystems hold no other regular file. The files of an installation environment come with VT-002. *Check 7:* the release file, the name of the image, and the three kulea packages carry 0.1.0; the version of a kulea package is read from its file name. The name, `kulea-os-0.1.0-amd64-test.img`, is the form of ADR-0026 with `-test` added. *Check 8,* its core: the names of `kulea/inputs`, which the signed list of the project content covers, are compared with the names that the image holds, the members of the site set among them; 365 names agree. The files that the assembly makes, which are no input, are the site set, `kulea/inputs`, and `kulea/content.SHA256.sig`, the signature file of the checksum list. A comparison of names outside the prototype ([`k8-inventory.txt`](./evidence/good/k8-inventory.txt)) differs in these three names and in those of the members of the site set. The inventory and the license mapping wait for KOS-OPS-06: the image holds no inventory, no license text, and no source archive. *Check 9:* row A-4.

**The checks seen to fail: all but check 2.** A job copies the finished image of the case `good` to a disk, changes the copy itself, and runs `check` on it ([`job-check.sh`](./job-check.sh)). What was changed is in `change.txt`, and the checksum of the copy before and after `check` in `unchanged.txt` of each case: `check` changed no copy. No mount and no `vnd` device was left.

| Case | Change of the copy | Stopped at | Status |
|---|---|---|---|
| [`check-set-byte`](./evidence/check-set-byte/check.out) | one byte of `base80.tgz` | check 1: `base80.tgz: FAIL` | 4 |
| [`check-set-removed`](./evidence/check-set-removed/check.out) | the set `man80.tgz` removed | check 1: `man80.tgz: FAIL` | 4 |
| [`check-environment-byte`](./evidence/check-environment-byte/check.out) | one byte of `bsd.rd` on the environment filesystem | check 6: `bsd.rd of the environment filesystem is not the file it comes from` | 4 |
| [`check-package-byte`](./evidence/check-package-byte/check.out) | one byte of the official package `atril` | check 3: `package atril-1.28.6 does not verify` | 4 |
| [`check-firmware-byte`](./evidence/check-firmware-byte/check.out) | one byte of the firmware archive | check 4: `vmm-firmware-1.16.3p12.tgz: FAIL` | 4 |
| [`check-key`](./evidence/check-key/check.out) | the site set packed anew with another test key under one name | check 5: `is not the key kuleatest-80-pkg of /etc/signify` | 4 |
| [`check-file-added`](./evidence/check-file-added/check.out) | a file added to the content filesystem | the coverage of the signatures: `kulea/added` | 4 |
| [`check-package-removed`](./evidence/check-package-removed/check.out) | the official package `atril` removed | check 8: `8.0/packages/amd64/atril-1.28.6.tgz` is named in the list and absent from the image | 4 |
| [`check-size`](./evidence/check-size/check.out) | the copy lengthened to 7,001 MiB | check 9 | 4 |

Check 7 failed in the case `check7-release-version` (section 6.6), in `assemble`, on an image made from a changed input. Check 2 was not seen to fail on an image; its rule is the one that row R-6 shows refusing a kernel file. A removed official package is noticed by check 8 alone: checks 1 to 7 look at what is there or, for the sets and the kernels, at the names of the specification.

The case `check-unchanged` runs `check` on an unchanged copy, as a daemon and at the console, and once on the same file under the name `….img.part`: status 0 each time, `CHECKED: every check holds`, and the copy unchanged ([`unchanged.txt`](./evidence/check-unchanged/unchanged.txt)).

### 6.5 Refusals (rows R-1 to R-7)

Each case is a fresh start of the assembly on new overlays; a change is made on the overlay of the disk of the inputs, by [`30-run.py`](./30-run.py). A byte is changed to its value plus one, and the run stores what was changed (`mutate.txt`). The prototype names what it stops at in a line that begins `assemble: STOPPED:`. A number in that line is the status of the tool that failed.

**R-1 to R-6 stop in `prepare`, before an image file exists.** In each of the thirteen cases the work directory then had only the file of the step names, and no image file under either name ([`prepare-left.txt`](./evidence/r1/prepare-left.txt)). The second invocation verifies the same inputs with the same function; a change between the two invocations is a case of section 6.6.

| Row | Change | What the tool said | Last line of the prototype, after `STOPPED:` | Status |
|---|---|---|---|---|
| R-1 | one byte of `base80.tgz` ([output](./evidence/r1/prepare.out)) | `base80.tgz: FAIL` | `the set directory does not verify (status 1)` | 2 |
| R-2 | one byte of `SHA256.sig` ([output](./evidence/r2-byte/prepare.out)) | `signature verification failed` | the same | 2 |
| R-2 | `SHA256.sig` absent ([output](./evidence/r2-absent/prepare.out)) | `can't open SHA256.sig` | the same | 2 |
| R-3 | one byte of the official package `atril` ([output](./evidence/r3-byte/prepare.out)) | `signature mismatch` | `package atril-1.28.6 does not verify with openbsd-80-pkg.pub (status 4)` | 2 |
| R-3 | a package with an official name, `xfce4-xkb-99.0`, signed with a test key, in the place of the official one ([output](./evidence/r3-official-name/prepare.out)) | `checked against wrong key` | `package xfce4-xkb-99.0 does not verify with openbsd-80-pkg.pub (status 1)` | 2 |
| R-3 | a test kulea package signed with the test key of the following series ([output](./evidence/r3-other-key/prepare.out)) | `checked against wrong key` | `package kulea-test-same-0.1.0 does not verify with kuleatest-80-pkg.pub (status 1)` | 2 |
| R-3 | a test kulea package without a signature ([output](./evidence/r3-unsigned/prepare.out)) | `unsigned gzip archive` | `package kulea-test-daemon-0.1.0 does not verify with kuleatest-80-pkg.pub (status 1)` | 2 |
| R-4 | one byte of the firmware archive ([output](./evidence/r4-byte/prepare.out)) | `vmm-firmware-1.16.3p12.tgz: FAIL` | `the firmware directory does not verify (status 1)` | 2 |
| R-4 | the signed list of the firmware directory absent ([output](./evidence/r4-absent/prepare.out)) | `can't open SHA256.sig` | the same | 2 |
| R-5 | the package `atril` of the specification absent ([output](./evidence/r5-name/prepare.out)) | (the prototype: `name atril is met by 0 packages`) | `the package set does not meet the specification` | 3 |
| R-5 | the dependency `libffi` absent ([output](./evidence/r5-dependency/prepare.out)) | (the prototype: six packages need `libffi-*`) | the same | 3 |

R-1 to R-4: Shown. R-5: Shown.

**R-6, the snapshot input.** The two files of section 4 were read in the assembly machine ([`r6.txt`](./evidence/snapshot/r6.txt)); the kernel was not started, and nothing of it was installed.

- The signed list of the snapshot directory verifies with `openbsd-80-base.pub`, the key of the release, and with no other base key of the machine (73 to 79 and 81: `checked against wrong key`).
- `bsd.rd` of that directory verifies against that list with the key of 8.0 (status 0), and not with the key of 8.1 (status 1).
- Its version string is `OpenBSD 8.0-current (RAMDISK_CD) #224: Fri Jan  1 01:43:03 CST 2027`. The version rule refuses it.
- In the place of `bsd.rd`, with the signed list of the release ([output](./evidence/r6-release-list/prepare.out); the size and checksum of the file put there are in [`mutate.txt`](./evidence/r6-release-list/mutate.txt)): `bsd.rd: FAIL`, and the assembly stops at the signature check, status 2.
- In the place of `bsd.rd`, with the signed list of the snapshot directory ([output](./evidence/r6-snapshot-list/prepare.out)): `Signature Verified`, `bsd.rd: OK`, and **the assembly is stopped by the version rule**, status 2. The specification of this case names `bsd.rd` as the only file of the set directory beside the list ([as read](./evidence/r6-snapshot-list/media-spec-read.txt)): the list is that of another build, and the other files of the release were not offered against it (that they would not verify against it was not run).

Shown. **The signature check does not tell a file of a snapshot directory from a file of the release when the list comes with the file:** on the day of the retrieval the list of the snapshot directory was signed with the base key of 8.0. Of the two checks of the prototype, the one on the version string refused the kernel in that case.

**R-7, an assembly that is ended.** Each in `assemble`, after a finished `prepare`.

| Case | What was done | What the prototype said | Status | What was left |
|---|---|---|---|---|
| a request ([`during.txt`](./evidence/r7-request/during.txt)) | `TERM` to the prototype while it copied the set directory | `ENDED BY REQUEST` | 143 | `…-test.img.part` of the full size of an image, 2,751,987,712 bytes; no mount and no `vnd` device ([`assemble-left.txt`](./evidence/r7-request/assemble-left.txt)) |
| content partition too small | `content-MiB 1024` ([as read](./evidence/r7-partition/media-spec-read.txt)) | `could not copy /vt033-inputs/packages/ffmpeg-9.0.2v1.tgz`; `install`: `No space left on device` | 1 | `.part` of the full size of that specification, 1,141,374,976 bytes; no mount and no `vnd` device ([`assemble-left.txt`](./evidence/r7-partition/assemble-left.txt)) |
| disk of the work too small | 2 GiB in the place of 12 GiB | `the image file could not be made (status 1)` | 1 | `.part` of 2,067,267,584 bytes; no mount and no `vnd` device ([`assemble-left.txt`](./evidence/r7-work-disk/assemble-left.txt)) |

In none of the three is a file left under the name of an image: the prototype gives the file that name only after the checks of section 6.4. A `.part` file can have the full size of an image, so that its size does not show whether it is finished.

**A second `assemble` beside a `.part` file.** After the case of the request, `assemble` was run once more in the same work directory ([`assemble-again.out`](./evidence/r7-request/assemble-again.out)). It verified the signed list and the inputs, and stopped before it made a file: `an image of that name exists`, status 1. The `.part` file had the same size and checksum before and after ([`again.txt`](./evidence/r7-request/again.txt)). What the request left, in the table above, was listed before this second invocation, which unmounts on its way out what it finds below the same work directory; the listing after it is the same ([`assemble-again-left.txt`](./evidence/r7-request/assemble-again-left.txt)). Shown.

### 6.6 The outcomes (row O-1)

| Outcome | Status | Last line | Observed in |
|---|---|---|---|
| finished and checked | 0 | `FINISHED AND CHECKED: NAME` | the assemblies of section 6.3 |
| (first invocation) inputs verified | 0 | `PREPARED: …` | every assembly |
| (`check`) every check holds | 0 | `CHECKED: every check holds for IMAGE` | `check-unchanged` |
| a size of the specification above 7,000 MiB | 1 | `STOPPED: check 9: the sizes of the specification give an image of more than 7000 MiB`; no file was made | `size-limit`: `content-MiB 7000` ([output](./evidence/size-limit/prepare.out)) |
| an input does not verify, or the version rule refuses a kernel | 2 | `STOPPED:` and the input or the kernel | R-1 to R-4, R-6 |
| an input changed between the two invocations | 2 | the same | `between-invocations-package`: one byte of `atril` ([output](./evidence/between-invocations-package/assemble.out)) |
| the specification is not the one of the first invocation | 2 | `STOPPED: the specification is not the one of the first invocation` | `between-invocations-spec`: `content-MiB 3072` in the place of 2560 ([output](./evidence/between-invocations-spec/assemble.out)) |
| the package set does not meet the specification | 3 | `STOPPED: the package set does not meet the specification` | R-5 |
| a firmware archive of the specification is missing or there twice | 3 | `STOPPED: not one firmware archive NAME` | not run; read from the source |
| a check on the finished image fails | 4 | `STOPPED:` and the check | the cases of section 6.4; `check7-release-version`: a release file that names 0.2.0 ([output](./evidence/check7-release-version/assemble.out)) |
| a filesystem of the finished image cannot be mounted | 4 | `STOPPED: mount`, with the status of `mount` | not run; read from the source |
| any other reason | 1 | `STOPPED:` and what could not be done; the message of the tool is above it or on standard error | R-7, space; the second `assemble` beside a `.part` file |
| ended by request (`TERM`, `HUP`) | 143 | `ENDED BY REQUEST` | R-7, request |
| ended by an interrupt (`INT`) | 130 | `ENDED BY REQUEST` | not run; read from the source |

In `between-invocations-package` and `between-invocations-spec`, `assemble` stopped before an image file existed. In `check7-release-version` the image was made and read again, and it kept the name `….img.part`.

Shown, with two limits. The status separates the outcomes that the table names, but not one input from another, nor space from another fault: that is in the text. The last line of a failed package check on the finished image is the same as that of a failed package verification of an input; the status, 4 or 2, and the step line before it tell them apart. A status 0 of the first invocation does not say that an image exists.

### 6.7 The start of the image (rows S-1 to S-4)

Each start is from a new copy of the image of the last assembly of the case `good`, as the only disk of the guest, a virtio block device ([`40-start.py`](./40-start.py)). Nothing is typed before the question of the installer: the firmware selects the disk itself.

**S-1, UEFI firmware** (OVMF, without Secure Boot). The firmware starts the disk; the boot loader is `BOOTX64 3.71`, and it boots `hd0a:/bsd.rd`, the copy on the environment filesystem ([`shell.txt`](./evidence/start-uefi/shell.txt)). The installer of the release asks "(I)nstall, (U)pgrade, (A)utoinstall or (S)hell?" ([screen](./evidence/start-uefi/first-question.png)). In the shell of the installer, `mount -r /dev/sd0d /mnt` mounts the content filesystem, and `ls -lR` lists 360 files whose names and sizes equal [`a3-listing.txt`](./evidence/good/a3-listing.txt). Shown.

**S-2, legacy BIOS firmware** (SeaBIOS). The boot loader is `BOOT 3.68` and boots `hd0a:/bsd.rd` ([screen](./evidence/start-bios/loader.png), with the lines of the firmware cut off at the top). The same question ([screen](./evidence/start-bios/first-question.png)) and the same 360 files ([`shell.txt`](./evidence/start-bios/shell.txt)). Shown.

**Finding:** in both starts the boot loader says `cannot open hd0a:/etc/random.seed: No such file or directory`. The image has no such file; the filesystem of the release image holds none either ([`a1.txt`](./evidence/good/a1.txt)).

**S-3 and S-4.** `halt -p` in the shell halted the system; the machine of the rig did not turn itself off, and the run ended it after "The operating system has halted". The copy was then compared with the file it was made from, sector by sector: **no difference**, after the start through UEFI ([`comparison.txt`](./evidence/start-uefi/comparison.txt)) and after the start through legacy BIOS ([`comparison.txt`](./evidence/start-bios/comparison.txt)). So nothing was written to the image. The mount list in the shell holds the RAM disk and the content filesystem, read-only, and no other filesystem of the image. Shown, Shown.

### 6.8 Durations

Steps of the prototype, on the clock of the guest, good to about 1 s. They are **values of the rig** and no requirement of the product, stated without the time in which a run was held. Made with [`80-durations.py`](./80-durations.py) from the runs of this task with the prototype as stored. The number in a head of the table is that of the runs that were read, and not the number of values of a step.

| Step of `prepare` (22 runs) | Duration | Step of `assemble` (9 runs) | Duration |
|---|---|---|---|
| verify the set directory (I-1) | 2 to 3 s | verify the signed checksum list of the project content | under 1 s |
| verify the official packages (I-2) | 4 to 5 s | verify the set directory | 3 s |
| verify the kulea packages (I-4) | under 1 s | verify the official packages | 4 s |
| verify the firmware directory (I-3) | up to 1 s | verify the kulea packages | under 1 s |
| check the package set (I-5) | 24 to 30 s | verify the firmware directory | under 1 s |
| make the project content | up to 1 s | extract the boot programs from the base set | 3 s |
| make the list of inputs | 6 to 7 s | make the image file and its partitions | 1 to 6 s |
| the whole invocation | 37 to 39 s | make the filesystems | under 1 s |
| | | EFI system partition | under 1 s |
| | | environment filesystem | up to 1 s |
| | | content filesystem | 14 to 18 s |
| | | install the boot programs | 2 s |
| | | read the finished image again, and check it | 12 to 13 s |
| | | the whole invocation | 44 s |

The inputs reach the assembly machine on a disk that was made once; no assembly copies them into the guest. The finished image leaves the guest by a copy with `dd` to a further disk, 9 to 10 s, which is no step of the prototype.

## 7. Differences from the documents and from the release image

Each is a choice of the prototype or a gap; none is a change of a document.

1. **No file `SHA256` is in the set directory.** KOS-ARC-05, section 2.1, names one; the local copy holds none, and none is made from the signed list. The installation script does not need it when `SHA256.sig` is there: by its source it writes the list from the signature file with `signify -Vep` (`install.sub`, `install_sets`).
2. **The environment filesystem holds its own copy of `bsd.rd`**, and `etc/boot.conf` is `set image /bsd.rd`. The release image names the file in its set directory and has `bsd` and `bsd.rd` at the root of its one filesystem; with two filesystems, the boot loader reads the first one. The test image has no `/bsd`.
3. **`/boot` is the file of the base set as it is.** The release image holds one from which, by the makefile of the release, a section was removed with `objcopy(1)`.
4. **The OpenBSD partition ends at the end of the file**; that of the release image 960 sectors before it.
5. **The partitions are `a` and `d`** (row A-1). No document names the letters.
6. **Two invocations with a signature between them** (row A-3). KOS-OPS-01, section 6.5, has no such step.
7. **Missing from the image:** the inventory, the license texts, and the source archives of KOS-ARC-05, section 2.1; the installation environment; the product's site script.
8. **Not done by the prototype:** the inventory and the SHA-256 checksum of step 8 (the checksum was computed by the job), and the comparisons with a ceremony record of section 6.3, for which none exists.
9. **Checks 5 and 6** compare files byte by byte with `cmp(1)`: each public key with the file of that name in `/etc/signify`, and each boot file with a file that `signify(1)` has just verified. The prototype computes no checksum for a decision and verifies no signature itself.
10. **Check 7** reads the version of a kulea package from its file name only.
11. **The version rule** accepts a kernel whose version string begins `OpenBSD 8.0 (`.

## 8. Limits

- The rig only: QEMU with a q35 machine; UEFI firmware without Secure Boot, and legacy BIOS firmware; the image as a virtio disk. No physical computer, and no USB storage device.
- A working set of packages, test content, test keys. No system was installed from the image; row A-6 installed the packages of its package directory on a copy of an installed guest.
- Each refusal was tried once. Each check on the finished image except check 2 was seen to fail once, on a change made for it (section 6.4). Check 2 was not seen to fail on an image; its rule refused a kernel file in row R-6. No step was run without `root`.
- Row K-5 rests on names: what ends in `.pub` or lies below `etc/signify`. A public key inside a file of another name, as a certificate bundle or a key that is built into a program, was not looked for, and archives inside a package were not opened.
- Durations are values of the rig.

**What the prototype does not see.** Each point is read from its source and was not tried.

1. **Of the files of OpenBSD, only the name is bound.** The files that the signed list of the project content names are bound by their checksums. For the others, check 8 compares names; the sizes and checksums of `kulea/inputs`, which the signed list covers, are never read. So another file that OpenBSD signed passes under the same name: a package of another version (in the first invocation if the set meets its dependencies), and also another signed list of the same base key with its own sets, against which check 2 stands, on three version strings, and on a finished image also check 6, where the boot files differ. This holds for an input, between the two invocations, and on a finished image. The name of a package is the name of its file, not that of its packing list (`check_packages`, `check_set`): a package under the file name of another would verify, and dependencies would be counted for the wrong name. "Pinned" in row A-3 means pinned by name.
2. **The site set is unpacked as `root` before the signed list that covers it is verified** (check 5 comes before the check of the list), and `kulea/release` is read before it too. In `assemble` the run has made these files itself; in `check`, on an image from elsewhere, it has not.
3. **Only regular files are seen** (`find . -type f`): a symbolic link, a directory, or a special file that is added to a filesystem of the image passes. "No other file" in rows A-3 and K-6 is "no other regular file".
4. **The checks read nothing outside the three filesystems:** not the boot code of sector 0, the partition table, the disklabel, or the first sector of the OpenBSD partition. Rows A-1 and A-2 read them outside the prototype, for the images that were assembled.
5. **The package set is checked in the first invocation only.** An official package that is added or removed between the two invocations passes the verification of the second and is noticed by check 8, after the image is made.
6. **A package that no name needs is printed and not refused.** "Every package is reached from a name" (row I-5) is an observation of the case `good`, not a condition of the prototype.
7. **`check` does not compare its specification with `kulea/media.spec` of the image.** `assemble` does.
8. **Checks 3, 4, 5, and 7 and the coverage of the signatures look at what they find on the image.** Check 5 requires besides that the four keys of the specification be in the site set. A missing firmware archive stops check 4 only because `signify -C` without a file checks its whole list.

## 9. Proposed consequences

| No. | Section | Change | Observed in |
|---|---|---|---|
| 1 | KOS-OPS-01, section 6.5 | A step between 5 and 7: the checksum list of the project content is made, signed with the media key outside the assembly machine, and placed on the image. The builder keeps its work directory between the two parts, because the list is that of one assembly: the site set is packed anew each time. The second part verifies the inputs again before it reads the sets, the official packages, and the firmware; the kulea packages that go on the image are the copies of its work directory, which the signed list covers | A-3, A-4, cases `between-invocations-package` and `between-invocations-spec` |
| 2 | KOS-OPS-01, section 6.5, steps 1 and 6 | Record the invocations of rows A-1 and A-2 | A-1, A-2, S-1, S-2 |
| 3 | KOS-ARC-05, section 2.1 | Name the partitions of the two filesystems: environment `a`, content `d`; `b`, which by convention is the swap partition of the boot disk (`disklabel(8)`), is left free | A-1, S-1, S-2 |
| 4 | KOS-OPS-01, section 6.6, check 2 | Say how the version string is read without a start: `what(1)`, after `gzip -dc` for a compressed kernel | K-2, R-6 |
| 5 | KOS-OPS-01, section 6.4 | The builder compares the names and versions of the set with the list of the acquisition, and takes the name of a package from its packing list | I-5; section 8, first point of what the prototype does not see (by the source) |

## 10. What H-006-03 has to know

1. The environment filesystem is partition `a`, 64 MiB, of which 60,576 KiB are free, with `boot`, `bsd.rd`, and `etc/boot.conf`. An installation environment needs a larger one: `environment-MiB` of [`media.spec`](./media.spec); the content partition follows it.
2. The content filesystem is partition `d`; a system started from the image mounts it from there.
3. `installboot(8)` was run with the environment filesystem as its root. By its source it writes into the boot code where `boot` lies (row A-2), so a `boot` that is replaced would need `installboot(8)` again; not tried.
4. The boot loader reads `etc/boot.conf` of partition `a`. The kernel of an environment and `bsd.rd` would both lie there, and the configuration names which starts.
5. Packages and sets that the environment takes in are verified in both invocations, by `verify_inputs`, and check 6 has then to name the origin of each file of the environment; today it compares five files and stops at any other file of the two filesystems.
6. The prototype's `make_image` fills the environment filesystem in one step; that is where an environment is added.
7. The boot loader asks for `/etc/random.seed`, which the image does not hold.

## 11. Decisions of the task

The choices of section 7, items 2 to 6 and 9 to 11, and the rule for the size of the content partition (row A-4), were the developer role's; the Handoff leaves them to the prototype. The set directory follows KOS-ARC-05, section 2.1, with `INSTALL.amd64` and `BUILDINFO`. The form of the media specification is that of row M-3.

## 12. Decisions

None of the choices of section 11 is a decision of the product.

The architecture role reviewed the proposed consequences of section 9 on 2027-01-02, and version 0.22.0 of the project enters the result in the documents. No decision on the design of the product is among them (RFC 006, section 3): what stays open is matter 17 of KOS-PMG-02, section 7.

In the table, "Taken" means that the document now says what the proposal asks. "Recorded" means that the document states the finding and that the question stays open. "No change" is followed by its reason.

| Row of section 9, or item of section 7 | Result |
|---|---|
| 1, the list of the project content and its signing | Recorded: KOS-OPS-01, sections 6.5 and 7.1. The steps of section 6.5 and the sessions of section 7.2 stay as they were. Open: matter 17. Taken: what each of the two parts verifies (KOS-OPS-01, section 6.3) |
| 2, the invocations | Taken: KOS-OPS-01, section 6.5 |
| 3, the letters of the partitions | Recorded: KOS-ARC-05, section 2.1. Open: matter 17 |
| 4, how the version string is read | Taken: KOS-OPS-01, section 6.6 |
| 5, the set against the list of the acquisition | Recorded: KOS-OPS-01, section 6.4. Open: matter 17 |
| Section 8, what the prototype does not see | Recorded for the first and the third point: KOS-OPS-01, sections 6.4 and 6.6, and matter 17. All eight points pass to H-006-03, which extends the prototype |
| Section 7, item 1, no file `SHA256` | No change: KOS-ARC-05, section 2.1, names the files as OpenBSD publishes them, and the acquisition of a release retrieves that file. The local copy of the rig was made without it |
| Section 7, items 2 to 4 | No change: they are choices for a test image without an installation environment. The kernels and the start configuration of the environment filesystem are the subject of VT-002 |
| Section 7, items 7 and 8 | No change: the installation environment comes with VT-002, and the inventory, the license texts, and the source archives with KOS-OPS-06 and VT-037. KOS-OPS-01, section 6.6, states how far checks 5, 6, and 8 were made |
| The start through legacy BIOS firmware (rows M-2, S-2, S-4) | Recorded: the header of ADR-0012; KOS-ARC-05, section 6.1 |
| The boot loader asks for `/etc/random.seed` (section 6.7) | No change: the installation image of the release holds no such file either. It passes to VT-002 with section 10, item 7 |
