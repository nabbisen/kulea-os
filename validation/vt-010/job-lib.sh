# VT-010: functions of the jobs of this task (job-*.sh), read after job-lib.sh
# of VT-015 and job-lib.sh of VT-007 (lib7.sh), whose "inv" runs a command as
# rc.d(8) runs a daemon (H-005-01, design item 4). Not run by itself.

R=8.0
A=amd64
OFFICIAL=$SERVICE/pub/OpenBSD/$R/packages/$A/

mark() {
	ftp -Vo /dev/null "$SERVICE/vt-010-mark/$1" >/dev/null 2>&1 || true
}
