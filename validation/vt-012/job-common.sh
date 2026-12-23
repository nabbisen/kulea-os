# VT-012: functions of the row jobs that use the helper. Read after job-lib.sh
# and job-accounts.sh.

PY=$(command -v python3 || command -v python3.14)

# sign_in_of NAME [SUFFIX]: the host signs NAME in at the sign-in window; then
# wait, at most 120 s, for the session record of the startup program, and 15 s
# more. A second sign-in of one job needs a SUFFIX: the host answers each name of
# a signal once.
sign_in_of() {
	ask "login-$1$2" 600
	_n=0
	while [ ! -f /var/run/kulea/session ] && [ $_n -lt 120 ]; do sleep 1; _n=$((_n + 1)); done
	echo "session record after $_n s: $(cat /var/run/kulea/session 2>&1)"
	ls -ld /var/run/kulea /var/run/kulea/*
	sleep 15
}

# client_as NAME: the test client as NAME, its commands from standard input.
# "su -l" starts a process of that account outside the graphical session.
client_as() {
	su -l "$1" -c /usr/local/bin/vt012-client
}

helper_pid() {
	pgrep -f '^/usr/local/sbin/vt012-helperd$'
}

# every line of the system log that the helper wrote. syslogd(8) writes equal
# lines that follow each other once, and then "last message repeated N times";
# a hangup makes it write that line at once. The line is kept.
helper_log() {
	pkill -HUP -x syslogd
	sleep 2
	cat /var/log/secure /var/log/messages /var/log/authlog /var/log/daemon 2>/dev/null |
	    awk '/kulea-helperd/ { print; ours = 1; next } /last message repeated/ && ours { print; next } { ours = 0 }'
}

# use_trial: the flavor "trial" of the package in the place of the package, in
# the snapshot of the run
use_trial() {
	rcctl stop kulea_helperd
	pkg_delete vt012-helperd >/dev/null || return 1
	pkg_add -D unsigned "$DIR/vt012-helperd-0.1.0-trial.tgz" || return 1
	rcctl enable kulea_helperd
	rcctl start kulea_helperd
	pkg_info -q | grep vt012
}
