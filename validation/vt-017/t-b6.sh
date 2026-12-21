#!/bin/sh
# VT-017, row B-6: what the test starts, in a shell of tester without a desktop
# session. Starts: a session bus (dbus-run-session), a display without a screen
# (Xvfb), the accessibility bus (at-spi-bus-launcher), and the test of A-1
# against the program. Run: sh t-b6.sh OUTDIR
out=$1
in=$HOME/.rig/in
. "$in/t-params.sh"
B6_ENV=$(echo "$PENV" | grep -c B6_ENV)
[ "$B6_ENV" = 0 ] && B6_ENV=
[ -n "$B6_ENV" ] && B6_ENV=1
echo "user: $(id -un), tty: $(tty 2>&1 | cut -c1-40), HOME $HOME"
echo "DISPLAY at the start: '${DISPLAY:-}'; DBUS_SESSION_BUS_ADDRESS: '${DBUS_SESSION_BUS_ADDRESS:-}'; XDG_RUNTIME_DIR: '${XDG_RUNTIME_DIR:-}'"
bin=/tmp/vt017-b6-bin
rm -rf "$bin"
mkdir -m 700 "$bin"
case $PROGRAM in
package) prog=/usr/local/bin/vt017-proto ;;
*) cp "$in/t-proto-trial" "$bin/vt017-proto"; chmod 700 "$bin/vt017-proto"; prog=$bin/vt017-proto ;;
esac
echo "program: $prog $(sha256 -q "$prog")"
export XDG_RUNTIME_DIR=$(mktemp -d /tmp/vt017-b6-run.XXXXXX)
chmod 700 "$XDG_RUNTIME_DIR"
cat >"$bin/inner.sh" <<'EOF'
#!/bin/sh
# runs inside dbus-run-session: the session bus exists here
out=$1
prog=$2
echo "session bus: $DBUS_SESSION_BUS_ADDRESS"
Xvfb :99 -screen 0 1366x768x24 -nolisten tcp >"$out/xvfb.log" 2>&1 &
xvfb=$!
n=0
until [ -S /tmp/.X11-unix/X99 ] || [ $n -ge 20 ]; do sleep 1; n=$((n + 1)); done
export DISPLAY=:99
echo "Xvfb started: process $xvfb, display $DISPLAY, screen 1366x768x24, socket $(ls -l /tmp/.X11-unix/X99 | cut -c1-60)"
/usr/local/libexec/at-spi-bus-launcher --launch-immediately >"$out/at-spi-bus-launcher.log" 2>&1 &
launcher=$!
n=0
until dbus-send --session --print-reply --dest=org.a11y.Bus /org/a11y/bus org.a11y.Bus.GetAddress >/dev/null 2>&1 || [ $n -ge 20 ]; do sleep 1; n=$((n + 1)); done
echo "at-spi-bus-launcher started: process $launcher; org.a11y.Bus answers after $n s"
echo "address of the accessibility bus: $(dbus-send --session --print-reply --dest=org.a11y.Bus /org/a11y/bus org.a11y.Bus.GetAddress 2>&1 | tail -n 1)"
echo "property AT_SPI_BUS of the root window of Xvfb: $(xprop -root AT_SPI_BUS 2>&1 | cut -c1-150)"
if [ -n "$B6_ENV" ]; then
	address=$(dbus-send --session --print-reply --dest=org.a11y.Bus /org/a11y/bus org.a11y.Bus.GetAddress 2>&1 | sed -n 's/.*string "\(.*\)"/\1/p')
	export AT_SPI_BUS_ADDRESS=$address
	echo "the test tells the program where the bus is: AT_SPI_BUS_ADDRESS=$AT_SPI_BUS_ADDRESS"
fi
echo "--- processes of the test"
ps -U "$(id -un)" -o pid,args | grep -E "dbus|Xvfb|at-spi" | grep -v grep | cut -c1-150
python3 "$HOME/.rig/in/t-vt017.py" tree "$out" "$prog" GSK_RENDERER=cairo VT017_ONLY=none
echo "t-vt017.py status $?"
kill $launcher $xvfb 2>/dev/null
sleep 1
EOF
export B6_ENV=${B6_ENV:-}
timeout 300 dbus-run-session -- sh "$bin/inner.sh" "$out" "$prog"
echo "dbus-run-session status $?"
rm -rf "$XDG_RUNTIME_DIR"
exit 0
