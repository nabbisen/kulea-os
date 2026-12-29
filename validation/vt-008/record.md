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

### 2.1 Inputs of OpenBSD 7.9 (rows K-1, K-2)

The list and its size were written before the retrieval: [`inputs-list.txt`](./evidence/inputs-list.txt), 334 files, 2,450,223,026 bytes. Twelve packages were added after it, 74,322,920 bytes, listed in [`inputs-list-added.txt`](./evidence/inputs-list-added.txt). [`inputs.txt`](./evidence/inputs.txt) names every file with its size, its SHA-256, and the result.

**The packages of 7.9 ask for more than the packages of 8.0.** `mpv` of 7.9 needs `yt-dlp`, which needs further packages down to `deno`; the system of VT-015 on 8.0 holds none of them. The twelve added packages are this chain. What becomes of them in the upgrade is the subject of row U-8.
