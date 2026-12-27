# VT-009: functions of the jobs on vt009-b (job-b*.sh), read after
# job-lib.sh of this directory. Not run by itself.

PROJ=/home/kulea-ports                 # the project ports directory
FULL=/usr/ports:/usr/ports/mystuff:$PROJ   # PORTSDIR_PATH of the builds
REGISTRY=/usr/ports/infrastructure/db/user.list

# The test ports of the job, unpacked into the project ports directory.
ports_unpack() {
	mkdir -p $PROJ
	tar -xf "$DIR/ports.tar" -C $PROJ || end_run 1
	chown -R root:wheel $PROJ
}

# PORTSDIR_PATH in /etc/mk.conf, beside the lines of VT-032
set_path() {
	unset_path
	echo "PORTSDIR_PATH=$1" >>/etc/mk.conf
}
unset_path() {
	sed '/^PORTSDIR_PATH=/d' /etc/mk.conf >/tmp/mk.conf.new
	cat /tmp/mk.conf.new >/etc/mk.conf
}

# The line of an account of the project in the account registry (ADR-0021,
# section 6, rule 7), with the identifier $1; and its removal
registry_line() {
	printf '%s _kuleatest\t\t_kuleatest\t\tkulea/kulea-test-daemon\n' "$1" >>$REGISTRY
}
registry_remove() {
	sed '/_kuleatest/d' $REGISTRY >/tmp/user.list.new
	cat /tmp/user.list.new >$REGISTRY
}

# clean_port DIR: the work directory, the packages, and the distribution files
# of a port are removed, so that the next build does every step again
clean_port() {
	su tester -c "cd $1 && make clean=all" >>"$O/clean.txt" 2>&1
}
