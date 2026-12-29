# VT-008: the one change of a guest of the task for the rig, run by root on
# its text console (30-guests.py setup): the agent of this task and the line
# of /etc/rc.local that starts it. Nothing else is changed.
exec >/dev/cua00 2>&1
echo "=== setup-guest begin"
status=0
uname -a | sed 's/^\([^ ]* [^ ]* [^ ]* [^ ]*\).*/\1/'
ls -l /etc/rc.local 2>&1
mkdir -p /root/rig
ftp -Vo /root/rig/agent.sh http://10.0.2.100/rig/vt008-agent.sh || status=1
sha256 /root/rig/agent.sh
chmod 600 /root/rig/agent.sh
echo 'sh /root/rig/agent.sh &' >>/etc/rc.local
cat /etc/rc.local
echo "=== setup-guest end $status"
exit $status
