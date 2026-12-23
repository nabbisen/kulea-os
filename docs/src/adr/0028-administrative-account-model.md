# ADR-0028: Administrative account model

| Field | Value |
|---|---|
| Decision ID | ADR-0028 |
| Title | Administrative account model |
| Status | Proposed |
| Date | 2026-12-08 |
| Decision owner | Project owner |
| Evidence class | Validation pending |
| Decision gate | G1 |
| Result of VT-014 | 2026-12-20, on OpenBSD 8.0 in a guest of the test rig (record of VT-014). Section 8, item 1: shown. A class file in `/etc/login.conf.d` governs a session that `xenodm(1)` starts, the fallback session, a start entry, and a sign-in on the text console, and takes its authentication styles and password hashing from `default`. Under the reference workload the browser and the office suite reach no limit of `default` or of `staff`. The limits proposed for the class are those of `default` for the data size and the open files, and 192 and 384 processes. The installation script of the release assigns `staff`, as fact 2 states. The environment of a class does not reach a session of the display manager. |
| Result of VT-012 | 2026-12-23, on OpenBSD 8.0 in a guest of the test rig (record of VT-012). Section 8, item 2: shown. The helper accepts the password of the administrator who requests, and refuses a wrong password and the password of another administrator. It reads the role at each request: an account that was removed from `wheel` between two requests of one connection is refused at the second. With the default of the release, `passwd(1)` accepts on the fourth attempt a password that its rules refused three times; the class of the product has to set `passwordtries`. |

## 1. Context

The Installer creates one account (FR-INS-010), and Settings creates further accounts (FR-ACC-001). This decision fixes how the authority to administer the system is assigned to accounts: which accounts are administrators, in what state the root account is left, which role a new account receives, and which login class and home directory mode accounts have. The privilege elevation model of [ADR-0008](0008-privilege-elevation-model.md) builds on it, because the Privileged Helper authenticates administrators.

The following verified facts bear on the choice.

1. **Root password in the installer.** The installation script of the baseline release asks for a root password and repeats the question until one is given: "The root password must be set." In the unattended mode the answer is an encrypted password or the value of 13 asterisks, which the manual documents as the way "to disable password logins, only permitting alternative access methods" ([S-SRC-INSTALL-SUB], [S-MAN-AUTOINSTALL]).
2. **User account in the installer.** The installation script offers to set up one user. It gives that user the user ID 1000, a group of the same number, the login class `staff`, and the shell `/bin/ksh`, adds the user to the group `wheel`, forwards the mail of root to the user, and creates the home directory as a copy of the skeleton directory ([S-SRC-INSTALL-SUB]).
3. **Paths to root in the base system.** Only members of `wheel` can use `su(1)` to become root, and `su(1)` asks for the root password ([S-MAN-SU]). `doas(1)` authenticates the invoking user with that user's own password. The baseline release installs no `doas.conf(5)`, and its example file permits the group `wheel` ([S-MAN-DOAS], [S-SRC-ETC]).
4. **Single-user mode.** The console is marked as secure in the terminal configuration of the baseline release. `init(8)` therefore starts a root shell in single-user mode without asking for the root password ([S-MAN-INIT], [S-SRC-ETC]). A root password does not protect a system against a person at the console, and a disabled root password does not prevent recovery.
5. **Login classes.** On amd64, the class `default` limits the data size of a process to 1536 MB, the number of processes to 128, and the number of open files to 512, with hard limits of 1536 MB, 256, and 1024. The class `staff` raises the hard limit of the data size to unlimited and the process limits to 256 and 512. A file in `/etc/login.conf.d` defines a class without a change of `/etc/login.conf` ([S-SRC-LOGIN-CONF], [S-MAN-LOGIN-CONF]).
6. **Sign-in.** `xenodm(1)` authenticates through BSD Authentication and applies the login class of the account to the session ([S-XENOCARA-XENODM]).
7. **Groups.** Members of `_shutdown` can run `shutdown(8)` ([S-MAN-SHUTDOWN]). The group has no members in the group file of the baseline release ([S-SRC-ETC]). The group `operator` has read access to the raw disk devices ([S-SRC-MAKEDEV]).
8. **Observation in the session.** A password typed in an X11 session can be observed by other programs of that session ([S-X11-PROTOCOL], [S-X11-SECURITY-EXT]).
9. **Original drafts.** The original project drafts propose that the installation creates "one unprivileged user account configured with doas(1) administrative access and \_shutdown group membership". They do not state what happens to the root password.

## 2. Requirements involved

| Item | Relevance |
|---|---|
| FR-INS-010 | The Installer collects one account with one password and creates it as an administrator. |
| FR-ACC-001, FR-ACC-005 | An administrator creates accounts and changes their role. |
| FR-ACC-003 | The last administrator cannot be removed. |
| FR-ACC-006 | No automatic sign-in by default. |
| NFR-SEC-011 | Administrative operations require authentication of an administrator. No rule grants root privilege without authentication. |
| NFR-SEC-016 | Home directories have mode 0700. |
| FR-DSK-003 | The local session user shuts down and restarts the computer without administrator authentication. |
| NFR-CMP-006 | Standard OpenBSD administration with the tools of the base system remains possible. |
| FR-INS-020 | The standard installer path produces a kulea OS system. |
| DP-4, DP-5, DP-6 | One clear workflow for each task, safe defaults, least privilege. |
| [KOS-FND-03](../foundation/users.md), sections 2 and 3 | The product is designed for personal computers that one person installs and maintains. One person holds the administrator role, and additional accounts are possible. |

## 3. Alternatives considered

**A. The first account is an administrator, and root sign-in is disabled.** The Installer asks for one account and one password. The account becomes a member of `wheel`. The password field of root holds the value that matches no password. Administration uses the password of the administrator's own account, through the Privileged Helper and through `doas(1)`. This contains the proposal of the original drafts and adds the treatment of the root password.

**B. A separate root password, as in the standard installer.** The Installer asks for a root password and for a user account, as the installation script does. Administrative operations are authorized with the root password. The user account is or is not a member of `wheel`.

**C. A dedicated administrator account, distinct from the daily account.** The Installer creates two accounts with two passwords: a standard account for daily work and an administrator account that is used only for administration. Root sign-in is disabled.

## 4. Technical and security evaluation

### 4.1 Comparison

| Criterion | A. First account administers | B. Root password | C. Dedicated administrator account |
|---|---|---|---|
| Secrets set at installation, in addition to the disk passphrase | One | Two | Two |
| Secret typed to authorize an administrative operation | Password of the own account | Root password, shared by everyone who administers | Password of the administrator account |
| Attribution of administrative operations in the log | To the account of the person | To root, for every person | To the administrator account |
| Daily work and administration in one session on a computer with one user | Yes | Yes, when the root password is typed in the daily session | No. Administration takes place in the session of the administrator account. |
| Exposure of the administrative secret to software of the daily session | Exposed when typed in the session (fact 8) | Exposed when typed in the session | Not exposed, if the administrator password is never typed in the daily session |
| Notification of updates to a person who can install them (FR-UPD-002, FR-UPD-005) | In the daily session | In the daily session, with the root password | Only in the session of the administrator account, which is not the session in use |
| Root sign-in at the sign-in screen and at a text console | Not possible | Possible unless blocked separately | Not possible |
| Agreement with OpenBSD documentation that refers to the root password | The root password does not exist. `doas(1)` is used. | Full | As A |
| Recovery of a lost administrative password | Single-user mode (fact 4) | Single-user mode | Single-user mode |

### 4.2 Assessment

**Alternative A** asks for the fewest secrets and gives one answer to the question which password an administrative prompt expects: the user's own. Administrative operations are attributed to a person. It leaves daily work and administration in one account on a computer with one user, so software that is hostile and runs in that session can capture the password when it is typed and act as root (T-03 in [KOS-SEC-01](../security/threat-model.md)). The separation that the operation classes of ADR-0008 provide is therefore a barrier against software that has not captured the password and against persons at an unlocked session, and not against persistent hostile software in the session of an administrator.

**Alternative B** matches the standard installer and the documentation of OpenBSD. It adds a second secret that is needed only for administration and has to be remembered between uses that can lie far apart. The root password is shared by all persons who administer the computer, and operations are attributed to root. The exposure to session software is the same as under A, because the root password is typed in the daily session. A usable root password also permits direct root sign-in at a text console, and at the sign-in screen and through remote login unless each is blocked separately.

**Alternative C** is the only alternative that keeps the administrative secret out of the daily session, provided that the rule of ADR-0008 holds that an administrator authorizes only in their own session. Its cost falls on every administrative task. The display manager offers one session at a time ([KOS-ARC-04](../architecture/desktop.md), section 10), so installing updates means signing out of the daily session and signing in to the administrator account. Update notifications reach a person who can act on them only in that second session. On a computer with one user, no notification reaches the session in use, and installing updates requires leaving it. Updates that are installed late are themselves a security risk (T-45).

Under alternative A, a user who wants the separation of alternative C obtains it by creating a standard account for daily work and using the first account only for administration. The account model supports both arrangements, and the default is the one that asks least of users who do not need the separation.

In none of the alternatives does the account model protect against a person at the console of a system without disk encryption, or against a person who knows the disk passphrase (fact 4, T-33).

### Review against the design principles

| Principle | Assessment of the selected approach |
|---|---|
| DP-1 Build on the upstream system as released | The model uses the group `wheel`, `doas(1)`, BSD Authentication, and login classes as the base system provides them. It deviates from the default result of the standard installer in three recorded points: DEV-03, DEV-04, and DEV-08. |
| DP-3 Fewer parts | One account and one password at installation. One role distinction, expressed by one group membership. |
| DP-4 One clear workflow for each task | Every administrative prompt expects the password of the signed-in administrator. |
| DP-5 Safe defaults, explicit changes | New accounts are standard accounts. A role change is a class C operation. Root sign-in is not available. |
| DP-6 Least privilege | Partly met. The first account holds the administrator role during daily work. The user guide describes the arrangement with a separate daily account. |
| DP-7 Transparent configuration | Roles are group memberships that every OpenBSD tool shows. No kulea OS component keeps its own list of roles. |
| DP-8 Fail safe, stay recoverable | The last administrator cannot be removed or changed to a standard account. Single-user mode remains available for recovery. |
| DP-10 Evidence before claims | The login class limits and their application to display manager sessions are not established. VT-014 is required. |

## 5. Maintenance implications

| Alternative | Recurring work |
|---|---|
| A | Three entries of the deviation register (DEV-03, DEV-04, DEV-08), checked at every baseline adoption. The login class file is reviewed against the classes of each new baseline release. The user guide explains that OpenBSD documentation which refers to the root password applies with `doas(1)`. |
| B | No deviation for the root password. The Installer has one more step with two more fields. Direct root sign-in is blocked in the display manager configuration and, if wanted, at the text console. Support for forgotten root passwords. |
| C | As A, and an Installer step for the second account, documentation of session switching for every administrative task, and a design for update notification to a standard account whose user is also the administrator. |

## 6. Selected approach

**Recommendation:** The account created at installation is an administrator. Direct root login is disabled. Further accounts are standard accounts unless an administrator changes their role.

The approach is alternative A, with these rules. The roles and their use by the Privileged Helper are specified in [KOS-SEC-03](../security/privilege-trust.md), section 2.

1. **Roles.** There are two roles. An administrator is an account that is a member of the group `wheel`. A standard account is an account that is not. No other group or file expresses the role.
2. **First account.** The account created at installation is an administrator. It has the user ID 1000 and a group of its own, as the installation script assigns them.
3. **Root.** The password field of root holds the value of 13 asterisks (DEV-08). The graphical Installer supplies this value to the installation script, so that root never has a usable password. Root keeps its home directory, its shell, and the forwarding of its mail to the first account. The sign-in screen refuses root independently of this ([KOS-ARC-04](../architecture/desktop.md), section 4.2). No authorized key is installed for root.
4. **Elevation.** An administrator obtains root privilege with the password of their own account: through the Privileged Helper for the operations of its catalog, and through `doas(1)` in a terminal, for which `/etc/doas.conf` contains the single rule `permit persist :wheel` (DEV-04).
5. **Further accounts.** An account created through Settings is a standard account. Giving an account the administrator role is a class C operation with confirmation (OP-31, DA-04). The last administrator cannot be removed or changed to a standard account (FR-ACC-003).
6. **Login class.** Every account created by the Installer or by Settings has the login class `kulea`, defined in `/etc/login.conf.d/kulea` (DEV-03). The class takes its authentication styles and its password hashing from the class `default` and sets the resource limits that a desktop session with the default application set needs. The limits are established by VT-014. The class is the same for both roles, so that a change of role is one change of group membership and resource limits do not depend on the role. The installation script assigns the class `staff` to the account it creates (fact 2). The site script of the installation changes the class of that account to `kulea` ([KOS-ARC-05](../architecture/install-boot-storage.md), section 3.5).
7. **Home directory.** Every home directory has mode 0700 and is owned by its account (NFR-SEC-016). The site script of the installation sets the mode for the first account (KOS-ARC-05, section 3.5). The Privileged Helper sets it when it creates an account (OP-13).
8. **Groups.** In variant A of the session power design, every account is a member of `_shutdown` (KOS-ARC-04, section 5.1). No account is a member of `operator`.
9. **Automatic sign-in.** Automatic sign-in is off. Turning it on is a class C operation (OP-32, DA-05).
10. **Standard installer path.** The standard installer path runs the same site script (KOS-ARC-05, section 10). The user enters a root password at the installer, as the installation script requires (fact 1), and creates one user with the documented answers. The site script then applies rules 6 and 7 and disables the root password. When the installer created no user account, the site script leaves the root password as entered and writes a notice, and the installed system does not have the account model of this decision.
11. **Separate daily account.** The user guide describes how a user creates a standard account for daily work and keeps the first account for administration.

## 7. Consequences

1. The user sets one account password at installation. It is also the password that authorizes administration. How well the system withstands other persons who reach the sign-in screen, or a session of a standard account, depends on the strength of this one password.
2. On a computer with one user, daily work takes place in an administrator account. Hostile software in that session can capture the password when it is typed and obtain root privilege (T-03). This limitation is published.
3. Instructions written for OpenBSD that say to sign in as root or to use `su(1)` do not apply as written. The user guide states that `doas(1)` is used with the user's own password.
4. A lost administrator password is replaced in single-user mode, which requires the disk passphrase on an encrypted system. The procedure is part of the recovery documentation ([KOS-ARC-05](../architecture/install-boot-storage.md), section 7). A person who knows the disk passphrase can use the same procedure to obtain root privilege (T-33).
5. A standard account on a computer whose administrator is absent cannot install updates (FR-UPD-005).
6. The deviations DEV-03, DEV-04, and DEV-08 are checked at every adoption of a baseline release ([KOS-ARC-02](../architecture/openbsd-integration.md), section 6).
7. The site script changes what the installation script has set up: the login class and the home directory mode of the first account and, on the standard installer path, the root password.

## 8. Verification requirements

1. VT-014 MUST record the resource limits with which the default browser and the office suite operate under the reference workload, and MUST show that a class defined in `/etc/login.conf.d` is applied to a session started by `xenodm(1)`.
2. VT-012 MUST show that the Privileged Helper authenticates an administrator with the password of the own account, and that it reads the role from the group database at the time of the request.
3. The acceptance tests MUST show that after installation the first account exists, is a member of `wheel`, has the login class `kulea`, and has a home directory with mode 0700 (FR-INS-010, NFR-SEC-016).
4. The acceptance tests MUST show that no password authenticates as root at the sign-in screen, at a text console, and through `su(1)`, and that an administrator obtains root privilege with `doas(1)` after authentication while a standard account does not (DEV-04, DEV-08).
5. The acceptance tests MUST show that an account created through Settings is a standard account, and that the removal and the role change of the last administrator are refused, also when requested directly from the Privileged Helper (FR-ACC-003, FR-ACC-005).
6. Inspection MUST find `/etc/doas.conf` to contain exactly the specified rule, and `/etc/login.conf` to be identical to the file of the baseline release.
7. VT-003 MUST show that the documented procedure of the standard installer path results in the same account model, and that the root password entered at the installer authenticates nowhere after the site script has run.

## 9. Supporting references

- Sources: [S-SRC-INSTALL-SUB], [S-MAN-AUTOINSTALL], [S-MAN-SU], [S-MAN-DOAS], [S-SRC-ETC], [S-MAN-INIT], [S-SRC-LOGIN-CONF], [S-MAN-LOGIN-CONF], [S-XENOCARA-XENODM], [S-MAN-SHUTDOWN], [S-SRC-MAKEDEV], [S-X11-PROTOCOL], [S-X11-SECURITY-EXT].
- [KOS-SEC-03](../security/privilege-trust.md), section 2: principals, roles, and paths to root.
- [KOS-SEC-01](../security/threat-model.md): T-03, T-04, T-33, T-34, T-45.
- [KOS-ARC-02](../architecture/openbsd-integration.md), section 6: DEV-03, DEV-04, DEV-08.
- [KOS-ARC-04](../architecture/desktop.md), sections 4 and 5.1.
- [ADR-0008](0008-privilege-elevation-model.md), ADR-0011, ADR-0012.
- Validation tasks VT-003, VT-012, VT-014 ([KOS-PMG-04](../project/backlog.md)).

<!-- source-links -->
[S-MAN-AUTOINSTALL]: ../reference/sources.md#s-man-autoinstall
[S-MAN-DOAS]: ../reference/sources.md#s-man-doas
[S-MAN-INIT]: ../reference/sources.md#s-man-init
[S-MAN-LOGIN-CONF]: ../reference/sources.md#s-man-login-conf
[S-MAN-SHUTDOWN]: ../reference/sources.md#s-man-shutdown
[S-MAN-SU]: ../reference/sources.md#s-man-su
[S-SRC-ETC]: ../reference/sources.md#s-src-etc
[S-SRC-INSTALL-SUB]: ../reference/sources.md#s-src-install-sub
[S-SRC-LOGIN-CONF]: ../reference/sources.md#s-src-login-conf
[S-SRC-MAKEDEV]: ../reference/sources.md#s-src-makedev
[S-X11-PROTOCOL]: ../reference/sources.md#s-x11-protocol
[S-X11-SECURITY-EXT]: ../reference/sources.md#s-x11-security-ext
[S-XENOCARA-XENODM]: ../reference/sources.md#s-xenocara-xenodm
