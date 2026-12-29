# Network and System Services

| Field | Value |
|---|---|
| Document ID | KOS-ARC-07 |
| Version | 1.0.3 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-29 |

## 1. Purpose

This document specifies the system services that run on an installed kulea OS system in the default configuration, the sockets that these services hold, the way in which network interfaces are configured, the default ruleset of the packet filter, and the handling of wireless networks, name resolution, time synchronization, networks that require sign-in through a web page, remote login, and printing.

It serves the requirements FR-NET-001 to FR-NET-012, FR-SEC-005, FR-SEC-006, NFR-SEC-001 to NFR-SEC-003, NFR-PRV-002, and NFR-PRV-006 of [KOS-REQ-01](../requirements/functional.md) and [KOS-REQ-02](../requirements/non-functional.md). It elaborates layer L3 of [KOS-ARC-01](system.md) and follows the recommendations of the Proposed decisions [ADR-0014](../adr/0014-network-configuration.md) and [ADR-0015](../adr/0015-default-services-and-firewall.md).

The document describes a specified design. No part of it is implemented ([KOS-REF-03](../reference/conventions.md), section 6). Statements about OpenBSD are taken from the manual pages and the source code that the references name. The source tree that was read is newer than the 8.0 release; VT-039 checked every source-derived fact against the release, and [KOS-REF-02](../reference/sources.md) states the result for each source. Where a validation task has observed a behavior in a guest of the test rig, the text names the record of the task. Where the design depends on run-time behavior that is not observed yet, the text names the validation task of [KOS-PMG-04](../project/backlog.md) that establishes it.

Two tables of this document are test references:

| Table | Requirement that is tested against it | Confirmed by |
|---|---|---|
| Socket inventory, section 3 | NFR-SEC-001 | VT-026 |
| Default ruleset and its exceptions, section 5 | NFR-SEC-002, FR-SEC-006 | VT-024 |

## 2. Default service set

### 2.1 Rules

1. The default configuration turns a service of the base system off only where a requirement demands it. One service is turned off: the remote login daemon.
2. The default configuration turns a service on, or adds one, only where a requirement needs the service. The tables of this section name the requirement for each.
3. A service that the baseline release enables and whose function no requirement names is kept as shipped. A system without it would differ from the base system that the OpenBSD documentation describes, and no requirement asks for the difference (DP-1). Section 2.2 marks these three services and states what depends on each.
4. No service of the default configuration accepts TCP connections or unsolicited UDP datagrams on an address other than a loopback address (NFR-SEC-001). The socket inventory of section 3 is the evidence.
5. The state of every service is held in `/etc/rc.conf.local` and is changed through `rcctl(8)`, by the installation, by the Privileged Helper, and by an administrator alike ([S-MAN-RCCTL], [S-MAN-RC-CONF]). kulea OS keeps no second record of service state (AR-3). The settings that the installation writes are entry DEV-02 of the deviation register ([KOS-ARC-02](openbsd-integration.md), section 6).
6. The project adds one daemon, the Privileged Helper (KC-08). The system starts and a user signs in when that daemon does not run (NFR-REL-003).

### 2.2 Services of the base system

The column "Baseline" gives the state in the default startup configuration of the baseline release ([S-SRC-RC-CONF]).

| Service | Baseline | kulea OS | Justification | Listening sockets |
|---|---|---|---|---|
| `syslogd(8)` | On | On | NFR-REL-008, FR-SEC-008: kulea OS components and the Privileged Helper record their operations through `syslog(3)`. | Local datagram socket `/dev/log`. No Internet-domain socket ([S-SRC-SYSLOGD]). |
| `pflogd(8)` | On | On | Kept as shipped (rule 3). It stores the packets that a rule of the packet filter marks for logging. | None. It reads the logging interface through `bpf(4)` ([S-SRC-LOCAL-SOCKETS]). |
| `dhcpleased(8)` | On | On | FR-NET-001, FR-NET-003: IPv4 address configuration by DHCP ([S-MAN-DHCPLEASED]). | None. See section 3. |
| `slaacd(8)` | On | On | FR-NET-001: IPv6 stateless address autoconfiguration ([S-MAN-SLAACD]). | None. It holds a raw ICMPv6 socket. See section 3. |
| `resolvd(8)` | On | On | FR-NET-001, FR-NET-011, NFR-PRV-006: the name servers that the network supplies are written to `/etc/resolv.conf` ([S-MAN-RESOLVD]). | None. |
| `ntpd(8)` | On | On | FR-DSK-015: the clock is synchronized by the time daemon of the baseline release in its default configuration. | Local control socket `/var/run/ntpd.sock`. No network listener ([S-SRC-NTPD]). |
| `smtpd(8)` | On | On | Kept as shipped (rule 3). It delivers the reports that the base system mails to root: the output of the scheduled maintenance scripts, the result of the periodic security check, and the output of the first-start scripts ([S-SRC-CRON-JOBS], [S-SRC-RC]). | TCP port 25 on the addresses of the loopback interface, and the local socket `/var/run/smtpd.sock` ([S-SRC-SMTPD-CONF], [S-SRC-LOCAL-SOCKETS]). |
| `sndiod(8)` | On | On | FR-DSK-005: audio output for the desktop session. | A local socket in `/tmp/sndio`. The manual states that without the network option the daemon "listens on the UNIX-domain socket only, and is not reachable from any network" ([S-MAN-SNDIO], [S-SRC-LOCAL-SOCKETS]). |
| `cron(8)` | On | On | Kept as shipped (rule 3). It runs the hourly log rotation and the daily, weekly, and monthly maintenance scripts of the base system. The daily script runs the periodic security check `security(8)`, a function that the baseline release enables by default and that NFR-SEC-010 keeps in place ([S-SRC-CRON-JOBS]). | Local socket `/var/run/cron.sock` ([S-SRC-LOCAL-SOCKETS]). |
| `sshd(8)` | On, unless the installer is told otherwise | **Off** | NFR-SEC-003, FR-INS-019. Section 9. | None. |
| `apmd(8)` | Off | **On** | FR-DSK-003, FR-DSK-008, FR-DSK-009, NFR-SEC-009: suspend on request, the action at the critical charge level, and the hook scripts that lock the session before suspend ([KOS-ARC-04](desktop.md), section 5). | Local socket `/var/run/apmdev`, accessible to root and to the group `wheel` ([S-SRC-APMD]). |
| `xenodm(1)` | Off | **On**, with the configuration file option | FR-DSK-001: graphical sign-in (KOS-ARC-04, section 4). | None. The X server that it starts accepts local connections only. See section 3.3. |
| `hotplugd(8)` | Off | **On**, when [ADR-0031](../adr/0031-removable-media-handling.md) is accepted with an alternative that uses it | FR-FIL-002: attachment of removable storage. Section 2.6. | None. It reads `/dev/hotplug` ([S-MAN-HOTPLUGD]). |
| Packet filter, variable `pf` | `YES` | `YES` | FR-SEC-006, NFR-SEC-002. Section 5. | Not a daemon. |

The installer of the baseline release asks whether `sshd(8)` is started, with the default answer "yes", and writes `sshd_flags=NO` to `/etc/rc.conf.local` when the answer is "no" ([S-SRC-INSTALL-SUB]). The installation of kulea OS gives the answer "no" ([KOS-ARC-05](install-boot-storage.md)).

The baseline lists `spamlogd(8)` with empty flags. The startup framework turns it off unless `spamd(8)` is enabled, so it does not run in the default configuration ([S-SRC-RC-SUBR]).

### 2.3 Services of packages and of the project

| Service | Origin | State | Justification | Listening sockets |
|---|---|---|---|---|
| `messagebus` | Official package `dbus` | On | FR-DSK-006, FR-DSK-009: the power manager of the Xfce profile requires the system message bus and the UPower daemon for the battery state and for display brightness (KOS-ARC-04, sections 2.8 and 5.1). | A local socket below `/var/run/dbus` ([S-SRC-LOCAL-SOCKETS], [S-PORTS-SESSION]). |
| `kulea_helperd` | kulea package, Privileged Helper (KC-08) | On | AR-4, NFR-SEC-005, NFR-SEC-011: every privileged operation of the installed system is a request to the helper ([KOS-SEC-03](../security/privilege-trust.md), sections 4 and 5). | Local socket `/var/run/kulea/helper.sock`. The helper opens no network socket (KOS-SEC-03, section 5.2). |

1. The service name of the helper contains an underscore, because the startup framework accepts only letters, digits, and underscores in a service name ([S-SRC-RC-SUBR]).
2. The daemons of UPower, polkit, and ConsoleKit2 are not services of the startup framework. The system message bus starts them on demand. In a default session of variant A of KOS-ARC-04, section 5.1, all three run: the session manager and the power manager of Xfce ask for them (record of VT-015, section 6.6). VT-013 records the same for variant B.
3. The package tools install the service script of a package and report it. They do not enable or start the service ([S-SRC-PKG-RCSCRIPT]). Package services are enabled by the default configuration component (KC-12), as [KOS-ARC-08](configuration.md), section 6, specifies.
4. No other package service is enabled. In particular, no multicast name service and no print service is enabled by default.

### 2.4 Services of the base system that stay disabled

The following services are disabled in the baseline release and remain disabled in kulea OS ([S-SRC-RC-CONF]). The list is that of the source tree named in section 1. VT-039 found the file identical in the release ([KOS-REF-02](../reference/sources.md)).

| Group | Services |
|---|---|
| Name resolution and address assignment | `unwind`, `unbound`, `nsd`, `dhcpd`, `dhcp6leased`, `dhcrelay`, `rad`, `rarpd`, `bootparamd` |
| Routing | `bgpd`, `bgplgd`, `dvmrpd`, `eigrpd`, `ldpd`, `mrouted`, `ospfd`, `ospf6d`, `ripd`, `route6d`, `rtrd`, `ifstated` |
| Remote access, file transfer, and file sharing | `ftpd`, `ftpproxy`, `ftpproxy6`, `tftpd`, `tftpproxy`, `inetd`, `identd`, `amd`, `lockd`, `mountd`, `nfsd`, `portmap`, `statd`, `iscsid` |
| Web, mail filtering, directory, and monitoring | `httpd`, `slowcgi`, `relayd`, `spamd`, `ldapd`, `ypbind`, `ypldap`, `ypserv`, `radiusd`, `snmpd`, `lldpd` |
| Virtual private networks and tunnels | `iked`, `isakmpd`, `sasyncd`, `npppd` |
| Wireless access point, serial lines, and network boot | `hostapd`, `ldattach`, `mopd`, `rbootd` |
| Virtual machines | `vmd`, `ldomd` |
| Printing | `lpd` |
| Hardware and console | `sensorsd`, `watchdogd`, `wsmoused`, `bpflogd` |

The base system service variables `ipsec`, `accounting`, `multicast`, and `spamd_black` keep the value `NO`, and `check_quotas` and `library_aslr` keep the value `YES`, as in the baseline release ([S-SRC-RC-CONF]).

An administrator enables any of these services with `rcctl(8)`. Settings shows the state of the services that it manages (section 9) and does not change the others (KOS-ARC-08, section 5).

### 2.5 Start order

The order is that of `rc(8)` of the baseline release ([S-SRC-RC]) and is not changed.

1. The temporary ruleset of `rc(8)` is loaded, and the packet filter is enabled.
2. `slaacd`, `dhcpleased`, and `resolvd` start, and `netstart(8)` configures the interfaces.
3. The ruleset of `/etc/pf.conf` is loaded.
4. `syslogd`, `pflogd`, and `ntpd` start.
5. After a release upgrade, the configuration merge script runs once.
6. The further daemons of the base system start, among them `smtpd` and `sndiod`. `sshd` would start here and does not, because it is disabled.
7. The first-start script runs when one exists.
8. The package services start in the order of the variable `pkg_scripts`: `messagebus`, then `kulea_helperd`.
9. `apmd`, `hotplugd`, `cron`, and `xenodm` start.

Between steps 1 and 3 the interfaces are configured under the temporary ruleset, which section 5.5 describes. The ruleset of `/etc/pf.conf` is in effect before any daemon that accepts connections starts. KOS-ARC-08, section 6, specifies that the default ruleset and the disabled state of `sshd(8)` are in place before the installed system starts for the first time.

### 2.6 Removable storage

`hotplugd(8)` passes attachment and detachment events of devices to two scripts, `/etc/hotplug/attach` and `/etc/hotplug/detach`, which it runs as root with the device class and the device name ([S-MAN-HOTPLUGD], [S-SRC-HOTPLUGD]). The event device has one reader at a time ([S-SRC-HOTPLUG]). The handling of removable storage, the mount options, the filesystem support table, and the scripts (entry DEV-07 of the deviation register) are specified by ADR-0031. The contribution of the desktop profile is specified in KOS-ARC-04, section 5.5. None of the alternatives of ADR-0031 opens a network socket.

## 3. Socket inventory of the default configuration

### 3.1 Scope and method

The inventory describes a newly installed system with the Xfce profile, started and connected to one network that offers DHCP and router advertisements, before any setting is changed and with no application started by a user. It is derived from the source code and the configuration files of the baseline release and of the packages. It is confirmed on an installed system by VT-026, and the socket inventory conformance suite ([KOS-SEC-05](../security/verification-testing.md), section 5) compares every release candidate with it. A socket that the comparison finds and that this section does not list is a defect of the release or of this document, and is resolved before the release is accepted.

### 3.2 Internet-domain sockets

This table is the reference of NFR-SEC-001.

| No. | Owner | Socket | Local address | Purpose | Input accepted from the network |
|---|---|---|---|---|---|
| S1 | `smtpd(8)` | TCP, listening | Port 25 on each address of the loopback interface `lo0` | Submission of local mail by programs of the system ([S-SRC-SMTPD-CONF], [S-MAN-SMTPD-CONF]) | None. The addresses are reachable from the same computer only. |
| S2 | `dhcpleased(8)`, process of the user `_dhcp` | UDP, bound, with the receiving side shut down | The leased IPv4 address, port 68. Present while a lease is held, one for each interface with a lease. | Source of lease renewals sent directly to the DHCP server ([S-SRC-DHCPLEASED]) | None. The socket does not receive. Replies of the server are read through `bpf(4)` (section 3.4). |
| S3 | `dhcpleased(8)`, `slaacd(8)` | Datagram sockets without an address | None | Interface control requests to the kernel ([S-SRC-DHCPLEASED], [S-SRC-SLAACD]) | None. |
| S4 | `slaacd(8)`, process of the user `_slaacd` | Raw ICMPv6 | No port. One socket for each routing table in use, which is one in the default configuration. | Sends router solicitations and receives router advertisements ([S-SRC-SLAACD]) | ICMPv6 messages that the packet filter passes (section 5). The daemon discards every message that is not a router advertisement. |
| S5 | `ntpd(8)`, process of the user `_ntp` | UDP, connected | A port chosen by the kernel. One socket for each time server in use. | Time queries to port 123 of the server ([S-SRC-NTPD]) | Datagrams from the connected server only ([S-MAN-CONNECT2]). |
| S6 | `ntpd(8)`, constraint process | TCP client, for the duration of one request | A port chosen by the kernel | TLS connection to port 443 of a constraint host ([S-SRC-NTPD], [S-MAN-NTPD]) | Replies on the connection only. |
| S7 | Every process that resolves a host name | UDP or TCP client, for the duration of one query | A port chosen by the kernel | Queries to port 53 of the name servers in `/etc/resolv.conf` (section 7) | Replies only. |
| S8 | `syspatch(8)`, `dbupdate(8)`, `pkg_add(1)`, and `fw_update(8)`, started by the Privileged Helper for the update check | TCP client, for the duration of the check | A port chosen by the kernel | HTTPS requests to the mirror, to `ftp.openbsd.org`, and to the kulea package repository, and an HTTP request to `firmware.openbsd.org` when a device of the computer asks for firmware ([KOS-ARC-06](packages-updates.md), section 4.3) | Replies on the connection only. |

Properties of the table:

1. S1 is the only socket that accepts connections, and it accepts them from the same computer only.
2. No socket of the table accepts an unsolicited UDP datagram.
3. S4 is neither a TCP nor a UDP socket. It is the means by which IPv6 address configuration receives router advertisements, and it is listed so that the inventory is complete.
4. The following sockets do not exist in the default configuration: a listener of `sshd(8)` (disabled), a UDP socket of `syslogd(8)` ([S-SRC-SYSLOGD]), a listener of `ntpd(8)` (the default configuration file contains no `listen on` line, [S-SRC-NTPD-CONF]), a TCP listener of the X server (section 3.3), a resolver on the loopback address (`unwind(8)` is disabled), and sockets of a print service or of a multicast name service (not installed, or not enabled).

### 3.3 Local sockets

Local sockets (`unix(4)`) are reachable only by processes of the same computer. They are listed so that the comparison of VT-026 has a complete reference.

| Owner | Socket | Access |
|---|---|---|
| `syslogd(8)` | `/dev/log` | Every account writes log messages. |
| `smtpd(8)` | `/var/run/smtpd.sock` | Local mail submission and control ([S-SRC-LOCAL-SOCKETS]). |
| `cron(8)` | `/var/run/cron.sock` | Notification of changed job tables. |
| `ntpd(8)` | `/var/run/ntpd.sock` | Control requests ([S-SRC-NTPD]). |
| `dhcpleased(8)` | `/dev/dhcpleased.sock` | Control requests, owner and group ([S-SRC-DHCPLEASED]). |
| `slaacd(8)` | `/dev/slaacd.sock` | Control requests ([S-SRC-SLAACD]). |
| `resolvd(8)` | A client socket that tests for a running `unwind(8)` | No listener ([S-SRC-LOCAL-SOCKETS]). |
| `sndiod(8)` | A socket in `/tmp/sndio` | Audio clients of the session. |
| `apmd(8)` | `/var/run/apmdev` | Root and the group `wheel` ([S-SRC-APMD]). |
| System message bus | A socket below `/var/run/dbus` | Clients of the bus, and the daemons that the bus starts on demand. |
| Privileged Helper | `/var/run/kulea/helper.sock` | Every account connects. The helper serves the local session user only (KOS-SEC-03, sections 5.2 and 6). |
| X server | The local connection socket of the display | The session of the signed-in user. |
| Session message bus and session programs | Local sockets of the session | The session user. |

The X server is started by `xenodm(1)`. The resource `listenTcp` of the display manager, which makes the X server listen for TCP connections, is false by default, and the configuration file of the display manager that the project delivers does not set it (KOS-ARC-04, section 4.2; [S-MAN-XENODM], [S-MAN-XORG]). The display manager of the base system contains no implementation of the remote display protocol XDMCP and creates no network socket of its own ([S-XENOCARA-XENODM-BUILD]).

### 3.4 Routing sockets and packet capture descriptors

These descriptors are not sockets that a remote host can address. They are listed because they carry network configuration traffic.

| Owner | Descriptor | Purpose |
|---|---|---|
| `dhcpleased(8)` | One `bpf(4)` descriptor for each interface | Reads DHCP replies and writes DHCP requests. The read filter accepts IPv4 UDP packets to port 68. The write filter accepts UDP packets from port 68 to port 67. The descriptor is locked against changes ([S-SRC-DHCPLEASED]). |
| `pflogd(8)` | One `bpf(4)` descriptor on the logging interface of the packet filter | Reads logged packets. |
| `dhcpleased(8)`, `slaacd(8)`, `resolvd(8)` | Routing sockets | Receive interface events and exchange name server proposals ([S-SRC-DHCPLEASED], [S-SRC-SLAACD], [S-MAN-RESOLVD]). |
| Session Agent, Settings | A routing socket, opened without privilege | Receive interface events (section 4.3). An account without privilege reads routing messages and changes nothing through the socket ([S-SRC-RTSOCK]). |

### 3.5 Connections that the system opens without a user action

The user guide lists these connections with the same content (NFR-PRV-002). The list is confirmed by the 24-hour capture of VT-026.

| Destination | Purpose | Data | When | Controlling setting |
|---|---|---|---|---|
| DHCP servers of the connected network | IPv4 address configuration | The hardware address of the interface as client identifier, and the computer name. Both are defaults of the DHCP client of the baseline release ([S-MAN-DHCPLEASED-CONF]). | When a link comes up, and at lease renewal | The automatic configuration of the interface (section 4). `/etc/dhcpleased.conf` for the content of the request. |
| Routers and neighbors on the local link | IPv6 address configuration and neighbor discovery | Router solicitations, neighbor solicitations and advertisements, multicast listener reports | When a link comes up, and periodically | The automatic configuration of the interface |
| The name servers supplied by the network or entered by the user | Name resolution for the entries below | The host names of the time servers, the constraint host, the mirror, `ftp.openbsd.org`, `firmware.openbsd.org`, and the kulea package repository | Before each of the connections below | `/etc/resolv.conf`, maintained by `resolvd(8)` (section 7) |
| The servers to which `pool.ntp.org` resolves, and `time.cloudflare.com`, UDP port 123 | Time synchronization | Time protocol requests | From startup, at intervals that the daemon chooses | The service `ntpd` and `/etc/ntpd.conf` |
| `9.9.9.9`, `2620:fe::fe`, and `www.google.com`, TCP port 443 | Time constraint: the date of an HTTPS response bounds the time accepted from the time servers ([S-MAN-NTPD]) | A TLS handshake and one HTTPS request | At startup of the daemon, and again at times that VT-026 records | The service `ntpd` and `/etc/ntpd.conf` |
| The mirror of `/etc/installurl`, `ftp.openbsd.org`, and the kulea package repository, TCP port 443; `firmware.openbsd.org`, TCP port 80, when a device of the computer asks for firmware | Check for updates (operation OP-01) | Specified in KOS-ARC-06, section 4.3 | Once per day when a network is available, and on request | The switch for the scheduled check in Settings (FR-UPD-002, [ADR-0032](../adr/0032-update-check-and-installation-defaults.md)) |
| `firmware.openbsd.org`, TCP port 80, and the mirror of `/etc/installurl` | Firmware detection and a check for base patches, which the installation script of the baseline release schedules for the first start ([S-SRC-INSTALL-SUB], [S-SRC-FW-UPDATE], [S-SRC-SYSPATCH]) | Requests for the firmware list and the patch list of the release | Once, at the first start after an installation and after a release upgrade, when a network is available | None. The commands are part of the baseline release ([KOS-ARC-05](install-boot-storage.md), section 8.1). |

1. The destinations of the time service are those of the unmodified `/etc/ntpd.conf` of the baseline release ([S-SRC-NTPD-CONF]). The project selects none of them and operates none of them.
2. `smtpd(8)` connects to another host only when a program on the computer submits mail for an external address. The default configuration submits none.
3. The system opens no connection to a host that the project operates, other than the kulea package repository during the update check. No component reports usage, hardware, or an identifier ([ADR-0027](../adr/0027-privacy-and-telemetry.md), NFR-PRV-001).
4. Applications that a user starts open their own connections. The connections that the default browser and the default email client open by themselves after they are started are captured by VT-026 and are listed in the user guide (ADR-0027, section 6, rule 9).

## 4. Network configuration architecture

### 4.1 Model

Network interfaces are configured by the files and daemons of the base system and by nothing else (ADR-0014, AR-10). kulea OS adds a presentation in Settings and in the Session Agent, and four operations of the Privileged Helper, three of which edit the files of the base system (section 4.4). There is no network management daemon of the project, and no component keeps a copy of the network configuration (AR-3).

| Function | Mechanism of the base system | State is held in | Changed by |
|---|---|---|---|
| Interface configuration at startup and on request | `netstart(8)`, which applies the lines of an interface file with `ifconfig(8)` ([S-MAN-HOSTNAME-IF], [S-SRC-NETSTART-FILES]) | `/etc/hostname.<interface>` | The installation; operations OP-03, OP-04, OP-15; an administrator with an editor |
| IPv4 addresses, routes, and name servers by DHCP | `dhcpleased(8)`, for interfaces with automatic configuration turned on ([S-MAN-DHCPLEASED]) | The kernel; leases in `/var/db/dhcpleased/` | The daemon |
| IPv6 addresses and routes | `slaacd(8)`, for interfaces with automatic configuration turned on ([S-MAN-SLAACD]) | The kernel | The daemon |
| Name servers | `resolvd(8)` ([S-MAN-RESOLVD]) | `/etc/resolv.conf` | The daemon; lines of the user are kept |
| Selection of a wireless network | The join list of the kernel ([S-MAN-IFCONFIG]) | The kernel, loaded from the `join` lines of the interface file | Operations OP-03 and OP-04 |
| Manual gateway | `netstart(8)` ([S-MAN-MYGATE]) | `/etc/mygate` | Operation OP-15 |

### 4.2 Interface files

1. The installation creates one interface file for each Ethernet interface and each wireless interface that is present, with the two lines `inet autoconf` and `inet6 autoconf` (FR-NET-001). The default configuration writes the files at installation and repeats the step at the first start for interfaces that the installing kernel did not attach (KOS-ARC-08, section 6.4). The option `autoconf` turns automatic configuration on and marks the interface as up ([S-MAN-IFCONFIG]). `dhcpleased(8)` and `slaacd(8)` monitor the interface state and send their requests when a link comes up ([S-MAN-DHCPLEASED], [S-MAN-SLAACD]). No kulea OS component takes part in the configuration of a wired adapter after installation.
2. Every interface file has the owner root, the group `wheel`, and the mode 0600. `netstart(8)` corrects a file that others can access or that root does not own, and does not remove access by the group. The installer of the baseline release creates the files with mode 0640 ([S-SRC-NETSTART-FILES], [S-SRC-INSTALL-SUB-HN]). The installation of kulea OS and the helper therefore set mode 0600 themselves (FR-NET-008).
3. The helper writes an interface file only in the forms of the following table and changes an interface file only when every line of it has one of these forms. A file with any other line is a custom file: Settings shows the adapter as configured by hand, with its state, and offers no change (KOS-ARC-08, section 5).

| Line | Written by | Meaning |
|---|---|---|
| `join 0x<hexadecimal name> wpakey 0x<64 hexadecimal digits>` | OP-03 | A remembered network with a pre-shared key |
| `join 0x<hexadecimal name>` | OP-03 | A remembered network without encryption |
| `inet autoconf` | Installation, OP-15 | IPv4 by DHCP |
| `inet6 autoconf` | Installation, OP-15 | IPv6 by stateless address autoconfiguration |
| `inet <address> <netmask>` and `inet6 <address> <prefix length>` | OP-15 | Manual addresses (section 4.5) |

The hexadecimal forms of the name and of the key are forms that `ifconfig(8)` documents ([S-SRC-IFCONFIG-WLAN]). The reason for their exclusive use is specified in KOS-SEC-03, section 4.5: `netstart(8)` executes each line as a command, and a network name is chosen by whoever operates the access point.

### 4.3 State and events

Settings and the Session Agent read the state of the network from the kernel each time they display it, with the interface requests that `ifconfig(8)` uses and without privilege: the list of interfaces, their flags and addresses, the link state, the name of the associated wireless network, the list of networks in range, and the list of remembered networks. The request that returns the remembered networks does not return their keys ([S-SRC-NET80211-IOCTL]).

They receive changes through a routing socket and do not poll (NFR-PRF-005). The promise `route` of `pledge(2)` covers this use ([S-MAN-PLEDGE]).

| Message of `route(4)` ([S-MAN-ROUTE4]) | Event | Reaction |
|---|---|---|
| `RTM_IFANNOUNCE` | An interface arrives or departs | The list of adapters is read again. |
| `RTM_IFINFO` | The link state or the flags of an interface change | The state of the adapter is read again. |
| `RTM_80211INFO` | A wireless interface is associated. The message carries the network name, the address of the access point, and the channel ([S-SRC-NET80211-IOCTL]). | The connected network is displayed. |
| `RTM_NEWADDR`, `RTM_DELADDR` | An address is added or removed | The addresses are read again. |
| `RTM_PROPOSAL` | A name server proposal is exchanged | The name servers are read again from `/etc/resolv.conf`. |

The state "connected" of the network panel means that the interface has a link and an address. It makes no statement about reachability of hosts beyond the local network (section 8).

VT-023 establishes the messages that arrive on each Tier 1 wireless driver, including after resume.

### 4.4 Changes

Each change follows the sequence of workflow WF-10 ([KOS-SEC-04](../security/formal-methods.md), section 6) and of NFR-REL-002:

1. The requesting component sends a request from the operation catalog (KOS-SEC-03, section 4.3). The helper validates the interface name against the interface list of the system and every other parameter against its grammar.
2. The helper checks that the interface file is recognized (section 4.2, rule 3), builds the new content, writes it to a new file in `/etc` with mode 0600, synchronizes it, and replaces the previous file by `rename(2)`.
3. The helper applies the change with the tool that the operation names.
4. The helper reads the state back and reports success only when the state equals the request. When applying fails, it restores the previous file and applies it again.
5. Settings displays the state that it reads from the kernel, not the state that it requested.

| Operation | Class | Content change | Applied with |
|---|---|---|---|
| OP-02 Scan for Wi-Fi networks | A | None | `ifconfig <interface> scan` (section 6.2) |
| OP-03 Join a Wi-Fi network | A | One `join` line is added. The file is created with the two `autoconf` lines when the interface has none. | `sh /etc/netstart <interface>` |
| OP-04 Forget a Wi-Fi network | A | The `join` line of the network is removed. | `ifconfig <interface> -join` with the name |
| OP-15 Configure an interface manually | B | The address lines are replaced (section 4.5). | `sh /etc/netstart <interface>` |

Class A operations are accepted from the local session user without authentication, and from no other account (FR-NET-009, KOS-SEC-03, sections 4.1 and 6). The limits on their frequency are those of KOS-SEC-03, section 4.2.

### 4.5 Manual addressing

Manual addressing serves FR-NET-010, a requirement of priority P2. Operation OP-15 replaces the `autoconf` lines of an interface file by address lines, writes the gateway to `/etc/mygate`, and writes the name servers that the administrator enters as lines of `/etc/resolv.conf`. `resolvd(8)` keeps lines that a user added to that file and appends them after the name servers that it learned ([S-MAN-RESOLVD]). The mode `automatic` of the operation restores the two `autoconf` lines.

`netstart(8)` ignores the IPv4 entries of `/etc/mygate` when any interface file contains `inet autoconf`, and the IPv6 entries correspondingly ([S-MAN-MYGATE]). A computer with one manually addressed adapter and one automatically configured adapter is therefore not covered by the gateway file alone. VT-023 establishes the behavior of this combination, and the specification of OP-15 is completed from its result before FR-NET-010 is scheduled.

### 4.6 Adapters attached after installation

An interface without an interface file is not configured by the base system. A wireless adapter that is attached after installation receives its file with the first OP-03 request. A wired adapter that is attached after installation, for example a USB Ethernet adapter, is listed by the network panel as not configured, and an administrator turns its automatic configuration on with OP-15. Section 11 records this as a limitation.

## 5. Default pf ruleset and its exceptions

### 5.1 Policy

The packet filter of the baseline release is enabled, and the default ruleset blocks every inbound packet that does not belong to a connection that the computer started, on every interface other than loopback, with the exceptions of section 5.3 (NFR-SEC-002, ADR-0015).

The default ruleset of the baseline release has a different policy. It blocks stateless traffic, passes connections in both directions, and blocks only inbound connections to the X11 ports ([S-SRC-PF-CONF]). A service that listens on a network address is therefore reachable under the baseline ruleset. Replacing the file is entry DEV-01 of the deviation register.

### 5.2 Specified ruleset

The following text is the specified content of `/etc/pf.conf` in the default configuration. It is the ruleset of the baseline release with two changes: the rule `pass` is limited to outbound traffic, and four rules for inbound ICMPv6 messages are added.

```
#	$OpenBSD: pf.conf,v 1.55 2017/12/03 20:40:04 sthen Exp $
#
# See pf.conf(5) and /etc/examples/pf.conf
#
# kulea OS default ruleset (KOS-ARC-07, section 5).
# The ruleset of OpenBSD with two changes: "pass" is limited to
# outbound traffic, and the inbound ICMPv6 rules are added.

set skip on lo

block return	# block stateless traffic
pass out	# establish keep-state for connections from this computer

# IPv6 neighbor discovery, router advertisements, multicast listener queries
pass in inet6 proto icmp6 all icmp6-type neighbrsol
pass in inet6 proto icmp6 all icmp6-type neighbradv
pass in inet6 proto icmp6 from fe80::/10 to any icmp6-type routeradv
pass in inet6 proto icmp6 from fe80::/10 to any icmp6-type listqry

# By default, do not permit remote connections to X11
block return in on ! lo0 proto tcp to port 6000:6010

# Port build user does not need network
block return out log proto {tcp udp} user _pbuild

# Service rules managed by Settings
```

1. The text has not been parsed by `pfctl(8)`. VT-024 checks it with `pfctl -nf`, loads it, and performs the tests of section 5.8. A correction that VT-024 requires changes this section before the decision gate of ADR-0015.
2. The first line is the revision identifier of the file of the baseline release from which the ruleset is derived. Its role in a release upgrade is specified in KOS-ARC-08, section 6.
3. The last rule that matches a packet decides ([S-MAN-PF-CONF]). The rules after `block return` therefore take precedence over it.
4. When remote login is turned on, Settings appends one service rule after the last comment line (section 9). No other service rule exists in the first general release.

### 5.3 Exceptions

Every packet that enters the computer on an interface other than loopback is blocked, with the following exceptions and with no others.

| No. | Exception | Rule | Justification |
|---|---|---|---|
| E1 | Traffic on the loopback interfaces | `set skip on lo` | Programs of the same computer communicate through loopback. The option exempts the interface group from filtering and is taken unchanged from the baseline ruleset ([S-MAN-PF-CONF]). |
| E2 | Replies to connections that the computer started | `pass out`, which creates state | A rule that passes a packet creates a state entry, and the packets of the same connection in both directions match that entry ([S-MAN-PF-CONF]). Name resolution, time synchronization, updates, and all applications depend on it. |
| E3 | ICMP and ICMPv6 error messages that refer to a connection of E2 | No rule. The messages match the state of the connection. | "ICMP error messages (which always refer to a TCP/UDP packet) are handled by the TCP/UDP states" ([S-MAN-PF-CONF]). The ICMPv6 types destination unreachable, packet too big, time exceeded, and parameter problem are matched to the state of the connection to which they refer ([S-SRC-PF]). Path MTU discovery depends on the packet too big message and on its IPv4 counterpart. |
| E4 | Inbound IPv6 neighbor solicitations | `pass in inet6 proto icmp6 all icmp6-type neighbrsol` | A neighbor that resolves the address of the computer, or that checks whether an address is in use, sends a solicitation that no earlier outbound packet announces. Without the rule the computer is unreachable over IPv6 even for replies. |
| E5 | Inbound IPv6 neighbor advertisements | `pass in inet6 proto icmp6 all icmp6-type neighbradv` | An advertisement that answers a solicitation of the computer matches the state of that solicitation. An unsolicited advertisement, by which a neighbor or a router announces a changed link-layer address or defends an address, matches no state, and the packet filter creates no state for advertisements ([S-SRC-PF]). |
| E6 | Inbound IPv6 router advertisements from link-local addresses | `pass in inet6 proto icmp6 from fe80::/10 to any icmp6-type routeradv` | `slaacd(8)` configures addresses and routes from router advertisements (FR-NET-001). A router solicitation and a router advertisement are different ICMPv6 types that the packet filter does not relate to each other: each such type has a state of its own that matches in one direction ([S-SRC-PF]). Routers also send advertisements periodically without a solicitation. |
| E7 | Inbound IPv6 multicast listener queries from link-local addresses | `pass in inet6 proto icmp6 from fe80::/10 to any icmp6-type listqry` | The computer answers the queries with listener reports for the multicast groups of its addresses. Network equipment that forwards multicast traffic only to reported listeners needs the reports in order to deliver neighbor solicitations to the computer. |

Notes on the exceptions:

1. **DHCP needs no exception.** `dhcpleased(8)` reads the replies of a DHCP server through a `bpf(4)` descriptor that it sets to capture and drop matching packets ([S-SRC-DHCPLEASED], [S-MAN-BPF]). The kernel hands a received packet to the capture descriptors before IP input processing, and frees the packet at that point when a descriptor in this mode matched. The packet filter is called from IP input processing, which such a packet does not reach. The same input path serves wired and wireless interfaces ([S-SRC-NETPATH]). Requests that the daemon writes through `bpf(4)` do not pass the IP output path, and lease renewals that it sends from its UDP socket leave under `pass out`. VT-024 confirms address configuration by DHCP under the ruleset on a wired and on a wireless interface. If it shows that an inbound rule is needed, the rule to add is the one that `rc(8)` uses in its temporary ruleset, `pass in inet proto udp from any port bootps to any port bootpc` ([S-SRC-RC]), and this section and NFR-SEC-002 name it as an exception.
2. **E4 to E7 are ICMPv6 only.** They open no TCP or UDP port. The packet filter drops neighbor discovery and router messages whose hop limit is not 255, which a packet that crossed a router cannot have ([S-SRC-PF]). The source restriction of E6 and E7 corresponds to the link-local source that these messages carry.
3. **Multicast listener messages carry a hop-by-hop option.** The packet filter blocks packets with such options by default and makes an exception in its own code for valid multicast listener messages ([S-MAN-PF-CONF], [S-SRC-PF]). E7 and the reports that leave under `pass out` therefore need no `allow-opts`. VT-024 confirms this.
4. **Type names** are those of `icmp6(4)`: `neighbrsol` 135, `neighbradv` 136, `routeradv` 134, `listqry` 130 ([S-MAN-ICMP6]).
5. RFC 4890 lists the messages of E3 to E7 among the ICMPv6 traffic addressed to a node that a filter must not drop ([S-RFC4890]). Section 5.4 states the one deviation from that list.

### 5.4 What the ruleset blocks

1. Every inbound TCP connection and every inbound UDP datagram that does not belong to a state, on every port. With `block return`, the computer answers a blocked TCP packet with a reset and a blocked packet of another protocol with an ICMP unreachable message ([S-MAN-PF-CONF]). This behavior is that of the baseline ruleset.
2. Inbound echo requests over IPv4 and IPv6. A host that sends `ping(8)` to the computer receives no echo reply. RFC 4890, an informational document, recommends that IPv6 echo requests are not dropped ([S-RFC4890]). The default ruleset does not follow that recommendation, because answering echo requests is not needed for any requirement and is not among the exceptions that NFR-SEC-002 names. Outbound echo requests and their replies pass under E2.
3. Inbound IPv6 redirect messages, and multicast listener reports of other hosts.
4. Inbound multicast and broadcast traffic of discovery protocols. No program of the default configuration uses them.
5. Outbound TCP and UDP traffic of the ports build account, as in the baseline ruleset.

The ruleset does not restrict outbound traffic of other accounts, does not filter by application, and does not log blocked inbound packets.

### 5.5 Ruleset during system start

`rc(8)` loads a temporary ruleset before it configures the interfaces, and replaces it by the ruleset of `/etc/pf.conf` after `netstart(8)` has run ([S-SRC-RC]). The temporary ruleset is part of the startup script of the base system, which kulea OS does not change (NFR-CMP-001).

The temporary ruleset blocks all traffic and passes the following: traffic on `lo0`, inbound TCP connections to the remote login port, outbound name queries, outbound IPv4 echo requests, DHCP in both directions, outbound neighbor and router solicitations, neighbor advertisements, inbound router advertisements, the client side of DHCPv6, and the redundancy protocol CARP. When a filesystem is mounted over NFS, it also passes NFS traffic, which is not the case in the default configuration. The rule for the remote login port is then the one inbound rule for a TCP port. During the interval in which the temporary ruleset is in effect, the remote login daemon has not been started, and in the default configuration it is not started at all (section 2.5). No process accepts a connection on that port.

When `/etc/pf.conf` cannot be loaded, for example after an edit with a syntax error, `rc(8)` reports the error of `pfctl(8)`. VT-024 establishes which rules are then in effect. The helper checks every ruleset with `pfctl -nf` before it replaces the file, so a change through Settings does not produce such a file.

### 5.6 Turning the firewall off and on

| Action | Operation | Effect |
|---|---|---|
| Turn off the firewall | OP-33, class C, destructive action DA-06 | `pfctl -d` disables the packet filter, and `rcctl disable pf` sets `pf=NO` in `/etc/rc.conf.local`, so that `rc(8)` does not enable the packet filter at the next start ([S-MAN-PFCTL-OPTS], [S-MAN-RC-CONF]). `/etc/pf.conf` is not changed. |
| Turn on the firewall | OP-19 with the action `enable`, class B | `rcctl enable pf`, `pfctl -e`, and `pfctl -f /etc/pf.conf`. The ruleset that is loaded is the one in the file, default or custom. |
| Restore the default ruleset | OP-19 with the action `restore-default`, class B | The default ruleset of the installed release, with the service rule of each service of section 9 that is enabled at that moment, is checked with `pfctl -nf`, replaces `/etc/pf.conf` atomically, and is loaded. The replaced file is saved first (KOS-ARC-08, section 4). |

1. Settings presents the confirmation that FR-SEC-007 requires before it requests OP-33, and before it requests the restoration over a custom ruleset.
2. `rcctl(8)` enables and disables base system services as well as daemons, and `pf` is the base system service variable that makes `rc(8)` enable the packet filter and load `/etc/pf.conf` ([S-MAN-RCCTL], [S-MAN-RC-CONF], [S-SRC-RCCTL]).
3. While the firewall is off, the security overview of Settings shows the state, and the Session Agent shows no further reminder. The state persists until an administrator turns the firewall on.

### 5.7 Recognition of the default ruleset

Settings shows whether the packet filter is enabled and whether the loaded ruleset is the default one (FR-SEC-006, FR-SEC-001). Reading the status and the loaded rules requires root, so the information comes from operation OP-07 ([S-SRC-MAKEDEV-NODES]).

1. **The file is the default** when its content equals the default ruleset of the installed release, followed by service rules from the fixed service list of section 9 and by nothing else.
2. **The loaded ruleset is the default** when the rules that `pfctl(8)` displays for the loaded ruleset equal the rules that it displays when it parses the default file without loading it. VT-024 establishes that the two displays are identical for an unchanged ruleset.
3. **Every other state is custom.** Settings shows "custom ruleset", does not edit the file, and offers the restoration of section 5.6. An administrator who edits the ruleset is not overridden: no kulea OS component rewrites `/etc/pf.conf` without a request that an administrator authorized (NFR-CMP-006).
4. A ruleset that was changed in the kernel without a change of the file, for example with `pfctl -f` and another file, is shown as custom until the next start or the next load of the file.

### 5.8 Validation

VT-024 loads the ruleset on a test system and establishes:

1. the syntax check and the loaded rules;
2. IPv4 address configuration by DHCP on a wired and on a wireless interface, including renewal;
3. IPv6 address configuration, neighbor discovery in both directions, and continued IPv6 connectivity over a period longer than the listener query interval of the test network;
4. path MTU discovery over IPv4 and IPv6 through a link with a smaller MTU;
5. that a listener started on a test TCP port and on a test UDP port is unreachable from a second host, and becomes reachable only after an administrator changes the firewall state through Settings (NFR-SEC-002);
6. the comparison method of section 5.7;
7. the behavior of `rc(8)` when `/etc/pf.conf` cannot be loaded.

## 6. Wi-Fi

### 6.1 Security modes

The wireless stack of the baseline release supports networks without encryption and networks with a pre-shared key. The key management values that `ifconfig(8)` accepts are `psk`, `sha256-psk`, and `802.1x`, and the default protocol version is `wpa2` ([S-MAN-IFCONFIG]). The key exchange of WPA3-Personal (SAE) is not implemented. The scan output only reports it ([S-SRC-NET80211], [S-SRC-IFCONFIG-WLAN]). The driver manuals state that enterprise networks require the packaged `wpa_supplicant` ([S-MAN-IWX], [S-PORTS-WPA-SUPPLICANT]).

The network panel derives the security type of each network from the fields of the scan result and treats it as follows (FR-NET-002, FR-NET-003, FR-NET-007).

| Security type shown | Scan result | Panel | Reason shown when unavailable |
|---|---|---|---|
| Open | No privacy flag | Join offered, with the statement that the network does not encrypt traffic | — |
| WPA2 Personal | WPA2 with pre-shared key | Join offered | — |
| WPA2/WPA3 Personal | Pre-shared key and SAE both offered | Join offered, using WPA2. VT-023 establishes the behavior on such a network. | — |
| WPA3 Personal | SAE only | Unavailable | The network accepts only WPA3, which this release of the base system does not support. |
| WPA2 or WPA3 Enterprise | 802.1X key management | Unavailable | Enterprise networks need additional software and manual configuration. The user guide describes the procedure. |
| WPA (first version) only | WPA1 without WPA2 | Unavailable | The network uses a protocol version that is turned off by default. |
| WEP | Privacy flag without WPA information | Unavailable | The network uses WEP, which the network panel does not configure. |

1. A network that is unavailable is listed, cannot be selected for joining, and shows its reason (FR-NET-007).
2. The base tools remain usable for the unavailable types that the base system or a package supports. An interface file that an administrator edits for such a network is a custom file (section 4.2).
3. The list of wireless adapters that the baseline release drives, and their limits, are a matter of hardware qualification ([KOS-REQ-03](../requirements/hardware.md), HW-005). Examples of limits that the driver manuals state: `iwx(4)` does not use the 802.11ax capabilities of its devices, and the manual of `bwfm(4)` states that the firmware of its devices is outdated and contains known vulnerabilities ([S-MAN-IWX], [S-MAN-BWFM]).

### 6.2 Scanning

1. The list of networks in range is read from the kernel without privilege. The request succeeds only while the interface is up and running, and the same request starts a new scan only when root issues it ([S-SRC-NET80211-IOCTL]).
2. While no network is joined, an interface that is up scans by itself ([S-MAN-IFCONFIG]). The panel displays the list that it reads.
3. While a network is joined, the list is refreshed by operation OP-02, in which the helper runs `ifconfig <interface> scan` as root (FR-NET-002). The kernel then starts a background scan, when the driver provides one, and discards the cached list except for the current access point ([S-SRC-NET80211-IOCTL]). The list that this request returns is the list before the scan. The panel reads the list again after the scan time that VT-023 establishes for each Tier 1 driver.
4. The panel refreshes on request and when it is opened. No component scans in the background on behalf of kulea OS (NFR-PRF-005).
5. A driver without a background scan function returns the cached list while a network is joined. VT-023 records the drivers concerned, and the hardware qualification record of a model states the limitation (FR-DOC-004).

### 6.3 Joining

1. The user selects a network and enters the passphrase where the network requires one. The Setup Assistant uses the same workflow (FR-FBS-002).
2. The requesting component derives the 256-bit key from the passphrase and the network name with the function that `ifconfig(8)` uses, and sends the name and the key in hexadecimal form with operation OP-03 ([S-SRC-IFCONFIG-WLAN], KOS-SEC-03, section 4.5). A passphrase has 8 to 63 characters, which the component checks before it sends the request. The passphrase is not sent to the helper and is stored nowhere.
3. The helper adds one `join` line (section 4.4). It refuses a network name that the file already contains. A remembered network whose passphrase changed is forgotten and joined again.
4. The helper never writes a `join` line with an empty name. Such a line makes the interface connect to any network without encryption when no remembered network is in range ([S-MAN-IFCONFIG]). The default configuration therefore connects only to networks that a user joined.
5. The panel observes the result through the events of section 4.3. The join succeeded when the interface reports the association with the requested network. When no association is reported within the time limit, the panel reports that no connection was established, states the usual cause for the security type, and requests OP-04 for the new network. The other `join` lines are not touched by either request, so the previously remembered networks remain as they were (FR-NET-006). The time limit is 30 seconds, and VT-023 confirms or revises it.
6. A wrong passphrase and an access point out of range are not distinguished by the base system at this interface. The message of the panel names both.

### 6.4 Remembered networks

1. The remembered networks of an adapter are the `join` lines of its interface file (FR-NET-004, FR-NET-008). `netstart(8)` loads them into the join list of the kernel at startup. The interface connects by itself to a network of the list that it finds during a scan ([S-MAN-IFCONFIG]).
2. Rejoining after startup, after resume, and after loss of signal is performed by the kernel and the driver from the join list, without a kulea OS component. VT-023 establishes it for two remembered networks, and hardware qualification measures the time after resume (HW-005).
3. The interface file is the only place where a key is stored. It is readable by root only (section 4.2). The stored value is the derived key, which gives access to the network of that name and is treated as the same secret as the passphrase ([KOS-SEC-02](../security/security-architecture.md), section 6).
4. The panel lists the remembered networks from the join list of the kernel, which does not disclose keys. It never displays a stored key.

### 6.5 Forgetting

Operation OP-04 removes the `join` line of the network from the interface file and removes the network from the join list of the kernel, which also disconnects the interface when it is connected to that network ([S-MAN-IFCONFIG]). After the operation, the name and the key of the network are absent from the network configuration files, and the network is not rejoined (FR-NET-005). The helper reads back the file and the join list.

## 7. Name resolution and time

### 7.1 Name resolution

1. Programs resolve names with the resolver of the C library, which reads `/etc/resolv.conf`. `resolvd(8)` maintains the file from the name servers that `dhcpleased(8)` and `slaacd(8)` learn from the connected network, and keeps lines that a user added ([S-MAN-RESOLVD]).
2. The default configuration contains no name server that the project selected, and the installation writes none (NFR-PRV-006, KOS-ARC-05). On a network that supplies a name server, the file contains the name servers of that network and no others.
3. `unwind(8)`, the validating resolver of the base system, stays disabled ([S-SRC-RC-CONF]). With it, a local validating resolver answers the queries of programs and sends its own queries to name servers, and it switches to the resolvers that the network supplies only when it detects that the network blocks its queries ([S-MAN-UNWIND]). The default configuration sends every query to the name servers of the connected network, which is what NFR-PRV-006 requires and what section 8 relies on. The consequence is that answers are not validated on the computer.
4. An administrator who enables `unwind(8)` with `rcctl(8)` changes this behavior with a standard tool. `resolvd(8)` then places the local resolver first ([S-MAN-RESOLVD]). Settings shows the name servers that it reads from the file and does not change the service.
5. Name servers that an administrator enters in Settings are written by OP-15 (section 4.5).
6. The Firefox packages of the baseline release set the preference that controls name resolution over HTTPS to the value that turns it off ([S-PORTS-BROWSERS], [S-MOZILLA-TRR]). The default browser is selected by [ADR-0030](../adr/0030-default-application-set.md). VT-026 confirms that the default application set sends its name queries to the name servers of the network.

### 7.2 Time

1. `ntpd(8)` runs with the unmodified configuration file of the baseline release (FR-DSK-015). The file names a server pool, one further server, the hardware sensors, and three constraint sources, and contains no `listen on` line ([S-SRC-NTPD-CONF]). The daemon is therefore a client only.
2. A constraint is the date of an HTTPS response from a named host. The manual describes it as an authenticated bound that reduces the effect of a forged time reply, not as a source of precise time ([S-MAN-NTPD]).
3. The connections are listed in section 3.5. An administrator changes the servers by editing `/etc/ntpd.conf`, which Settings does not manage.
4. The time zone is the symbolic link `/etc/localtime`, set by the installation and changed by operation OP-16 (KOS-SEC-03, section 4.3). The same operation sets the time by hand.
5. On a network without access to the time servers the clock keeps the time of the hardware clock. No kulea OS component depends on synchronized time for its own correctness, other than through the certificate checks of the tools of the base system.

## 8. Captive portals

A network that requires sign-in through a web page intercepts name resolution or the first web request of a newly connected computer and answers with its sign-in page. FR-NET-011 requires that the default configuration does not prevent this sign-in.

The default configuration meets the requirement through four properties, and adds no component for the purpose.

| Property | Where specified | Effect |
|---|---|---|
| Name queries go to the name servers that the network supplies | Section 7.1, items 1 to 3 | The network answers the queries of the browser, including with the address of its sign-in page. |
| No local resolver validates or replaces those answers | Section 7.1, item 3 | An answer that the network rewrites is not rejected on the computer. |
| The default browser does not resolve names through a service of its own | Section 7.1, item 6 | The browser sees the same answers as the system. |
| The packet filter does not restrict outbound connections | Section 5.4 | The browser reaches the sign-in page on any port that the network uses. |

1. **No detection service.** kulea OS contains no component that probes for a sign-in page, and the system contacts no host for that purpose. A probe would be a connection without a user action to a host that someone must operate, which DP-12 and NFR-PRV-001 exclude where a requirement does not need it. The network panel shows that the adapter is connected to the local network and makes no statement about the Internet (section 4.3).
2. **Procedure for the user.** After joining such a network, the user opens the browser, and the network presents its sign-in page. The user guide describes the procedure and states that the page appears for a request without encryption, because a network cannot answer an encrypted request in the name of another site.
3. **Before sign-in**, the time service and the update check fail to reach their hosts. They report the failure in their normal way and try again later (KOS-ARC-06, section 4). No setting changes.
4. **Validation.** VT-023 establishes the behavior of the default browser on a test network with a sign-in page: that the sign-in page is reached and that external sites are reached after sign-in, with the default configuration (the acceptance criterion of FR-NET-011). Functions of the default browser that detect such networks by themselves are recorded by VT-020 and VT-026 and are listed among the connections of the browser in the user guide.

## 9. Remote login

### 9.1 Default

`sshd(8)` is disabled on a newly installed system: `rcctl get sshd status` reports the service as disabled, no `sshd` process runs, and the default ruleset contains no rule for the service (NFR-SEC-003, FR-INS-019). Routine updates and release upgrades do not change the state. `/etc/rc.conf.local` belongs to no file set, so `syspatch(8)` and `sysmerge(8)` do not replace it (KOS-ARC-08, section 6). The conformance suite checks the state after each update and upgrade test.

### 9.2 Turning remote login on and off

Settings offers one switch for remote login on its security page (FR-SEC-005). The service list of the first general release has this one entry.

| Service | Daemon | Service rule appended to the default ruleset |
|---|---|---|
| Remote login | `sshd` | `pass in proto tcp to port ssh` |

**Turning on** is operation OP-34, class C, destructive action DA-07. Before the request, Settings states that the computer will accept connections from the network, on every network to which it is connected, and that every account with a password can then be tried from the network (FR-SEC-007). The helper then:

1. adds the service rule to a copy of the ruleset, checks the copy with `pfctl -nf`, replaces `/etc/pf.conf` atomically, and loads it;
2. runs `rcctl enable sshd` and `rcctl start sshd`;
3. reads back the service status and the presence of the rule, and reports success only when both are as requested. When the service does not start, it removes the rule again.

**Turning off** is operation OP-20, class B. The helper runs `rcctl disable sshd` and `rcctl stop sshd`, removes the service rule, loads the ruleset, and reads back that no process listens on the service port and that the rule is absent (the acceptance criterion of FR-SEC-005).

1. The rule and the service state change together, in the order that never leaves a listening service behind an open rule after a failed step.
2. **With a custom ruleset** (section 5.7), the helper changes the service state and does not edit the ruleset. Settings states that the ruleset is custom, that it was not changed, and that the rule for the service is the administrator's to add or remove.
3. The treatment of remote sessions that are established when remote login is turned off is examined together with the ruleset in VT-024: whether stopping the service ends them, and whether their state entries are removed with the rule.

### 9.3 Configuration of the daemon

The configuration file `/etc/ssh/sshd_config` of the baseline release is not changed. In it the daemon listens on port 22 of all addresses, permits password authentication for accounts, and permits root to log in only with a method other than a password ([S-SRC-SSHD-CONFIG]). The root account of kulea OS has no usable password (entry DEV-08 of the deviation register, [ADR-0028](../adr/0028-administrative-account-model.md)).

**Guidance:** The user guide recommends key-based authentication for anyone who turns remote login on, and describes how to turn password authentication off in the configuration file of the daemon.

A session that an account opens through remote login is not the local session of that account. Its treatment by the Privileged Helper is specified in KOS-SEC-03, section 6.3.

## 10. Printing

Printing to printers is requirement FR-DSK-013, with priority P2. It is not part of the first general release. Printing to a PDF file (FR-DSK-012) is a function of the applications and needs no service.

The design is constrained now as follows, so that later work does not change the default configuration.

1. No print service is installed or enabled by default. The socket inventory of section 3 and the ruleset of section 5 contain nothing for printing.
2. The print service is the packaged CUPS with its filters and drivers ([S-PORTS-PRINTING]), installed through Settings with operation OP-11 when an administrator adds a printer. The line printer daemon of the base system stays disabled.
3. After its installation the print service accepts connections on loopback only. Sharing of printers with other hosts is not offered.
4. A release that offers printing publishes an addition to the socket inventory and, if discovery of network printers needs inbound packets, an addition to the service list of section 9.2 with its rule. VT-022 establishes the services, the open sockets, and the firewall rules that printing to a network printer requires.
5. Enabling the service needs an operation that the catalog of KOS-SEC-03 does not yet contain. It is added when FR-DSK-013 is scheduled.

## 11. Limitations

1. **WPA3 and enterprise networks.** A network that accepts only WPA3 cannot be joined. An enterprise network cannot be joined through the network panel. It requires the packaged `wpa_supplicant` and manual configuration (section 6.1).
2. **Stored keys.** The key of each remembered network is stored without encryption in a file that root reads (section 6.4). On an installation without disk encryption, a person with access to the disk reads it. While `netstart(8)` applies an interface file, the key is an argument of an `ifconfig(8)` command and is visible in the process list for the duration of that command, at every start and at every join ([S-SRC-NETSTART-FILES], KOS-SEC-03, section 4.5). The value is the derived key, not the passphrase.
3. **Data sent to every network.** The DHCP client sends the hardware address of the interface and the computer name to the DHCP server of every network that the computer joins (section 3.5). The default configuration does not change this behavior of the baseline release.
4. **Adapters attached after installation.** A wired adapter that is attached after installation is not configured automatically (section 4.6). The operation that configures it belongs to a requirement of priority P2.
5. **Stateful DHCPv6.** The base system has no client for address assignment by DHCPv6. An IPv6 network that assigns addresses only in that way provides no IPv6 address.
6. **Virtual private networks.** Settings offers no configuration of virtual private networks (FR-NET-012, priority P3). The interfaces of the baseline release are configured by hand, and such a configuration is a custom configuration.
7. **Scan results.** The list of networks is as current as the last scan of the driver (section 6.2). A network that does not announce its name is not listed, and the network panel does not join networks by a typed name in the first general release.
8. **Name resolution.** Answers of name servers are not validated on the computer, and the operator of the connected network sees every name query (section 7.1).
9. **Echo requests.** The computer does not answer echo requests from other hosts (section 5.4).
10. **Firewall scope.** The default ruleset restricts inbound traffic. It does not restrict what programs of the computer send, and it does not protect against a hostile network beyond blocking unsolicited inbound packets.
11. **Evidence.** The ruleset text, the socket inventory, and the event handling are derived from source code and manual pages. They are confirmed by VT-023, VT-024, and VT-026 before the decision gates of ADR-0014 and ADR-0015.

<!-- source-links -->
[S-MAN-BPF]: ../reference/sources.md#s-man-bpf
[S-MAN-BWFM]: ../reference/sources.md#s-man-bwfm
[S-MAN-CONNECT2]: ../reference/sources.md#s-man-connect2
[S-MAN-DHCPLEASED]: ../reference/sources.md#s-man-dhcpleased
[S-MAN-DHCPLEASED-CONF]: ../reference/sources.md#s-man-dhcpleased-conf
[S-MAN-HOSTNAME-IF]: ../reference/sources.md#s-man-hostname-if
[S-MAN-HOTPLUGD]: ../reference/sources.md#s-man-hotplugd
[S-MAN-ICMP6]: ../reference/sources.md#s-man-icmp6
[S-MAN-IFCONFIG]: ../reference/sources.md#s-man-ifconfig
[S-MAN-IWX]: ../reference/sources.md#s-man-iwx
[S-MAN-MYGATE]: ../reference/sources.md#s-man-mygate
[S-MAN-NTPD]: ../reference/sources.md#s-man-ntpd
[S-MAN-PF-CONF]: ../reference/sources.md#s-man-pf-conf
[S-MAN-PFCTL-OPTS]: ../reference/sources.md#s-man-pfctl-opts
[S-MAN-PLEDGE]: ../reference/sources.md#s-man-pledge
[S-MAN-RC-CONF]: ../reference/sources.md#s-man-rc-conf
[S-MAN-RCCTL]: ../reference/sources.md#s-man-rcctl
[S-MAN-RESOLVD]: ../reference/sources.md#s-man-resolvd
[S-MAN-ROUTE4]: ../reference/sources.md#s-man-route4
[S-MAN-SLAACD]: ../reference/sources.md#s-man-slaacd
[S-MAN-SMTPD-CONF]: ../reference/sources.md#s-man-smtpd-conf
[S-MAN-SNDIO]: ../reference/sources.md#s-man-sndio
[S-MAN-UNWIND]: ../reference/sources.md#s-man-unwind
[S-MAN-XENODM]: ../reference/sources.md#s-man-xenodm
[S-MAN-XORG]: ../reference/sources.md#s-man-xorg
[S-MOZILLA-TRR]: ../reference/sources.md#s-mozilla-trr
[S-PORTS-BROWSERS]: ../reference/sources.md#s-ports-browsers
[S-PORTS-PRINTING]: ../reference/sources.md#s-ports-printing
[S-PORTS-SESSION]: ../reference/sources.md#s-ports-session
[S-PORTS-WPA-SUPPLICANT]: ../reference/sources.md#s-ports-wpa-supplicant
[S-RFC4890]: ../reference/sources.md#s-rfc4890
[S-SRC-APMD]: ../reference/sources.md#s-src-apmd
[S-SRC-CRON-JOBS]: ../reference/sources.md#s-src-cron-jobs
[S-SRC-DHCPLEASED]: ../reference/sources.md#s-src-dhcpleased
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-HOTPLUG]: ../reference/sources.md#s-src-hotplug
[S-SRC-HOTPLUGD]: ../reference/sources.md#s-src-hotplugd
[S-SRC-IFCONFIG-WLAN]: ../reference/sources.md#s-src-ifconfig-wlan
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-INSTALL-SUB-HN]: ../reference/sources.md#s-src-install-sub-hn
[S-SRC-LOCAL-SOCKETS]: ../reference/sources.md#s-src-local-sockets
[S-SRC-MAKEDEV-NODES]: ../reference/sources.md#s-src-makedev-nodes
[S-SRC-NET80211]: ../reference/sources.md#s-src-net80211
[S-SRC-NET80211-IOCTL]: ../reference/sources.md#s-src-net80211-ioctl
[S-SRC-NETPATH]: ../reference/sources.md#s-src-netpath
[S-SRC-NETSTART-FILES]: ../reference/sources.md#s-src-netstart-files
[S-SRC-NTPD]: ../reference/sources.md#s-src-ntpd
[S-SRC-NTPD-CONF]: ../reference/sources.md#s-src-ntpd-conf
[S-SRC-PF]: ../reference/sources.md#s-src-pf
[S-SRC-PF-CONF]: ../reference/sources.md#s-src-pf-conf
[S-SRC-PKG-RCSCRIPT]: ../reference/sources.md#s-src-pkg-rcscript
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-RC-CONF]: ../reference/sources.md#s-src-rc-conf
[S-SRC-RC-SUBR]: ../reference/sources.md#s-src-rc-subr
[S-SRC-RCCTL]: ../reference/sources.md#s-src-rcctl
[S-SRC-RTSOCK]: ../reference/sources.md#s-src-rtsock
[S-SRC-SLAACD]: ../reference/sources.md#s-src-slaacd
[S-SRC-SMTPD-CONF]: ../reference/sources.md#s-src-smtpd-conf
[S-SRC-SSHD-CONFIG]: ../reference/sources.md#s-src-sshd-config
[S-SRC-SYSLOGD]: ../reference/sources.md#s-src-syslogd
[S-SRC-SYSPATCH]: ../reference/sources.md#s-src-syspatch
[S-XENOCARA-XENODM-BUILD]: ../reference/sources.md#s-xenocara-xenodm-build
