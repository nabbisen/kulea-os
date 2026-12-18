# Source Register

| Field | Value |
|---|---|
| Document ID | KOS-REF-02 |
| Version | 1.0.2 |
| Status | Approved by the project owner on 2026-12-08 |
| Date | 2026-12-12 |

## 1. Purpose

This register lists every source that the kulea OS documentation set cites ([KOS-REF-03](conventions.md), section 7). A reference of the form `[S-NAME]` in a document resolves to one entry of this register. Each entry records the source, its location, its version or date, the date on which it was accessed, the claims it supports, and the documents that cite it.

## 2. Rules

1. Entries name primary sources: the documentation, release notes, manual pages, source code, and package metadata of the project concerned, and the published text of a standard or license.
2. An entry is added together with the first claim that cites it. An entry that no document cites is removed.
3. An entry that is tied to a release of OpenBSD is verified again for every baseline release ([KOS-ARC-02](../architecture/openbsd-integration.md), section 8), and its version field is updated.
4. The column "Claims supported" summarizes what the documentation takes from the source. It does not extend the source: a statement that goes beyond what the source says is not covered by the reference.
5. No entry refers to a source that was not read. Where a source was unavailable, the claim was not made, and the missing evidence is recorded as a validation task ([KOS-PMG-04](../project/backlog.md)).

## 3. Evidence base and its limits

| Evidence | State used |
|---|---|
| OpenBSD website | The source repository of the website (`www`) at commit `e5820f5b` of 2026-12-04, read from the public Git conversion of the OpenBSD repositories. Locations are given as the addresses of the published pages. |
| OpenBSD source tree | The `src` repository at commit `9720849d` of 2026-12-05, read from the public Git conversion. This is the development branch that follows the OpenBSD 8.0 release of 2026-10-20, not the 8.0 release branch. |
| OpenBSD ports tree | The `ports` repository at commit `0d297332` of 2026-12-05, development branch. |
| Package indexes and mirror listings | `cdn.openbsd.org` and `firmware.openbsd.org`, on the date in the column "Accessed" of each entry (2026-12-05 or 2026-12-08). |
| Xenocara | Files of `xenodm` and of the X server, read on 2026-12-08 from the public Git conversion of the Xenocara repository, branch `master`. This is a development state later than the OpenBSD 8.0 release. |
| Manual pages | The manual page sources in the `src` repository at the commit above, unless the location names `man.openbsd.org`. |
| Other projects and standards | The published documents and repositories named in each entry, on the date in the column "Accessed". |

The following limits apply to every claim that cites this register.

1. Facts taken from the development branch of the source tree and the ports tree were verified against the release sources of OpenBSD 8.0 and its errata patches by validation task VT-039 on 2026-12-09. The column "Version or date" of each such entry states the result, and a claim that did not hold was corrected. The limits of that verification are stated in its record, section 8. Package versions and package availability for OpenBSD 8.0 are taken from the release package indexes, not from the development ports tree.
2. Facts about `xenodm(1)` are taken from its manual page for OpenBSD 8.0 and from the Xenocara files named in the entries. The Xenocara files were read in their development state, in which the console scripts of `xenodm` had been changed after the release. VT-039 verified the facts taken from them against the release.
3. No claim in the documentation set rests on software that the project built, installed, or ran on OpenBSD. Behavior that has to be observed is the subject of validation tasks.
4. Signatures of downloaded files were not verified, because the research host has no `signify(1)`. The entries that name signed files state what the files contain, not that their signatures are valid.
5. Version numbers of other projects are those found on the access date. They are not statements about a later date.
