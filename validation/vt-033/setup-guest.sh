# VT-033: the one change of the assembly machine for the rig, run by root on
# its text console (10-guest.py setup): the agent and the line of
# /etc/rc.local that starts it. Nothing else is changed, and no package is
# installed.
exec >/dev/cua00 2>&1
echo "=== setup-guest begin"
status=0
uname -a | sed 's/^\([^ ]* [^ ]* [^ ]* [^ ]*\).*/\1/'
echo "installed packages: $(pkg_info -q | wc -l | tr -d ' ')"
ls -l /etc/rc.local 2>&1
mkdir -p /root/rig
ftp -Vo /root/rig/agent.sh http://10.0.2.100/rig/vt033-agent.sh || status=1
sha256 /root/rig/agent.sh
chmod 600 /root/rig/agent.sh
echo 'sh /root/rig/agent.sh &' >>/etc/rc.local
cat /etc/rc.local
echo "=== setup-guest end $status"
exit $status
