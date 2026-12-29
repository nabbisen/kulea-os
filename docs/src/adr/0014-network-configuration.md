# ADR-0014: Network configuration architecture

| Field | Value |
|---|---|
| Decision ID | ADR-0014 |
| Title | Network configuration architecture |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |

## 1. Context

A person who uses a portable computer connects it to wired and wireless networks without opening a terminal (UC-04). OpenBSD configures networks with files, a small set of daemons, and `ifconfig(8)`, and its package collection contains no graphical tool for the task. This ADR decides which software holds the network configuration of an installed kulea OS system, which software changes it, and what the graphical interface is built on.

The following facts were verified in the manual pages, the source tree, and the ports tree of the baseline release. The trees that were read are newer than the 8.0 release. VT-039 checked the facts that were read from the manual pages and the trees against the release, and [KOS-REF-02](../reference/sources.md) states the result for each of these sources. Fact 8 was corrected with version 0.6.0.

1. **Interface configuration.** Each interface is configured from a file `/etc/hostname.<interface>`, whose lines `netstart(8)` applies with `ifconfig(8)` at startup and on request ([S-MAN-HOSTNAME-IF], [S-SRC-NETSTART-FILES]).
2. **Address configuration.** `dhcpleased(8)` configures IPv4 by DHCP and `slaacd(8)` configures IPv6 by stateless autoconfiguration on interfaces on which automatic configuration is turned on. Both monitor interface state and act when a link comes up. `resolvd(8)` writes the name servers that they learn to `/etc/resolv.conf` and keeps lines of the user ([S-MAN-DHCPLEASED], [S-MAN-SLAACD], [S-MAN-RESOLVD]). All three are enabled by default ([S-SRC-RC-CONF]).
3. **Wireless networks.** Scanning and joining are functions of the kernel. A `join` line adds a network with its key to a list in the kernel, and the interface connects by itself to a network of the list that it finds ([S-MAN-IFCONFIG]). Changing the list requires root ([S-SRC-NET80211-IOCTL]).
4. **What is readable without privilege.** The list of networks in range, the list of remembered networks without their keys, and the state of an interface are readable by every account. The list of networks in range is returned only while the interface is up, and a new scan is started only for root, only while a network is joined, and only on drivers that provide a background scan ([S-SRC-NET80211-IOCTL]). Events about interfaces, addresses, and wireless association are delivered on a routing socket that an account without privilege reads ([S-MAN-ROUTE4], [S-SRC-RTSOCK]).
5. **Security modes.** The kernel supports networks without encryption and networks with a pre-shared key. The key exchange of WPA3-Personal (SAE) is not implemented, and the scan output only reports it ([S-SRC-NET80211], [S-SRC-IFCONFIG-WLAN]). Enterprise networks (802.1X) require the packaged `wpa_supplicant`. The documentation of that package states that on OpenBSD it "is *not* used for the more common WPA-PSK wireless networks" and that scanning and joining are controlled by the kernel ([S-PORTS-WPA-SUPPLICANT], [S-MAN-IWX]).
6. **Stored keys.** The key of a remembered network is stored in the interface file, without encryption. `netstart(8)` removes access by others from such a file. The installer of the baseline release creates the files with mode 0640, which lets the members of the group `wheel` read them ([S-SRC-NETSTART-FILES], [S-SRC-INSTALL-SUB-HN]).
7. **Lines are commands.** `netstart(8)` builds a command from each line of an interface file and executes it with the shell. A line that begins with `!` is a shell command ([S-SRC-NETSTART-FILES]). While a file is applied, a key in it is an argument of an `ifconfig(8)` process.
8. **Packages.** The ports tree contains no NetworkManager, no ConnMan, no iwd, and no applet that selects or configures a network. Two packages show the state of a wireless interface and configure nothing (`wmwlmon` and a plug-in of GkrellM). The ports tree contains `wifind`, a command-line program that connects to known networks, and `wpa_supplicant` ([S-PORTS-TREE], [S-PORTS-WIFIND], [S-PORTS-WPA-SUPPLICANT]).
9. **DHCP client defaults.** The DHCP client sends the hardware address of the interface as client identifier and the name of the host, unless `/etc/dhcpleased.conf` says otherwise ([S-MAN-DHCPLEASED-CONF]).
10. **DHCPv6.** The DHCPv6 daemon of the base system requests prefix delegations for downstream interfaces and is disabled by default. The base system has no client that obtains an interface address by DHCPv6 ([S-MAN-DHCP6LEASED], [S-SRC-RC-CONF]).

The original architecture draft proposes that a Wi-Fi selector of the project writes `join` entries with `inet autoconf` and `inet6 autoconf` to the interface files, that the selector obtains privilege through scoped entries in `/etc/doas.conf`, and that `dhcpleased`, `slaacd`, `dhcp6leased`, `resolvd`, and `unwind` are enabled. The file model of the draft is alternative A below. The privilege path is decided by [ADR-0008](0008-privilege-elevation-model.md), and the state of `unwind` by [ADR-0015](0015-default-services-and-firewall.md).

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-NET-001 | Wired adapters are configured automatically for IPv4 and IPv6. |
| FR-NET-002 to FR-NET-007 | List, join, remember, forget, state and failure, and unsupported security modes of wireless networks. |
| FR-NET-008, NFR-SEC-007 | Keys are stored only in the network configuration files of the baseline release, readable by root only, and are not written to other places. |
| FR-NET-009 | The local session user joins and forgets networks without administrator authentication. A request from another session is refused. |
| FR-NET-010, FR-NET-012 | Manual addressing (P2) and virtual private networks (P3). |
| FR-NET-011, NFR-PRV-006 | Sign-in through a web page is not prevented. Name resolution follows the connected network. |
| FR-FBS-002 | The Setup Assistant offers the same workflow. |
| HW-005, HW-007 | Wireless and wired adapters of qualified models scan, join, rejoin after resume, and obtain addresses. |
| NFR-CMP-006, AR-3 | Changes made with the standard tools are shown and not overwritten. No component keeps a copy of system state. |
| NFR-REL-002, NFR-REL-003 | Configuration files are changed atomically. The system starts and signs users in without a daemon of the project. |
| NFR-PRF-005 | Background components are driven by events and do not poll with a period under 60 seconds. |
| NFR-SEC-005, NFR-SEC-012 | Privileged code is confined, and input is validated at the privilege boundary. |
| NG-3, AR-10, NFR-MNT-001 | The project authors no service manager, configuration database, or network management daemon, and bounds its component inventory. |
| DP-1, DP-2, DP-3, DP-6, DP-7 | Build on the upstream system as released. Reuse before authoring. Fewer parts. Least privilege. Transparent configuration. |

## 3. Alternatives considered

- **A. Base tools and files through the helper.** The files and daemons of fact 1 to fact 3 hold and apply the configuration. Settings and the Session Agent read state from the kernel and from the files, without privilege. Changes are requests to the Privileged Helper, which edits the interface file and runs the base tool: scan, join, forget, and manual addressing. No process of the project runs between requests on behalf of the network. The proposal of the original draft has this file model.
- **B. A network daemon of the project.** A long-running privileged daemon holds the list of known networks in a store of its own, scans, selects a network, applies addresses, and offers an interface to the desktop, in the manner of the network managers of other systems.
- **C. The packaged `wpa_supplicant` as the default path for wireless networks.** Wireless networks are configured in the configuration file of the supplicant, which runs for every wireless interface.
- **D. A network manager of a third party.** A network manager or connection program that exists elsewhere is packaged and used: NetworkManager, ConnMan, or iwd, none of which is in the ports tree, or the packaged command-line program `wifind`.
- **E. No graphical network configuration.** The system is installed with automatic configuration for the adapters that are present, and wireless networks are configured with `ifconfig(8)` and an editor as the OpenBSD documentation describes.

## 4. Technical and security evaluation

### 4.1 Comparison

| Criterion | A | B | C | D | E |
|---|---|---|---|---|---|
| FR-NET-001 | Met by the base system alone | Met | Met by the base system alone | Met | Met by the base system alone |
| FR-NET-002 to FR-NET-007 | Met by Settings and four helper operations, within the limits of section 4.2 | Met | Not met for networks with a pre-shared key, which the package does not handle on OpenBSD (fact 5) | Not available without porting work, see section 4.4 | Not met. NFR-USA-001 requires graphical completion of UC-04. |
| FR-NET-008 | Met. Keys are in the interface file only, with mode 0600 set by the helper. | Not met when the daemon has its own store. Met only if the daemon writes interface files, which is then alternative A with a daemon added. | Not met. Credentials are in the file of the supplicant. | Depends on the program | Met, with the mode that the administrator sets |
| Privileged code that the project maintains | Four operations of the helper, without parsing of network data | A daemon that runs permanently as root and handles scan results and interface events | Configuration generator for the supplicant, and its service | A port and its patches | None |
| Copies of state (AR-3) | None | The store of the daemon | The file of the supplicant beside the interface file | The store of the program | None |
| Behavior when the software of the project is absent | The network operates as configured. The files are the complete configuration. | The network is not managed | The network depends on the supplicant | The network depends on the program | Not applicable |
| Conformance with AR-10 and NG-3 | Conforms | Contradicts AR-10 | Conforms | Conforms | Conforms |

### 4.2 Verified limits of alternative A

These limits follow from the base system and apply to every alternative that uses its wireless stack.

1. **No WPA3-Personal.** A network that accepts only SAE cannot be joined. A network that offers both a pre-shared key and SAE is joined with the pre-shared key, which VT-023 confirms.
2. **Enterprise networks need the packaged supplicant.** The network panel lists them as unavailable with the reason, and the user guide describes the manual procedure with the package (FR-NET-007).
3. **Keys are stored in a root-only file without encryption.** A person who reads the disk of an installation without disk encryption reads them. The helper sets mode 0600, because the mode of the installer and the correction by `netstart(8)` leave the group `wheel` able to read (fact 6).
4. **Scan trigger and join need root.** Both are therefore operations of the helper (OP-02, OP-03, OP-04), offered to the local session user without authentication (FR-NET-009). Reading the lists needs no privilege and is done by the session components themselves.
5. **A key is briefly an argument of a process.** When `netstart(8)` applies an interface file, at startup and after each change, each key is an argument of an `ifconfig(8)` command (fact 7). The value is the key derived from the passphrase, not the passphrase. The base system offers no other way to load a key.
6. **Refresh depends on the driver.** A new scan while a network is joined is a background scan, which not every driver provides, and no event announces its completion (fact 4).
7. **Adapters attached later.** An interface without a file is not configured. The helper creates the file for a wireless adapter at the first join. For a wired adapter the design has no operation of class A ([KOS-ARC-07](../architecture/network-services.md), section 4.6).
8. **Manual gateway.** The gateway file of the base system is ignored for an address family when any interface uses automatic configuration for it ([S-MAN-MYGATE]). The design of manual addressing is completed after VT-023.
9. **Data sent to every network.** The DHCP client sends the hardware address and the computer name by default (fact 9).

### 4.3 Security evaluation of alternative A

1. **Input at the privilege boundary.** The network name is chosen by whoever operates an access point, and `netstart(8)` executes lines as commands (fact 7). The helper therefore accepts and writes the name and the key only in the hexadecimal forms that `ifconfig(8)` documents, so that no octet of either reaches the shell in another form ([KOS-SEC-03](../security/privilege-trust.md), section 4.5). This rule is the most sensitive validation of the operation catalog and is verified at assurance level AL4 with the other parameter validators.
2. **Scan data is not parsed with privilege.** The kernel receives and parses the frames of access points. The session components read the resulting list as the session user. The helper never reads scan results.
3. **Operations without authentication.** A process of the local session user can add and remove remembered networks and start scans without a password, at the rates that KOS-SEC-03, section 4.2, limits. A program that runs in the session can thus make the computer join a network that it names, as the user can. The operations cannot write any other line to an interface file and cannot touch a file that contains lines of another form (KOS-ARC-07, section 4.2).
4. **No listener.** The alternative adds no socket to the inventory of KOS-ARC-07, section 3, other than the routing sockets that the session components open for reading.
5. **Failure.** A failed join leaves the earlier `join` lines as they were. A failed write leaves the previous file in place (NFR-REL-002). When the helper does not run, the network operates as configured and Settings shows the state read-only (NFR-REL-003).

### 4.4 Evaluation of the other alternatives

1. **B** would be the largest privileged component of the project and would run permanently. It would duplicate the join list of the kernel, the event handling of `dhcpleased(8)` and `slaacd(8)`, and the arbitration of `resolvd(8)`, and it would hold credentials outside the files that OpenBSD documents (FR-NET-008). Network changes made with the standard tools would bypass its store (NFR-CMP-006). AR-10 excludes it. It would add no supported security mode, because the limits of section 4.2 lie in the kernel.
2. **C** cannot serve networks with a pre-shared key on OpenBSD, according to the documentation of the package itself (fact 5), and it does not add WPA3-Personal. Its place is the manual procedure for enterprise networks. A later decision can add a graphical configuration for enterprise networks on top of it. The current requirements ask for none.
3. **D.** NetworkManager, ConnMan, and iwd are not packaged (fact 8). Packaging one of them would be porting work on software that the project does not maintain, placed in the kulea package repository, whose scope [ADR-0005](0005-kulea-package-repository-scope.md) limits to software that the project authors. The packaged `wifind` selects among known networks without a graphical interface. That function is already provided by the join list of the kernel.
4. **E** costs nothing and meets FR-NET-001. It does not meet the wireless requirements for a person who does not use a terminal.

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | Alternative A uses the files, daemons, and tools of the base system unchanged and adds no file format. |
| DP-2 Reuse before authoring | Selection among remembered networks, roaming, address configuration, and name server handling are functions of the base system. The project authors the presentation and four file edits. |
| DP-3 Fewer parts | No daemon, no store, and no supplicant in the default configuration. |
| DP-6 Least privilege | Reading needs no privilege. Each change is one validated operation. Privileged code does not parse data that comes from the network. |
| DP-7 Transparent configuration | The complete configuration is in `/etc/hostname.<interface>`, `/etc/resolv.conf`, and `/etc/mygate`. An edit with the standard tools is displayed by Settings, and a file that Settings does not recognize is left unchanged. |
| DP-8 Fail safe, stay recoverable | Atomic replacement, read-back, and restoration of the previous file on failure. |
| DP-10 Evidence before claims | Unsupported security modes are shown as unavailable with their reason. The limits of section 4.2 are stated in the user guide. |
| DP-12 Privacy by default | No connectivity probe and no project-selected resolver. The data that the DHCP client sends is documented. |
| DP-13 Sustainable pace with upstream | A new security mode or driver of a later baseline release becomes usable through the same files. The design depends on interfaces that are listed in section 5. |

## 5. Maintenance implications

1. **Interfaces on which alternative A depends.** The forms of `join` and `wpakey` lines and the behavior of `netstart(8)` are documented in manual pages. The requests with which the session components read the network list and the join list, and the format of the wireless routing message, are defined in kernel header files and used by `ifconfig(8)`, and are not described as stable interfaces. They are entered in the upstream interface inventory ([KOS-ARC-02](../architecture/openbsd-integration.md), section 7) with a conformance test, and are confined to the platform library (KC-11).
2. **Each baseline adoption** repeats the conformance tests, compares the security modes that the new release supports with the table of KOS-ARC-07, section 6.1, and updates the reasons that the panel shows. When a baseline release implements SAE, the change for kulea OS is a new value of the security parameter of OP-03 and a new line form.
3. **Hardware qualification** records, for each wireless driver of a qualified model, the scan refresh behavior and the rejoin time ([KOS-OPS-03](../operations/hardware-qualification.md)).
4. **Alternative B** would add a daemon with its own state to every one of these steps, and a security review of permanently running privileged code at every release.
5. **Alternative D** would add the maintenance of a port of third-party software against each baseline release.

## 6. Selected approach

**Recommendation:** The network daemons and configuration files of the base system, operated through Settings and the Privileged Helper. No additional network management daemon.

This is alternative A. Its elaboration is KOS-ARC-07, sections 4, 6, 7, and 8.

1. `dhcpleased(8)`, `slaacd(8)`, and `resolvd(8)` run as shipped. `unwind(8)` and `dhcp6leased(8)` stay disabled (ADR-0015).
2. The installation writes an interface file with automatic configuration for each Ethernet and wireless interface that is present.
3. Remembered wireless networks are the `join` lines of the interface file, in hexadecimal form, in a file with mode 0600. The key is derived from the passphrase by the requesting component. The passphrase is stored nowhere.
4. The operations are OP-02 (scan), OP-03 (join), OP-04 (forget), all of class A, and OP-15 (manual addressing, class B, priority P2). Each follows the sequence of validation, atomic replacement, application with the base tool, and read-back.
5. Settings, the Setup Assistant, and the Session Agent read state from the kernel and the files each time they display it and receive changes through a routing socket. They hold no copy.
6. An interface file with a line that the helper does not write is a custom file. Settings shows the adapter and its state and offers no change ([KOS-ARC-08](../architecture/configuration.md), section 5).
7. Security modes that the base system does not support are shown as unavailable with the reason. `wpa_supplicant` is not installed by default.
8. The default configuration contains no file `/etc/dhcpleased.conf`. Whether the computer name is withheld from DHCP servers by such a file, as an additional entry of the deviation register, is a question of [ADR-0027](0027-privacy-and-telemetry.md) that this ADR leaves to the project owner.

## 7. Consequences

1. The project maintains no network daemon. The network of an installed system is described completely by the OpenBSD documentation, and a system from which the kulea packages are removed keeps its network configuration.
2. The limits of section 4.2 are limits of the product. They are stated in the user guide and, for WPA3 and enterprise networks, in the network panel at the place where they matter.
3. The quality of wireless roaming, of rejoining after resume, and of scan refresh is that of the kernel and the driver. The project qualifies hardware against it and cannot improve it in the distribution layer. Improvements are contributed upstream ([KOS-ARC-03](../architecture/languages-toolchain.md), section 5).
4. The network panel is a component that the project authors and maintains, because no packaged tool exists (KOS-ARC-04, section 2.8, constraint 1).
5. A wired adapter that is attached after installation is not configured automatically in the first general release. Section 8 names the open point.
6. Virtual private networks, enterprise networks, tethering devices with their own interface types, and networks joined by a typed name are configured with the base tools. The resulting files are custom files that Settings displays and does not change.

## 8. Verification requirements

1. Acceptance tests MUST cover each requirement FR-NET-001 to FR-NET-009 and FR-NET-011 with the acceptance criterion of the requirement, on each Tier 1 reference machine for the criteria that name hardware.
2. A test MUST show that after a join the key is present only in the interface file, that the file has the owner root and the mode 0600, and that after forgetting neither the name nor the key of the network is present in a network configuration file (FR-NET-005, FR-NET-008).
3. Property-based tests and fuzzing MUST show that the validator of OP-03 and OP-04 accepts only hexadecimal names of 1 to 32 octets and keys of exactly 64 hexadecimal digits, and that the line it produces consists of the fixed words and hexadecimal digits only. The validator is verified at AL4 ([KOS-SEC-04](../security/formal-methods.md), section 4).
4. A test MUST show that a request for OP-02, OP-03, or OP-04 from an account that is not the local session user is refused (FR-NET-009).
5. A test MUST show that an interface file with a line of an unrecognized form is displayed as custom and is not changed by any operation (NFR-CMP-006).
6. The interruption test of NFR-REL-002 MUST cover the interface file.
7. A system-call trace of the Session Agent over one idle hour MUST show no periodic reading of network state (NFR-PRF-005).
8. The conformance test of the upstream interface inventory MUST cover the requests and the routing message named in section 5, item 1.

Validation task required before acceptance:

- **VT-023** establishes on the baseline release: scan, join, forget, and roaming between two stored networks through `ifconfig(8)` and `hostname.if(5)`; the effect of applying an interface file with `netstart(8)` on an existing association; the events delivered on the routing socket, including after resume; the scan refresh behavior and scan time of each Tier 1 wireless driver; the time limit for a join attempt; the behavior on a network with a sign-in page; the behavior on a network that offers WPA2 and WPA3; and manual addressing together with automatic configuration on another adapter.

Open points that the result of VT-023 and the project owner decide:

1. Whether an operation of class A that turns on automatic configuration for a newly attached wired adapter is added to the catalog, or whether the mode `automatic` of OP-15 is scheduled with priority P1.
2. The form of manual gateway configuration (section 4.2, item 8).

## 9. Supporting references

- [S-MAN-HOSTNAME-IF], [S-MAN-IFCONFIG], [S-MAN-DHCPLEASED], [S-MAN-DHCPLEASED-CONF], [S-MAN-SLAACD], [S-MAN-RESOLVD], [S-MAN-ROUTE4], [S-MAN-MYGATE], [S-MAN-DHCP6LEASED], [S-MAN-IWX]
- [S-SRC-NETSTART-FILES], [S-SRC-IFCONFIG-WLAN], [S-SRC-NET80211], [S-SRC-NET80211-IOCTL], [S-SRC-RTSOCK], [S-SRC-INSTALL-SUB-HN], [S-SRC-RC-CONF]
- [S-PORTS-TREE], [S-PORTS-WIFIND], [S-PORTS-WPA-SUPPLICANT]
- KOS-ARC-07, sections 4 and 6 to 8; KOS-ARC-08, section 5; KOS-SEC-03, sections 4 and 6; [KOS-ARC-04](../architecture/desktop.md), sections 2.8 and 7; ADR-0008; ADR-0015
- Original drafts: the technical architecture draft, section on networking

<!-- source-links -->
[S-MAN-DHCP6LEASED]: ../reference/sources.md#s-man-dhcp6leased
[S-MAN-DHCPLEASED]: ../reference/sources.md#s-man-dhcpleased
[S-MAN-DHCPLEASED-CONF]: ../reference/sources.md#s-man-dhcpleased-conf
[S-MAN-HOSTNAME-IF]: ../reference/sources.md#s-man-hostname-if
[S-MAN-IFCONFIG]: ../reference/sources.md#s-man-ifconfig
[S-MAN-IWX]: ../reference/sources.md#s-man-iwx
[S-MAN-MYGATE]: ../reference/sources.md#s-man-mygate
[S-MAN-RESOLVD]: ../reference/sources.md#s-man-resolvd
[S-MAN-ROUTE4]: ../reference/sources.md#s-man-route4
[S-MAN-SLAACD]: ../reference/sources.md#s-man-slaacd
[S-PORTS-TREE]: ../reference/sources.md#s-ports-tree
[S-PORTS-WIFIND]: ../reference/sources.md#s-ports-wifind
[S-PORTS-WPA-SUPPLICANT]: ../reference/sources.md#s-ports-wpa-supplicant
[S-SRC-IFCONFIG-WLAN]: ../reference/sources.md#s-src-ifconfig-wlan
[S-SRC-INSTALL-SUB-HN]: ../reference/sources.md#s-src-install-sub-hn
[S-SRC-NET80211]: ../reference/sources.md#s-src-net80211
[S-SRC-NET80211-IOCTL]: ../reference/sources.md#s-src-net80211-ioctl
[S-SRC-NETSTART-FILES]: ../reference/sources.md#s-src-netstart-files
[S-SRC-RC-CONF]: ../reference/sources.md#s-src-rc-conf
[S-SRC-RTSOCK]: ../reference/sources.md#s-src-rtsock
