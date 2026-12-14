#!/bin/sh
# VT-015, WP-2 and WP-3: install the prototype of the profile and make the
# changes of the guest that this task needs. The job of root, run through the
# agent of VT-032 with the archive of the prototype (profile.tar) beside it.
# Every change is listed here and in the record.
#
#   I-1  the files of the prototype, from profile.tar, below /, and
#   I-2  the service flags of xenodm, through rcctl(8): both by profile/install.sh,
#        the script of the prototype (the one change outside the directories
#        that the documents assign, KOS-ARC-04, section 4.1)
#   I-3  ~tester/.xsession is moved to /root/rig: a .xsession file takes the
#        place of the session of the profile (KOS-ARC-04, section 4.4, step 3)
#   I-4  the agent of this task, /root/rig/agent15.sh, and the line of
#        /etc/rc.local that starts it in place of the agent of VT-032
#   I-5  the second account tester2, for row A-8
#
# Output goes to the serial port. The host keeps extracts of it.

DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
home=/home/tester

echo "=== guest-install begin"
echo "--- files delivered with this job"
sha256 "$DIR"/*

echo "--- the nine default files of xenodm against the set (before)"
mkdir -p /tmp/xetc && tar -xzpf /var/sysmerge/xetc.tgz -C /tmp/xetc ./etc/X11/xenodm
(cd /tmp/xetc/etc/X11/xenodm && sha256 *) | sort >/tmp/xetc-sums
(cd /etc/X11/xenodm && sha256 GiveConsole TakeConsole Xreset Xresources Xservers Xsession Xsetup_0 Xstartup xenodm-config) | sort >/tmp/etc-sums
if cmp -s /tmp/xetc-sums /tmp/etc-sums; then echo "equal to the file set: yes"; else echo "equal to the file set: NO"; diff /tmp/xetc-sums /tmp/etc-sums; fi

echo "=== I-1 and I-2 the prototype and the flags of xenodm"
sh "$DIR/install.sh" "$DIR" || { echo "=== guest-install end 1"; finish 1; }
ls -lR /etc/kulea /usr/local/libexec/kulea /usr/local/share/kulea
(cd / && find etc/kulea usr/local/libexec/kulea usr/local/share/kulea usr/local/bin/kulea-session-action \
    usr/local/share/applications/kulea-session-*.desktop -type f | sort | xargs sha256)

echo "=== I-3 the .xsession of the test user"
# The stage may run again (a revision of the prototype): a file that an earlier
# run moved is not moved again.
if [ -f "$home/.xsession" ]; then
	ls -l "$home/.xsession"
	install -d -o root -g wheel -m 700 /root/rig
	cp -p "$home/.xsession" /root/rig/tester.xsession.saved
	rm "$home/.xsession"
else
	echo "no $home/.xsession: moved by an earlier run of this stage"
fi
ls -l "$home/.xsession" /root/rig/tester.xsession.saved 2>&1

echo "=== I-4 the agent"
install -o root -g wheel -m 600 "$DIR/agent.sh" /root/rig/agent15.sh
echo "--- /etc/rc.local before"
cat /etc/rc.local
sed 's|^sh /root/rig/agent.sh &$|sh /root/rig/agent15.sh \&|' /etc/rc.local >/tmp/rc.local.new
cat /tmp/rc.local.new >/etc/rc.local
echo "--- /etc/rc.local after"
cat /etc/rc.local
ls -l /root/rig /etc/rc.local

echo "=== I-5 the second account"
if id tester2 >/dev/null 2>&1; then
	echo "tester2 exists: made by an earlier run of this stage"
else
	useradd -m -s /bin/ksh -c "second test account" tester2
	usermod -p "$(encrypt rig-user-password)" tester2
fi
id tester tester2
grep -E '^(tester|tester2):' /etc/passwd | cut -d: -f1,3,4,5,6,7

echo "--- /etc/X11/xenodm after the installation: the files are the files of the set"
(cd /etc/X11/xenodm && sha256 GiveConsole TakeConsole Xreset Xresources Xservers Xsession Xsetup_0 Xstartup xenodm-config) | sort >/tmp/etc-sums
if cmp -s /tmp/xetc-sums /tmp/etc-sums; then echo "equal to the file set: yes"; else echo "equal to the file set: NO"; fi
sync
echo "=== guest-install end 0"
finish 0
