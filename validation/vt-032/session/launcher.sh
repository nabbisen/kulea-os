#!/bin/sh
# VT-032, step 2, WP-5: launcher of the tests inside the session.
#
# Installed by guest-setup.sh as ~tester/.rig/launcher.sh, a file of the
# test account, and started by the session through the autostart entry
# ~tester/.config/autostart/rig-launcher.desktop. A program that it starts
# therefore runs as the session user, inside the session, with the
# environment that the session gives its programs.
#
# 1. It writes ~/.rig/ready, which the agent of root reports as the signal
#    "session-ready".
# 2. It waits until root has placed a test in ~/.rig/in and written
#    ~/.rig/go, then runs "sh ~/.rig/in/test.sh ~/.rig/out" and writes the
#    exit status to ~/.rig/out/status.

dir=$HOME/.rig
env | grep -E '^(DISPLAY|DBUS_SESSION_BUS_ADDRESS|XDG_[A-Z_]*|GTK_MODULES|NO_AT_BRIDGE|GNOME_ACCESSIBILITY)=' \
    >"$dir/session-environment"
echo ready >"$dir/ready"
until [ -f "$dir/go" ]; do sleep 1; done
sh "$dir/in/test.sh" "$dir/out" >"$dir/out/test.log" 2>&1
echo $? >"$dir/out/status.new"
mv "$dir/out/status.new" "$dir/out/status"
