# Hardware Qualification

| Field | Value |
|---|---|
| Document ID | KOS-OPS-03 |
| Version | 1.0.2 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document defines the procedure that produces the evidence for every statement of hardware support that kulea OS makes. It defines the roles, the reference environment, the qualification items `Q-<AREA>`, the format of a qualification record, the review of records submitted by third parties, the publication of the qualified hardware list, and the handling of tier changes. The tiers, their criteria, and the hardware requirements `HW-NNN` are defined in [KOS-REQ-03](../requirements/hardware.md). The platform ceilings are decided in ADR-0003.

Four rules govern the procedure.

1. A qualification record states what was executed on one model with one release. It makes no statement about other models, other configurations of the same product, or other releases (DP-10).
2. The procedure is executed on the installed product in its default configuration. The operator changes no setting except where an item names the change.
3. Actions are performed through the workflows of the product where the function under qualification is a function of the product. The resulting state is read with tools of the base system, so that an item does not depend on the component that it qualifies.
4. A record that supports a release is produced on the artifacts of that release. Runs on OpenBSD development snapshots, on development previews, and on earlier release candidates prepare a qualification. They are not records ([KOS-PMG-05](../project/release-readiness.md), section 3).

No machine has been qualified at the date of this document, and the reference machine models are not selected (VT-034). The procedure is a specification. It has not been executed. Tool names and options were verified in the sources of the base system and in the manual pages named in section 4.1. The behavior of the tools on the baseline release is confirmed by the first qualification run (VT-034), and VT-039 checked the facts taken from the development source tree against the release ([KOS-REF-02](../reference/sources.md)).

## 2. Roles

The roles are held by the project roles of [KOS-FND-01](../foundation/charter.md), section 6.

| Role | Held by | Responsibility |
|---|---|---|
| Project owner | Project owner | Selects the reference machine models ([KOS-REQ-03](../requirements/hardware.md), section 6). Approves the move of a Tier 1 model to a lower tier. Approves the qualified hardware list as part of the release decision. |
| Procedure owner | Architecture role | Maintains this procedure and the reference environment. Evaluates platform eligibility at each baseline adoption (ADR-0003). Compiles the qualified hardware list from the records. |
| Qualification operator | Development role | Executes the qualification items on a machine and produces the record with its evidence files. |
| Reviewer | A member of the architecture role or of the development role who did not produce the record | Checks each record against section 5 and each result against its pass criterion. Proposes the tier. Reviews third-party submissions (section 6). |
| Third-party submitter | A person outside the project | Executes the published procedure on a machine of their own and submits a record (section 6). |

A record is accepted only after review. The operator of a record does not review it.

## 3. Reference environment

The reference environment is the equipment and the configuration against which the items are executed. Its actual composition, with manufacturer, model, and firmware version of each device, is written into every record (section 5).

### 3.1 Virtual reference machine

The virtual reference machine is the platform of the automated acceptance suite (HW-015) and of the tests that remove power or alter artifacts ([KOS-REQ-05](../requirements/acceptance.md), section 3). It is a QEMU virtual machine for the amd64 architecture with UEFI firmware. The table states the device classes. The exact configuration was established by VT-032 and is the guest definition of its record: QEMU 11.1.4 on a Linux host with KVM acceleration, the firmware image that the record names with its checksum, the device models of the table, and the command line (record of VT-032, section 3). QEMU is available as a package of the baseline release ([S-PORTS-QEMU]). Its operation on an OpenBSD host has not been examined.

| Device class | Specified configuration | Driver of the baseline release |
|---|---|---|
| Firmware | UEFI firmware image for QEMU. Secure Boot is not enabled. | Not applicable |
| Processor and memory | Virtual amd64 processors of the QEMU model `qemu64`, without the virtualization extension, and memory, in the variants listed below | Not applicable |
| Storage | One virtual block device as the target disk | `vioblk(4)` |
| Installation media | The installation image attached as a USB storage device, so that the start path is the one of FR-INS-001 | `umass(4)` |
| Network | One virtual network adapter on a network that only the test rig controls | `vio(4)` |
| Entropy | Virtual entropy device | `viornd(4)` |
| Display | A graphics adapter whose frame buffer the firmware passes to the kernel: the QEMU device `VGA` with 4 MB of video memory. The display has 1360 by 768 pixels. | `efifb(4)`, with the X server driver `wsfb` |
| Keyboard and pointing device | USB keyboard and USB pointing device on a virtual USB 3 host controller | `xhci(4)`, `ukbd(4)`, `ums(4)` |
| Audio | A USB audio device (QEMU `usb-audio`). It has no recording channel. | `uaudio(4)` |

The drivers named are enabled in the amd64 kernel configuration of the baseline release ([S-SRC-GENERIC-AMD64]). That configuration enables mode setting drivers for Intel, AMD, and ATI Radeon graphics devices only, and the driver for the virtual graphics adapter of the virtio family is disabled in it. The display of the virtual reference machine is therefore a firmware frame buffer ([S-MAN-EFIFB]), and the X server driver for such a display is not accelerated ([S-MAN-WSFB]). Items Q-GFX and Q-DISP record this state on the virtual reference machine.

VT-032 confirmed on OpenBSD 8.0 that every driver of the table attaches to its device, that the X server runs with the driver `wsfb`, and that QEMU records a tone that is played in the guest. Three results of that task shape the table (record of VT-032).

1. **Display size.** QEMU shows a display whose width is a multiple of 8 pixels, so the virtual reference machine cannot show 1366 by 768 pixels. Its display has 1360 by 768 pixels. A test that names 1366 by 768 pixels runs at 1360 by 768 pixels on this machine (KOS-REQ-05, section 3).
2. **Audio.** A High Definition Audio device gives the guest no audio device: `azalia(4)` attaches and finds no codec. The USB audio device plays sound. Recording is tested on a reference machine.
3. **Processor model.** The packages of the graphical session ran on the model `qemu64`.

The virtual reference machine exists in four variants. Each acceptance item names the variant that it needs.

| Variant | Difference from the standard variant | Used for |
|---|---|---|
| Standard | None. Two processors, 4,096 MB of memory, and a disk of 40 GB (VT-032). The memory size and the disk size stay above the published minimums. | The automated acceptance suite |
| Minimum resources | Memory size and disk size are exactly the minimums that the release publishes under NFR-PRF-001. | FR-INS-022, NFR-PRF-001 |
| Two disks | A second virtual block device. | FR-INS-004, FR-INS-007 |
| Unknown devices | One device without a driver on the PCI bus (QEMU `edu`) and one on the USB bus (QEMU `usb-ccid`), added to the command line of the guest. The kernel reports the first as not configured and attaches the second to the generic driver `ugen(4)`. QEMU 11.1.4 has no model of a wireless network adapter and no model of a network adapter whose firmware is not on the installation media (VT-032). These two cases are tested on a reference machine. | FR-INS-003, HW-017 |

How the test rig sends input to the guest, captures its display, and collects result files is part of the test rig design (ADR-0019, [KOS-OPS-02](ci.md)).

### 3.2 Reference access point

Q-WIFI is executed against one access point in the following configuration.

| Property | Configuration |
|---|---|
| Radios | One radio in the 2.4 GHz band and one in the 5 GHz band, both active. |
| Network names | One network name for each band, so that the name identifies the band of an association. |
| Security | WPA2 with a passphrase (pre-shared key) on both networks. Modes that require WPA3 and enterprise authentication are off ([KOS-REQ-03](../requirements/hardware.md), section 5). |
| Passphrase | A test passphrase of 20 printable ASCII characters, recorded with the environment. |
| Channels | A fixed channel in each band, without automatic channel selection. The 5 GHz channel is one that does not require radar detection, so that the access point does not change channel during a measurement. |
| Channel width and modes | 20 MHz in the 2.4 GHz band with 802.11n enabled. 80 MHz in the 5 GHz band with 802.11ac enabled. |
| Addresses | IPv4 addresses by DHCP and IPv6 prefixes by router advertisement, provided by the reference network of section 3.3. |
| Placement | The machine under qualification stands 2 to 5 metres from the access point with a free line of sight. No other client transfers data during a measurement. |

### 3.3 Reference network and reference host

| Element | Configuration |
|---|---|
| Reference switch | An Ethernet switch with 1000BASE-T ports. For a machine with a faster Ethernet port, a switch that offers the speed of that port. The record states the highest speed of the switch. |
| Reference host | A computer that runs the baseline OpenBSD release and is connected to the reference switch by cable. It runs `tcpbench -s`, serves the reference data file with `httpd(8)`, and answers ICMP echo requests ([S-MAN-TCPBENCH], [S-MAN-HTTPD]). |
| Address service | DHCP and router advertisements for the wired and the wireless network. |
| Software sources | The machine under qualification reaches the package, patch, and firmware sources that the product uses, either the public ones or copies on the reference host. |

### 3.4 Reference peripherals and files

| Item | Description |
|---|---|
| USB keyboard and USB pointing device | Wired devices of the standard human interface device class. |
| USB storage device | A device with one FAT filesystem that holds the reference data file. |
| External display | A display with a native resolution of at least 1920 by 1080, with a cable for each connector type of the machine. |
| Headphones | Wired headphones with a 3.5 mm plug. |
| USB audio device | A device of the USB audio class with a headphone output. It is used by the acceptance case for the selection of the output device (KOS-REQ-05, AT-DSK-05). |
| Reference sound file | A WAV file of 30 seconds: a 1 kHz tone on the left channel for 10 seconds, on the right channel for 10 seconds, and on both for 10 seconds. |
| Reference data file | A file of 1 GiB of pseudo-random data whose SHA-256 checksum is recorded with the environment. |
| Camera test page | A page that requests the camera through the media interface of the browser and shows the stream. How it is served so that the default browser grants access is fixed by VT-034. |

### 3.5 State of the machine under qualification

1. The firmware of the machine is at the version stated in the record. Firmware settings are at their defaults, except that Secure Boot is off (KOS-REQ-03, section 5) and the start from USB storage is permitted. Every changed setting is listed in the record.
2. The product is installed by the Installer from the installation media of the release under qualification, in two installations: installation E with disk encryption, which is the default, and installation P without disk encryption.
3. After installation, the Setup Assistant is completed and all available updates are installed, except where an item states otherwise.
4. Portable computers are connected to external power, except in Q-POWER.
5. The operator works in the session of the administrator account created during installation. Commands that read state are run in a terminal, with `doas(1)` where a tool requires it.

## 4. Qualification items

### 4.1 Common rules

**Results.** Each item ends with one of four results: *pass*, *fail*, *not applicable* (the model lacks the hardware, with the reason), or *not executed* (with the reason). An item passes only when every part of its pass criterion is met and every evidence file listed for it is part of the record.

**Method codes.** The codes are those of [KOS-REF-03](../reference/conventions.md), section 5.4: T (test), D (demonstration: the function is operated on the hardware and observed to work), and I (inspection).

**Time limits.** Limits such as 300 seconds for a start are qualification limits. They decide whether an item passes. They are not the performance budgets of NFR-PRF-004.

**Order.** The items are executed in the order of the table. Q-BOOT produces the two installations that the other items use. Q-FW is executed on installation E before a network is connected for the first time.

| Item | Area | Requirement | Applies to | Installation |
|---|---|---|---|---|
| Q-BOOT | Start and installation | HW-001 | Every model | E and P |
| Q-FW | Firmware | HW-014 | Every model | E |
| Q-CPU | Processor, memory, thermal behavior | HW-002 | Every model | E |
| Q-GFX | Graphics | HW-003 | Every model | E |
| Q-DISP | Display outputs and backlight | HW-004 | Models with an external display connector or an internal display | E |
| Q-ETH | Wired networking | HW-007 | Models with an Ethernet port | E |
| Q-WIFI | Wireless networking | HW-005 | Models with a wireless adapter | E |
| Q-AUDIO | Audio | HW-006 | Every model | E |
| Q-STOR | Storage | HW-010 | Every model | E and P |
| Q-USB | USB and input devices | HW-011 | Every model | E |
| Q-CAM | Camera | HW-012 | Models with an internal camera | E |
| Q-POWER | Suspend, resume, power | HW-008 | Every model; suspend and battery parts for portable models | E |
| Q-HIB | Hibernation | HW-009 | Portable models | E and P |
| Q-LIMITS | Unavailable functions and devices without a driver | HW-013, HW-017 | Every model | E |

**Tools.** The items use the following tools of the baseline release. No tool is installed for qualification.

| Tool | Use in the items | Source |
|---|---|---|
| `dmesg(8)`, `/var/run/dmesg.boot` | Kernel messages of the current start: attached drivers, firmware identification, devices reported as "not configured" | [S-SRC-RC], [S-SRC-AUTOCONF], [S-SRC-AMD64-MACHDEP] |
| `sysctl(8)` | `hw.vendor`, `hw.product`, `hw.version`, `hw.ncpufound`, `hw.ncpuonline`, `hw.blockcpu`, `hw.physmem`, `hw.sensors`, `hw.perfpolicy`, `hw.cpuspeed` | [S-MAN-SYSCTL2], [S-SRC-SCHED] |
| `pcidump(8)`, `usbdevs(8)` | PCI devices with vendor, product, and class; USB devices with vendor, product, and attached driver | [S-MAN-PCIDUMP], [S-MAN-USBDEVS] |
| `fw_update(8)` | `-l` lists the drivers of the machine for which firmware packages exist; `-n` reports the steps without performing them | [S-MAN-FW-UPDATE], [S-SRC-FW-UPDATE] |
| `ifconfig(8)` | Link status, media, addresses, wireless scan results, network name and channel of an association | [S-MAN-IFCONFIG], [S-SRC-IFCONFIG] |
| `tcpbench(1)`, `ping(8)`, `ftp(1)`, `netstat(1)` | Data transfer for a stated time, reachability with a time stamp, file download, interface failure counters | [S-MAN-TCPBENCH], [S-MAN-PING], [S-SRC-FTP], [S-MAN-NETSTAT] |
| `sha256(1)`, `dd(1)` | Checksums, processor load, and the reference write | [S-MAN-SHA256], [S-MAN-DD] |
| `aucat(1)`, `sndioctl(1)` | Playback and recording of a file, and the values of `output.level` and `output.mute` | [S-MAN-AUCAT], [S-MAN-SNDIO] |
| `apm(8)`, `zzz(8)`, `ZZZ(8)` | Power source, battery charge, suspend, and hibernation | [S-MAN-APMD] |
| `xrandr(1)`, `glxinfo(1)`, `xbacklight(1)`, `video(1)` | Display outputs and modes, the renderer of the graphics library, backlight level, capabilities of a video device | [S-MAN-XRANDR], [S-MAN-GLXINFO], [S-MAN-XBACKLIGHT], [S-MAN-VIDEO1] |
| `wsconsctl(8)` | `display.brightness` | [S-MAN-KBD] |

### Q-BOOT Start and installation

- **Requirement:** HW-001
- **Applies to:** Every model.
- **Procedure:**
  1. Record the identification of the model: `hw.vendor`, `hw.product`, `hw.version`, the firmware line of `dmesg` (`bios0` with vendor, version, and date), and the identifiers of processor, graphics device, wireless adapter, and storage controller ([KOS-REQ-03](../requirements/hardware.md), section 2).
  2. Start the installation media from a USB storage device through the UEFI firmware, with Secure Boot off. Record whether any input other than the boot-device selection of the firmware was needed.
  3. Install with disk encryption (installation E) without network access. Start the installed system and save the output of `dmesg`.
  4. Sign in and leave the Setup Assistant uncompleted. From the session menu, shut the computer down and start it again five times, and restart it five times. At each start, enter the passphrase when the boot loader asks for it, and measure the time from that entry to the sign-in screen.
  5. Repeat steps 3 and 4 without disk encryption (installation P). The time is measured from power-on or from the restart request.
- **Pass criterion:** The media start to the first screen of the Installer. Both installations complete with the completion screen of the Installer. Each installed system reaches a sign-in screen that accepts input in ten consecutive starts, each within 300 seconds, with no operator action other than the entry of the passphrase.
- **Method:** D, T
- **Evidence:** Model identification. `dmesg` output of the first start of each installation. A table of the 20 starts with kind (shutdown or restart), time, and result.

### Q-FW Firmware

- **Requirement:** HW-014
- **Applies to:** Every model.
- **Procedure:**
  1. On installation E, before a network has been connected and before the Setup Assistant has been completed, save the output of `fw_update -l` and the list of firmware packages registered in the package database.
  2. Connect a network and complete the firmware step of the Setup Assistant (FR-FBS-003). Restart when the Setup Assistant states that a restart is required.
  3. Save the list of registered firmware packages again, and save the output of `fw_update -n`.
  4. For each registered firmware package, record its source: the installation media or the download by the firmware tool.
- **Pass criterion:** After step 2, a firmware package is registered for every driver that `fw_update -l` listed, and `fw_update -n` reports no firmware to add. Each device whose driver is on the list operates in the item that qualifies it. The record lists every firmware package with its version and source.
- **Method:** T, I
- **Evidence:** The three saved outputs. The table of firmware packages with version and source.

### Q-CPU Processor, memory, and thermal behavior

- **Requirement:** HW-002
- **Applies to:** Every model.
- **Procedure:**
  1. Save `hw.ncpufound`, `hw.ncpuonline`, `hw.blockcpu`, `hw.physmem`, `hw.perfpolicy`, and the `cpu0` and memory lines of `dmesg`. Confirm that `sysctl.conf(5)` sets neither `hw.blockcpu` nor `hw.smt`.
  2. Record the microcode revision that the `cpu0` line of `dmesg` shows after the word "patch", from the first start of installation E and from a start after Q-FW.
  3. Start one process `sha256 < /dev/zero` for each online processor and stop all of them after 1,800 seconds. Every 60 seconds during the load, save `hw.sensors` and `hw.cpuspeed`.
  4. After the load, save `dmesg` and confirm that the session responds.
- **Pass criterion:** `hw.ncpufound` equals the number of logical processors in the specification of the processor. `hw.blockcpu` has the default value of the baseline release, and `hw.ncpuonline` equals `hw.ncpufound` less the logical processors of the classes that `hw.blockcpu` names. When `fw_update -l` lists a microcode driver (`intel` or `amd`), its firmware package is registered and the microcode revision after Q-FW is not lower than before. `hw.physmem` is at least 85 percent of the installed memory, and the record states the memory that the firmware reserves for graphics. The load runs for 1,800 seconds without a shutdown, a restart, a kernel panic, or a critical temperature message of the kernel.
- **Method:** D, T
- **Evidence:** The saved values. The two microcode revisions. The series of sensor and speed samples with the highest temperature. `dmesg` after the load.

The number of online processors is the number of processors on which the scheduler places processes, and the processors of a blocked class are removed from it ([S-SRC-SCHED]). The boot loader of the baseline release loads the microcode file from the firmware directory of the installed system, and the kernel prints the revision in use ([S-SRC-AMD64-MACHDEP]). When the two revisions of step 2 are equal, the record states that the firmware of the machine already held the revision. How the revision inside a firmware package is read with tools of the base system is established by VT-034, and the comparison is then added to the pass criterion. The kernel reports a critical temperature of a thermal zone with a message and shuts the system down ([S-SRC-ACPITZ]).

### Q-GFX Graphics

- **Requirement:** HW-003
- **Applies to:** Every model.
- **Procedure:**
  1. Save the lines of `dmesg` that show the graphics device, the driver attached to it, and the `wsdisplay` device attached to that driver.
  2. In the session, save the output of `xrandr` and of `glxinfo -B`.
- **Pass criterion:** One of the mode setting drivers of the baseline release (`inteldrm`, `amdgpu`, `radeondrm`) is attached to the graphics device. For the internal display, or the primary display of a model without one, the mode that `xrandr` marks as current is the mode that it marks as preferred, and it equals the native resolution in the specification of the display. The renderer that `glxinfo` reports names the graphics device of the model and is not a software rasterizer of the graphics library.
- **Method:** D, T
- **Evidence:** The saved outputs.

`xrandr` marks preferred modes with "+" and the current mode with "*" ([S-MAN-XRANDR]). `glxinfo` reports the renderer of the graphics library, and its option `-B` limits the output to the basic information ([S-MAN-GLXINFO]). The graphics library of OpenBSD 8.0 builds two software rasterizers, whose renderer strings are `softpipe` and `llvmpipe (LLVM <version>, <n> bits)` (record of VT-039, section 6.4). In VT-032 the virtual reference machine reported `llvmpipe` (record of VT-032).

### Q-DISP Display outputs and backlight

- **Requirement:** HW-004
- **Applies to:** Models with an external display connector, for the connector part. Models with an internal display, for the brightness part.
- **Procedure:** For each connector type of the model:
  1. With the session running, connect the reference external display. Measure the time until the display configuration of the desktop offers it. Save the output of `xrandr`.
  2. Select the mirrored arrangement and confirm that both displays show the same content at a mode that both support.
  3. Select the extended arrangement, move a window to the external display, and save the output of `xrandr`.
  4. Suspend and resume. Save the output of `xrandr` and compare it with that of step 3.
  5. Remove the display. Measure the time until all windows are on the remaining display.

  For the internal display: press the brightness keys, and move the brightness control that the desktop session provides (FR-DSK-006). Before and after each action, save the value of `xbacklight -get` or of `wsconsctl display.brightness`.
- **Pass criterion:** For every connector type, connection and removal take effect within 10 seconds, both arrangements operate, and the arrangement after resume equals the arrangement before suspend. The brightness keys and the brightness control each change the visible backlight and the saved value.
- **Method:** D
- **Evidence:** The saved outputs, the two times for each connector type, and the brightness values.

A desktop computer without an internal display is tested with two external displays where it has two connectors. A connector that delivers a display signal only through USB4 or Thunderbolt tunnelling is not qualified and is listed as a limitation (KOS-REQ-03, section 5).

### Q-ETH Wired networking

- **Requirement:** HW-007
- **Applies to:** Models with an Ethernet port.
- **Procedure:**
  1. With the wireless network off, connect the port to the reference switch. After 30 seconds, save the output of `ifconfig` for the interface.
  2. Save the failure counters of the interface (`netstat -I` with the interface name).
  3. Download the reference data file from the reference host with `ftp(1)` and compute its checksum with `sha256(1)`.
  4. Send data to the reference host for 60 seconds with `tcpbench -t 60`.
  5. Save the failure counters again.
- **Pass criterion:** The interface reports the status "active", an IPv4 address obtained by DHCP, and an IPv6 address formed from the advertised prefix. The media line shows the highest speed common to the port and the reference switch, in full duplex. The checksum of the downloaded file equals the recorded checksum. `tcpbench` runs for the full time. The input and output failure counters did not increase.
- **Method:** D, T
- **Evidence:** The saved outputs, the checksum, and the summary line of `tcpbench`.

### Q-WIFI Wireless networking

- **Requirement:** HW-005
- **Applies to:** Models with a wireless adapter.
- **Procedure:**
  1. With no cable connected, open the network selection of the desktop (FR-NET-002) and save the list of networks. Save the output of `ifconfig` with the interface name and `scan`.
  2. Join the 2.4 GHz reference network with its passphrase through the network selection. Save the output of `ifconfig` for the interface. Remove the network from the stored networks.
  3. Join the 5 GHz reference network in the same way and save the output of `ifconfig`.
  4. Start `tcpbench -t 1800` toward the reference host. Every 10 seconds, save the status line and the wireless line of `ifconfig` for the interface.
  5. In each suspend cycle of Q-POWER, measure the time from resume to the first answered echo request, as Q-POWER describes.
- **Pass criterion:** Both reference networks appear in the network selection and in the scan output. Each join results in the status "active" with the network name of the band, a channel of that band, and an address obtained from the reference network. All 180 samples of step 4 show the status "active" and the hardware address of the same access point radio, and `tcpbench` runs for the full 1,800 seconds. In each suspend cycle, the reference host answers within 30 seconds after resume.
- **Method:** D, T
- **Evidence:** The saved outputs, the sample series, the summary line of `tcpbench`, and the table of rejoin times.

The scan output lists, for each access point, the network name, channel, hardware address, signal strength, and security flags ([S-MAN-IFCONFIG], [S-SRC-IFCONFIG]). Channels 1 to 13 belong to the 2.4 GHz band, and channels 36 and above to the 5 GHz band. An adapter that operates in one band only fails this item and is recorded with that limitation.

### Q-AUDIO Audio

- **Requirement:** HW-006
- **Applies to:** Every model. The speaker part applies to models with internal speakers, and the microphone part to models with an internal microphone.
- **Procedure:**
  1. Play the reference sound file with `aucat -i` through the internal speakers.
  2. Connect the headphones and play the file again.
  3. During playback, press the volume keys and the mute key, and move the volume control of the desktop. After each action, save `sndioctl output.level` and `sndioctl output.mute`.
  4. With audio recording at its default, record 10 seconds of speech with `aucat -o` and play the recording.
  5. Enable audio recording in Settings (FR-SEC-004), record 10 seconds of speech, and play the recording. Disable audio recording again.
- **Pass criterion:** The tone is audible from the left speaker, the right speaker, and both, in the order of the file, and in the same order in the headphones. Each volume action changes the audible level and the value of `output.level`, and the mute key changes `output.mute` and silences the output. The recording of step 4 is silent. The recording of step 5 reproduces the speech.
- **Method:** D
- **Evidence:** The saved values and the two recordings.

### Q-STOR Storage

- **Requirement:** HW-010
- **Applies to:** Every model. The item is executed once on installation E and once on installation P.
- **Procedure:**
  1. Save `dmesg`. In the home directory, write a file of 4 GiB of pseudo-random data with `dd(1)` from `/dev/random`, and compute its checksum with `sha256(1)`.
  2. Run `sync(8)` and restart the computer from the session menu.
  3. Compute the checksum of the file again. Save `dmesg` and delete the file.
- **Pass criterion:** Q-BOOT passed for the installation. The two checksums are equal. `dd` reports the full amount written. The kernel messages after the test contain no message of the storage controller, the disk, or the encrypted volume that was not present before the test.
- **Method:** D, T
- **Evidence:** The output of `dd`, both checksums, and both `dmesg` outputs.

### Q-USB USB and input devices

- **Requirement:** HW-011
- **Applies to:** Every model.
- **Procedure:**
  1. For each USB port of the model, with the session running: connect the USB keyboard and type a line of text, connect the USB pointing device and move the pointer, and connect the USB storage device, open it in the file manager (FR-FIL-002), compute the checksum of the reference data file on it, and detach it. After each connection, save the output of `usbdevs -v`.
  2. At the sign-in screen, enter the account name and the password with the internal keyboard and move the pointer with the internal pointing device.
  3. In the session, type with the internal keyboard, move the pointer, select with the primary and the secondary button, and scroll a document with two fingers on a touchpad.
- **Pass criterion:** At every port, each of the three devices appears in `usbdevs -v` with its driver and operates, and the checksum of the reference data file is the recorded one. The internal keyboard and the internal pointing device operate at the sign-in screen and in the session, including two-finger scrolling.
- **Method:** D
- **Evidence:** A table of the ports with the result for each device, the saved outputs, and the checksums.

A port with a connector for which the reference peripherals have no plug is tested through a passive adapter, which the record names. Functions of a port that depend on USB4 or Thunderbolt tunnelling are not qualified (KOS-REQ-03, section 5).

### Q-CAM Camera

- **Requirement:** HW-012
- **Applies to:** Models with an internal camera.
- **Procedure:**
  1. Save the lines of `dmesg` that show the camera and its driver, and the output of `video -q`.
  2. With video recording at its default, open the camera test page in the default browser.
  3. Enable video recording in Settings (FR-SEC-004), open the camera test page again, and observe the image for 60 seconds. Disable video recording again.
- **Pass criterion:** A video driver is attached to the camera. In step 2 the page shows no camera image. In step 3 the page shows the moving image of the camera for 60 seconds.
- **Method:** D
- **Evidence:** The saved outputs and a screen capture of step 3.

When the item fails or is not executed, the model is listed with the limitation that the camera is not qualified. The requirement is a SHOULD requirement, and the failure does not lower the tier.

### Q-POWER Suspend, resume, and power

- **Requirement:** HW-008, with the lock check of NFR-SEC-009
- **Applies to:** Part A applies to every model. Parts B and C apply to portable models.
- **Procedure:**
  - **Part A, shutdown and restart.** The ten starts of installation E in Q-BOOT are initiated from the session menu.
  - **Part B, power source and battery.** With external power connected, save `apm -a`, `apm -l`, and `apm -b`. Disconnect external power, wait 10 minutes, and save them again. Compare with the power indicator of the desktop. Reconnect external power.
  - **Part C, suspend and resume.** Join the 5 GHz reference network with no cable connected, open a document with unsaved text, and start a loop in a terminal that appends, once per second, the time in seconds and the result of `ping -c 1 -w 1` toward the reference host to a file. Perform 20 consecutive cycles: 10 with Suspend from the session menu and 10 by closing the lid. Leave the computer suspended for 60 seconds in each cycle and resume it as the model provides. After each resume, record whether the lock screen is shown and whether any content of the session is visible before the password is entered. Unlock with the internal keyboard, move the pointer, play the reference sound file, and confirm that the document is unchanged.
- **Pass criterion:** Part A: Q-BOOT passed for installation E. Part B: `apm -a` reports 1 with external power and 0 without it, the charge reported by `apm -l` is lower after the 10 minutes on battery, and the power indicator of the desktop shows the same power source and a charge within 2 percentage points of `apm -l`. Part C: all 20 cycles complete. After each resume the lock screen is shown, no session content is visible before the password is entered, display, keyboard, pointing device, and audio operate, the document is unchanged, and the reference host answers within 30 seconds. The system log contains one suspend entry and one resume entry of `apmd(8)` for each cycle.
- **Method:** D, T
- **Evidence:** The saved `apm` values. A table of the 20 cycles with the path, the lock result, the device results, and the rejoin time. The log of the loop. The `apmd` entries of the system log.

`apm -a` reports 0 for a disconnected and 1 for a connected external power source, and `apm -l` reports the estimated battery charge in percent ([S-MAN-APMD]). `apmd(8)` writes a log entry when the system suspends and when it resumes ([S-SRC-APMD]). The rejoin time of a cycle is taken from the log of the loop: the suspension leaves a gap in the recorded times, and the rejoin time is the difference between the first time after the gap and the time of the first answered request after it. On a model that is not portable, part C is executed when suspend is to be listed as a qualified function. Otherwise the entry of the model states that suspend is not qualified.

### Q-HIB Hibernation

- **Requirement:** HW-009
- **Applies to:** Portable models whose installation has a swap area sized for hibernation (ADR-0013).
- **Procedure:** On installation E, open a document with unsaved text and request hibernation with `ZZZ(8)`. When the computer has powered down, start it, enter the passphrase when the boot loader asks for it, and unlock the session. Perform five consecutive cycles. Repeat the five cycles on installation P.
- **Pass criterion:** In all ten cycles the computer powers down, the session returns locked after the start, no session content is visible before the password is entered, the document is unchanged, and network and audio operate.
- **Method:** D
- **Evidence:** A table of the ten cycles and the `apmd` entries of the system log.

When the item fails or is not executed, the model is listed with the limitation that hibernation is not qualified. The requirement is a SHOULD requirement, and the failure does not lower the tier.

### Q-LIMITS Unavailable functions and devices without a driver

- **Requirement:** HW-013, HW-017
- **Applies to:** Every model.
- **Procedure:**
  1. Save the lines of `dmesg` that end in "not configured", the output of `pcidump -v`, and the output of `usbdevs -v`.
  2. From these outputs and from the specification of the model, list each device of the classes of KOS-REQ-03, section 5, that the model contains: a Bluetooth controller, a fingerprint reader, a Trusted Platform Module, a USB4 or Thunderbolt controller, a wireless adapter with 802.11ax capability, and the Secure Boot function of the firmware.
  3. List each device that the kernel reports as not configured, with its bus identifiers, and each USB device whose only driver is `ugen(4)`.
  4. Start the installation media and save the hardware summary of the Installer (FR-INS-003). In the installed system, save the Hardware Report (FR-TRB-001).
  5. Compare the lists of steps 2 and 3 with the hardware summary and with the Hardware Report.
- **Pass criterion:** Every device of step 2 is stated in the hardware summary of the Installer as a function that the baseline release does not provide. Every device that the kernel reports as not configured appears in the hardware summary and in the Hardware Report with its bus identifiers. The limitations proposed for the entry of the model on the qualified hardware list repeat the devices of step 2.
- **Method:** T, I
- **Evidence:** The saved outputs, the two lists, the hardware summary, the Hardware Report, and the comparison.

The kernel marks a device for which no driver attaches with the words "not configured" ([S-SRC-AUTOCONF]). A USB device without a specific driver attaches to `ugen(4)` and is not reported in that way ([S-MAN-UGEN]). Step 3 therefore reads such devices from `usbdevs -v`, which names the driver of each device ([S-MAN-USBDEVS]). On a model without a device that lacks a driver, the criterion of HW-017 is demonstrated on the variant "unknown devices" of the virtual reference machine (section 3.1).

## 5. Qualification record

A qualification record is one directory with a record file and the evidence files. The record file is plain text in a fixed layout, so that the qualified hardware list is generated from the records.

| Section of the record | Content |
|---|---|
| Model | Manufacturer, product name, and model number. Identifiers of processor, graphics device, wireless adapter, and storage controller. Installed memory and storage size. Kind of model: portable, desktop, or virtual. |
| Firmware | Firmware vendor, version, and date. Every firmware setting that differs from the default. |
| Software | kulea OS version and baseline release (ADR-0026). Checksum of the installation image. Patch level of the base system and date of the package update at the time of the run. |
| Run | Dates of the run. Name of the operator and of the reviewer, or "third party" with the name that the submitter chose to publish. |
| Reference environment | Access point, switch, reference host, and peripherals with manufacturer, model, and firmware version. Deviations from section 3. |
| Results | For each item: result, the measured values that the pass criterion names, and the names of the evidence files. |
| Firmware packages | The table of Q-FW. |
| Limitations | Every failed, not applicable, or not executed item in the wording proposed for the qualified hardware list, and the devices of Q-LIMITS. |
| Acceptance tests | The result of each acceptance test group that the proposed tier requires on the model ([KOS-REQ-03](../requirements/hardware.md), section 3.2), with a reference to the test record. |
| Proposed tier | The tier that the operator proposes, the tier that the reviewer confirms, and the reasons where they differ. |
| Hardware Report | The report of the installed system in its redacted form (FR-TRB-002). |

Rules for records:

1. Evidence files are the unedited outputs of the tools. Serial numbers, hardware addresses, the computer name, account names, and network names are removed from the published copy in the same way as in the Hardware Report.
2. A record is not changed after review. A correction is a new record that names the record it replaces.
3. Records of the project are part of the release records and are published with the qualified hardware list.

## 6. Third-party submissions

A person outside the project may qualify a machine and submit the record. The project collects no hardware data from installed systems (RC-5). A submission is a deliberate act of the submitter.

1. **Content.** A submission is a complete record in the format of section 5, produced with this procedure on a published release of the current release series. The reference environment is the equipment of the submitter. The record states it, and it states each deviation from section 3.
2. **Acceptance tests.** The acceptance test groups that Tier 2 requires are executed on the machine in the form that [KOS-REQ-05](../requirements/acceptance.md), section 2, defines for execution on a model.
3. **Personal data.** The submitter decides under which name the record is published. The record contains the redacted Hardware Report. The reviewer removes personal data that a submission contains beyond that.
4. **Review.** A reviewer checks that the record is complete, that the identifiers in the kernel messages, the device lists, and the Hardware Report agree with each other and with the stated model, that the software identification names a published release, and that each result is supported by the evidence file that its item requires. A result with method D that rests on the observation of the submitter is accepted on their statement and is marked as such.
5. **Result.** An accepted record is evidence for Tier 2 or Tier 3 and is marked as third-party evidence on the qualified hardware list. It is never evidence for Tier 1, which requires hardware that the project holds. A record that is incomplete or inconsistent is returned with the reasons.
6. **No listing without a record.** A report that OpenBSD or kulea OS starts on a machine is not a submission and leads to no entry on the list.

## 7. Publication of the qualified hardware list

1. **Content.** The qualified hardware list contains one entry for each model with an accepted record for the release series. An entry states the identification of the model, the tier, the limitations, the date of the record, the baseline release (HW-016), the kulea OS version of the record, the installation path, the origin of the evidence (project or third party), and a reference to the record.
2. **Generation.** The list is generated from the record files. No entry is written by hand. A model without an accepted record does not appear.
3. **Platform statements.** The list is preceded by the platform eligibility table of [KOS-REQ-03](../requirements/hardware.md), section 4, and by the limits that apply to every platform (KOS-REQ-03, section 5). Every arm64 entry carries the statements that ADR-0003 requires.
4. **Publication.** The list is published with each release: in the release notes, in the packaged user guide (FR-DOC-004), and on the project site. The list of a release is not changed after publication, except to add entries from third-party records accepted later and to add a limitation that became known. Each change is dated.
5. **State at the date of this document.** The list is empty.

## 8. Tier changes

The rules of [KOS-REQ-03](../requirements/hardware.md), section 3.3, are applied as follows.

1. **Assignment.** The reviewer assigns to a model the highest tier whose criteria the record meets in full, within the ceiling of its platform.
2. **Validity.** A record supports the entry of a model for the release on which it was produced and for the later releases of the same release series whose changes do not affect the qualified functions. The release readiness record of each later release states whether qualification was repeated and why ([KOS-PMG-05](../project/release-readiness.md), section 4.12).
3. **Expiry.** When a new release series is published, a model without a record on that series is removed from Tier 1 and Tier 2 in the list of that series.
4. **Failure on a Tier 1 model.** A failed item with a MUST requirement on a Tier 1 reference machine blocks the release, and a defect is recorded ([KOS-OPS-04](quality-assurance.md), section 5). The release proceeds when the failure is corrected and the item passes, or when the project owner approves the move of the model to a lower tier. The reference set then still contains three Tier 1 models, or the release does not meet RRC-25.
5. **Failure on a Tier 2 model.** The failure is added to the limitations of the entry. When a requirement that Tier 2 names fails, the model is moved to Tier 3.
6. **Promotion.** A model is moved to a higher tier only by a new record that meets the criteria of that tier. A third-party record does not promote a model to Tier 1.
7. **Platform ceiling.** A change of the highest tier of a platform requires a superseding ADR and the approval of the project owner (ADR-0003).
8. **Withdrawal.** When a defect that invalidates a published entry becomes known after a release, the entry is corrected with a dated note, and the defect is handled under KOS-OPS-04, section 5.

<!-- source-links -->
[S-MAN-APMD]: ../reference/sources.md#s-man-apmd
[S-MAN-AUCAT]: ../reference/sources.md#s-man-aucat
[S-MAN-DD]: ../reference/sources.md#s-man-dd
[S-MAN-EFIFB]: ../reference/sources.md#s-man-efifb
[S-MAN-FW-UPDATE]: ../reference/sources.md#s-man-fw-update
[S-MAN-GLXINFO]: ../reference/sources.md#s-man-glxinfo
[S-MAN-HTTPD]: ../reference/sources.md#s-man-httpd
[S-MAN-IFCONFIG]: ../reference/sources.md#s-man-ifconfig
[S-MAN-KBD]: ../reference/sources.md#s-man-kbd
[S-MAN-NETSTAT]: ../reference/sources.md#s-man-netstat
[S-MAN-PCIDUMP]: ../reference/sources.md#s-man-pcidump
[S-MAN-PING]: ../reference/sources.md#s-man-ping
[S-MAN-SHA256]: ../reference/sources.md#s-man-sha256
[S-MAN-SNDIO]: ../reference/sources.md#s-man-sndio
[S-MAN-SYSCTL2]: ../reference/sources.md#s-man-sysctl2
[S-MAN-TCPBENCH]: ../reference/sources.md#s-man-tcpbench
[S-MAN-UGEN]: ../reference/sources.md#s-man-ugen
[S-MAN-USBDEVS]: ../reference/sources.md#s-man-usbdevs
[S-MAN-VIDEO1]: ../reference/sources.md#s-man-video1
[S-MAN-WSFB]: ../reference/sources.md#s-man-wsfb
[S-MAN-XBACKLIGHT]: ../reference/sources.md#s-man-xbacklight
[S-MAN-XRANDR]: ../reference/sources.md#s-man-xrandr
[S-PORTS-QEMU]: ../reference/sources.md#s-ports-qemu
[S-SRC-ACPITZ]: ../reference/sources.md#s-src-acpitz
[S-SRC-AMD64-MACHDEP]: ../reference/sources.md#s-src-amd64-machdep
[S-SRC-APMD]: ../reference/sources.md#s-src-apmd
[S-SRC-AUTOCONF]: ../reference/sources.md#s-src-autoconf
[S-SRC-FTP]: ../reference/sources.md#s-src-ftp
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-GENERIC-AMD64]: ../reference/sources.md#s-src-generic-amd64
[S-SRC-IFCONFIG]: ../reference/sources.md#s-src-ifconfig
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-SCHED]: ../reference/sources.md#s-src-sched
