#!/bin/sh
# VT-032, step 2, WP-10: what the kernel reports for devices without a
# driver. Runs as root in the guest; 89-devices.py delivers and starts it
# (design rule 1). It changes nothing.
#
# All output goes to the serial port, between "=== guest-devices begin" and
# "=== guest-devices end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-devices begin"
echo "--- devices that no driver configured (message buffer of the start)"
grep -E 'not configured' /var/run/dmesg.boot
echo "--- network adapters and firmware (message buffer of the start)"
grep -E '^(fxp|em|re|rl|vio|vmx|dc|pcn|ne|ugen|uftdi|ucom|cdce|urndis|uhidev|ums)[0-9]|firmware' /var/run/dmesg.boot
echo "--- pcidump"
pcidump 2>&1
echo "--- usbdevs -v"
usbdevs -v 2>&1
echo "--- ifconfig, interfaces"
ifconfig -a 2>&1 | grep -E '^[a-z]'
echo "--- /etc/firmware"
ls /etc/firmware 2>&1
echo "=== guest-devices end 0"
