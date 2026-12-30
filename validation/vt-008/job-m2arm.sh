#!/bin/sh
# VT-008, row M-2, on a copy of vt008-p: /etc/sysmerge.ignore (DEV-09) is
# removed, then the guest is armed with the completion script held back
# (job-u2.sh). Its next start runs the upgrade.
HOLD=1
rm /etc/sysmerge.ignore || exit 1
echo "removed /etc/sysmerge.ignore"
. "$1/job-u2.sh"
