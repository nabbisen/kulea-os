# VT-009: functions of the jobs of the rows (job-*.sh), read after
# job-lib.sh of VT-015 and job-lib.sh of VT-007 (lib7.sh), whose "inv" runs a
# command as rc.d(8) runs a daemon (H-005-01, design item 4). Not run by
# itself.

R=8.0
A=amd64
OFFICIAL=$SERVICE/pub/OpenBSD/$R/packages/$A/
# The test repositories (50-repo.py): one directory for each release and
# architecture (KOS-ARC-06, section 6.2); the one of most rows is "test"
TESTREPO=$SERVICE/vt-009/test/$R/$A/

mark() {
	ftp -Vo /dev/null "$SERVICE/vt-009-mark/$1" >/dev/null 2>&1 || true
}
