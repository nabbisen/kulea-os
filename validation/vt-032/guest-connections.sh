#!/bin/sh
# VT-032, step 2, review W-3: does the service of the rig answer a second
# connection while one is open? Runs as root in the guest; 84-connections.py
# delivers and starts it (design rule 1). The service offers rig/probe.txt.
#
# A. One request alone (control).
# B. A connection that is opened and sends nothing for 20 seconds (nc(1)),
#    and during it one request.
# C. Two requests at the same time.
# D. One request alone again, after the others.
#
# Each request prints "RIGCONN CASE STATUS SHA256" and the messages of
# ftp(1). All output goes to the serial port, between
# "=== guest-connections begin" and "=== guest-connections end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-connections begin"
URL=http://10.0.2.100/rig/probe.txt

get() {
	# get CASE: one request; prints the result line
	rm -f "/tmp/probe-$1"
	ftp -Vo "/tmp/probe-$1" "$URL" 2>"/tmp/probe-$1.err"
	status=$?
	sum=$(sha256 -q "/tmp/probe-$1" 2>/dev/null || echo none)
	echo "RIGCONN $1 $status $sum"
	sed "s/^/  ftp $1: /" "/tmp/probe-$1.err"
}

echo "--- A: one request"
get a

echo "--- B: an idle connection, and one request during it"
sleep 20 | nc -w 25 10.0.2.100 80 >/tmp/idle.out 2>&1 &
idle=$!
sleep 2
echo "idle connection: $(netstat -n -f inet -p tcp | grep -c '10.0.2.100.80 .*ESTABLISHED') established"
get b
wait "$idle"
echo "idle connection ended with status $?; it received $(wc -c </tmp/idle.out | tr -d ' ') bytes"

echo "--- C: two requests at the same time"
get c1 &
get c2 &
wait

echo "--- D: one request"
get d
echo "=== guest-connections end 0"
