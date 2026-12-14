#!/bin/sh
# VT-015: read-only root job: which programs of the packages the observers of
# the rows can use. Output goes to the serial port.
DIR=$1
DEVICE=$2
OUT=$(mktemp -d /tmp/out.XXXXXXXX)
. "$DIR/job-lib.sh"
echo "=== guest-tools begin"
echo "--- programs of gtk+3 and libnotify"
pkg_info -L gtk+3 2>&1 | grep -E "/bin/" | head
pkg_info | grep -iE "notify|gtk|gobject|gstreamer|pulse|pipewire|alsa|sndio" | cut -c1-100
ls /usr/local/bin | grep -iE "notify|gtk|python|gi-|gdbus|gsettings" 
echo "--- python modules"
for py in python3 python3.14; do command -v $py; done
/usr/local/bin/python3 -c "import sys; print(sys.version)" 2>&1
/usr/local/bin/python3 -c "import gi; print('gi', gi.__file__)" 2>&1 | tail -1
/usr/local/bin/python3 -c "import pyatspi; print('pyatspi', pyatspi.__file__)" 2>&1 | tail -1
echo "--- the mounted file systems"
mount | cut -c1-100
echo "--- audio"
rcctl get sndiod flags
sysctl kern.audio 2>&1
ls -l /dev/audio* /dev/mixer* /dev/video* /dev/sndiod* 2>&1 | head -20
audioctl 2>&1 | head -5
echo "--- the accounts of the test and their groups (for the rows V-7, A-7, A-8, R-6)"
id tester
id tester2
grep -E '^(wheel|_shutdown|operator|audio|_sndiop):' /etc/group
echo "--- video, camera"
dmesg | grep -iE "uvideo|video[0-9]|uaudio|azalia|audio[0-9]|usb" | cut -c1-110 | head -20
echo "=== guest-tools end"
finish 0
