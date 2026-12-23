# VT-007, WP-2: the changes of the guest vt007-s, run by root on its text
# console (20-guest.py setup-s). Two changes and no other: the agent of the
# rig, which exists only for the test, and /etc/installurl, which names the
# service of the rig (H-005-01, section 5, design item 2).
exec >/dev/cua00 2>&1
echo "=== setup-s begin"
status=0
echo "--- before"
uname -a | sed 's/^\([^ ]* [^ ]* [^ ]* [^ ]*\).*/\1/'
echo "/etc/installurl: $(cat /etc/installurl 2>/dev/null)"
echo "installed patches: $(syspatch -l | wc -l | tr -d ' ')"
echo "installed packages: $(pkg_info -q | wc -l | tr -d ' ')"
ls -l /etc/rc.local 2>/dev/null
echo "--- /etc/installurl"
echo http://10.0.2.100/pub/OpenBSD >/etc/installurl
cat /etc/installurl
echo "--- the agent"
mkdir -p /root/rig
ftp -Vo /root/rig/agent.sh http://10.0.2.100/rig/vt007-agent.sh || status=1
sha256 /root/rig/agent.sh
chmod 600 /root/rig/agent.sh
echo 'sh /root/rig/agent.sh &' >>/etc/rc.local
cat /etc/rc.local
df -h
echo "=== setup-s end $status"
