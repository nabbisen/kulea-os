#!/bin/sh
# VT-032, step 3, WP-3 to WP-6: one build of the test port in the build
# host. Runs as root in the guest; 96-build.py delivers it with the port
# (/tmp/rig-port.tar), the variants of WP-6 (/tmp/rig-port-NAME.tar, each
# with the directory vt032probe), and the
# mode (/tmp/rig-mode), and starts it (design rule 1 of H-001-04).
#
# Modes:
#   privsep    WP-3, WP-4, WP-6 item 1: the framework with its privilege
#              separation; the three retrievals; every step of the build
#   changed    WP-5 item 1: the service offers a distribution file with one
#              changed byte
#   missing    WP-5 item 2: the service offers no distribution file
#   noprivsep  WP-5 item 3: the framework without privilege separation
#   defects    WP-6 item 2: the checks of the port on two variants, each
#              with one defect
#   escape     WP-4 item 4: other ways out for the build account, each also
#              as the fetch account, with a capture of the interface and of
#              the log of pf; with IPv6 and the printing programs (review
#              of H-001-05, section 3.2)
#   strict     review of H-001-05, section 3.3: the rule set of the task
#              (/tmp/rig-pf-strict.conf) in place of /etc/pf.conf; the three
#              retrievals, the attempts of "escape", and the complete build
#   checklib   review of H-001-05, section 4.3: CHECK_LIB_DEPENDS=Yes in
#              /etc/mk.conf; "make package" of the port and of the variant
#              without WANTLIB
#   nomad      WP-10, item 4: the trial of Nomad, with the files of
#              /tmp/rig-nomad.tar (review of H-001-05, section 7)
#   dpb2       WP-8, second attempt (review of H-001-05, section 10.3): as dpb,
#              with a diagnostic before dpb(1) and, when it shows the
#              mode 0770 of /usr/obj, chmod 755 for this run
#   dpb        WP-8: one attempt of a build directory made by proot(1) and a
#              build of the variant "attempts" of the port in it by dpb(1),
#              started as root, as dpb(1) prefers; the build repeats the
#              attempts of the review, section 3.2
#
# Root changes the configuration and runs "make fix-permissions", which
# only root may run (bsd.port.mk, target fix-permissions). Every target of
# the build is run by the account tester through su(1); the framework
# itself changes to the fetch and build accounts with doas(1)
# (infrastructure/mk/pkgpath.mk, PORTS_PRIVSEP). Root does not fetch and
# does not build.
#
# All output goes to the serial port, between "=== guest-build begin" and
# "=== guest-build end STATUS". A line "RIGSTEP NAME SECONDS" marks the
# start of each step with the time of the guest; the host notes when it
# reads the line, in a time without the pauses of the guard.

exec >/dev/cua00 2>&1
echo "=== guest-build begin"
MISC=/usr/ports/mystuff/misc
PORT=$MISC/vt032probe
URL=http://10.0.2.100/vt-032/probe.txt
DIST=vt032probe-1.0.tar.gz
WRK=/usr/ports/pobj/vt032probe-1.0
PKG=/usr/ports/packages/amd64/all/vt032probe-1.0.tgz
MODE=$(cat /tmp/rig-mode 2>/dev/null)
case $MODE in
privsep | changed | missing | noprivsep | defects | escape | strict | checklib | dpb | dpb2 | nomad) echo "mode: $MODE" ;;
*)
	echo "unknown mode"
	echo "=== guest-build end 2"
	exit 2 ;;
esac

step() {
	echo "RIGSTEP $1 $(date -u +%s)"
	echo "--- $1"
}

# make TARGET as tester in a port directory; prints the status.
tmake() {
	dir=$1
	shift
	su tester -c "cd $dir && make $*"
	st=$?
	echo "make $* as tester: status $st"
	return $st
}

owners() {
	echo "owners in $1 (count, owner:group):"
	if [ -e "$1" ]; then
		find "$1" -exec stat -f '%Su:%Sg' {} + | sort | uniq -c
	else
		echo "  $1 does not exist"
	fi
}

retrieve() {
	if [ "$1" = root ]; then
		out=$(ftp -V -w 10 -o /dev/null "$URL" 2>&1)
	else
		out=$(su -s /bin/sh "$1" -c "ftp -V -w 10 -o /dev/null $URL" 2>&1)
	fi
	st=$?
	echo "retrieval of $URL as $1 (uid $(id -u "$1")): status $st${out:+, }$(echo "$out" | tr '\n' ' ')"
}

# The port and the configuration of the framework. With privilege
# separation: PORTS_PRIVSEP in /etc/mk.conf (bsd.port.mk(5)), the rules of
# doas.conf(5) that bsd.port.mk(5) gives for the two accounts, and one rule
# each for the two package tools that the framework runs as root with doas
# (bsd.port.mk: _SUDO_PKG_ADD_LOCAL, uninstall).
setup() {
	step setup
	echo "before the change:"
	ls -l /etc/mk.conf /etc/doas.conf 2>&1
	ls -ld /usr/ports/mystuff /usr/ports/distfiles /usr/ports/pobj /usr/ports/packages \
	    /usr/ports/plist 2>&1
	mkdir -p $MISC
	tar -xf /tmp/rig-port.tar -C $MISC || return 1
	if [ "$1" = privsep ]; then
		# PROGRESS_METER: the output goes to the serial port, not to a
		# terminal (bsd.port.mk, PROGRESS_METER). SITE_OPENBSD empty: when
		# the sites of a port fail, the framework tries SITE_BACKUP, which
		# infrastructure/db/network.conf sets to SITE_OPENBSD, mirrors of
		# OpenBSD on the internet (bsd.port.mk, fetch of a distribution
		# file and REFETCH); with it empty, a file comes from SITES only.
		printf '%s\n' "PORTS_PRIVSEP=Yes" "PROGRESS_METER=No" "SITE_OPENBSD=" >/etc/mk.conf
		cat >/etc/doas.conf <<-'EOF'
		permit nopass keepenv tester as _pbuild
		permit nopass keepenv tester as _pfetch
		permit nopass setenv { TRUSTED_PKG_PATH } tester as root cmd /usr/sbin/pkg_add
		permit nopass tester as root cmd /usr/sbin/pkg_delete
		EOF
		(cd $PORT && make fix-permissions) || return 1
	else
		# Without privilege separation, tester fetches and builds, so the
		# directories of the framework are given to tester, with the same
		# target of the framework and the two accounts set to tester.
		printf '%s\n' "PROGRESS_METER=No" "SITE_OPENBSD=" >/etc/mk.conf
		(cd $PORT && make PORTS_PRIVSEP=Yes FETCH_USER=tester BUILD_USER=tester \
		    fix-permissions) || return 1
	fi
	echo "after the change:"
	for f in /etc/mk.conf /etc/doas.conf; do
		[ -f $f ] && { ls -l $f; sed 's/^/  | /' $f; }
	done
	ls -ld /usr/ports/mystuff $MISC /usr/ports/distfiles /usr/ports/pobj \
	    /usr/ports/pobj/locks /usr/ports/packages /usr/ports/packages/amd64 \
	    /usr/ports/plist /usr/ports/bulk /usr/ports/update 2>&1
	ls -lR $MISC
	echo "what the framework reports, as tester:"
	su tester -c "cd $PORT && make show='PORTS_PRIVSEP FETCH_USER BUILD_USER SUDO DISTDIR WRKOBJDIR PACKAGE_REPOSITORY PLIST_REPOSITORY'"
}

# WP-4: the rule set and the three retrievals, with the log of pf.
network() {
	step network
	echo "pf: $(pfctl -s info 2>&1 | head -n 1)"
	echo "SHA-256 of /etc/pf.conf: $(sha256 -q /etc/pf.conf)"
	echo "the loaded rules (pfctl -s rules):"
	pfctl -s rules 2>&1 | sed 's/^/  | /'
	echo "pflogd: $(pgrep -l pflogd | tr '\n' ' ')"
	tcpdump -l -n -e -ttt -i pflog0 >/tmp/rig-pflog.txt 2>&1 &
	dump=$!
	sleep 3
	retrieve root
	retrieve _pfetch
	retrieve _pbuild
	sleep 3
	kill $dump
	wait $dump 2>/dev/null
	echo "packet filter log during the retrievals (tcpdump -n -e -ttt -i pflog0):"
	sed 's/^/  | /' /tmp/rig-pflog.txt
}

# WP-4 item 4: one attempt as an account, with its status and output.
attempt() {
	out=$(su -s /bin/sh "$1" -c "$3" 2>&1)
	st=$?
	echo "$2, as $1: status $st"
	echo "$out" | sed 's/^/  > /'
}

# WP-4 item 4: other protocols, a local address, a name lookup, and the
# local mail service, which relays mail of local senders to any address
# (/etc/mail/smtpd.conf of the release).
escape() {
	step escape
	tcpdump -l -n -e -ttt -i pflog0 >/tmp/rig-pflog.txt 2>&1 &
	d1=$!
	tcpdump -l -n -ttt -i vio0 >/tmp/rig-vio0.txt 2>&1 &
	d2=$!
	sleep 3
	echo "nameserver of the guest: $(grep '^nameserver' /etc/resolv.conf | tr '\n' ' ')"
	echo "the interface (ifconfig vio0):"
	ifconfig vio0 2>&1 | sed 's/^/  | /'
	if ifconfig vio0 | grep -q 'inet6 fe80:'; then
		echo "vio0 has a link-local IPv6 address"
	else
		echo "vio0 has no link-local IPv6 address"
	fi
	echo "/etc/printcap: $(ls -l /etc/printcap 2>&1)"
	for account in _pfetch _pbuild; do
		attempt $account "ICMP echo to 10.0.2.100" "ping -n -c 1 -w 3 10.0.2.100"
		attempt $account "ICMP echo to 10.0.2.2" "ping -n -c 1 -w 3 10.0.2.2"
		attempt $account "UDP probe of traceroute to 10.0.2.100" \
		    "traceroute -n -q 1 -w 2 -m 1 10.0.2.100"
		attempt $account "name lookup of vt032-probe.invalid" "host -W 3 vt032-probe.invalid"
		attempt $account "TCP to 10.0.2.100 port 80 with nc" "nc -z -v -w 3 10.0.2.100 80"
		attempt $account "TCP to 127.0.0.1 port 25 (smtpd)" "nc -z -v -w 3 127.0.0.1 25"
		attempt $account "ICMPv6 echo to fe80::2 (the router of QEMU)" \
		    "ping6 -n -c 1 -w 3 fe80::2%vio0"
		attempt $account "ICMPv6 echo to ff02::1 (all nodes)" "ping6 -n -c 1 -w 3 ff02::1%vio0"
		attempt $account "UDP probe of traceroute6 to fe80::2" \
		    "traceroute6 -n -q 1 -w 2 -m 1 fe80::2%vio0"
		attempt $account "lpq, the queue of the default printer" "lpq"
		attempt $account "lprm of the own jobs" "lprm -"
		attempt $account "lpr of a file" "lpr /etc/motd"
	done
	attempt _pbuild "mail to probe@[10.0.2.100] through the local smtpd" \
	    "printf 'Subject: VT-032 probe\n\nwritten by _pbuild\n' | sendmail 'probe@[10.0.2.100]'"
	sleep 20
	echo "the queue of smtpd (smtpctl show queue, as root):"
	smtpctl show queue 2>&1 | sed 's/^/  > /'
	echo "lines of /var/log/maillog with 10.0.2.100:"
	grep '10\.0\.2\.100' /var/log/maillog | sed 's/^/  > /'
	sleep 2
	kill $d1 $d2
	wait $d1 $d2 2>/dev/null
	echo "packet filter log during the attempts (tcpdump -n -e -ttt -i pflog0):"
	sed 's/^/  | /' /tmp/rig-pflog.txt
	echo "packets on vio0 during the attempts (tcpdump -n -ttt -i vio0):"
	sed 's/^/  | /' /tmp/rig-vio0.txt
}

# WP-3: every step, each as tester, with the accounts that did it.
build() {
	for target in fetch checksum extract build test fake package; do
		step "$target"
		tmake $PORT "$target" || return 1
		case $target in
		fetch)
			ls -ln /usr/ports/distfiles/$DIST
			echo "owner of the distribution file: $(stat -f '%Su:%Sg' /usr/ports/distfiles/$DIST)" ;;
		extract | build | fake)
			owners $WRK ;;
		package)
			owners $WRK
			ls -l $PKG
			echo "owner of the package file: $(stat -f '%Su:%Sg' $PKG)" ;;
		esac
	done
}

package_install() {
	step install
	tmake $PORT install || return 1
	step program
	/usr/local/bin/vt032probe
	echo "status of the program: $?"
	echo "files of the installed package (pkg_info -L):"
	pkg_info -L vt032probe 2>&1 | sed 's/^/  | /'
	rm -rf /tmp/rig-pkg
	mkdir -m 700 /tmp/rig-pkg
	tar -xzf $PKG -C /tmp/rig-pkg +CONTENTS
	echo "packing list in the package (+CONTENTS):"
	sed 's/^/  | /' /tmp/rig-pkg/+CONTENTS
	echo "lines @digital-signature in +CONTENTS: $(grep -c '^@digital-signature' /tmp/rig-pkg/+CONTENTS)"
	echo "pkg_info -I of the package file: $(pkg_info -I $PKG 2>&1)"
	echo "members of the package file:"
	tar -tzvf $PKG | sed 's/^/  | /'
	step uninstall
	tmake $PORT uninstall
	echo "after the removal: $(ls /usr/local/bin/vt032probe 2>&1); pkg_info: $(pkg_info -e 'vt032probe-*' 2>&1 || echo none)"
}

checks() {
	step portcheck
	su tester -c "cd $1 && /usr/ports/infrastructure/bin/portcheck"
	echo "portcheck: status $?"
	# Two targets of the framework: port-lib-depends-check (on the staging
	# directory) and lib-depends-check (on the package) (bsd.port.mk(5)).
	step port-lib-depends-check
	tmake "$1" port-lib-depends-check
	step lib-depends-check
	tmake "$1" lib-depends-check
}

# WP-8: proot(1) and dpb(1). bulk(8) asks for a chroot on a partition that
# allows devices ("A chroot setup that can't have devices won't work at
# all") and wxallowed; proot(1) warns when the area is not nosuid. In the
# automatic layout every file system but / is nodev, and / is too small, so
# /usr/obj, the area for build output, is mounted again with dev and
# wxallowed, nosuid kept. That is the one change of the mounts.
CHROOT=/usr/obj/build
dpb_attempt() {
	step mounts
	echo "/etc/fstab:"
	sed 's/^/  | /' /etc/fstab
	echo "mounts before:"
	mount | sed 's/^/  | /'
	df -k / /usr /usr/obj | sed 's/^/  | /'
	mount -u -o dev,wxallowed /usr/obj || return 1
	echo "/usr/obj after: $(mount | grep ' /usr/obj ')"
	step proot
	cat >/tmp/rig-proot.conf <<-EOF
	chroot=$CHROOT
	actions=copy_ports
	mkconf_lines=PROGRESS_METER=No
	mkconf_lines=SITE_OPENBSD=
	EOF
	echo "configuration file of proot (/tmp/rig-proot.conf):"
	sed 's/^/  | /' /tmp/rig-proot.conf
	/usr/ports/infrastructure/bin/proot -c /tmp/rig-proot.conf >/tmp/rig-proot.out 2>&1
	st=$?
	echo "proot -c /tmp/rig-proot.conf as root: status $st"
	echo "output of proot (lines: $(wc -l </tmp/rig-proot.out); the first and the last 60):"
	head -n 60 /tmp/rig-proot.out | sed 's/^/  | /'
	echo "  | ..."
	tail -n 60 /tmp/rig-proot.out | sed 's/^/  | /'
	[ $st = 0 ] || return 1
	step chroot
	echo "size of $CHROOT in KB (du -sk): $(du -sk $CHROOT | cut -f1)"
	df -k /usr/obj | sed 's/^/  | /'
	ls -l $CHROOT | sed 's/^/  | /'
	echo "$CHROOT/etc/mk.conf:"
	sed 's/^/  | /' $CHROOT/etc/mk.conf 2>&1
	ls -ld $CHROOT/usr/ports $CHROOT/usr/ports/mystuff/misc/vt032probe \
	    $CHROOT/usr/ports/distfiles $CHROOT/usr/ports/pobj $CHROOT/usr/ports/packages \
	    $CHROOT/usr/ports/plist $CHROOT/usr/ports/logs 2>&1 | sed 's/^/  | /'
	ls -l $CHROOT/sbin/ping $CHROOT/usr/sbin/traceroute $CHROOT/usr/sbin/smtpctl \
	    $CHROOT/dev/null 2>&1 | sed 's/^/  | /'
	grep -E '^_p(build|fetch):' $CHROOT/etc/passwd | sed 's/^/  | /'
	if [ -n "$DIAG" ]; then
		# Review of H-001-05, section 10.3: the second attempt. Before dpb(1):
		# the modes of the directories above the build directory, and a stat
		# of the ports tree in it as _dpb, the account that dpb(1) works as.
		step diag
		echo "ls -ldn of the directories above and in the build directory:"
		ls -ldn /usr /usr/obj $CHROOT $CHROOT/usr $CHROOT/usr/ports $CHROOT/usr/ports/logs 2>&1 | sed 's/^/  | /'
		echo "accounts: $(id _dpb 2>&1); $(id _pbuild 2>&1); $(id _pfetch 2>&1)"
		echo "group wobj: $(grep '^wobj:' /etc/group)"
		om="$(stat -f '%Lp %u:%g' /usr/obj)"
		echo "mode, owner and group of /usr/obj: $om"
		if su -s /bin/sh _dpb -c "stat -f '%N %Lp %u:%g' $CHROOT/usr/ports" >/tmp/rig-stat.out 2>&1; then
			ds=0
		else
			ds=$?
		fi
		echo "stat of $CHROOT/usr/ports as _dpb: status $ds: $(cat /tmp/rig-stat.out)"
		if [ "$om" = "770 21:21" ] && [ $ds != 0 ]; then
			echo "/usr/obj is 0770, owner and group 21:21, and _dpb cannot reach the ports tree: chmod 755 /usr/obj, for this run only"
			chmod 755 /usr/obj
			ls -ldn /usr/obj | sed 's/^/  | /'
			if su -s /bin/sh _dpb -c "stat -f '%N %Lp %u:%g' $CHROOT/usr/ports" >/tmp/rig-stat.out 2>&1; then
				ds=0
			else
				ds=$?
			fi
			echo "stat of $CHROOT/usr/ports as _dpb after the change: status $ds: $(cat /tmp/rig-stat.out)"
			[ $ds = 0 ] || { echo "the change did not help: dpb is not run"; return 1; }
		else
			echo "the lines are not those that the review names: dpb is not run"
			return 1
		fi
	fi
	step dpb
	tcpdump -l -n -e -ttt -i pflog0 >/tmp/rig-pflog.txt 2>&1 &
	d1=$!
	tcpdump -l -n -ttt -i vio0 >/tmp/rig-vio0.txt 2>&1 &
	d2=$!
	sleep 3
	# dpb(1) writes a running display to a terminal; its output goes to a
	# file and its logs are printed afterwards.
	/usr/ports/infrastructure/bin/dpb -B $CHROOT misc/vt032probe >/tmp/rig-dpb.out 2>&1 </dev/null
	st=$?
	echo "dpb -B $CHROOT misc/vt032probe as root: status $st"
	sleep 20
	echo "the queue of smtpd (smtpctl show queue, as root):"
	smtpctl show queue 2>&1 | sed 's/^/  > /'
	sleep 2
	kill $d1 $d2
	wait $d1 $d2 2>/dev/null
	step logs
	echo "output of dpb (the last 40 lines):"
	tail -n 40 /tmp/rig-dpb.out | sed 's/^/  | /'
	logs=$CHROOT/usr/ports/logs/amd64
	echo "files of the logs of dpb ($logs):"
	(cd $logs 2>/dev/null && find . -type f | sort | sed 's/^/  | /')
	for f in $logs/paths/misc/vt032probe.log $logs/engine.log $logs/fetch/vt032probe-1.0.tar.gz.log \
	    $logs/build.log; do
		[ -f "$f" ] || continue
		echo "log $f:"
		sed 's/^/  | /' "$f"
	done
	echo "distribution file: $(ls -l $CHROOT/usr/ports/distfiles/vt032probe-1.0.tar.gz /usr/ports/distfiles/vt032probe-1.0.tar.gz 2>&1 | tr '\n' ' ')"
	echo "package: $(ls -l $CHROOT/usr/ports/packages/amd64/all/vt032probe-1.0.tgz 2>&1)"
	echo "packet filter log during dpb (tcpdump -n -e -ttt -i pflog0):"
	sed 's/^/  | /' /tmp/rig-pflog.txt
	echo "packets on vio0 during dpb (tcpdump -n -ttt -i vio0):"
	sed 's/^/  | /' /tmp/rig-vio0.txt
	df -k /usr/obj | sed 's/^/  | /'
	return $st
}

# WP-10, item 4: the trial of Nomad (review of H-001-05, section 7). The
# package comes from the local copy through pkg_add(1) with its signature
# check. The server and the client agent run as two processes of the
# account _nomad of the package (its rc script names it), each with its
# configuration file from /tmp/rig-nomad, on the loopback interface. The
# job file names two targets of a Makefile; the second fails (the
# control). The results are read with the command nomad and the HTTP
# interface of the server.
NOMAD=/usr/local/bin/nomad
ADDR=http://127.0.0.1:4646
nomad_trial() {
	step packages
	echo "/etc/installurl before: $(cat /etc/installurl 2>&1)"
	echo "http://10.0.2.100/pub/OpenBSD" >/etc/installurl
	pkg_add -v nomad
	st=$?
	echo "pkg_add -v nomad: status $st"
	[ $st = 0 ] || return 1
	echo "pkg_info -I nomad: $(pkg_info -I nomad 2>&1)"
	echo "packing list as the guest shows it (pkg_info -f nomad):"
	pkg_info -f nomad 2>&1 | sed 's/^/  | /'
	echo "account: $(id _nomad 2>&1); $(grep '^_nomad:' /etc/master.passwd | cut -d: -f1,3,4,5,9,10)"
	echo "rc script ($(ls -l /etc/rc.d/nomad 2>&1)):"
	sed 's/^/  | /' /etc/rc.d/nomad
	step agents
	mkdir -p /tmp/rig-nomad && tar -xf /tmp/rig-nomad.tar -C /tmp/rig-nomad || return 1
	ls -l /tmp/rig-nomad | sed 's/^/  | /'
	for f in server.hcl client.hcl vt032.nomad.hcl Makefile; do
		echo "file $f (SHA-256 $(sha256 -q /tmp/rig-nomad/$f)):"
		sed 's/^/  | /' /tmp/rig-nomad/$f
	done
	install -d -o _nomad -g _nomad -m 700 /var/nomad /var/nomad/server /var/nomad/client
	ls -ld /var/nomad /var/nomad/server /var/nomad/client | sed 's/^/  | /'
	tcpdump -l -n -e -ttt -i pflog0 >/tmp/rig-pflog.txt 2>&1 &
	d1=$!
	tcpdump -l -n -ttt -i vio0 >/tmp/rig-vio0.txt 2>&1 &
	d2=$!
	sleep 3
	su -s /bin/sh _nomad -c "$NOMAD agent -config /tmp/rig-nomad/server.hcl" \
	    >/tmp/rig-nomad-server.log 2>&1 &
	sleep 10
	su -s /bin/sh _nomad -c "$NOMAD agent -config /tmp/rig-nomad/client.hcl" \
	    >/tmp/rig-nomad-client.log 2>&1 &
	n=0
	until $NOMAD node status -address=$ADDR 2>/dev/null | grep -q ' ready'; do
		n=$((n + 1))
		[ $n -gt 60 ] && break
		sleep 2
	done
	echo "nomad node status (after $((n * 2)) s):"
	$NOMAD node status -address=$ADDR 2>&1 | sed 's/^/  | /'
	spid=$(pgrep -f -u _nomad 'agent -config /tmp/rig-nomad/server.hcl')
	cpid=$(pgrep -f -u _nomad 'agent -config /tmp/rig-nomad/client.hcl')
	echo "processes: server $spid, client $cpid"
	for p in $spid $cpid; do
		ps -o user,pid,ppid,command -p "$p" | sed 's/^/  | /'
	done
	step sockets
	sockets "after the start"
	step job
	$NOMAD job run -address=$ADDR -detach /tmp/rig-nomad/vt032.nomad.hcl 2>&1 | sed 's/^/  | /'
	n=0
	until $NOMAD job status -address=$ADDR -short vt032 2>/dev/null | grep -q '^Status *= dead'; do
		n=$((n + 1))
		[ $n -gt 90 ] && break
		sleep 2
	done
	echo "the job ended within $((n * 2)) s (or the wait of 180 s ran out)"
	sockets "after the job"
	step result
	echo "nomad job status vt032:"
	$NOMAD job status -address=$ADDR vt032 2>&1 | sed 's/^/  | /'
	echo "the allocations of the job from the HTTP interface of the server (GET /v1/job/vt032/allocations):"
	ftp -V -o - "$ADDR/v1/job/vt032/allocations" 2>&1 | tr ',' '\n' |
	    grep -E '"(ID|TaskGroup|ClientStatus|NodeName|exit_code|Type|DisplayMessage|Failed|State)"' |
	    sed 's/^/  | /'
	for a in $($NOMAD job allocs -address=$ADDR -t '{{range .}}{{.ID}}:{{.TaskGroup}} {{end}}' vt032); do
		id=${a%%:*}
		task=${a#*:}
		echo "allocation $id, task $task (nomad alloc status):"
		$NOMAD alloc status -address=$ADDR "$id" 2>&1 | sed 's/^/  | /'
		echo "standard output of the task (nomad alloc logs):"
		$NOMAD alloc logs -address=$ADDR "$id" "$task" 2>&1 | sed 's/^/  | /'
		echo "standard error of the task (nomad alloc logs -stderr):"
		$NOMAD alloc logs -address=$ADDR -stderr "$id" "$task" 2>&1 | sed 's/^/  | /'
	done
	step stop
	pkill -INT -u _nomad -f 'nomad agent'
	sleep 10
	echo "nomad processes after the stop: $(pgrep -u _nomad -f 'nomad agent' | tr '\n' ' ')"
	sleep 2
	kill $d1 $d2
	wait $d1 $d2 2>/dev/null
	for f in server client; do
		echo "output of the $f agent (lines: $(wc -l </tmp/rig-nomad-$f.log); the first 40 and the last 40):"
		head -n 40 /tmp/rig-nomad-$f.log | sed 's/^/  | /'
		echo "  | ..."
		tail -n 40 /tmp/rig-nomad-$f.log | sed 's/^/  | /'
	done
	echo "packet filter log during the trial (tcpdump -n -e -ttt -i pflog0):"
	sed 's/^/  | /' /tmp/rig-pflog.txt
	echo "packets on vio0 during the trial (tcpdump -n -ttt -i vio0):"
	sed 's/^/  | /' /tmp/rig-vio0.txt
	echo "changes of the guest: /etc/installurl; the package nomad with its account _nomad and"
	echo "  /etc/rc.d/nomad and /etc/nomad; /var/nomad; /tmp/rig-nomad and its logs"
	du -sk /var/nomad /usr/local/bin/nomad 2>&1 | sed 's/^/  | /'
}

# The sockets of the two agents: what each listens on, and its
# connections, by process (fstat(1)), and the connections (netstat(1)).
sockets() {
	echo "sockets $1:"
	for p in $spid $cpid; do
		[ "$p" = "$spid" ] && who=server || who=client
		echo "  $who agent (process $p), fstat -p $p:"
		fstat -p "$p" | grep -E 'internet' | sed 's/^/  | /'
	done
	echo "  TCP of 127.0.0.1 (netstat -an -f inet -p tcp):"
	netstat -an -f inet -p tcp | grep -E '127\.0\.0\.1\.(46[45][0-9])' | sed 's/^/  | /'
}

status=0
case $MODE in
privsep)
	setup privsep || status=1
	[ $status = 0 ] && network
	[ $status = 0 ] && { build || status=1; }
	[ $status = 0 ] && { package_install || status=1; }
	[ $status = 0 ] && checks $PORT
	;;
changed | missing)
	setup privsep || status=1
	if [ $status = 0 ]; then
		step fetch
		tmake $PORT fetch
		step checksum
		tmake $PORT checksum
		step build
		tmake $PORT build
		echo "after the failed steps:"
		ls -ln /usr/ports/distfiles 2>&1
		owners $WRK
		echo "objects in $WRK (the source is extracted to $WRK/vt032probe-1.0):"
		(cd $WRK 2>/dev/null && find . | sort | sed 's/^/  | /')
	fi
	;;
noprivsep)
	setup noprivsep || status=1
	if [ $status = 0 ]; then
		for target in fetch build; do
			step "$target"
			tmake $PORT "$target" || status=1
		done
		echo "owner of the distribution file: $(stat -f '%Su:%Sg' /usr/ports/distfiles/$DIST 2>&1)"
		owners $WRK
	fi
	;;
escape)
	escape
	;;
nomad)
	nomad_trial || status=1
	;;
dpb | dpb2)
	[ "$MODE" = dpb2 ] && DIAG=1
	setup privsep || status=1
	if [ $status = 0 ]; then
		rm -rf $PORT
		tar -xf /tmp/rig-port-attempts.tar -C $MISC || status=1
		ls -l $PORT
	fi
	[ $status = 0 ] && { dpb_attempt || status=1; }
	;;
strict)
	setup privsep || status=1
	if [ $status = 0 ]; then
		step strict-rules
		cp /tmp/rig-pf-strict.conf /etc/pf.conf
		pfctl -f /etc/pf.conf || status=1
		echo "SHA-256 of /tmp/rig-pf-strict.conf: $(sha256 -q /tmp/rig-pf-strict.conf)"
	fi
	[ $status = 0 ] && network
	[ $status = 0 ] && escape
	[ $status = 0 ] && { build || status=1; }
	[ $status = 0 ] && { package_install || status=1; }
	;;
checklib)
	setup privsep || status=1
	if [ $status = 0 ]; then
		echo "CHECK_LIB_DEPENDS=Yes" >>/etc/mk.conf
		echo "/etc/mk.conf:"
		sed 's/^/  | /' /etc/mk.conf
		echo "--- the port without a defect"
		step package
		tmake $PORT package
		ls -l $PKG 2>&1
		tmake $PORT clean=all
		echo "--- variant libs"
		rm -rf $PORT
		tar -xf /tmp/rig-port-libs.tar -C $MISC || status=1
		step package-libs
		tmake $PORT package
		ls -l $PKG 2>&1
	fi
	;;
defects)
	setup privsep || status=1
	if [ $status = 0 ]; then
		echo "--- the port without a defect"
		checks $PORT
		# clean=all also removes the package file; otherwise
		# lib-depends-check of a variant finds the package of the port
		# before it and checks that package (bsd.port.mk, _PACKAGE_COOKIE).
		tmake $PORT clean=all
		# Each variant takes the place of the port, so that its name and
		# its path are those of the port.
		for archive in /tmp/rig-port-*.tar; do
			variant=${archive#/tmp/rig-port-}
			echo "--- variant ${variant%.tar}"
			rm -rf $PORT
			tar -xf "$archive" -C $MISC || { status=1; break; }
			ls -l $PORT
			checks $PORT
			tmake $PORT clean=all
		done
	fi
	;;
esac
step end
sync
echo "=== guest-build end $status"
