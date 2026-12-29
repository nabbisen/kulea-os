# ADR-0027: Privacy and telemetry

| Field | Value |
|---|---|
| Decision ID | ADR-0027 |
| Title | Privacy and telemetry |
| Status | Accepted |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Policy |
| Decision gate | G0 |
| Decision date | 2026-12-08 |
| Conditions | None. VT-026 verifies the decided approach after the decision (section 8). |
| Result of VT-039 | 2026-12-09 (record of VT-039). Section 8, item 10: the sources of facts 1 to 7 that are manual pages, files of the source tree, or files of the ports tree were checked against OpenBSD 8.0, and [KOS-REF-02](../reference/sources.md) states the result for each of them. A claim of three of these sources did not hold for the release: the key management values of `ifconfig(8)`, the range of the identifiers of the base system, and the versions of the browsers. Facts 1 to 7 use none of them. |

## 1. Context

An operating system can transmit data about its use and its hardware to its producer, can carry an identifier that links its requests, and opens network connections that the user did not request. This decision fixes what kulea OS does in these three respects, how the connections that remain are made known, and where reports that help the project are kept. It applies to the components that the project authors, to the default configuration that the project ships, and to the hosts that the project operates. It records the non-goal NG-12 of [KOS-FND-02](../foundation/vision.md) and the constraint RC-5 of [KOS-FND-04](../foundation/principles.md) as a decision.

In this document, telemetry means the transmission of usage data, diagnostic data, or hardware information from an installed system to the project, or to a party that acts for the project, without the user initiating that transmission.

The following verified facts bear on the choice.

1. **Time synchronization of the baseline release.** `ntpd(8)` is one of the services that the default startup configuration enables ([S-SRC-RC-CONF]). Its default configuration file names the server pool `pool.ntp.org` and the server `time.cloudflare.com` as time sources, and `9.9.9.9`, `2620:fe::fe`, and `www.google.com` as constraint sources ([S-SRC-NTPD-CONF]). A constraint is the date in the response of an HTTPS server, obtained over TLS. It bounds the time that the daemon accepts from the time servers and thereby reduces the effect of forged time protocol packets ([S-MAN-NTPD]).
2. **Address configuration of the baseline release.** The DHCP client sends the hardware address of the interface as client identifier and the name of the host to the DHCP server. An option that suppresses the name exists and is set for each interface by its name ([S-MAN-DHCPLEASED-CONF]). For IPv6 address autoconfiguration, temporary addresses with random interface identifiers are enabled by default. `ifconfig(8)` can replace the link layer address of an interface by a random one ([S-MAN-IFCONFIG]). `resolvd(8)` enters the name servers that the network supplies ([S-MAN-RESOLVD]).
3. **Installation script of the baseline release.** When a network interface is configured during installation, the script requests the mirror list from `ftplist1.openbsd.org`. When that request succeeded, the script sends a second request to the same host at the end of the installation, which carries the time zone, the installation method, and the location of the file sets when they were retrieved over HTTP. The script schedules two commands for the first start of the installed system: `fw_update(8)` and, on a release kernel of an architecture with base patches, a check for patches with `syspatch -c` ([S-SRC-INSTALL-SUB]). `fw_update(8)` retrieves from `firmware.openbsd.org` over HTTP ([S-SRC-FW-UPDATE]).
4. **No periodic update check in the baseline release.** The daily, weekly, and monthly maintenance scripts and the system crontab contain no call of `syspatch(8)`, `pkg_add(1)`, `fw_update(8)`, or `sysupgrade(8)` ([S-SRC-ETC]). A scheduled check for updates is therefore a connection that kulea OS adds.
5. **Requests of the update tools.** The update tools of the base system retrieve files with `ftp(1)`, whose requests carry the User-Agent "OpenBSD ftp" ([S-SRC-FTP]). A request shows the network address, the time, the release, the architecture, and the names of the files requested ([KOS-ARC-06](../architecture/packages-updates.md), section 4.3).
6. **Identifiers that exist without an action of the project.** The start script of the base system generates the host keys of `sshd(8)` when they are missing, whether or not the service is enabled ([S-SRC-RC]). The message bus package, which the desktop environment requires, creates the file `/etc/machine-id` with a new identifier when the package is installed ([S-PORTS-SESSION], [S-DBUS-UUIDGEN]). The kernel reports the serial number and the unique identifier that the firmware of the machine supplies through `sysctl(2)`, without a privilege check ([S-SRC-KERN-SYSCTL]). Network adapters have hardware addresses.
7. **Packaged browsers.** The Firefox and Firefox ESR ports install the same preference file and the same policy file. The preference file sets `app.shield.optoutstudies.enabled`, `app.normandy.enabled`, `browser.safebrowsing.enabled`, `browser.safebrowsing.malware.enabled`, `extensions.pocket.enabled`, and `browser.newtabpage.enabled` to false and sets `network.trr.mode` to 5, the value that turns name resolution over HTTPS off. The policy file sets the policy `DisableFirefoxStudies`. Neither file contains a preference whose name includes `telemetry` or `datareporting`, and the policy file does not contain the policy `DisableTelemetry` ([S-PORTS-BROWSERS]). The packages are built without the update function of the browser ([S-PORTS-MOZILLA-MODULE]). These facts describe the files of the ports. The connections that the packaged browser opens by itself after it is started are established by VT-026.
8. **Hosts of the project.** The kulea package repository is a set of static files, and its server runs no program on behalf of a request ([KOS-SEC-06](../security/supply-chain.md), section 8.1). The servers of the repository and of the download location record the network address, the time, and the requested file of each request, and these logs are deleted after at most 14 days ([KOS-OPS-01](../operations/build-release.md), section 8.5).
9. **Original drafts.** The original project drafts contain no statement on usage data, telemetry, or identifiers. They propose a weekly background check for updates with a notification, which is an automatic connection of the kind that this decision documents.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| NFR-PRV-001 | No kulea OS component transmits usage data, diagnostic data, or hardware information unless the user initiates the transmission of that data. |
| NFR-PRV-002 | Every connection that the default configuration opens without a user action is listed in the user guide with destination, purpose, data, and controlling setting. |
| NFR-PRV-004, FR-TRB-001, FR-TRB-002 | The Hardware Report is written to local storage, redacted by default, shown before it is saved, and not transmitted by the tool. |
| NFR-PRV-005 | No kulea OS component creates or transmits an identifier that is unique to the installation or to the user. |
| NFR-PRV-006 | Name resolution uses the name servers of the connected network. No resolver is selected by the project. |
| NFR-PRV-003 | Audio and video recording are off by default. The control is specified in [KOS-SEC-02](../security/security-architecture.md), section 3 (SCN-17). |
| FR-UPD-002 | The system checks for updates once per day, and the check can be turned off. |
| FR-FBS-005 | The Setup Assistant presents the state of the automatic update check and of audio and video capture. |
| FR-TRB-005 | The documentation states where problems are reported. |
| FR-DOC-001, FR-DOC-003 | The user guide and the release notes, which carry the connection list and its changes. |
| DP-1, DP-7, DP-10, DP-12 | Build on the upstream system as released, transparent configuration, evidence before claims, privacy by default. |
| NG-12, RC-5 | The product collects no telemetry. The project operates no infrastructure that receives data from installed systems. |

## 3. Alternatives considered

**A. No telemetry, no identifier, documented connections, local reports.** No component of the project transmits data about the system or its use. No identifier of the installation is created. The connections that the default configuration opens without a user action are those of the baseline release and one scheduled update check, and all of them are listed in the documentation. Reports are created on the computer and leave it only by an action of the user.

**B. Transmission with consent.** A component offers to send a hardware report or usage counts to a host of the project. The function is off until the user turns it on, and the user sees what is sent.

**C. Telemetry by default.** The transmission of alternative B is on in the default configuration and can be turned off in Settings.

**D. Counting through the update check.** The update check carries a random identifier of the installation, or the project evaluates the request logs of its servers for each address, in order to count installations and to learn which releases are in use.

**E. Fewer connections than the baseline release.** In addition to alternative A, the default configuration removes or redirects connections of the baseline release: the time service is turned off or directed to hosts that the project selects, the computer name is withheld from DHCP servers, the hardware address is replaced by a random one, and no update check is scheduled.

The original drafts take no position between these alternatives (fact 9).

## 4. Technical and security evaluation

### 4.1 Comparison

| Criterion | A. No telemetry | B. With consent | C. By default | D. Counting | E. Fewer connections |
|---|---|---|---|---|---|
| Data that leaves the computer without a user action | The requests of the documented connections | As A | As A, and usage or hardware data until the user turns it off | As A, with an identifier or an evaluation that links the requests of one installation | Fewer requests than A |
| Service that the project operates to receive data | None. The hosts of the project serve static files. | A collection service with storage | A collection service with storage | An evaluation of the logs or a service that reads the identifier | None, or time servers when the time service is redirected |
| Data about users that the project holds | Request logs for at most 14 days | The submitted reports | Usage records of all systems that did not turn the function off | A record for each installation | As A |
| Check by a user | A traffic capture is compared with the published list | Each transmission has to be inspectable | Each transmission has to be inspectable | The identifier is visible in the requests | As A |
| Information that the project gains | None from installed systems | Reports of the users who consent, which do not represent all users | Usage and hardware data of every system on which the function stays on | Number of installations and releases in use | None |
| New code and new exposure | None | Code that collects and sends system data, and a server that accepts data from every sender | As B | An identifier store, or a process that works on addresses | Configuration changes, and generated files for each interface |
| Effect on security functions | None | None on the installed system | None on the installed system | None | An unsynchronized clock affects the validation of TLS certificates. Without a scheduled check the user does not learn of patches. |
| Agreement with NG-12 and RC-5 | Yes | No | No | No | Yes |
| Deviation from the baseline defaults | None | None | None | None | One entry of the deviation register for each changed default |

### 4.2 Assessment

**Alternative A** adds no data flow and can be checked from outside the system: a capture of the traffic of an installed system either equals the published list or it does not. Its cost is that the project learns nothing from installed systems. The number of installations, the hardware in use, the releases in use, and failures in the field stay unknown unless users report them.

**Alternative B** gives the project hardware information from the users who consent. It requires a component that gathers system data and sends it, a service that accepts data from any sender, storage of that data, and a procedure for its protection and deletion. The service is a host that receives data from installed systems, which RC-5 excludes, and its content is of interest to an adversary who looks for systems with a known weakness. The need that the alternative serves is met without transmission by the tool: the Hardware Report is saved locally, and a user who wants to help attaches it to a hardware qualification submission or to a problem report ([KOS-OPS-03](../operations/hardware-qualification.md), section 6).

**Alternative C** has the properties of B for every system on which the function has not been turned off. It conflicts with NFR-PRV-001 and with DP-12.

**Alternative D** provides two figures: the number of installations and the releases in use. An identifier in the update check makes the requests of one computer linkable across networks and over time, for the project and for every observer of a request that is not encrypted. The evaluation of request logs for each address needs no change of the product and produces the same linkage on the server for as long as an address is stable. Both conflict with NFR-PRV-005 and RC-5. Counts of requests for each file, without addresses, remain available (fact 8).

**Alternative E** reduces what the destinations of the baseline defaults learn. Each part has a cost. Turning off the time service leaves the clock to the hardware, and a wrong clock makes valid TLS certificates fail validation. Directing the time service to other hosts makes the project the selector, or the operator, of hosts that every installed system contacts. Withholding the computer name requires a configuration file with an entry for each interface by name, which a privileged component has to generate and maintain as adapters are added (fact 2). Random hardware addresses break address-based settings of home networks, such as fixed address assignments. Omitting the scheduled check removes the notification of security patches. The alternative also moves the default configuration away from the documented behavior of the baseline release (DP-1).

### 4.3 Defaults of the baseline release

| Default of the baseline release | Treatment | Reason |
|---|---|---|
| Time service with its default time sources and constraint sources | Kept. The configuration file is not changed. | Correct time is needed for the validation of TLS certificates. The project selects and operates no time server. |
| DHCP client identifier and computer name | Kept. The Installer proposes a computer name that contains no part of the account name or of the full name. | The suppression of the name is configured for each interface by name (fact 2). The hardware address is visible to the local network in any case. |
| Hardware address of each adapter | Kept. No random address is configured. | Address-based settings of home networks keep working. |
| Temporary IPv6 addresses | Kept | A privacy function of the baseline release that needs no change. |
| Name servers of the connected network | Kept (NFR-PRV-006) | No resolver is selected by the project. |
| First-start commands of the installation script | Kept | The installation script runs unmodified ([KOS-ARC-05](../architecture/install-boot-storage.md), section 3.4). |
| Requests of the installation script to the mirror list host | Not made by the graphical Installer, which configures no interface. Made on the standard installer path when the user configures a network. | The script runs unmodified in both paths. |

### Review against the design principles

| Principle | Assessment of the selected approach |
|---|---|
| DP-1 Build on the upstream system as released | The connections of the baseline release are kept as released. No default is redirected to a host of the project. |
| DP-3 Fewer parts | No collection component, no consent dialog, no collection service. |
| DP-5 Safe defaults, explicit changes | Nothing is transmitted in the default configuration beyond the documented connections. The scheduled check is the one automatic connection that the product adds, and an administrator can turn it off. |
| DP-7 Transparent configuration | Each documented connection names the configuration file or setting that controls it. |
| DP-10 Evidence before claims | The connection list is derived from source code and configuration files. It is confirmed by the capture of VT-026 before it is published as tested. |
| DP-12 Privacy by default | Met for the components and the configuration of the project. Not extended to packaged applications, whose behavior is that of their packages (section 6, rule 9). |
| DP-13 Sustainable pace with upstream | The list is derived again at every adoption of a baseline release. No patch of the base system is involved. |

## 5. Maintenance implications

| Alternative | Recurring work |
|---|---|
| A | The connection list is derived again at every adoption of a baseline release from the time service configuration, the installation script, and the service defaults of that release, and it is confirmed by a capture for every release. Every design review of a component answers the review question of DP-12. |
| B, C | As A, and the operation of a collection service, the protection and deletion of the collected data, the maintenance of the data format on both sides, and the presentation of the transmitted content to the user in every supported language. |
| D | As A, and the operation of the evaluation, and the maintenance of the identifier across upgrades and reinstallations. |
| E | As A, and one deviation for each changed default, a generated DHCP configuration that follows hardware changes, and the selection or operation of time servers. |

## 6. Selected approach

**Decision:** No telemetry and no installation identifier. Every automatic network connection is documented.

The approach is alternative A, with these rules.

1. **Scope.** The rules bind every component that the project authors, the default configuration that the project ships, and the hosts that the project operates.
2. **No collection.** No component transmits usage data, diagnostic data, or hardware information unless the user initiates the transmission of that data (NFR-PRV-001). No component contains a function for such a transmission to the project, whether turned on or off. Diagnostic output of the components is written to local logs ([KOS-SEC-02](../security/security-architecture.md), section 7).
3. **No identifier.** No component creates, stores, or transmits an identifier that is unique to the installation or to the user (NFR-PRV-005). Requests to the hosts of the project are issued by the tools of the base system in their unchanged form, and no component adds a field to them. No component reads an identifier of fact 6 into a request.
4. **Connection list.** Every connection that a system in the default configuration opens without a user action is recorded with its destination, its purpose, the data it carries, the time at which it occurs, and the setting that controls it. The list covers the installation, the first start, and operation. Its reference form is [KOS-ARC-07](../architecture/network-services.md), section 3.5, together with [KOS-ARC-06](../architecture/packages-updates.md), section 4.3, and [KOS-ARC-05](../architecture/install-boot-storage.md), sections 8.1 and 10. The user guide contains the list with the same content (NFR-PRV-002).
5. **Defaults of the baseline release.** The connections of the baseline release are kept as section 4.3 states and are entries of the list. The project selects no time server, no name server, and no host for the detection of network sign-in pages, and it operates none.
6. **Connection that the product adds.** The scheduled update check is the only connection without a user action that a component of the project opens. It occurs once per day when a network is available, uses the destinations of KOS-ARC-06, section 4.3, and is controlled by a setting that an administrator changes (FR-UPD-002). The Setup Assistant shows its state (FR-FBS-005).
7. **Reports.** The Hardware Report is generated on the computer, is redacted by default, is shown to the user before it is saved, and is written only to storage that the user chooses. The tool opens no network connection (FR-TRB-002, NFR-PRV-004). A problem report or a hardware qualification submission is sent by the user, through the channel that the documentation names (FR-TRB-005).
8. **Hosts of the project.** The repository and the download location serve static files and run no program on behalf of a request. Their request logs are kept for at most 14 days and are used to operate and protect the service. The project derives no record of an individual installation from them. Counts that contain no network address may be kept ([KOS-OPS-01](../operations/build-release.md), section 8.5). The user guide states the period, and it names every party other than the project that operates such a host for the project.
9. **Packaged applications.** Applications are installed from the packages of OpenBSD with the configuration of those packages (ADR-0004). VT-026 records the connections that the default browser and the default email client open by themselves after they are started, and the user guide lists them. Where a default application reports usage or diagnostic data to its producer in the configuration of its package, and the application provides a documented system-wide configuration file that turns the function off, the default configuration of kulea OS contains that file, and it is an entry of the deviation register ([KOS-ARC-02](../architecture/openbsd-integration.md), section 6). Where no such file exists, the release notes and the user guide name the function and the setting that controls it.
10. **Computer name.** The account step of the Installer proposes a computer name that contains no part of the account name or of the full name, and states that the networks which the computer joins receive the name.
11. **Changes.** A new connection without a user action is a change of this decision's list. It is stated in the release notes with its destination, its data, and its controlling setting (FR-DOC-003).
12. **Public statements.** Statements about privacy in public material use the wording of KOS-SEC-02, section 8.3, which refers to the components of the project and to the documented list.

## 7. Consequences

1. The project has no figures on the number of installations, the hardware in use, the releases in use, or failures on installed systems. Quality information comes from qualification, from tests, and from reports that users choose to submit (RC-5). Decisions on hardware tiers and on support periods are taken without usage figures.
2. The defaults of the baseline release reveal the network address of the computer, and the fact that it is running, to the operators of the time sources and of the constraint sources. The project selects none of these hosts and has no agreement with their operators.
3. The scheduled update check reveals the network address, the time, the release, the architecture, and the names of the packages concerned to the mirror and to the repository of the project. The firmware request is readable on the network path (T-27 in [KOS-SEC-01](../security/threat-model.md)).
4. Every network that the computer joins receives the hardware address of the adapter and the computer name. The product contains no function that hides the network address or the hardware address.
5. An installed system contains identifiers that the project did not create: the host keys, the identifier of the message bus package, and the identifiers of the hardware (fact 6). Programs that run on the system can read the hardware identifiers, and the other identifiers as far as the modes of their files permit. NFR-PRV-005 concerns the components of the project and does not remove these identifiers.
6. Packaged applications open the connections that their producers and their packages define. The rules cover the default browser and the default email client through rule 9. They do not cover software that a user installs afterward.
7. The connection list is a release artifact. A capture that differs from the list blocks the release until the list or the system is corrected (RRC-14 in [KOS-PMG-05](../project/release-readiness.md)).
8. On the standard installer path, a user who configures a network during installation causes the requests of the installation script to the mirror list host of OpenBSD (fact 3). The documented answers of that path configure no network ([KOS-ARC-05](../architecture/install-boot-storage.md), section 10).
9. A later proposal to collect data, including collection with consent, requires a new decision that replaces this one.

## 8. Verification requirements

1. VT-026 MUST capture all traffic of a newly installed system in the default configuration over 24 hours, on a network that offers DHCP and router advertisements, beginning with the first start, and MUST list each destination with its protocol, its port, and the process that opened the connection.
2. The destinations of the capture MUST equal the connection list, and the list in the user guide MUST equal the reference form (NFR-PRV-001, NFR-PRV-002, RRC-14).
3. VT-026 MUST capture the traffic of the default browser and of the default email client, each started in a new account and left without input for one hour, and MUST record the destinations and the functions that open them, together with the system-wide configuration file that controls each function, where one exists.
4. A capture of an installation with the graphical Installer on a connected network MUST contain no packet that the installation environment sent.
5. A capture with the scheduled update check turned off MUST contain no connection to the update sources over 24 hours (FR-UPD-002).
6. The requests captured during update checks of two separately installed systems MUST differ only in fields determined by time, network address, and installed package versions (NFR-PRV-005).
7. Source inspection of every component MUST find no code that transmits usage data, diagnostic data, or hardware information, and no generated or stored identifier (NFR-PRV-001, NFR-PRV-005).
8. The Hardware Report tool MUST open no network connection while a report is generated, displayed, and saved, and a report generated on a test system with known identifiers MUST contain none of them in the default mode (FR-TRB-002, NFR-PRV-004).
9. At every adoption of a baseline release, the connection list MUST be derived again from the time service configuration, the installation script, and the service defaults of that release, and every difference MUST be stated in the release notes.
10. VT-039 MUST confirm facts 1 to 7 of section 1 against the release branch of the baseline release.

## 9. Supporting references

- Sources: [S-SRC-RC-CONF], [S-SRC-NTPD-CONF], [S-MAN-NTPD], [S-MAN-DHCPLEASED-CONF], [S-MAN-IFCONFIG], [S-MAN-RESOLVD], [S-SRC-INSTALL-SUB], [S-SRC-FW-UPDATE], [S-SRC-ETC], [S-SRC-FTP], [S-SRC-RC], [S-PORTS-SESSION], [S-DBUS-UUIDGEN], [S-SRC-KERN-SYSCTL], [S-PORTS-BROWSERS], [S-PORTS-MOZILLA-MODULE].
- [KOS-ARC-07](../architecture/network-services.md), section 3.5: connections that the system opens without a user action.
- [KOS-ARC-06](../architecture/packages-updates.md), section 4.3: what the update check transmits.
- [KOS-ARC-05](../architecture/install-boot-storage.md), sections 8.1 and 10: first start and standard installer path.
- [KOS-OPS-01](../operations/build-release.md), section 8.5: request logs. [KOS-SEC-06](../security/supply-chain.md), section 8.1: properties of the repository.
- [KOS-SEC-01](../security/threat-model.md), T-27. [KOS-SEC-02](../security/security-architecture.md), SCN-24 and section 8.3.
- ADR-0004, ADR-0014, ADR-0015, ADR-0030, ADR-0032.
- Validation tasks VT-026, VT-039 ([KOS-PMG-04](../project/backlog.md)).

<!-- source-links -->
[S-DBUS-UUIDGEN]: ../reference/sources.md#s-dbus-uuidgen
[S-MAN-DHCPLEASED-CONF]: ../reference/sources.md#s-man-dhcpleased-conf
[S-MAN-IFCONFIG]: ../reference/sources.md#s-man-ifconfig
[S-MAN-NTPD]: ../reference/sources.md#s-man-ntpd
[S-MAN-RESOLVD]: ../reference/sources.md#s-man-resolvd
[S-PORTS-BROWSERS]: ../reference/sources.md#s-ports-browsers
[S-PORTS-MOZILLA-MODULE]: ../reference/sources.md#s-ports-mozilla-module
[S-PORTS-SESSION]: ../reference/sources.md#s-ports-session
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-FTP]: ../reference/sources.md#s-src-ftp
[S-SRC-FW-UPDATE]: ../reference/sources.md#s-src-fw-update
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-KERN-SYSCTL]: ../reference/sources.md#s-src-kern-sysctl
[S-SRC-NTPD-CONF]: ../reference/sources.md#s-src-ntpd-conf
[S-SRC-RC]: ../reference/sources.md#s-src-rc
[S-SRC-RC-CONF]: ../reference/sources.md#s-src-rc-conf
