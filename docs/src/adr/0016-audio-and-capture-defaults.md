# ADR-0016: Audio and media capture defaults

| Field | Value |
|---|---|
| Decision ID | ADR-0016 |
| Title | Audio and media capture defaults |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |
| Result of VT-015 | 2026-12-15, on OpenBSD 8.0 in a guest of the test rig (record of VT-015). Section 8, item 1: shown for the browser and for three candidate players, with no sound server. Item 2: volume and mute from the panel are shown; the mixer presents no device control; playback reaches the USB audio device, and the selection of another device was not exercised. Item 3: the volume keys change the level with the USB audio device; the mute key had no effect, which is not determined; the internal device is not observable in the rig. Item 6: with recording off the browser receives silence and no error (fact 6); capture with recording on, and the camera, are not observable in the rig. No result contradicts a fact of section 1. |
| Result of VT-039 | 2026-12-09 (record of VT-039, section 6.4). Section 8, item 5: recorded. The video device nodes of OpenBSD 8.0 belong to root with the mode 600, and a console session receives no additional group; section 6, rule 6, states what follows. Fact 10 on the sound servers in the packages was corrected with version 0.3.0. |
| Result of VT-010 | 2026-12-28, for a working set of packages that is no decision (record of VT-010, rows C-1 and I-1, and the files of its closure). Section 6, rule 1: the working set holds the package `pulseaudio`, which installs a sound server (fact 10). The speech synthesizer `espeak` needs the library `pcaudiolib`, and that library needs the package. The installation of row I-1 installed it. Whether a program starts the sound server in a session was not observed; VT-018 examines it. |

## 1. Context

This decision covers three matters: the audio system through which applications play and record sound, whether the default session contains an additional sound server, and the state of audio and video recording in a newly installed system together with the way that state is changed.

The original project drafts list the audio daemon of the base system among the default services and make no statement on capture.

The facts that bear on the decision are:

1. **Audio system of the base system.** Programs reach the audio hardware through `sndiod(8)`, which serves several programs at a time and converts between the formats of programs and hardware. The server is enabled in the default configuration of the base system and listens on a UNIX-domain socket only, unless an option names a network address. The device nodes of the audio hardware belong to the group of the audio server and are not accessible to user accounts ([S-MAN-SNDIO], [S-SRC-RC-CONF], [S-MAN-AUDIO-VIDEO]).
2. **One user at a time.** The manual states: "For privacy reasons only one user may have connections to sndiod(8) at a given time." A user is identified by a session cookie that is stored in the home directory ([S-MAN-SNDIO]).
3. **Devices.** The default configuration of the server uses the first four audio devices. On most computers the internal device is the first and a USB audio device becomes the second when it is attached. Programs use a default device name that is bound to the first device. The binding is changed with the control `server.device`. The server does not switch to a device that is attached while it runs. When the device in use is detached, the server falls back to the last device that worked, and after a switch to a USB device it uses that device while it is attached and the internal device otherwise ([S-MAN-SNDIO], [S-OB-FAQ-MEDIA]).
4. **Controls.** `sndioctl(1)` and the control interface of the audio library read and set the controls of the server: output level, mute, input level, the device binding, and a playback level for each connected program. The set of controls depends on the device. The manual shows these commands as commands of an ordinary user ([S-MAN-SNDIO]).
5. **Volume keys.** By default the keyboard driver of the kernel adjusts the level of the first audio device when the volume keys of a keyboard are pressed ([S-MAN-SYSCTL2]).
6. **Capture controls.** The system control `kern.audio.record` has the default value 0, with which recording is muted for all audio devices: a recording program receives silence in place of the recorded samples. The setting can be overridden for a single device with a mixer variable. The system control `kern.video.record` has the default value 0, with which recording is blanked for all video devices. The OpenBSD FAQ gives privacy as the reason for both defaults and describes how the superuser changes them at run time and in `/etc/sysctl.conf` ([S-MAN-SYSCTL2], [S-MAN-AUDIO-VIDEO], [S-OB-FAQ-MEDIA]). This is platform constraint PC-12.
7. **Access to video devices.** The FAQ states that only root is allowed to access video devices by default and that the permissions of the device must be changed for use by an ordinary user. The documentation of the Firefox port gives the same instruction. In the revision of the display manager scripts that precedes the changes made after the 8.0 release, the startup program of the console display assigns the console and the graphics device nodes to the account that signs in, and the reset program returns them to root. Neither names a video device. In the development tree, after the 8.0 release, the video device nodes are accessible to the group that a console session receives ([S-OB-FAQ-MEDIA], [S-PORTS-BROWSERS], [S-XENOCARA-XENODM], [S-MAN-AUDIO-VIDEO], [S-SRC-LOGIN-WSCONS]).
8. **Applications.** The ports of the candidate default applications that play or record sound are built for `sndio(7)`: the Mozilla port module used by Firefox and Thunderbird, Chromium, mpv, and VLC. The same holds for the media libraries GStreamer, SDL2, OpenAL, PortAudio, libcanberra, and libao ([S-PORTS-BROWSERS], [S-PORTS-APPS], [S-PORTS-TREE]).
9. **Desktop.** The mixer of Xfce is built for `sndio(7)` alone and contains a panel plugin and a mixer application. Its support for key bindings is disabled in the port. The Xfce panel plugin for PulseAudio is a separate package outside the Xfce meta-packages ([S-PORTS-XFCE]).
10. **Sound servers in the packages.** In OpenBSD 8.0 the PulseAudio port installs the sound server, with a module for `sndio(7)`. PipeWire is packaged for OpenBSD 8.0 at version 1.6.9, and its port installs the PulseAudio compatibility service of PipeWire without a configuration that starts it. In the development tree, after the release, the PulseAudio port contains the client libraries and utilities without the server, its description names the compatibility service of PipeWire as the server side, and the PipeWire port starts that service. The PipeWire port adds an output plugin for `sndio(7)`, which the port marks as not yet submitted to the upstream project, and disables the ALSA, Bluetooth, and video capture back ends. The port of the speech service carries the comment that PipeWire produces no sound because it lacks `sndio(7)` support. The two statements in the ports tree disagree ([S-PORTS-PIPEWIRE], [S-PORTS-A11Y], [S-MIR-80-PKG-AMD64]).
11. **Hardware.** The kernel configurations contain the drivers for High Definition Audio devices and USB audio devices, and the driver for cameras of the USB video class. They contain no audio driver for the Raspberry Pi boards ([S-SRC-GENERIC-AMD64], [S-SRC-GENERIC-ARM64], [S-OB-FAQ-MEDIA]).
12. **Known limitation of the server.** The manual of the audio server lists the low quality of its sample rate conversion as a defect and advises against conversion to a lower rate when recording ([S-MAN-SNDIO]).

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-DSK-005, FR-DSK-004 | The session offers volume, mute, and selection of the output device, and the panel shows the audio volume. |
| FR-SEC-004 | Settings allows an administrator to turn audio capture and video capture on and off with the system controls of the baseline release. Both are off after a default installation. |
| NFR-PRV-003 | Recording is off in the default configuration and is turned on only by an administrator action. |
| FR-SEC-007, DA-08 | Turning recording on reduces protection and is a confirmed action. |
| FR-FBS-005 | The Setup Assistant presents the default state of audio capture and video capture and states where each is changed. |
| HW-006, HW-012 | Qualification of audio playback, volume keys, the microphone, and the camera of a model. |
| NFR-SEC-001 | No network service is offered by default. |
| NFR-CMP-001, NFR-CMP-006 | Base system files stay unmodified, and the standard administration of OpenBSD stays usable. |
| AX-006, ADR-0024 | Speech output of the screen reader reaches the audio device through the audio system selected here. |
| PC-12 | The baseline release disables capture by default through two system controls. |
| DP-1, DP-3, DP-5, DP-12 | Reuse of the base system, few parts, safe defaults with explicit changes, and privacy by default. |
| KOS-SEC-03, section 4 | The operation catalog contains the operations that turn recording off (OP-21) and on (OP-35). |

## 3. Alternatives considered

**A. `sndio(7)` alone, capture off, turned on by an administrator.** The audio system of the base system is the only audio path. The two system controls keep their default. An administrator changes them in Settings.

**B. `sndio(7)` with an additional sound server.** PipeWire and its PulseAudio compatibility service are started in the default session, and applications that use those interfaces play through them.

**C. Capture on by default.** The audio system of alternative A, with both system controls set to 1 at installation so that calls and recording work without a setting.

**D. Capture turned on by the session user.** The audio system of alternative A, with capture off by default and a control in the session that turns it on without administrator authentication.

**E. No control in the product.** The audio system of alternative A, with capture off by default and changed only with the tools of the base system at a terminal.

Doing nothing corresponds to alternative E.

## 4. Technical and security evaluation

**Alternative A.** Every candidate default application and every media library of fact 8 uses the audio system of the base system directly, and the mixer of the desktop is built for it (fact 9). No daemon, no package, and no socket is added. The capture state of a new installation equals that of OpenBSD, and the controls are the ones that the OpenBSD documentation describes (fact 6), so the knowledge of an OpenBSD administrator applies without change. The product adds a visible state and a graphical control: the security page of Settings shows both states and requests operation OP-21 or OP-35 of the Privileged Helper. The limits are stated below.

**Alternative B.** The session would contain a second audio path with a daemon that the upstream project starts through a service manager which OpenBSD does not have, and two statements in the ports tree disagree on whether its output reaches `sndio(7)` (fact 10). In the ports tree of OpenBSD 8.0, the PulseAudio port still contains its own server and the PipeWire port does not start its compatibility service, so the alternative would also have to select and start one of the two. No candidate default application requires it (fact 8). The niri port depends on PipeWire for screen casting ([S-PORTS-NIRI]), which concerns the alternative profile (ADR-0010). In the default profile it adds parts without a function (DP-3).

**Alternative C.** A newly installed system would deliver microphone and camera data to every program of the signed-in user. This contradicts NFR-PRV-003 and reverses a default that OpenBSD sets for privacy (PC-12).

**Alternative D.** The control would be an operation without authentication. Software that runs in the session could then turn recording on by itself, and recording by such software is the event that the default exists to prevent. The operation classes of the Privileged Helper restrict operations without authentication to those that are read-only or limited to the network association and the power state ([KOS-SEC-03](../security/privilege-trust.md), section 4.1).

**Alternative E.** NFR-PRV-003 is met and FR-SEC-004 is not. A user who needs a microphone for a call would have to change a system control and a configuration file as root at a terminal.

**What the selected controls provide and what they do not provide.**

1. **Silent failure.** With a control off, a recording program receives silence or blank frames and no error (fact 6). An application therefore shows a working microphone or camera that transmits nothing. The user guide describes this symptom, and the security page of Settings shows the state of both controls.
2. **No separation between programs.** The controls apply to the whole system. While a control is on, every program that the signed-in user runs can record. The default browser asks for permission per site with its own mechanism. No mechanism of the base system limits recording to one application.
3. **One user at the audio server.** A program of another account does not obtain a connection to the audio server while the session user holds one (fact 2).
4. **Authentication.** Turning recording on is a class C operation: the password of an administrator is required for every request, and the confirmation dialog states the effect (DA-08). Turning recording off is a class B operation.
5. **Persistence.** The operations change the running system and the line of `/etc/sysctl.conf`, so the state persists across restarts and is visible to an administrator in the file that OpenBSD documents for it.
6. **Video devices.** Turning the system control on does not by itself give the session user access to a camera where only root can open the device node (fact 7). Rule 6 of section 6 states the design.

**Audio output.** Volume and mute are controls of the audio server and need no privilege. Selection of the output device is the control `server.device` (fact 3). A newly attached USB audio device is not selected automatically, so the session presents the choice. The reviewed sources do not state whether the Xfce mixer presents this control, and VT-015 establishes it. The volume keys act on the first audio device (fact 5), and VT-015 records their effect when another device is selected.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | The audio system, its defaults, and the capture controls are those of the base system. |
| DP-2 Reuse before authoring | The project writes a Settings page and two catalog operations. It writes no audio software. |
| DP-3 Fewer parts | No sound server is added to the session. |
| DP-5 Safe defaults, explicit changes | Recording is off after installation. Turning it on is a confirmed action with the password of an administrator. |
| DP-7 Transparent configuration | The state is held in the system controls and in `/etc/sysctl.conf`, where the tools of OpenBSD read and change it. |
| DP-10 Evidence before claims | Device selection in the mixer is not described as supported: the mixer presents no device control (VT-015). Camera operation in the browser is not described as supported before it is observed on a computer. |
| DP-12 Privacy by default | A newly installed system records neither sound nor video. |

## 5. Maintenance implications

**Alternative A.** The project maintains the security page of Settings and the operations OP-21 and OP-35. At each baseline adoption three items are verified again: the names and defaults of the two system controls, the ownership of the video device nodes, and the names of the server controls that the session uses. The second item changes between OpenBSD 8.0 and the development tree (fact 7).

**Alternative B.** In addition, the project would maintain the start of the sound server in the session and its configuration, and would verify audio output through it at each baseline adoption.

**Alternatives C and D.** The items of alternative A. Alternative D adds an operation class that the design of the Privileged Helper does not contain.

**Alternative E.** None in the product. The user guide would describe the terminal procedure.

## 6. Selected approach

**Recommendation:** `sndio(7)` as the audio system. Audio and video recording stay disabled by default and are enabled by an administrator in Settings.

The rules of the decision are:

1. **Audio system.** `sndio(7)` with `sndiod(8)` of the baseline release, in its default configuration, is the audio system of the product. The default installation contains no additional sound server.
2. **Applications.** An application is admitted to the default application set only if its package plays sound through `sndio(7)` (ADR-0030).
3. **Output control.** The panel shows the volume control of the Xfce mixer. The user selects the output device in the session, through the mixer where it presents the device control and otherwise through Settings ([KOS-ARC-04](../architecture/desktop.md), section 5.4). The session does not change the output device without an action of the user.
4. **Capture default.** The default configuration leaves `kern.audio.record` and `kern.video.record` at 0 and contains no line for them in `/etc/sysctl.conf`.
5. **Capture control.** An administrator turns audio recording and video recording on and off separately on the security page of Settings, through operations OP-35 and OP-21. No other component of the product changes the controls. The Setup Assistant presents their state (FR-FBS-005). Neither it nor the Installer turns recording on.
6. **Video devices.** While video recording is turned on, the local session user has access to the video devices for the duration of the session, and no other account has. On a baseline release whose video device nodes are accessible to the group of the console session, this follows from the base system. For OpenBSD 8.0, VT-039 found that the video device nodes belong to root with the mode 600 and that a console session receives no additional group (record of VT-039, section 6.4). Only root can open them, so the access is given at sign-in and withdrawn at sign-out by the programs that the display manager runs as root, in the way the scripts of the base system treat the console and the graphics devices (fact 7), and the specification of these programs in KOS-SEC-03, section 6.2, is extended accordingly before gate G1.
7. **Visibility.** The security overview of Settings shows the state of both controls. The user guide states that a recording program receives silence or blank frames while a control is off.
8. **Network.** The audio server keeps its default of listening on the local socket only.
9. **Review triggers.** This ADR is reopened if a baseline release changes the default of a capture control, if it provides a control that limits recording to single programs, if a default application requires a sound server, or if VT-015 shows that playback, volume control, or device selection cannot be provided with `sndio(7)` alone.

## 7. Consequences

1. Audio works in a default installation without a session daemon of the project, and the socket inventory gains no entry.
2. A user who starts a call in a newly installed system transmits silence and a blank picture until an administrator turns recording on. The Setup Assistant presents the state of both controls and states where they are changed (FR-FBS-005), and the user guide describes the symptom.
3. While recording is turned on, every program of the signed-in user can record. The product does not limit recording to one application and states this in the confirmation dialog of DA-08.
4. A USB audio device is used only after the user selects it. After that selection the audio server uses it whenever it is attached (fact 3).
5. Applications that support only the PulseAudio or PipeWire interfaces produce no sound in the default installation. The official packages remain installable, and their configuration is outside the support of the product.
6. Screen sharing from the default browser is not part of the default configuration. For the extended-support release of Firefox, the port documentation ties it to turning off the confinement of the main process, which FR-APP-004 excludes ([S-PORTS-BROWSERS]).
7. Computers without an audio driver in the baseline release, among them the Raspberry Pi boards, have no sound. The qualified hardware list states this per model (HW-006).
8. KOS-SEC-03 gains the device access rule of rule 6 where the baseline release requires it.

## 8. Verification requirements

1. VT-015 MUST show playback from the default browser and from the default media player through `sndio(7)` in a default session, with no sound server running.
2. VT-015 MUST show volume and mute control from the panel, and MUST record whether the mixer presents the device control and whether a selected USB audio device receives playback (FR-DSK-005).
3. VT-015 MUST record the effect of the volume keys with the internal device selected and with a USB audio device selected (HW-006).
4. The acceptance tests MUST show that both controls return 0 after a default installation, that a recording program receives silence and blank frames, that OP-35 and OP-21 change the running value and the line of `/etc/sysctl.conf`, and that the state persists across a restart (NFR-PRV-003, FR-SEC-004).
5. VT-039 MUST record the ownership and mode of the video device nodes in the OpenBSD 8.0 release.
6. VT-015 MUST show microphone and camera capture in the default browser after an administrator has turned recording on, with the confinement configuration of the browser package unchanged (FR-SEC-004, FR-APP-004), and MUST show that a second account has no access to the camera during the session.
7. The socket conformance suite MUST confirm that the audio server holds no listening network socket (NFR-SEC-001).
8. The hardware qualification of a model MUST include the items Q-AUDIO and, where a camera is present, Q-CAM ([KOS-OPS-03](../operations/hardware-qualification.md)).

A result that contradicts a fact of section 1 is a reason to reopen this ADR.

## 9. Supporting references

- [S-MAN-SNDIO], [S-MAN-SYSCTL2], [S-MAN-AUDIO-VIDEO], [S-OB-FAQ-MEDIA], [S-SRC-RC-CONF], [S-SRC-LOGIN-WSCONS]
- [S-PORTS-XFCE], [S-PORTS-PIPEWIRE], [S-PORTS-BROWSERS], [S-PORTS-APPS], [S-PORTS-A11Y], [S-PORTS-NIRI], [S-PORTS-TREE], [S-XENOCARA-XENODM]
- [S-SRC-GENERIC-AMD64], [S-SRC-GENERIC-ARM64], [S-MIR-80-PKG-AMD64]
- [KOS-ARC-04](../architecture/desktop.md), section 5.4; [KOS-ARC-01](../architecture/system.md), sections 5.4 and 7 (DA-08)
- [KOS-SEC-03](../security/privilege-trust.md), sections 4 and 6 (OP-21, OP-35); [KOS-FND-04](../foundation/principles.md), section 3 (PC-12)
- [KOS-OPS-03](../operations/hardware-qualification.md) (Q-AUDIO, Q-CAM)
- [KOS-PMG-02](../project/decisions.md), section 5 (register entry); [KOS-PMG-04](../project/backlog.md) (VT-015, VT-039)
- ADR-0009 (default profile), ADR-0010 (alternative profile), ADR-0024 (accessibility), ADR-0030 (applications)

<!-- source-links -->
[S-MAN-AUDIO-VIDEO]: ../reference/sources.md#s-man-audio-video
[S-MAN-SNDIO]: ../reference/sources.md#s-man-sndio
[S-MAN-SYSCTL2]: ../reference/sources.md#s-man-sysctl2
[S-MIR-80-PKG-AMD64]: ../reference/sources.md#s-mir-80-pkg-amd64
[S-OB-FAQ-MEDIA]: ../reference/sources.md#s-ob-faq-media
[S-PORTS-A11Y]: ../reference/sources.md#s-ports-a11y
[S-PORTS-APPS]: ../reference/sources.md#s-ports-apps
[S-PORTS-BROWSERS]: ../reference/sources.md#s-ports-browsers
[S-PORTS-NIRI]: ../reference/sources.md#s-ports-niri
[S-PORTS-PIPEWIRE]: ../reference/sources.md#s-ports-pipewire
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-PORTS-XFCE]: ../reference/sources.md#s-ports-xfce
[S-SRC-GENERIC-AMD64]: ../reference/sources.md#s-src-generic-amd64
[S-SRC-GENERIC-ARM64]: ../reference/sources.md#s-src-generic-arm64
[S-SRC-LOGIN-WSCONS]: ../reference/sources.md#s-src-login-wscons
[S-SRC-RC-CONF]: ../reference/sources.md#s-src-rc-conf
[S-XENOCARA-XENODM]: ../reference/sources.md#s-xenocara-xenodm
