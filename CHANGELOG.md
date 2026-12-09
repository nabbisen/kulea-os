# Changelog

This file records the changes of the kulea OS project: releases, once they exist, and changes of the documentation baseline in `docs/src`.

No kulea OS software has been released.

## Documentation baseline

### 1.0.2 (2026-12-10)

Changes after validation task VT-027, which established the base conformance test on OpenBSD 8.0 (`validation/vt-027/record.md`, section 9). They are made under RFC 001, section 14, with the approval of the project owner. The text of no requirement and no decision is changed. The table that NFR-CMP-001 refers to for its exception has two more rows.

- KOS-ARC-02 (1.0.2), section 3.2: the table of the mechanisms of the baseline release that change installed files is completed. The start script relinks 12 programs besides the libraries. Two mechanisms are added: the start script, and programs that write at run time. The rows of kernel relinking, installer output, and base patches state what VT-027 observed. The section states three properties of the test, among them that it does not yet judge objects that no file set contains.
- KOS-PMG-04 (1.0.1): validation task VT-044 is added, the classification of the installed objects that no file set contains. It joins the first group of Phase 1.
- ADR-0001: the header records the result of VT-027.

### 1.0.1 (2026-12-09)

Corrections of facts after validation task VT-039, which checked the facts taken from OpenBSD development trees against the OpenBSD 8.0 release (`validation/vt-039/record.md`, section 9). They are made under RFC 001, section 14. No requirement and no decision is changed.

- KOS-REF-02 (1.0.1): each of the 254 entries that were read from development trees states the result of the check against OpenBSD 8.0. The claims of 20 entries are corrected or completed. Section 3 states that the verification was made.
- KOS-REQ-03 (1.0.1), ADR-0031: the amd64 and i386 kernels of OpenBSD 8.0 contain read-only NTFS code. Whether the default configuration then mounts NTFS storage is left to VT-021.
- KOS-ARC-07 (1.0.1): `ifconfig(8)` of OpenBSD 8.0 accepts three key management values.
- KOS-ARC-04 (1.0.1), ADR-0024: the Orca port of OpenBSD 8.0 builds no component with the Rust toolchain.
- KOS-ARC-05 (1.0.1), KOS-ARC-02 (1.0.1), ADR-0012: the installation script of the release is revision 1.1292, with the same question texts.
- ADR-0006, ADR-0007, ADR-0021: versions and counts of the ports tree of the release (Go 1.27.1, GTK 4.22.5, 125 ports that use the cargo module, 370 registry entries, base identifiers 0 to 121).
- ADR-0008: the patches of the polkit port and the file modes of the authentication programs.
- ADR-0010, ADR-0011: one packaged greeter is described as listing X11 and Wayland sessions; no port documents the configuration.
- ADR-0016, KOS-SEC-03 (1.0.1): the sound servers in the ports tree of OpenBSD 8.0, and the result of VT-039 for the video device nodes: only root can open them.

### 1.0.0 (2026-12-08)

- The project owner approved the documentation baseline: 37 documents and 32 Architecture Decision Records.
- The project owner accepted the eight decisions of gate G0: ADR-0001, ADR-0002, ADR-0003, ADR-0004, ADR-0009 (on condition of validation task VT-015), ADR-0022, ADR-0023, and ADR-0027. The other 24 decisions have the status Proposed. KOS-PMG-02, section 5.5, lists the decisions with their conditions.
- KOS-PMG-02, section 2: the header of an Accepted ADR records the result of a condition or of a validation task that the ADR names.
- The RFC process is established: `rfcs/done/000-rfc-lifecycle-policy.md`, with the conventions of the project in `rfcs/README.md`.

### 0.1.0 (2026-12-08)

- Proposed documentation baseline.
