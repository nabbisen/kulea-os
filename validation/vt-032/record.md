# VT-032 Build and test environment

| Item | Value |
|---|---|
| Task | VT-032 ([KOS-PMG-04](../../docs/src/project/backlog.md), section 3) |
| RFC and Handoff | [RFC 001](../../rfcs/accepted/001-validation-environment-and-baseline-facts.md); [H-001-01](../../rfcs/handoffs/001-validation-environment-and-baseline-facts/H-001-01-work-area-and-installation-rig.md) (step 1 of 3) |
| Date | 2026-12-09. The times in the evidence are UTC, from 2026-12-08 23:09 to 2026-12-09 02:00. |
| Baseline release | OpenBSD 8.0, amd64, as released. No patch is applied. |
| Carried out by | The architecture role, in place of the developer role, on the instruction of the project owner of 2026-12-09 |
| State | In progress |
| Result | Partly confirmed. Step 1 is complete. Steps 2 and 3 (H-001-04, H-001-05) are not started. |

## 1. Question

KOS-PMG-04 states the exit evidence of the task as follows.

> Isolated build hosts for the baseline release, and a QEMU test rig in which an OpenBSD guest with a graphical session is installed and operated by an automated test. The input, capture, and result transfer mechanics of the rig (KOS-OPS-02, section 2.4), and the evaluation of the job schedulers against the criteria of KOS-OPS-02, section 2.6. The four variants of the virtual reference machine with their device models, among them a wireless adapter without a driver and an adapter whose firmware is not on the media. A display of 1366 by 768 pixels. The record of the QEMU version and of the firmware image.

Step 1 (H-001-01) answers this part: Can the unmodified OpenBSD 8.0 be installed in a QEMU guest without manual input, from verified artifacts only, in a guest without a route to another network? Do the three mechanisms of KOS-OPS-02, section 2.4, that the installation needs work on this guest: input as key events, capture of the display, and start from a recorded disk state? Which drivers attach to the device classes of KOS-OPS-03, section 3.1?

## 2. Result

Yes, with one device class that does not work. The unmodified installation image of OpenBSD 8.0 was installed ten times in ten attempts with a complete response file, without manual input. In the three runs with the final guest definition, the time from the start of QEMU to the login prompt of the installed system was 112 to 138 seconds. The only input before the installer read its response file was sent as key events: the choice of the automatic installation and the location of the response file. The three mechanisms worked. Every kernel driver that KOS-OPS-03, section 3.1, names attached, but `azalia(4)` found no codec on the High Definition Audio device of QEMU, so the guest has no audio device. Two attempts before the ten stopped at a question of the installer: the response file had no answer for one, and the answer `no` for the other. Both are recorded. Of the destinations that an installed guest tried, the service of the rig answered a connection and no other did. The gateway address of QEMU answered echo requests.

## 3. Environment

| Item | Value |
|---|---|
| Host operating system | CachyOS Linux (rolling release), kernel 7.3.8-1-cachyos, amd64 |
| Host processor | An amd64 processor with the virtualization extension of AMD. Its model, frequency, and features are not published (section 7, item 6). |
| QEMU | 11.1.4 (package `qemu-system-x86` 11.1.4-1) |
| Acceleration | KVM |
| Firmware | `OVMF_CODE.4m.fd` of the package `edk2-ovmf` 202611-1, SHA-256 `cbabb20bb33d960f9106e0d76cd0668000ffc5bbcc2de3717eb4db7806532801`. Variable store: a copy of `OVMF_VARS.4m.fd` of the same package for each guest, SHA-256 `5d2ac383371b408398accee7ec27c8c09ea5b74a0de0ceea6513388b15be5d1e`. The package holds a second image with Secure Boot support, `OVMF_CODE.secboot.4m.fd`. It is not used. |
| Other host tools | `signify` 33 (package `signify` 33-1.1), `curl` 8.23.0, Python 3.14.10 |
| Rights | The account that ran the work, without administrator rights. The device `/dev/kvm` is open to every account on this host. |

The guest is defined by one command line, in [`30-guest.sh`](./30-guest.sh). The file prints the complete command line before it starts QEMU. For the final installation it is in [`evidence/runs/run7/qemu.log`](./evidence/runs/run7/qemu.log).

| Property | Value |
|---|---|
| Machine | `q35`, 2 virtual processors, 4096 MB of memory. No default device (`-nodefaults`). |
| Processor model | `qemu64`, a model that QEMU defines, with the virtualization extension off (`svm=off`). The guest reports `QEMU Virtual CPU version 2.5+`. |
| Target disk | qcow2 image of 40 GB as a virtio block device |
| Installation medium | `install80.img`, raw, read only, as a USB storage device. Attached only for an installation, and verified before each. |
| Network | One virtio network adapter on the user-mode network of QEMU with `restrict=on`. One forwarding rule: TCP port 80 of the address 10.0.2.100 is answered by [`serve.py`](./serve.py), which QEMU starts for each connection. |
| Entropy | virtio entropy device |
| Display | The device `VGA` of QEMU. The kernel uses the frame buffer of the firmware. QEMU shows no window (`-display none`). |
| Input | USB keyboard and USB tablet on a `qemu-xhci` controller. No PS/2 controller (`i8042=off`). |
| Audio | `intel-hda` with the codec `hda-duplex`, on an audio back end that produces and records no sound |
| Serial port | The first serial port of the guest is written to the file `serial.log` of the run. |
| Control | QEMU Machine Protocol on a UNIX socket in the directory of the run. No network listener. |

The processor count, the memory size, the disk size, and the processor model are provisional (H-001-01, WP-4, and section 9, C-3).

## 4. Artifacts

**Key.** The base key of OpenBSD 8.0, `openbsd-80-base.pub`, was taken in three copies: from the OpenBSD source tree (commit `9720849d`), from the release page in the OpenBSD web tree (commit `e5820f5b`), and from the mirror. The three are equal ([`evidence/key.txt`](./evidence/key.txt)). The key value is:

```
RWSMSt0erHTctUxq2JDAgQRo64ztikp8JvQeiSPte3NZ0Geou0TkTEiE
```

**Files.** Two signed checksum lists and seventeen files were retrieved from `https://cdn.openbsd.org/pub/OpenBSD/8.0/`. The signature of each list verified with the key, and each file verified with `signify -C` against the list of its directory. [`evidence/artifacts.txt`](./evidence/artifacts.txt) lists each with its size and SHA-256.

The guest of this step uses one of the files:

| File | Size in bytes | SHA-256 | Verification |
|---|---|---|---|
| `amd64/install80.img` | 839352320 | `f64311b5bb1078a47fe62f1dca269061906d7318c7f0a2db36b4c0171993d7df` | Verified |

The other sixteen (the kernels and file sets of `amd64/`, `BUILDINFO`, and the source archives `src.tar.gz`, `sys.tar.gz`, `xenocara.tar.gz`, `ports.tar.gz`) are in the local copy for the later Handoffs. No package was retrieved.

**Check of the verification.** The verification accepts an unchanged file, rejects a file with one byte added, and rejects a checksum list with one digit changed ([`evidence/verify-check.txt`](./evidence/verify-check.txt)).

**Test accounts of the guests.** `root` with the password `rig-root-password`, and `tester` with the password `rig-user-password`. They are not secrets.

## 5. Procedure

Every command is run from the top directory of the repository, by an account without administrator rights. `NAME` is a name that the person chooses for an installation.

| Step | Command | What it does |
|---|---|---|
| 1 | `sh validation/vt-032/10-key.sh` | Creates the work area. Compares the three copies of the key. Installs the key in the work area only when they are equal. |
| 2 | `sh validation/vt-032/20-fetch.sh` | Retrieves the files over HTTPS into a staging directory and verifies each. A file enters the local copy only after its verification. A file that fails is set aside and the procedure fails. |
| 3 | `sh validation/vt-032/21-verify-check.sh` | Shows that the verification rejects changed input. |
| 4 | `python3 validation/vt-032/40-install.py NAME` | Creates an empty disk, installs OpenBSD without manual input with the response file [`install.conf`](./install.conf), waits for the first start, reads its state, and shuts the guest down. |
| 5 | `python3 validation/vt-032/50-observe.py NAME RUN` | Starts the installed guest with writes that do not reach the disk image, signs in with key events, and reads the state of the system. |
| 6 | `sh validation/vt-032/60-disk-state.sh NAME` | Runs step 5 twice. Fails when the SHA-256 of the disk image or of the variable store changed, or when the second run finds a file that the first created. |
| 7 | `python3 validation/vt-032/65-reach.py NAME` | Tries destinations from inside the installed guest, among them listeners that the procedure opens on the IPv4 and IPv6 loopback addresses of the host. Fails when a destination other than the service of the rig answers, or when the output of a probe is not a known refusal. |
| 8 | `python3 validation/vt-032/55-audio.py NAME` | Starts the installed guest once for each of six audio devices of QEMU and reads what the guest reports. |
| 9 | `python3 validation/vt-032/70-evidence.py ITEM...` | Copies logs and captures of runs to `evidence/runs/`, as text. Its header states what it changes in the text. |
| 10 | `sh validation/vt-032/90-check.sh` | Checks the files under `validation/` before a commit. |

The other files: [`lib.sh`](./lib.sh) holds the common settings, [`rig.py`](./rig.py) operates one guest through the QEMU Machine Protocol, and [`serve.py`](./serve.py) answers the requests of the guest.

Settings. The work area is `.git-exclude/work/phase1/`, which is not versioned, with the directories `keys/`, `mirror/`, `guests/`, `runs/`, and `served/` (the files that the rig offers to a guest). The variable `KULEA_WORK` names another work area, `KULEA_MIRROR` another mirror, `KULEA_OPENBSD_TREES` the directory with the OpenBSD source and web trees that step 1 reads, and `KULEA_FW_CODE` and `KULEA_FW_VARS` other firmware files.

How the rig knows what the guest does:

1. The guest reports nothing to the rig before a system is installed, and the rig does not read the display. It takes a display that has not changed for a set time as the sign that the guest waits for input: 12 seconds at the installer, 60 seconds for the first start, 20 seconds for a later start.
2. The end of the installation is the event `RESET` of QEMU, which follows the restart by the installer.
3. An installed system writes text to its first serial port (`/dev/cua00`), and the rig reads the file that QEMU writes. A command that the rig types has the form `{ echo '=== title'; command; echo '=== end'; } >/dev/cua00 2>&1`. A last line that the guest writes shows the rig that all commands ran.
4. The guest is shut down with the power button event of QEMU (`system_powerdown`).

The stored evidence was written with:

```
python3 validation/vt-032/70-evidence.py try1 try1/failed.png try2 try2/failed.png \
    try3 run1 run2 run3 run4 run5 run6 \
    run7 run7/1-installer-prompt.png run7/2-response-file-question.png \
    run7/4-first-start.png run8 run9 \
    run7-state-1 run8-observe run9-observe run8-state-1 run8-state-2 run9-reach
```

## 6. Observations

Paths are relative to [`evidence/`](./evidence/). Each directory `runs/RUN/` holds, of one run, `rig.log` (the log of the rig, with seconds since the start of QEMU), `serial.txt` (the serial output of the guest), and, where they exist, `qemu.log` (the command line) and `http.log` (the requests of the guest).

### 6.1 Runs

Three series of installations were made. The final series is the evidence of this record. The earlier ones are kept because they are attempts.

| Runs | Guest definition and procedure files | Response file |
|---|---|---|
| `try1` | Processor model of the host (`-cpu host`). Procedure files in an earlier state. | The committed file without the line `Default IPv4 route = none`, with the line `Do you expect to run the X Window System = yes`, and with the answer `Continue without verification = no` |
| `try2` | As `try1` | As `try1`, with the line `Default IPv4 route = none` |
| `try3`, `run1` to `run3` | As `try1`. From `run1`, the installation run also reads the state of the first start. | As `try2`, with the answer `Continue without verification = yes` |
| `run4` to `run6` | As `run1` | As committed |
| `run7` to `run9` | As committed | As committed |

Runs on installed guests, each with writes that do not reach the disk image:

| Runs | Content | Stored |
|---|---|---|
| `run7-state-1`, `run8-observe`, `run9-observe` | State of the three installed systems of the final series | Yes |
| `run8-state-1`, `run8-state-2`, `run9-reach` | Disk state and reach of the guest (O-16, O-18) | Yes |
| `run7-audio-*` (six runs) | Comparison of audio devices (O-24) | Result only, `audio-variants.txt` |
| `run7-state-2`, `run7-reach` | First runs of steps 6 and 7 with the final guest definition. The guest behaved as in the later runs. Both procedures then reported a failure because of defects in their own checks: one compared text before it removed the carriage returns, the other took the words `could be reached` of an error message for an answer. The checks were corrected, and the steps were repeated on `run8`. | No |
| `run8-reach` | Step 7 after that correction, with the result of O-18 for the destinations that it tried. After the second review, the procedure got a second listener on the IPv6 loopback address, the IPv6 host address of QEMU as a destination, and a stricter reading of the output. It was repeated as `run9-reach`. | No |
| `try3-obs`, `run4-state-1`, `run4-state-2`, `run5-observe`, `run6-observe`, `run4-reach`, `run5-reach`, `audio-*` (five runs), `run4-audio-*` (six runs), `run4-qemu64` | Trials of the procedures and the same observations on the earlier series. None failed, and none gave a result that differs from the stored ones, except where O-12 says so. | No |

### 6.2 Installation

**O-1. Start of the installation medium.** With an empty target disk, the firmware reports `failed to load Boot0002 "UEFI Misc Device" ... Not Found` for the disk and starts the installation medium from the USB storage device without input. The boot loader `BOOTX64 3.71` starts `bsd.rd`. (`runs/run7/serial.txt`, first lines)

**O-2. Console of the installer.** The installer runs on the graphical console: the installation kernel reports `efifb0 at mainbus0: 2048x2048, 32bpp`, `wsdisplay0 at efifb0 mux 1: console`, and `wskbd0 at ukbd0: console keyboard`. It stops at the prompt `(I)nstall, (U)pgrade, (A)utoinstall or (S)hell?`. In `run7` to `run9` the display stopped changing 17 to 18 seconds after the start of QEMU, in the earlier runs after 14 to 17 seconds, and in `try3` after 25 seconds. (`runs/run7/1-installer-prompt.png`, `runs/*/rig.log`)

**O-3. Key events reach the installer.** After the key events `a` and Enter, the display shows `a` after the prompt, then `Could not determine auto mode.` and the question `Response file location? [http://10.0.2.2/install.conf]`. (`runs/run7/2-response-file-question.png`)

**O-4. The response file is retrieved.** After the key events for `http://10.0.2.100/install.conf` and Enter, the service of the rig logged one request, `GET /install.conf`, with status 200, and the installer asked no further question. (`runs/run7/http.log`, `runs/run7/rig.log`)

**O-5. First failed attempt.** With a response file without an answer for the default route, the installer stopped with `Question has no answer in response file: "default ipv4 route? (ipv4 address or 'none')"` and `failed; check /tmp/ai/ai.log`, and showed a shell prompt. The rig ended the run after the display had not changed for 300 seconds. (`runs/try1/failed.png`, `runs/try1/rig.log`)

**O-6. Second failed attempt.** The response file answered `no` to the question whether to continue without verification. The installer showed `Directory does not contain SHA256.sig. Continue without verification? [no] no` and stopped with `failed; check /tmp/ai/ai.log`. (`runs/try2/failed.png`, `runs/try2/rig.log`)

**O-7. Ten complete installations.** Every attempt after the two failed ones completed without manual input.

| Run | Installation, from the last key event to the restart | First start, from the restart to the login prompt | From the start of QEMU to the login prompt |
|---|---|---|---|
| `try3` | 83 s | 28 s | 166 s |
| `run1` | 49 s | 29 s | 121 s |
| `run2` | 55 s | 29 s | 126 s |
| `run3` | 43 s | 33 s | 118 s |
| `run4` | 41 s | 28 s | 112 s |
| `run5` | 53 s | 28 s | 126 s |
| `run6` | 40 s | 28 s | 111 s |
| `run7` | 64 s | 29 s | 138 s |
| `run8` | 39 s | 26 s | 112 s |
| `run9` | 41 s | 29 s | 115 s |

The times count from the start of `30-guest.sh`. In the final series that file verifies the installation medium before it starts QEMU, so the last column of `run7` to `run9` contains that verification. The last column also contains the two waiting times of 12 seconds at the installer. No column contains the 60 seconds after which the rig takes the first start as complete. A whole run of the final series, with that waiting time, the reading of the state, and the shutdown, took 235 to 260 seconds. (`runs/*/rig.log`)

**O-8. Questions and answers.** The log of the installer shows every question with the answer taken. Among them: no `sshd(8)` by default, the X Window System not started by `xenodm(1)`, the default console not changed to `com0`, the account `tester`, the root disk `sd0` without encryption, a GPT on the whole disk, and the automatic layout with nine filesystems, a swap partition, and the system partition of the firmware. The installer did not ask `Do you expect to run the X Window System`: the list of the answered questions that it mails does not contain it, in `run1` to `run9`, whose mail was read. (`runs/run7/serial.txt`, messages `install log` and `install response file`)

**O-9. Sets of the installation image.** The installer reports `Directory does not contain SHA256.sig. Continue without verification? [no]`. With the answer `yes` it installs `bsd`, `bsd.mp`, `bsd.rd`, `base80.tgz`, `comp80.tgz`, `man80.tgz`, `game80.tgz`, `xbase80.tgz`, `xshare80.tgz`, `xfont80.tgz`, `xserv80.tgz`, and `BUILDINFO`, and reports no verification. (`runs/run7/serial.txt`, message `install log`)

**O-10. Same kernels and sets in nine runs; same file names below `/usr` in the final three.** `run1` to `run9` report the installation kernel `OpenBSD 8.0 (RAMDISK_CD) #79` and the installed kernel `OpenBSD 8.0 (GENERIC.MP) #84: Tue Oct  6 23:13:49 MDT 2026`, and their installer logs list the same kernels and sets. On the installed systems of `run7`, `run8`, and `run9`, the files below `/usr`, without `/usr/share/relink`, are 22197 in number, and the SHA-256 of the sorted list of their names is `0dbba76d22d9399fd58b37735eb4ed3e2cc5f7d5e617406ed8a2066a21e15c3c` in each. The kernel messages of the first start of the three differ only in the available memory, in an address in the line `usbd_free_xfer`, and in the identifier of the disk. (`runs/run*/serial.txt`, `runs/run7-state-1/serial.txt`, `runs/run8-observe/serial.txt`, `runs/run9-observe/serial.txt`)

**O-11. Start of the installed system.** After the restart the firmware starts an entry `OpenBSD` from the target disk (`\EFI\OPENBSD\BOOTX64.EFI`), although the installation medium is still attached. The kernel reports `root on sd0a`. The installer reported `Multiprocessor machine; using bsd.mp instead of bsd.` The login prompt `OpenBSD/amd64 (rig.my.domain) (ttyC0)` appears on the graphical console. (`runs/run7/serial.txt`, `runs/run7/4-first-start.png`)

**O-12. First start without a reachable mirror.** In the final series, `fw_update` reports `add none; update none` during the installation and at the first start, `syspatch` reports `cdn.openbsd.org: no address associated with name`, and `ntpd` reports `DNS root probe failed`. In the earlier series, with the processor model of the host, `fw_update` reported instead `Cannot fetch http://firmware.openbsd.org/firmware/8.0/SHA256.sig` and `firmware.openbsd.org: no address associated with name`, both times. In every run the start goes on, and `/etc/rc.firsttime` does not exist afterwards. The mail of root is forwarded to `tester`, whose mailbox holds the installer log, the response file as answered, and the output of the first start. (`runs/run7/serial.txt`, `runs/run4/serial.txt`, `runs/run7-state-1/serial.txt`)

**O-13. State of the installed system.** Enabled services: `check_quotas`, `cron`, `dhcpleased`, `library_aslr`, `ntpd`, `pf`, `pflogd`, `resolvd`, `slaacd`, `smtpd`, `sndiod`, `syslogd`. Neither `sshd` nor `xenodm` is among them. The account `tester` is a member of `wheel`. No `/etc/boot.conf` exists. The kernel `/bsd` has another size and date than `/bsd.booted`, and `/var/log/messages` reports `reorder_kernel: kernel relinking done`. (`runs/run7-state-1/serial.txt`, `runs/run7/serial.txt`)

### 6.3 Mechanisms of the rig

**O-14. Key events on the installed system.** The rig signed in as `root` on the graphical console with key events and typed seventeen commands, and two more in the run that writes the marker file. For every command, the serial output holds the opening line, the output, and the closing line, and the last line of the procedure arrived, in each run. The characters sent include upper case, digits, and the punctuation of a shell command line. (`runs/run8-observe/rig.log`, `runs/run8-observe/serial.txt`)

**O-15. Capture of the display.** The command `screendump` of the QEMU Machine Protocol wrote the display as PNG, 2048 by 2048 pixels. Three captures of the final series are stored, with 72295 to 74711 bytes each: the prompt of the installer, the question for the response file after the key events, and the login prompt of the installed system. Two captures of the failed attempts are stored as well. (`runs/run7/1-installer-prompt.png`, `runs/run7/2-response-file-question.png`, `runs/run7/4-first-start.png`, `runs/try1/failed.png`, `runs/try2/failed.png`)

**O-16. Start from a recorded disk state.** The installed guest of `run8` was started twice with the option `-snapshot`. The first run created the file `/root/rig-marker` and listed it. The second run did not find it. The SHA-256 of the disk image and of the variable store of the firmware were the same before the runs, between them, and after them. (`disk-state.txt`, `runs/run8-state-1/serial.txt`, `runs/run8-state-2/serial.txt`)

**O-17. Shutdown.** After the power button event, the guest shut down within 13 to 17 seconds, and QEMU reported `SHUTDOWN` with the reason `guest-shutdown`, in every run that reached that step. (`runs/*/rig.log`)

**O-18. Reach of the guest.** The installed guest of `run9` has the IPv4 address 10.0.2.15 and IPv6 addresses from the address services of QEMU. It has no IPv4 default route and an IPv6 default route to `fe80::2`. The procedure added an IPv4 default route to 10.0.2.2 and tried these destinations ([`evidence/reach.txt`](./evidence/reach.txt), `runs/run9-reach/serial.txt`):

| Destination | Result |
|---|---|
| Service of the rig, `http://10.0.2.100/install.conf` | The file was retrieved. |
| Listeners of the procedure on the IPv4 and IPv6 loopback addresses of the host, through the host addresses of QEMU, 10.0.2.2 and `fec0::2` | `Connection refused` for both. No connection arrived at a listener. A connection from the host itself had arrived at each before. |
| Name service of QEMU, 10.0.2.3 and `fec0::3` | `connection timed out; no servers could be reached` |
| An address of the internet, TCP port 443, IPv4 and IPv6 | `Connection refused` |
| An address of the internet, name query over UDP | `connection timed out; no servers could be reached` |
| Echo request to 10.0.2.2 | Answered |

### 6.4 Devices

**O-19. Kernel message buffer of the first start.** The serial output of each installation run holds the complete buffer of the first start, between the lines `=== kernel message buffer of the first start` and `=== end`. In `run7` it has 183 lines. It holds the messages of the installation kernel and then those of the installed kernel. A later start holds the messages of the installed kernel only. (`runs/run7/serial.txt`, `runs/run7-state-1/serial.txt`)

**O-20. Device classes of KOS-OPS-03, section 3.1, on the installed kernel.** (`runs/run7/serial.txt`, second part of the buffer of O-19)

| Device class | Driver named | Attached | Lines of the buffer |
|---|---|---|---|
| Firmware | Not applicable | — | `efi0 at bios0: UEFI 2.7`; `efi0: EDK II rev 0x10000` |
| Processor and memory | Not applicable | — | `cpu0 at mainbus0: apid 0 (boot processor)`; `cpu1 at mainbus0: apid 1 (application processor)`; `real mem = 4252233728 (4055MB)` |
| Storage | `vioblk(4)` | Yes | `vioblk0 at virtio0`; `sd0 at scsibus1 targ 0 lun 0: <VirtIO, Block Device, >`; `sd0: 40960MB, 512 bytes/sector, 83886080 sectors` |
| Installation media | `umass(4)` | Yes | `umass0 at uhub0 port 3 configuration 1 interface 0 "QEMU QEMU USB HARDDRIVE" rev 3.00/0.00 addr 2`; `sd1: 800MB, 512 bytes/sector, 1639360 sectors` |
| Network | `vio(4)` | Yes | `vio0 at virtio1: 1 queue, address 52:54:00:12:34:56` |
| Entropy | `viornd(4)` | Yes | `viornd0 at virtio2` |
| Display | `efifb(4)` | Yes | `efifb0 at mainbus0: 2048x2048, 32bpp`; `wsdisplay0 at efifb0 mux 1: console (std, vt100 emulation)` |
| Display, X server driver | `wsfb` | Not examined | The X server was not started in this step. |
| Keyboard and pointing device | `xhci(4)`, `ukbd(4)`, `ums(4)` | Yes | `xhci0 at pci0 dev 2 function 0 "Red Hat xHCI" rev 0x01: msix, xHCI 1.0`; `ukbd0 at uhidev0: 8 variable keys, 6 key codes`; `wskbd0 at ukbd0: console keyboard, using wsdisplay0`; `ums0 at uhidev1: 5 buttons, Z dir`; `wsmouse0 at ums0 mux 0` |
| Audio | `azalia(4)` | Yes, without a codec | `azalia0 at pci0 dev 6 function 0 "Intel 82801FB HD Audio" rev 0x01: msi`; `azalia0: No codecs found`. No `audio(4)` device attaches, and `audioctl` reports `/dev/audioctl0: Device not configured` (`runs/run7-state-1/serial.txt`). |

"Attached" means that the kernel reports the driver for the device. Of these devices, the disk, the installation medium, the network adapter, the display, and the keyboard were also used in this step. The entropy device and the pointing device were not exercised.

**O-21. Devices that the installed kernel reports as not configured.** Seven lines, the same in every run (`runs/run7/serial.txt`):

```
"ACPI0006" at acpi0 not configured
"PNP0A06" at acpi0 not configured
"PNP0A06" at acpi0 not configured
"PNP0A06" at acpi0 not configured
"QEMU0002" at acpi0 not configured
"ACPI0010" at acpi0 not configured
"Bochs VGA" rev 0x02 at pci0 dev 5 function 0 not configured
```

The last line is the graphics adapter of the guest definition.

**O-22. Devices that the installation kernel reports as not configured.** Thirteen lines: the seven of O-21, and `cpu at mainbus0`, `acpicpu at acpi0`, `"Intel 82801FB HD Audio"`, `"Intel 82801IB LPC"`, `"Intel 82801I SMBus"`, and `uhid at uhidev1`, which follows the line of the USB tablet. (`runs/run7/serial.txt`, first part of the buffer of O-19)

**O-23. Other kernel messages.** The installed kernel reports `usbd_free_xfer: xfer=... not free` twice when the USB keyboard attaches, in every run. In the earlier series, with the processor model of the host, it reported `vmm0 at mainbus0: SVM/RVI`. In the final series no `vmm` line appears. (`runs/run7/serial.txt`, `runs/run4/serial.txt`)

**O-24. Audio devices of QEMU.** Six audio devices were compared on the installed guest of `run7` ([`evidence/audio-variants.txt`](./evidence/audio-variants.txt)).

| Device of QEMU | Driver that attached | `audio(4)` device |
|---|---|---|
| `intel-hda` with `hda-duplex` (the guest definition) | `azalia0`, `No codecs found` | No |
| `ich9-intel-hda` with `hda-duplex` | `azalia0`, `No codecs found` | No |
| `intel-hda,msi=off` with `hda-duplex` | `azalia0`, `No codecs found` | No |
| `AC97` | `auich0`, `ac97: codec id 0x83847600 (SigmaTel STAC9700)` | `audio0 at auich0` |
| `ES1370` | `eap0` | `audio0 at eap0` |
| `usb-audio` | `uaudio0`, `channels: 2 play, 0 rec` | `audio0 at uaudio0` |

For the three devices with an `audio(4)` device, `audioctl` reports two play and two record channels, also for `usb-audio`, whose driver reports no recording channel. No sound was played or recorded.

## 7. Differences

Differences from Handoff H-001-01, with the reason.

1. **Who carried it out, and the review.** The architecture role carried out the work instead of the developer role, on the instruction of the project owner. The same role wrote the Handoff. Before the first commit, a reviewer that had the files and not the conclusions of the author reviewed the record, the procedure files, and the evidence. Its findings led to the changes that the final series contains: the processor model, the verification of the medium before use, the staging directory of the retrieval, the procedure for the reach of the guest, and checks that fail.
2. **More installation runs.** The Handoff asks for three runs. Ten were made in three series (section 6.1).
3. **Processor model.** The Handoff names no processor model. The first two series used the model of the host. The final guest definition uses `qemu64`, so that the guest does not depend on the model and the features of the host processor and does not show them, and so that a guest gets no virtualization extension. The guest still reports the frequency of the host processor (item 6).
4. **Check of the verification** (`21-verify-check.sh`), **reach of the guest** (`65-reach.py`), and **check before a commit** (`90-check.sh`). Added. The first shows that the verification can fail. The second lets the isolation of RFC 001, section 7, rest on an observation.
5. **Comparison of audio devices** (`55-audio.py`, O-24). The Handoff asks only whether the named driver attached. The comparison was added because the named device gives no audio device, and the later Handoff needs to know which device does. For it, `30-guest.sh` takes the audio device from the variable `KULEA_RIG_AUDIO` when it is set. Only `55-audio.py` sets it.
6. **What the evidence does not show of the host.** The record publishes the operating system, the kernel, the versions of the tools, and the vendor of the virtualization extension. It does not publish the model, the frequency, and the features of the processor. In the stored serial output of the first two series, every line that describes a processor is replaced with a note, and in all series the frequency is (`70-evidence.py`). The project owner decided on 2026-12-09 that the model of the host is not published.
7. **Welcome message removed.** The welcome message of OpenBSD in the mailboxes is replaced with a note in the stored serial output. It is a file of the release.
8. **File `SHA256`.** The Handoff names the files `SHA256` and `SHA256.sig`. Only the signed lists were retrieved. They contain the checksums, and the unsigned list is not used.
9. **Command line.** The Handoff asks for the complete command line in the record. The record refers to `30-guest.sh` and to the command line that the file printed for a run (section 3).
10. **State of the first start read in the installation run.** `40-install.py` signs in after the first start and reads the kernel message buffer, the system log, and the mailboxes, because the buffer of the first start exists only then.
11. **Directory `served/`** in the work area, besides the four directories that the Handoff names.

## 8. Limits

1. **Audio.** The guest as defined has no audio device. Which audio device the rig uses is not decided. Only the codec `hda-duplex` and a back end without sound were tried with the High Definition Audio device. Why `azalia(4)` finds no codec is not established. No sound was played or recorded with any device.
2. **Graphical session.** No X server was started. The X server driver, the graphical session, the accessibility interface, and pointer events (`input-send-event`) are not examined. The pointing device attached, and no event was sent to it.
3. **Display size.** The frame buffer is 2048 by 2048 pixels. The guest definition sets no size. The display of 1366 by 768 pixels that the task requires is not examined.
4. **Other mechanisms.** The removal of power at a chosen step, the hard reset, and the transfer of files into and out of a guest with a second disk are not examined. Text leaves the guest through the serial port only.
5. **Detection by an unchanged display.** The rig does not read the display. It types when the display has not changed for 12 seconds. The prompt of the installer appeared 14 to 25 seconds after the start, so a pause of the start of more than 12 seconds before the prompt would make the rig type too early. Such a run is expected to fail later, at the waiting time for the restart or for the last line of the guest. This case did not occur and was not tried. The method does not hold for a display that changes while the system waits, such as a clock in a graphical session.
6. **One host.** One host, one QEMU version, one firmware image, one guest at a time. The load of the host was not measured, and the durations vary (39 to 83 seconds for the installation). KVM was used on a processor of one vendor. No OpenBSD host was examined.
7. **Number of runs.** Ten complete installations in ten attempts with a complete response file. This shows no failure rate.
8. **Verification of the sets.** The installer reports no verification of the sets of the official image (O-9). The protection in this rig is the verification of the whole image before each installation. That the image holds no signature file rests on the message of the installer. The content of the image was not inspected.
9. **Comparison of the installed systems.** The comparison of O-10 covers the names of the files below `/usr` on three systems. It does not cover the content of the files or the other filesystems.
10. **Patches and firmware.** The guests are OpenBSD 8.0 as released. No patch and no firmware file was installed, because the guest reaches no mirror. Why `fw_update` tried to retrieve a file only with the processor model of the host was not examined.
11. **Isolation.** O-18 covers the destinations of its table, from an installed system. It does not cover other ports of the host, other protocols, or the installer environment. No control run with an unrestricted network was made, because such a run would give a guest a route to the internet. That a connection to 10.0.2.2 or to `fec0::2` would arrive at the loopback address of the host without the restriction rests on the documentation of QEMU. The address 10.0.2.2 answers echo requests. Whether QEMU answers them itself was not examined.
12. **Secure Boot.** The firmware image without Secure Boot support was used. The state of Secure Boot was not read from the firmware.
13. **Key.** The three copies of the key were obtained on three paths, all of them from OpenBSD over the network. No copy from a medium outside the network was compared.
14. **Final procedure files.** Steps 1 to 9 were run with the procedure files as committed. Steps 6 and 7 were corrected after earlier runs (section 6.1), and the stored results are those of the committed files. In step 2, the committed file retrieved the two signed lists and one file through its staging directory. It verified the other sixteen files in place, because an earlier form of the file had retrieved them.

## 9. Proposed consequences

The architecture role decides on each proposal.

| No. | Statement | Observation | Proposal |
|---|---|---|---|
| C-1 | KOS-OPS-03, section 3.1, row Audio: a High Definition Audio device with `azalia(4)` | O-20, O-24: the driver attaches and finds no codec. The guest has no audio device. | Mark the row as not confirmed. Select the audio device in H-001-04, after sound was played and recorded in a guest. Devices that gave an `audio(4)` device: `AC97` with `auich(4)`, `ES1370` with `eap(4)`, `usb-audio` with `uaudio(4)`. |
| C-2 | KOS-OPS-03, section 3.1, rows Storage, Installation media, Network, Entropy, Display (`efifb(4)`), Keyboard and pointing device | O-20: each named kernel driver attached. | Record the attachment as confirmed for QEMU 11.1.4 with the firmware of section 3. The X server driver `wsfb`, and the function of the entropy device and of the pointing device, stay open. |
| C-3 | KOS-OPS-03, section 3.1: "The exact configuration is fixed by VT-032" | Section 3 and `30-guest.sh` | Refer to this record for the configuration of step 1. Processor count, memory size, disk size, and processor model stay provisional. The table of KOS-OPS-03 has no entry for the processor model. Add one, and fix the model in H-001-04, when the needs of the packages are known. |
| C-4 | KOS-OPS-02, section 2.4, table: key events with `send-key`, capture with `screendump`, the option that writes to temporary files | O-3, O-14, O-15, O-16 | Record the three mechanisms as confirmed on a Linux host with KVM. Pointer events, removal of power, and the transfer by a second disk stay open. |
| C-5 | KOS-OPS-02, section 2.4, table: no mechanism is named for text results of a guest before a second disk exists | O-14: the serial port carried all results of this step. | Consider the serial port as a mechanism for text results. Decide with the result transfer of H-001-04. |
| C-6 | KOS-OPS-02, section 2.4: nothing states how the rig recognizes that a guest waits for input | Section 5 and limit 5 | State the method in the supplement BL-012, with its limits. A method that reads the display or a signal of the guest is to be examined in H-001-04. |
| C-7 | KOS-ARC-05, section 2.1, and ADR-0012, section 1, item 5: the official installation image carries the file sets without the signature file, so that its installer asks whether to continue without verification (PC-7) | O-6, O-9: observed for `amd64/install80.img`, through the message of the installer. | Record the statement as observed on the release for this image. |
| C-8 | ADR-0012, section 1, item 5: in unattended mode an unanswered question of this kind stops the installation | O-5: a question without an answer and without a default stopped the installation. O-6: the answer `no` to the verification question stopped it. The verification question without an answer in the file was not tried. | No change. Leave the remaining case to VT-039. |
| C-9 | KOS-OPS-02, section 2.4, rule 2: guests reach a local copy of the release, package, patch, and firmware directories | O-12: without that copy and without name resolution, `syspatch` reports a failure at the first start, and the start goes on. | No change to the rule. The service for the guest needs name resolution, or a configuration of the guest that names the local copy. Design it in the first later Handoff whose guest needs packages, patches, or firmware. |
| C-10 | KOS-PMG-04, task VT-032: a display of 1366 by 768 pixels | O-2, O-20: the frame buffer is 2048 by 2048 pixels with the device `VGA` and no size set. | Fix the display size of the guest definition in H-001-04. |
| C-11 | RFC 001, section 7: "A guest has no route to the internet or to the local network. It reaches only the local copy of section 5.2." | O-18. In this step the service of the rig offers the response file only, not the local copy. | Keep `65-reach.py` as a step of every later guest definition that changes the network. |

No statement of a document was contradicted, except the audio row (C-1).

**Host operating system of the rig.** RFC 001, section 5.3, asks for a statement on the selection that ADR-0019 leaves to this task. Step 1 was established on a Linux host with KVM. The statement is made when steps 2 and 3 are complete. No OpenBSD host was examined in this step.
