# VT-009, WP-1: the changes of the guest vt009-b, run by root on its text
# console (20-guest.py setup-b). The agent of the rig, which exists only for
# the test; /etc/installurl, which names the service of the rig; and the
# configuration of the ports framework of VT-032 (guest-build.sh, mode
# privsep): three lines in /etc/mk.conf and the four rules of /etc/doas.conf.
exec >/dev/cua00 2>&1
echo "=== setup-b begin"
status=0
echo "--- before"
uname -a | sed 's/^\([^ ]* [^ ]* [^ ]* [^ ]*\).*/\1/'
echo "/etc/installurl: $(cat /etc/installurl 2>/dev/null)"
echo "installed packages: $(pkg_info -q | wc -l | tr -d ' ')"
ls -l /etc/mk.conf /etc/doas.conf /etc/rc.local 2>&1
ls -ld /usr/ports /home 2>&1
df -k
echo "--- /etc/installurl"
echo http://10.0.2.100/pub/OpenBSD >/etc/installurl
cat /etc/installurl
echo "--- the agent"
mkdir -p /root/rig
ftp -Vo /root/rig/agent.sh http://10.0.2.100/rig/vt009-agent.sh || status=1
sha256 /root/rig/agent.sh
chmod 600 /root/rig/agent.sh
echo 'sh /root/rig/agent.sh &' >>/etc/rc.local
cat /etc/rc.local
echo "--- the framework (VT-032)"
printf '%s\n' "PORTS_PRIVSEP=Yes" "PROGRESS_METER=No" "SITE_OPENBSD=" >/etc/mk.conf
cat >/etc/doas.conf <<-'EOF'
permit nopass keepenv tester as _pbuild
permit nopass keepenv tester as _pfetch
permit nopass setenv { TRUSTED_PKG_PATH } tester as root cmd /usr/sbin/pkg_add
permit nopass tester as root cmd /usr/sbin/pkg_delete
EOF
for f in /etc/mk.conf /etc/doas.conf; do
	ls -l $f
	sed 's/^/  | /' $f
done
echo "=== setup-b end $status"
exit $status
