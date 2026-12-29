# ADR-0015: Default service set and host firewall policy

| Field | Value |
|---|---|
| Decision ID | ADR-0015 |
| Title | Default service set and host firewall policy |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |

## 1. Context

A desktop computer is carried between networks that its user does not control. The services that run on it by default and the policy of its packet filter decide what such a network can reach. This ADR selects the set of services that an installed kulea OS system runs in the default configuration and the way in which the default ruleset of `pf(4)` is defined, delivered, and changed.

The decision starts from the defaults of the baseline release, which were verified in its source tree. The tree that was read is newer than the 8.0 release. VT-039 checked the facts that were read from the manual pages and the trees against the release, and [KOS-REF-02](../reference/sources.md) states the result for each of these sources. No fact of this section needed a correction.

1. **Remote login.** The baseline release starts `sshd(8)` by default. The installer asks whether the daemon is started, with the default answer "yes", and writes `sshd_flags=NO` to `/etc/rc.conf.local` when the answer is "no" ([S-SRC-RC-CONF], [S-SRC-INSTALL-SUB]). The default configuration of the daemon listens on port 22 of all addresses and permits password authentication ([S-SRC-SSHD-CONFIG]).
2. **Default ruleset.** The packet filter is enabled by default. The ruleset of the baseline release skips loopback, blocks stateless traffic, passes connections in both directions, blocks inbound connections to the X11 ports, and blocks outbound TCP and UDP traffic of the ports build account ([S-SRC-PF-CONF]). An inbound connection to any other port is passed.
3. **Services that the baseline enables.** `cron`, `dhcpleased`, `ntpd`, `pflogd`, `resolvd`, `slaacd`, `smtpd`, `sndiod`, `sshd`, and `syslogd` are enabled ([S-SRC-RC-CONF]). Apart from `sshd`, none of them listens on a network address in its default configuration: `smtpd` listens on the loopback interface and on a local socket ([S-SRC-SMTPD-CONF]); `ntpd` creates listeners only for `listen on` lines, and its default file has none ([S-SRC-NTPD], [S-SRC-NTPD-CONF]); `sndiod` listens on a local socket only ([S-MAN-SNDIO]); `syslogd` closes its UDP sockets when no rule sends to another host ([S-SRC-SYSLOGD]); `dhcpleased` and `slaacd` hold a send-only UDP socket and a raw ICMPv6 socket ([S-SRC-DHCPLEASED], [S-SRC-SLAACD]).
4. **Services that the baseline disables.** `apmd`, `xenodm`, `hotplugd`, `unwind`, and every server daemon are disabled ([S-SRC-RC-CONF]).
5. **Service state.** Service state is held in `/etc/rc.conf.local` and is changed with `rcctl(8)`, which handles daemons and the base system service variables, among them `pf` ([S-MAN-RCCTL], [S-MAN-RC-CONF], [S-SRC-RCCTL]). The startup script loads the ruleset from the fixed path `/etc/pf.conf`. The startup configuration has no variable for another path ([S-SRC-RC], [S-MAN-RC-CONF]).
6. **Ruleset during startup.** Before the interfaces are configured, the startup script loads a temporary ruleset that blocks all traffic with exceptions for loopback, inbound remote login, outbound name queries, DHCP, and IPv6 neighbor discovery and router advertisements. It loads `/etc/pf.conf` after the interfaces are configured and before the daemons of fact 3 other than the address configuration daemons start ([S-SRC-RC]).
7. **Address configuration under a blocking ruleset.** `dhcpleased(8)` reads DHCP replies through `bpf(4)` in a mode that removes the packet before IP input processing, where the packet filter is called ([S-SRC-DHCPLEASED], [S-MAN-BPF], [S-SRC-NETPATH]). For ICMPv6, the packet filter matches error messages and solicited neighbor advertisements to existing states, and does not relate a router advertisement to a router solicitation ([S-SRC-PF]).
8. **The file in a release upgrade.** `/etc/pf.conf` is part of the configuration file set, installed with mode 0600 ([S-SRC-ETC-DIST]). `sysmerge(8)` compares it during a release upgrade unless the file is named in `/etc/sysmerge.ignore` ([S-MAN-SYSMERGE]).
9. **Packages.** The package tools do not enable or start the service of a package ([S-SRC-PKG-RCSCRIPT]).

The original architecture draft proposes a default installation in which `sshd(8)` and listening daemons are disabled, `unwind(8)` is enabled, and the packet filter loads a ruleset of the form `set skip on lo`, `block return in all`, and `pass out quick` with state, with limits on the number of states for each source. The draft describes the result as a system with no listening network ports. The review of the drafts for publication notes that this description is too absolute, because a resolver on the loopback address is a listening socket.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| NFR-SEC-001 | No process accepts TCP connections or unsolicited UDP datagrams on an address other than loopback. The socket inventory of KOS-ARC-07, section 3, is the test reference. |
| NFR-SEC-002, FR-SEC-006 | The packet filter is enabled with a default ruleset that blocks unsolicited inbound packets, with listed exceptions. Settings shows whether the packet filter is enabled and whether the loaded ruleset is the default one. An administrator who edits the ruleset is not overridden. |
| NFR-SEC-003, FR-INS-019, FR-SEC-005 | Remote login is disabled until an administrator enables it, and the firewall rule for the service changes together with the service state. |
| FR-SEC-001, FR-SEC-007 | The security overview shows firewall and remote login state. Changes that reduce protection are confirmed. |
| FR-NET-001, FR-NET-011, NFR-PRV-006 | Address configuration operates under the ruleset. Name resolution follows the connected network. |
| FR-DSK-001, FR-DSK-003, FR-DSK-005, FR-DSK-008, FR-DSK-009, FR-DSK-015, FR-FIL-002 | Functions of the desktop that need a service: sign-in, power actions, audio, time, removable storage. |
| NFR-PRV-002 | Every connection that the system opens without a user action is documented. |
| NFR-CMP-001, NFR-CMP-005, NFR-CMP-006 | Files of the base system change only through its own mechanisms or as recorded deviations. The system remains administrable with the standard tools. |
| NFR-SEC-010 | Protections that the baseline release enables by default are not weakened. |
| NFR-REL-002, NFR-REL-003 | Configuration changes are atomic and validated. The system starts without the daemon of the project. |
| DP-1, DP-3, DP-5, DP-7, DP-12 | Build on the upstream system as released. Fewer parts. Safe defaults, explicit changes. Transparent configuration. Privacy by default. |

## 3. Alternatives considered

The decision has two parts, and each has its own alternatives.

### Service set

- **A. Service set of the baseline release, unchanged.** Every service keeps the state of the baseline release, including a running `sshd(8)`. The services of the desktop are added.
- **B. Baseline set with remote login disabled and the services of the desktop added.** `sshd` is disabled. `apmd`, `xenodm`, the system message bus, the Privileged Helper, and, depending on ADR-0031, `hotplugd` are enabled, each for a named requirement. Every other service keeps its baseline state.
- **C. Reduced set.** As B, and in addition every baseline service whose function no requirement names is disabled: `smtpd`, `cron`, and `pflogd`.
- **D. Set of the original draft.** As B, with the validating resolver `unwind(8)` enabled.

### Default ruleset

- **E. Ruleset of the baseline release, unchanged.** `/etc/pf.conf` is not touched. Protection rests on the absence of listening services.
- **F. Replace `/etc/pf.conf` by a kulea OS default ruleset.** The file of the base system is replaced at installation by a ruleset that passes outbound connections and blocks inbound packets, with listed exceptions. The replacement is a recorded deviation.
- **G. A separate ruleset file.** `/etc/pf.conf` keeps its baseline content, or is reduced to one `include` line, and the rules of the project are in a file that the project owns. The rules are loaded by a script of the project during startup, or through the `include`.
- **H. Ruleset text of the original draft.** As F in delivery, with the rules that the draft names: `block return in all`, `pass out quick` with state, and limits on states for each source.

## 4. Technical and security evaluation

### 4.1 Service set

| Criterion | A | B | C | D |
|---|---|---|---|---|
| NFR-SEC-001 | Not met. `sshd` accepts connections on all addresses. | Met, by the inventory of KOS-ARC-07, section 3, subject to VT-026. | Met | Met. `unwind` listens on loopback only ([S-MAN-UNWIND]). |
| NFR-SEC-003 | Not met | Met | Met | Met |
| Functions that requirements name | Present | Present | Present | Present |
| Functions of the base system that depend on the set | Present | Present | Log rotation, the scheduled maintenance, the periodic security check, and the delivery of their reports stop ([S-SRC-CRON-JOBS]). | Present |
| NFR-PRV-006 | Met | Met | Met | Not met. `resolvd(8)` places the local resolver first in `/etc/resolv.conf`, and the resolver sends its own queries to name servers that the connected network did not supply ([S-MAN-RESOLVD], [S-MAN-UNWIND]). |
| Settings written by the installation | Desktop services | Desktop services, `sshd` off | Desktop services, four services off | Desktop services, `sshd` off, `unwind` on |

1. **A** leaves a password-authenticated login service reachable from every network that the computer joins. It contradicts NFR-SEC-003 and is not pursued.
2. **C** removes no network exposure, because none of the three services accepts input from the network (fact 3). It removes functions on which the base system depends: `cron(8)` runs the hourly log rotation and the daily script, which runs the periodic security check `security(8)` and mails its result to root, and `smtpd(8)` delivers that mail. The periodic check is a function that the baseline release enables by default, and NFR-SEC-010 keeps such functions in place.
3. **D** adds validation of name server answers on the computer. It conflicts with the acceptance criterion of NFR-PRV-006, under which every name query goes to the name server of the connected network and `/etc/resolv.conf` contains no other server. The manual of `unwind(8)` states that the resolver switches to the resolvers of the network when it detects that its queries are blocked, so D is not excluded by FR-NET-011 alone. The choice between validation on the computer and resolution through the connected network is made by NFR-PRV-006. An administrator enables `unwind(8)` with one `rcctl(8)` command.
4. **B** changes the state of one baseline service and adds the services that the desktop needs.

### 4.2 Service-by-service decision under alternative B

"Baseline" is the verified state of fact 3 and fact 4. The complete table with sockets is KOS-ARC-07, section 2.

| Service | Baseline | Decision | Basis |
|---|---|---|---|
| `sshd` | On | Off | NFR-SEC-003, FR-INS-019 |
| `syslogd` | On | Keep | NFR-REL-008, FR-SEC-008 |
| `dhcpleased`, `slaacd`, `resolvd` | On | Keep | FR-NET-001, NFR-PRV-006 |
| `ntpd` | On | Keep, with the unmodified configuration file | FR-DSK-015 |
| `sndiod` | On | Keep | FR-DSK-005 |
| `cron` | On | Keep as shipped | Log rotation and scheduled maintenance of the base system. NFR-SEC-010 for the periodic security check. |
| `smtpd` | On | Keep as shipped | Delivery of the reports of the base system to root. Loopback only. |
| `pflogd` | On | Keep as shipped | Storage of packets that a rule logs. No socket. |
| `apmd` | Off | On | FR-DSK-003, FR-DSK-008, FR-DSK-009, NFR-SEC-009 |
| `xenodm` | Off | On | FR-DSK-001 |
| `hotplugd` | Off | On, when ADR-0031 is accepted with an alternative that uses it | FR-FIL-002 |
| `unwind` | Off | Keep off | NFR-PRV-006 |
| All other daemons of the base system | Off | Keep off | No requirement |
| `messagebus` (package) | Not installed | On | FR-DSK-006, FR-DSK-009, through the power manager of the profile ([KOS-ARC-04](../architecture/desktop.md), section 5.1) |
| Privileged Helper (kulea package) | Not present | On | AR-4, NFR-SEC-005, NFR-SEC-011 |

Three services are kept without a requirement that names their function: `cron`, `smtpd`, and `pflogd`. Section 6 states how the recommendation treats them.

### 4.3 Delivery of the ruleset

| Criterion | E | F | G | H |
|---|---|---|---|---|
| NFR-SEC-002 | Not met. Inbound connections are passed. | Met, subject to VT-024 | Met only after the separate file is loaded | Met for IPv4. IPv6 address configuration is affected, see section 4.4. |
| Protection when a user starts a program that listens | None | The program is unreachable from other hosts | As F after loading | As F |
| Files of the base system changed | None | `/etc/pf.conf` (DEV-01) | None, or `/etc/pf.conf` reduced to an `include` | `/etc/pf.conf` |
| Where an administrator finds the rules | `/etc/pf.conf` | `/etc/pf.conf` | A second file that the documentation of OpenBSD does not mention | `/etc/pf.conf` |
| Behavior after removal of the kulea packages | Unchanged | The ruleset stays and keeps protecting | With an `include`, the ruleset fails to load when the included file is gone. With a loading script, the baseline ruleset is in effect. | As F |

1. **E** relies on the absence of listeners. The default configuration has none (NFR-SEC-001), but a program that a user starts and that opens a port is at once reachable from every host of the connected network. E does not meet NFR-SEC-002 or FR-SEC-006.
2. **G with a loading script** leaves the baseline ruleset in effect from the moment the startup script loads `/etc/pf.conf` until the script of the project runs, and again whenever an administrator reloads `/etc/pf.conf` with the command that the OpenBSD documentation gives. The startup script offers no variable that names another ruleset file (fact 5).
3. **G with an `include`** still changes `/etc/pf.conf`, so it does not avoid the deviation. It lets a package update change the rules without a change of `/etc/pf.conf`, which is a change of protection that the administrator does not see in the file they edit (DP-7), and it makes the loading of the ruleset depend on a file that a package removal deletes (NFR-CMP-005).
4. **F** keeps one file, in the place that `pf.conf(5)` documents, with the content that is in effect. Its cost is the deviation DEV-01, the exclusion entry DEV-09 that follows from it, and the handling of the file in a release upgrade ([KOS-ARC-08](../architecture/configuration.md), section 6).

### 4.4 Content of the ruleset

The specified text is in [KOS-ARC-07](../architecture/network-services.md), section 5.2. It is the baseline ruleset with two changes: `pass` becomes `pass out`, and four inbound ICMPv6 rules are added.

1. **Smallest difference from the baseline.** The rules for loopback, for the X11 ports, and for the ports build account are kept as they are, and the baseline action `block return` is kept. A reader who knows the baseline ruleset sees the two changes.
2. **IPv6 needs inbound rules.** Under a ruleset that blocks inbound packets, neighbor solicitations from other nodes, unsolicited neighbor advertisements, and router advertisements match no state (fact 7). Without rules for them the computer loses IPv6 connectivity and `slaacd(8)` configures no address. The draft text of alternative H contains no such rules. RFC 4890 lists these messages, and multicast listener queries, among the ICMPv6 traffic that a filter must not drop ([S-RFC4890]).
3. **DHCP needs no inbound rule** (fact 7). VT-024 confirms it on wired and wireless interfaces and names the rule to add if the confirmation fails (KOS-ARC-07, section 5.3).
4. **Error messages need no rule.** They match the state of the connection to which they refer ([S-MAN-PF-CONF], [S-SRC-PF]). Path MTU discovery therefore operates.
5. **Echo requests are not answered.** NFR-SEC-002 limits exceptions to address configuration. RFC 4890 recommends that IPv6 echo requests are passed. The ruleset does not follow that recommendation, and KOS-ARC-07, section 5.4, states the difference. The project owner can add the exception with a change of NFR-SEC-002.
6. **`quick` and state limits.** The draft text uses `quick` on the outbound rule and limits on states for each source. The specified ruleset has one outbound rule, for which `quick` changes nothing that a requirement names, and it sets no limits. `pf.conf(5)` documents state and source limiters ([S-MAN-PF-CONF]). No requirement calls for them, and a limit that is too low breaks applications in ways that are hard to diagnose. They are left to a later decision with measurements.
7. **No logging of blocked packets.** The ruleset logs only what the baseline ruleset logs. A log of every blocked inbound packet on a public network grows without serving a requirement.

### 4.5 Security limits

1. The ruleset restricts inbound packets. It does not restrict outbound traffic, does not separate applications, and gives no protection against a hostile name server or router beyond what the protocols provide.
2. The inbound ICMPv6 rules accept neighbor discovery and router advertisements from any node on the local link. A hostile node on that link can announce itself as a router. This is a property of the protocol, and the baseline ruleset has the same exposure.
3. During startup the temporary ruleset of the base system passes inbound connections to the remote login port (fact 6). No process listens on that port in that interval, and none in the default configuration.
4. An administrator can turn the firewall off. The action is a class C operation with a confirmation (DA-06), and the state is shown in the security overview.
5. A custom ruleset is under the control of the administrator who wrote it. Settings shows it as custom and does not evaluate it.
6. The remote login daemon, once enabled, runs with the configuration of the baseline release, which permits password authentication. The confirmation text says so (KOS-ARC-07, section 9).

### Review against the design principles

| Principle | Result |
|---|---|
| DP-1 Build on the upstream system as released | Alternative B changes the state of one baseline service. Alternative F changes one file, by two edits of its rules, and records it as DEV-01. The startup script and the configuration files of all daemons are unchanged. |
| DP-3 Fewer parts | No firewall front end, no rule generator, and no second ruleset file. One service rule exists in the first general release. |
| DP-5 Safe defaults, explicit changes | Remote login and inbound connections are off until an administrator turns them on. Turning the firewall off and turning remote login on are confirmed operations. |
| DP-6 Least privilege | Reading and changing the packet filter needs root and is done by the Privileged Helper through four fixed operations. Settings runs without privilege. |
| DP-7 Transparent configuration | The ruleset in effect is the content of `/etc/pf.conf`. Service state is in `/etc/rc.conf.local`. Both are read and changed with the standard tools, and Settings displays what it reads. |
| DP-8 Fail safe, stay recoverable | A ruleset is checked with `pfctl -nf` before it replaces the file. A replaced custom ruleset is saved. |
| DP-10 Evidence before claims | The socket inventory and the ruleset are test references. They are confirmed by VT-026 and VT-024 before this ADR is accepted. |
| DP-12 Privacy by default | No service of the project contacts a host. The connections of the baseline daemons are listed for the user guide. Name resolution follows the connected network. |

## 5. Maintenance implications

1. **Each baseline adoption.** The list of services in the startup configuration of the new release is compared with KOS-ARC-07, section 2. A service that the new release enables by default is examined for sockets and added to the tables. The comparison is a job of the baseline tracking lane ([KOS-OPS-02](../operations/ci.md), section 5).
2. **The ruleset.** The default ruleset of the new release is compared with the one from which the kulea OS ruleset is derived. When it changed, the kulea OS ruleset is derived again and carries the new revision identifier (KOS-ARC-08, section 6). The baseline ruleset last changed in 2017 ([S-SRC-PF-CONF]).
3. **Tests.** The socket inventory suite and the ruleset test run for every release candidate ([KOS-SEC-05](../security/verification-testing.md), section 5). Their maintenance is the recurring cost of this decision.
4. **Service rules.** Each service that Settings learns to enable adds one entry to the service list of KOS-ARC-07, section 9.2, and one recognized line. Printing is the next candidate (VT-022).
5. Alternatives G and H would add a second file or further rule classes to this work. Alternative C would add four service settings whose effect on the base system has to be checked at each adoption.

## 6. Selected approach

**Recommendation:** Remote login disabled. A default `pf(4)` ruleset that blocks unsolicited inbound traffic. Each service that the project enables or adds is justified by a requirement, and three services of the baseline release are kept as shipped without one.

The recommendation combines alternatives B and F.

1. **Remote login.** The installation answers "no" to the question of the installer of the baseline release, which writes `sshd_flags=NO`. Settings turns remote login on with operation OP-34 and off with operation OP-20, and changes the service rule together with the service state (KOS-ARC-07, section 9).
2. **Service set.** The services and their justification are those of KOS-ARC-07, section 2. A service is added to the default set only by a change of that table that names the requirement.
3. **Services kept as shipped.** A requirement names the function of every service that kulea OS enables or adds, and of six of the nine baseline services that remain enabled. For `cron`, `smtpd`, and `pflogd` no requirement names the function. They are kept because the base system depends on them (section 4.1, item 2) and because none of them accepts input from the network. The project owner decides with this ADR whether this treatment stands or whether a requirement for the scheduled maintenance and the local reports of the base system is added to KOS-REQ-02.
4. **Default ruleset.** `/etc/pf.conf` is replaced at installation by the ruleset of KOS-ARC-07, section 5.2 (DEV-01). The exceptions are those of KOS-ARC-07, section 5.3, and no others.
5. **Turning the firewall off and on.** Operation OP-33 (class C, DA-06) disables the packet filter with `pfctl -d` and sets `pf=NO` through `rcctl(8)`. Operation OP-19 (class B) sets `pf=YES`, enables the packet filter, and loads `/etc/pf.conf`. Neither operation changes the file.
6. **Recognize or leave.** Settings treats `/etc/pf.conf` as the default ruleset only when its content is the default of the installed release with service rules from the fixed service list. Any other content is a custom ruleset: Settings shows it as custom, changes service state without editing it, and replaces it only by the explicit restoration of OP-19, after a confirmation and with a saved copy (KOS-ARC-07, sections 5.6 and 5.7; KOS-ARC-08, section 5).
7. **Delivery.** The ruleset and the service settings are applied by the default configuration component (KC-12) before the first start of the installed system, and are not applied again over a state that an administrator changed (KOS-ARC-08, section 6).

## 7. Consequences

1. A program that a user starts and that listens on a port is not reachable from other hosts until an administrator changes the ruleset. Applications that depend on inbound connections or on discovery by multicast, for example some file sharing and media programs, do not work in the default configuration. The user guide states this (FR-DOC-004).
2. Settings offers two firewall states, on and off, and one service rule. A person who needs another rule edits `/etc/pf.conf`, after which Settings shows the ruleset as custom and no longer manages service rules in it.
3. The computer does not answer echo requests from other hosts.
4. `/etc/pf.conf` differs from the file of the file set. The base conformance test lists it as deviation DEV-01. Entry DEV-09 excludes the file from the comparison of `sysmerge(8)`, and the default configuration package carries the ruleset of each release series to the installed systems (KOS-ARC-08, section 6).
5. The exceptions of the ruleset are ICMPv6 neighbor discovery, router advertisements, and multicast listener queries. The wording of NFR-SEC-002, "exceptions for address configuration", is read to include them.
6. The reports that the base system mails to root accumulate in the mailbox of root. No kulea OS component reads or presents them in the first general release.
7. Printing and every later service that accepts inbound packets requires an addition to the service list and to the published inventory before it is offered.

## 8. Verification requirements

1. The socket inventory conformance suite MUST compare the open sockets of a newly installed system with KOS-ARC-07, section 3, for every release candidate, and MUST fail on any socket that the inventory does not list.
2. A port scan from a second host on the same network segment MUST find no open TCP port and none of the UDP ports named in the test procedure (NFR-SEC-001).
3. The ruleset test MUST show that the ruleset loaded on a newly installed system equals the published ruleset, that a listener on a test port is unreachable from a second host, and that it becomes reachable only after an administrator changes the firewall state through Settings (NFR-SEC-002).
4. The test of remote login MUST show `rcctl get sshd status` reporting the service as disabled after installation, after a routine update, and after a release upgrade, and MUST show that turning remote login on and off changes the service and the rule together (NFR-SEC-003, FR-SEC-005).
5. A test MUST show that Settings displays a hand-edited ruleset as custom and leaves it unchanged across a restart, a routine update, and a release upgrade (FR-SEC-006, NFR-CMP-006).
6. The interruption test of NFR-REL-002 MUST cover `/etc/pf.conf` and `/etc/rc.conf.local`.
7. The comparison of the service list of a new baseline release with KOS-ARC-07, section 2, MUST be part of each baseline adoption.

Validation tasks required before acceptance:

- **VT-024** loads the specified ruleset, checks its syntax, and establishes address configuration over IPv4 and IPv6, path MTU discovery, the blocking of unsolicited inbound connections, the comparison method for the loaded ruleset, and the behavior of the startup script with a ruleset that cannot be loaded.
- **VT-026** records the open sockets and the connections of a newly installed system over 24 hours and confirms the inventory and the connection list.

If VT-024 shows that the specified ruleset prevents address configuration on an interface type, the ruleset is corrected in KOS-ARC-07 before the decision gate, and the recommendation is unchanged.

## 9. Supporting references

- [S-SRC-RC-CONF], [S-SRC-RC], [S-SRC-INSTALL-SUB], [S-SRC-PF-CONF], [S-SRC-SSHD-CONFIG], [S-SRC-SMTPD-CONF], [S-SRC-NTPD], [S-SRC-NTPD-CONF], [S-SRC-SYSLOGD], [S-SRC-DHCPLEASED], [S-SRC-SLAACD], [S-SRC-PF], [S-SRC-NETPATH], [S-SRC-RCCTL], [S-SRC-ETC-DIST], [S-SRC-CRON-JOBS], [S-SRC-PKG-RCSCRIPT]
- [S-MAN-PF-CONF], [S-MAN-PFCTL-OPTS], [S-MAN-RC-CONF], [S-MAN-RCCTL], [S-MAN-BPF], [S-MAN-SNDIO], [S-MAN-UNWIND], [S-MAN-RESOLVD], [S-MAN-SYSMERGE], [S-RFC4890]
- KOS-ARC-07, sections 2, 3, 5, and 9; KOS-ARC-08, sections 4 to 6; [KOS-SEC-03](../security/privilege-trust.md), section 4.3 (operations OP-07, OP-19, OP-20, OP-33, OP-34); [ADR-0014](0014-network-configuration.md); [ADR-0017](0017-configuration-management.md); [ADR-0031](0031-removable-media-handling.md)
- Original drafts: the technical architecture draft, sections on system daemons, networking, and host firewall policy; the publication content review, item on listening ports

<!-- source-links -->
[S-MAN-BPF]: ../reference/sources.md#s-man-bpf
[S-MAN-PF-CONF]: ../reference/sources.md#s-man-pf-conf
[S-MAN-PFCTL-OPTS]: ../reference/sources.md#s-man-pfctl-opts
[S-MAN-RC-CONF]: ../reference/sources.md#s-man-rc-conf
[S-MAN-RCCTL]: ../reference/sources.md#s-man-rcctl
[S-MAN-RESOLVD]: ../reference/sources.md#s-man-resolvd
[S-MAN-SNDIO]: ../reference/sources.md#s-man-sndio
[S-MAN-SYSMERGE]: ../reference/sources.md#s-man-sysmerge
[S-MAN-UNWIND]: ../reference/sources.md#s-man-unwind
[S-RFC4890]: ../reference/sources.md#s-rfc4890
[S-SRC-CRON-JOBS]: ../reference/sources.md#s-src-cron-jobs
[S-SRC-DHCPLEASED]: ../reference/sources.md#s-src-dhcpleased
[S-SRC-ETC-DIST]: ../reference/sources.md#s-src-etc-dist
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-NETPATH]: ../reference/sources.md#s-src-netpath
[S-SRC-NTPD]: ../reference/sources.md#s-src-ntpd
[S-SRC-NTPD-CONF]: ../reference/sources.md#s-src-ntpd-conf
[S-SRC-PF]: ../reference/sources.md#s-src-pf
[S-SRC-PF-CONF]: ../reference/sources.md#s-src-pf-conf
[S-SRC-PKG-RCSCRIPT]: ../reference/sources.md#s-src-pkg-rcscript
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-RC-CONF]: ../reference/sources.md#s-src-rc-conf
[S-SRC-RCCTL]: ../reference/sources.md#s-src-rcctl
[S-SRC-SLAACD]: ../reference/sources.md#s-src-slaacd
[S-SRC-SMTPD-CONF]: ../reference/sources.md#s-src-smtpd-conf
[S-SRC-SSHD-CONFIG]: ../reference/sources.md#s-src-sshd-config
[S-SRC-SYSLOGD]: ../reference/sources.md#s-src-syslogd
