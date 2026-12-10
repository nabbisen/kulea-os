# Validation records

This directory holds the records of the validation tasks of kulea OS (`VT-NNN`, [KOS-PMG-04](../docs/src/project/backlog.md), section 3). A record states what was observed on the baseline release, how the observation is repeated, and what follows from it for the documentation.

The form of a record and its rules are defined in [RFC 001](../rfcs/accepted/001-validation-environment-and-baseline-facts.md), section 5.1.

Nothing in this directory is a component of kulea OS. The files beside a record are the procedure and the evidence of that record.

## Index

| Task | Subject | State | Result | Record |
|---|---|---|---|---|
| VT-027 | Base conformance test | Complete, 2026-12-10 | Confirmed, with findings. Every difference between an installed OpenBSD 8.0 and its eight file sets, with the archives that the installer unpacks from them, has a class and a rule from the release sources: 35 after the first start, 140 after all 35 base patches. The result is repeatable. Three deliberate changes fail the procedure, and so does a patched file at the content of the sets. Objects that no set holds are counted, not classified. | [record](./vt-027/record.md) |
| VT-032 | Build and test environment | In progress, 2026-12-10 | Partly confirmed. Step 1 of 3: OpenBSD 8.0 installs in a QEMU guest without manual input, and key events, display capture, and the start from a recorded disk state work. The High Definition Audio device of QEMU gives no audio device. Step 2, part 1: a test through AT-SPI operated a program of an Xfce session in five of five runs, with packages from the local copy and files transferred on a second disk. 1366 by 768 pixels is not reached on the display of QEMU; the virtual reference machine uses 1360 by 768. `pkg_add` refused a package file with one changed byte. Step 2, part 2: a removal of power by ending QEMU needs a raw disk image; with it, as with `system_reset`, the start repaired the filesystems and the synced part of a file remained, while an overlay image of the format qcow2 lost writes. A tone played through USB audio, now the audio device of the guest. With a disk of 16 GB the installation completes, but `/usr` is too small for the relinking of the kernel, which fails. `virtio-vga` gives 1366 by 768 in the guest, with a distorted picture on the display of QEMU. | [record](./vt-032/record.md) |
| VT-039 | Re-verification of source-derived facts | Complete, 2026-12-09 | Partly confirmed. Of the 254 entries of the source register that were read from development trees, 233 hold for OpenBSD 8.0. 19 have a claim that does not hold, and 2 rest on a program that an erratum added. | [record](./vt-039/record.md) |
