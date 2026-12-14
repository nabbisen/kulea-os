#!/bin/sh
# VT-013: fourth exploratory test: the window of a notification popup.
out=$1
R=$out/explore.txt
say() { echo "$@" >>"$R"; }
n=0
until pgrep -x xfce4-notifyd >/dev/null || [ "$n" -ge 60 ]; do sleep 1; n=$((n + 1)); done
sleep 15
xwininfo -root -tree | awk '/0x[0-9a-f]+/{print $1}' | sort >"$out/w0"
notify-send "explore" "popup"
sleep 2
xwininfo -root -tree | awk '/0x[0-9a-f]+/{print $1}' | sort >"$out/w1"
for w in $(comm -13 "$out/w0" "$out/w1"); do
	say "new window $w: $(xwininfo -id "$w" | grep -E "Window id|Map State|Width|Height" | tr '\n' ' ')"
done
sleep 20
for w in $(comm -13 "$out/w0" "$out/w1"); do
	say "20 s later $w: $(xwininfo -id "$w" 2>&1 | grep -E "Map State|error" | tr '\n' ' ')"
done
rm -f "$out/w0" "$out/w1"
