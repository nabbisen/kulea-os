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
privsep | changed | missing | noprivsep | defects | escape | strict | checklib) echo "mode: $MODE" ;;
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
