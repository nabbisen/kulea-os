#!/bin/sh
# VT-008, rows M-4 and M-5, on a copy of vt008-p: two changes that an
# administrator makes, each to another file; then the guest is armed with the
# completion script held back (job-u2.sh). Its next start runs the upgrade.
#   M-4  /etc/ssh/sshd_config: a file of the etc set that 8.0 changes too (the
#        first start of the unchanged system replaced it, row U-6)
#   M-5  /etc/pf.conf: a rule of the administrator, with DEV-09 in place
HOLD=1
echo "MaxAuthTries 4" >>/etc/ssh/sshd_config
echo "block out proto tcp to port 25" >>/etc/pf.conf
sshd -t && pfctl -nf /etc/pf.conf || exit 1
echo "added one line to /etc/ssh/sshd_config and one rule to /etc/pf.conf"
. "$1/job-u2.sh"
