/*
 * VT-013 (H-003-03, answer 1.2 to question Q2): the one table of the task.
 *
 * A table of the rig, not of the product. It gives the guest one device that
 * can wake the machine from sleep, so that acpi0 of OpenBSD registers as a
 * wake-up device (sys/dev/acpi/acpi.c, acpi_foundprw) and the kernel does not
 * refuse a suspend (sys/kern/subr_suspend.c). The device has the identifier
 * of a sleep button (PNP0C0E), so that acpibtn(4) attaches to it.
 *
 * Its _PRW names the general-purpose event 0x10 and the deepest sleep state
 * S3. The tables of the guest (acpidump, run acpi-read) use the events 0x01
 * (empty method) and 0x02 (hot plug of processors) only; the block of the
 * machine has 64 events. Event 0x10 has no method and nothing else uses it.
 *
 * No method and no other object: the device does nothing.
 *
 * Compiled in the guest by iasl(8) of the package acpica (run acpi-build).
 */
DefinitionBlock ("", "SSDT", 2, "KULEA ", "WAKE    ", 0x00000001)
{
    Scope (\_SB)
    {
        Device (SLPB)
        {
            Name (_HID, EisaId ("PNP0C0E"))
            Name (_PRW, Package (0x02)
            {
                0x10,
                0x03
            })
        }
    }
}
