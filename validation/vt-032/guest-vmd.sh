#!/bin/sh
# VT-032, H-003-01: the outer guest, a build host that runs guests of vmd(8).
# Runs as root in the outer guest; 98-vmd.py delivers it with the mode
# (/tmp/rig-mode) and the small files (/tmp/rig-files.tar) and starts it
# (design rule 1 of H-001-04).
#
# Modes:
#   probe    row V-1: does vmm(4) attach, with a mode, and does vmd(8) start.
#            It prints yes or no, never the name of the mode.
#   prepare  the second disk, the files of the inner guest, vmd(8) and the web
#            server. Changes the guest: the state is recorded afterwards.
#   install  row V-8: the installation of the inner guest by autoinstall(8).
#            Changes the guest: the state is recorded afterwards.
#   info     rows V-2, V-3 (start), V-6, V-9 (the console), V-11 (kernel
#            started directly): the installed inner guest runs a job.
#
# All output goes to the serial port, between "=== guest-vmd begin" and
# "=== guest-vmd end STATUS". A line "RIGSTEP NAME SECONDS" marks the start
# of each step with the time of the guest.

exec >/dev/cua00 2>&1
echo "=== guest-vmd begin"
MODE=$(cat /tmp/rig-mode 2>/dev/null)

VMD=/vmd
HT=$VMD/www/htdocs
REL=$HT/pub/OpenBSD/8.0
AMD=$REL/amd64
KEY=/etc/signify/openbsd-80-base.pub
RIG=http://10.0.2.100
FILES=/tmp/rig-files

step() {
	echo "RIGSTEP $1 $(date -u +%s)"
	echo "--- $1"
}

finish() {
	echo "=== guest-vmd end $1"
	exit "$1"
}

# fetch URL FILE: a file of the service of the rig
fetch() {
	ftp -V -o "$2" "$1" || {
		echo "retrieval failed: $1"
		finish 1
	}
}

# vm_tty NAME: the pty of the console of a VM, from vmctl status
vm_tty() {
	vmctl status | awk -v n="$1" '$NF == n { print $6 }'
}

# vm_running NAME: whether vmctl status lists the VM as running
vm_running() {
	vmctl status | awk -v n="$1" '$NF == n && $(NF-1) == "running" { found = 1 } END { exit !found }'
}

# relay NAME LOG: store what the VM writes to its console, with a program
relay() {
	_tty=$(vm_tty "$1")
	case $_tty in
	tty*) ;;
	*)
		echo "no console of $1: '$_tty'"
		finish 1 ;;
	esac
	# the settings of a pty are lost when the last program closes it: the same
	# shell holds it open from the stty to the end of the cat
	{ stty raw -echo; cat; } <"/dev/$_tty" >"$2" &
	RELAY=$!
	echo "console of $1: /dev/$_tty, stored in $2 by cat, pid $RELAY"
}

# printlog LOG: the console log without the progress bars and carriage returns
printlog() {
	tr '\r' '\n' <"$1" | tr -d '\000' | grep -Ev '\*\*\*\*|^[[:space:]]*$' | sed 's/^/    | /'
}

# waitvm NAME SECONDS: wait until the VM has left the state running
waitvm() {
	_n=0
	while vm_running "$1"; do
		sleep 5
		_n=$((_n + 5))
		# progress, so that a wait that does not end can be told from one that does
		if [ $((_n % 300)) -eq 0 ] || [ $_n -eq 60 ]; then
			_size=$(wc -c <"$3" | tr -d ' ')
			echo "after $_n s: console log $_size bytes; last lines:"
			tr '\r' '\n' <"$3" | tr -c '[:print:]\n' '?' | grep -Ev '^[[:space:]]*$' | tail -n 3 | sed 's/^/    | /'
			if [ "$_size" = "${_prev:-}" ]; then
				echo "the console log does not grow; the wait is ended"
				return 1
			fi
			_prev=$_size
		fi
		[ $_n -lt "$2" ] || {
			echo "VM $1 still running after $2 s"
			return 1
		}
	done
	echo "VM $1 stopped after about $_n s"
}

# waitlog LOG PATTERN SECONDS: wait until the log holds a line with PATTERN; it
# ends the wait when the log does not grow over a progress interval
waitlog() {
	_n=0
	_prev=
	until grep -q "$2" "$1"; do
		sleep 5
		_n=$((_n + 5))
		if [ $((_n % 300)) -eq 0 ]; then
			_size=$(wc -c <"$1" | tr -d ' ')
			echo "after $_n s: console log $_size bytes; last lines:"
			tr '\r' '\n' <"$1" | tr -c '[:print:]\n' '?' | grep -Ev '^[[:space:]]*$' | tail -n 3 | sed 's/^/    | /'
			if [ "$_size" = "$_prev" ]; then
				echo "the console log does not grow; the wait is ended"
				return 1
			fi
			_prev=$_size
		fi
		[ $_n -lt "$3" ] || {
			echo "no line '$2' after $3 s"
			return 1
		}
	done
	echo "line '$2' found after about $_n s"
}

# typeto NAME TEXT: write TEXT to the console of the VM, as a program
typeto() {
	printf '%s' "$2" >"/dev/$(vm_tty "$1")"
}

case $MODE in
probe | prepare | install | info | debug | firmware) echo "mode: $MODE" ;;
*)
	echo "unknown mode"
	finish 2 ;;
esac

mkdir -p $FILES
[ -f /tmp/rig-files.tar ] && tar xf /tmp/rig-files.tar -C $FILES

if [ "$MODE" = probe ]; then
	step "vmm"
	line=$(dmesg | grep '^vmm0 at ')
	if [ -n "$line" ]; then
		echo "vmm(4) attached: yes"
		case $line in
		*unknown*) echo "mode reported by vmm(4): no (unknown)" ;;
		*) echo "mode reported by vmm(4): yes" ;;
		esac
	else
		echo "vmm(4) attached: no"
	fi
	ls -l /dev/vmm
	step "vmd"
	rcctl enable vmd
	rcctl start vmd
	echo "rcctl start vmd: status $?"
	sleep 2
	rcctl check vmd
	echo "rcctl check vmd: status $?"
	vmctl status
	echo "vmctl status: status $?"
	ps -axo user,pid,command | grep '[v]md'
	step "end"
fi

if [ "$MODE" = prepare ]; then
	step "second disk"
	sysctl hw.disknames
	fdisk -iy sd1 >/dev/null
	printf 'a a\n\n\n\nw\nq\n' | disklabel -E sd1 >/dev/null
	disklabel sd1 | sed -n '1,12p'
	disklabel sd1 | grep '^  a:'
	newfs -q sd1a || finish 1
	duid=$(disklabel sd1 | sed -n 's/^duid: //p')
	mkdir -p $VMD
	echo "$duid.a $VMD ffs rw,noatime 1 2" >>/etc/fstab
	mount $VMD || finish 1
	df -k $VMD

	step "files of the inner guests"
	mkdir -p $AMD $HT/vt-032/distfiles $HT/rig $HT/vmd $VMD/www/logs $VMD/fw
	for f in bsd bsd.mp bsd.rd base80.tgz comp80.tgz man80.tgz BUILDINFO SHA256.sig; do
		fetch $RIG/pub/OpenBSD/8.0/amd64/$f $AMD/$f
	done
	fetch $RIG/pub/OpenBSD/8.0/SHA256.sig $REL/SHA256.sig
	fetch $RIG/pub/OpenBSD/8.0/ports.tar.gz $REL/ports.tar.gz
	step "verification"
	echo "key: $KEY, $(sed -n 2p $KEY)"
	(cd $AMD && signify -C -p $KEY -x SHA256.sig bsd bsd.mp bsd.rd base80.tgz comp80.tgz man80.tgz BUILDINFO) || finish 1
	(cd $REL && signify -C -p $KEY -x SHA256.sig ports.tar.gz) || finish 1
	step "files of the build"
	fetch $RIG/vt-032/probe.txt $HT/vt-032/probe.txt
	fetch $RIG/vt-032/distfiles/vt032probe-1.0.tar.gz $HT/vt-032/distfiles/vt032probe-1.0.tar.gz
	for f in port.tar guest-build.sh guest-ports.sh build-mode; do
		fetch $RIG/rig/$f $HT/rig/$f
	done
	step "firmware package"
	fwname=$(cat $FILES/fw-name)
	fetch $RIG/firmware/8.0/SHA256.sig $VMD/fw/SHA256.sig
	fetch $RIG/firmware/8.0/$fwname $VMD/fw/$fwname
	ls -l $VMD/fw
	du -sk $VMD

	step "disk of the inner guest"
	vmctl create -s 20G raw:$VMD/inner.raw
	echo "vmctl create: status $?"
	ls -ls $VMD/inner.raw
	step "configuration"
	cp $FILES/vmd-vm.conf /etc/vm.conf
	cp $FILES/vmd-httpd.conf /etc/httpd.conf
	cp $FILES/vmd-install.conf $HT/install.conf
	cp $FILES/vmd-job.sh $HT/vmd/job.sh
	cp $FILES/vmd-rc.local $VMD/rc.local
	cp $FILES/vmd-pf.conf $VMD/pf-vmd.conf
	chmod -R a+rX $VMD/www
	vmd -n || finish 1
	echo "vm.conf checked"
	httpd -n || finish 1
	pfctl -nf $VMD/pf-vmd.conf && echo "pf rules checked"
	rcctl enable httpd vmd
	rcctl start httpd
	echo "rcctl start httpd: status $?"
	rcctl restart vmd
	st=$?
	echo "rcctl restart vmd: status $st"
	[ $st -eq 0 ] || finish 1
	sleep 2
	ftp -V -o - http://127.0.0.1/install.conf | sed -n 1,3p
	vmctl status
	sync
	step "end"
fi

# the job of the inner guest comes from the procedure files of each run, and
# the stages after the installation do not keep the disk
case $MODE in
prepare | install) ;;
*) cp $FILES/vmd-job.sh $HT/vmd/job.sh ;;
esac

if [ "$MODE" = install ]; then
	step "rules of the packet filter"
	pfctl -f $VMD/pf-vmd.conf
	pfctl -sr
	pfctl -e 2>/dev/null
	step "start"
	vmctl start -B net -b $AMD/bsd.rd inner
	echo "vmctl start: status $?"
	sleep 2
	vmctl status
	relay inner $VMD/console-install.log
	step "installation"
	# the timer of the installer starts only after a start from the network
	# by the BIOS or with a response file in the ramdisk: a program answers
	# the one question, as the installer is not started by hand
	waitlog $VMD/console-install.log 'utoinstall or' 300
	typeto inner 'a
'
	echo "answered: autoinstall"
	# a start with a kernel gives no boot file: the installer proposes the
	# address of vmd(8) itself, and the program accepts it
	waitlog $VMD/console-install.log 'Response file location' 120
	typeto inner '
'
	echo "answered: the proposed location of the response file"
	waitlog $VMD/console-install.log 'rebooting' 2400
	echo "waited: status $?"
	sleep 2
	vmctl stop -f -w inner
	echo "vmctl stop -f -w: status $?"
	kill $RELAY 2>/dev/null
	step "console of the installation"
	printlog $VMD/console-install.log | tail -n 400
	step "the installed system"
	vnconfig vnd0 $VMD/inner.raw
	mount /dev/vnd0a /mnt || finish 1
	ls /mnt | tr '\n' ' '; echo
	grep -E '^tty00|^console' /mnt/etc/ttys
	cat /mnt/etc/boot.conf 2>/dev/null
	cat /mnt/etc/installurl 2>/dev/null
	cp $VMD/rc.local /mnt/etc/rc.local
	echo "rc.local of the inner guest set"
	umount /mnt
	vnconfig -u vnd0
	sync
	step "end"
fi

if [ "$MODE" = debug ]; then
	step "rules of the packet filter"
	pfctl -f $VMD/pf-vmd.conf
	pfctl -e 2>/dev/null
	step "start"
	vmctl start -B net -b $AMD/bsd.rd inner
	T=$(vm_tty inner)
	echo "tty $T"
	stty -f /dev/$T raw -echo
	cat /dev/$T >$VMD/console-debug.log &
	RELAY=$!
	sleep 45
	step "head of the log"
	wc -c <$VMD/console-debug.log
	tr '\r' '\n' <$VMD/console-debug.log | tr -c '[:print:]\n' '?' | grep -Ev '^[[:space:]]*$' | sed -n '28,200p' | uniq -c
	step "tty settings"
	stty -a -f /dev/$T
	step "input"
	printf 'x\n' >/dev/$T
	sleep 10
	tr '\r' '\n' <$VMD/console-debug.log | tr -c '[:print:]\n' '?' | grep -Ev '^[[:space:]]*$' | tail -n 12 | uniq -c
	kill $RELAY 2>/dev/null
	vmctl stop -f -w inner
	step "end"
fi

if [ "$MODE" = firmware ]; then
	step "rules of the packet filter"
	pfctl -f $VMD/pf-vmd.conf
	pfctl -e 2>/dev/null
	echo info >$HT/vmd/job-mode
	step "the package and the key"
	ls -l $VMD/fw
	ls -l /etc/signify/openbsd-80-fw.pub
	ls -l /etc/firmware 2>&1 | head -5
	step "start from the disk without the BIOS image"
	vmctl start -m 1G -p 2 -L -d $VMD/inner.raw inner-disk
	echo "vmctl start: status $?"
	sleep 5
	vmctl status
	vmctl stop -f -w inner-disk 2>&1 | head -3
	step "refusal: a copy with one changed byte"
	mkdir -p $VMD/fw-bad
	cp $VMD/fw/SHA256.sig $VMD/fw-bad/
	for f in $VMD/fw/vmm-firmware-*.tgz; do cp $f $VMD/fw-bad/; done
	_bad=$(ls $VMD/fw-bad/vmm-firmware-*.tgz)
	printf 'X' | dd of=$_bad bs=1 seek=1000 conv=notrunc 2>/dev/null
	cmp $_bad $VMD/fw/${_bad##*/} | head -1
	fw_update -p $VMD/fw-bad vmm
	echo "fw_update with the changed copy: status $?"
	ls -l /etc/firmware 2>&1 | head -5
	step "installation from the verified package"
	fw_update -p $VMD/fw vmm
	echo "fw_update: status $?"
	ls -l /etc/firmware 2>&1 | head -5
	step "start from the disk with the BIOS image"
	vmctl start -m 1G -p 2 -L -d $VMD/inner.raw inner-disk
	echo "vmctl start: status $?"
	sleep 2
	vmctl status
	_tty=$(vm_tty inner-disk)
	{ stty raw -echo; cat; } <"/dev/$_tty" >$VMD/console-fw.log &
	RELAY=$!
	waitlog $VMD/console-fw.log '=== inner-job end' 900
	vmctl stop -f -w inner-disk
	echo "vmctl stop -f -w: status $?"
	kill $RELAY 2>/dev/null
	step "console of the inner guest"
	printlog $VMD/console-fw.log | tail -n 80
	step "end"
fi

if [ "$MODE" = info ]; then
	step "rules of the packet filter"
	pfctl -f $VMD/pf-vmd.conf
	pfctl -e 2>/dev/null
	echo info >$HT/vmd/job-mode
	step "start"
	vmctl start inner
	echo "vmctl start: status $?"
	sleep 2
	vmctl status
	relay inner $VMD/console-info.log
	step "job"
	n=0
	until grep -q '^=== inner-job end' $VMD/console-info.log; do
		sleep 3
		n=$((n + 3))
		[ $n -lt 900 ] || { echo "no end of the job after 900 s"; break; }
	done
	vmctl stop -f -w inner
	echo "vmctl stop -f -w: status $?"
	kill $RELAY 2>/dev/null
	step "console of the inner guest"
	printlog $VMD/console-info.log
	step "end"
fi
finish 0
