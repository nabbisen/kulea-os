#!/bin/sh
# VT-014, WP-2: the readings of the workload, by a job of root (nice to the
# lowest priority). usage: sh readings.sh USER SUMMARY PROCS STOPFILE
# Every 30 s (the guest clock) until the file STOPFILE exists, one reading:
#   SUMMARY  one line for each moment: moment (UTC, epoch), processes and
#            threads of the account, kern.nfiles, kern.nprocs, kern.nthreads,
#            memory and swap in use (top(1), swapctl(8)), use of /tmp (kB),
#            the largest data size, stack size and number of open files of one
#            process of the account with the program that holds it, and the
#            highest descriptor number (the limit "open files" is compared
#            with the number of the next descriptor)
#   PROCS    for each moment, a line for each process of the account: moment
#            (epoch), pid, program, data size (kB), stack size (kB), resident
#            size (kB), open files, highest descriptor number (-1: none listed)
# The data size is the one that the kernel compares with the limit "data size"
# (ps(1) keyword dsiz: the pages of private writable memory of the process,
# vm_dused); the open files are the descriptors that fstat(1) lists for the
# process (the column FD a number); the threads are the lines of ps -H.
USER=$1
SUMMARY=$2
PROCS=$3
STOP=$4
INTERVAL=30
PATH=$PATH:/usr/local/bin:/usr/local/sbin:/usr/X11R6/bin
export PATH

next=$(date +%s)
while [ ! -f "$STOP" ]; do
	now=$(date +%s)
	iso=$(date -u +%FT%TZ)
	ps -U "$USER" -o pid=,comm=,dsiz=,ssiz=,rss= >/tmp/rd.ps 2>/dev/null
	fstat -u "$USER" 2>/dev/null | awk 'NR > 1 && $4 ~ /^[0-9]+[a-z]*$/ { n[$3]++; if ($4 + 0 > m[$3]) m[$3] = $4 + 0 } END { for (p in n) print p, n[p], m[p] }' >/tmp/rd.fd
	awk -v t="$now" 'NR == FNR { fd[$1] = $2; mx[$1] = $3; next } { print t, $1, $2, $3, $4, $5, ($1 in fd) ? fd[$1] : 0, ($1 in mx) ? mx[$1] : -1 }' /tmp/rd.fd /tmp/rd.ps >/tmp/rd.out
	cat /tmp/rd.out >>"$PROCS"
	nproc=$(wc -l </tmp/rd.ps | tr -d ' ')
	nthr=$(ps -U "$USER" -H -o pid= 2>/dev/null | wc -l | tr -d ' ')
	maxd=$(sort -k4,4nr /tmp/rd.out | head -1 | awk '{print $4 "kB " $2 ":" $3}')
	maxs=$(sort -k5,5nr /tmp/rd.out | head -1 | awk '{print $5 "kB " $2 ":" $3}')
	maxf=$(sort -k7,7nr /tmp/rd.out | head -1 | awk '{print $7 " " $2 ":" $3}')
	maxfd=$(sort -k8,8nr /tmp/rd.out | head -1 | awk '{print $8 " " $2 ":" $3}')
	mem=$(top -b -d1 2>/dev/null | sed -n 's/^Memory: //p' | head -1 | tr ' ' '_')
	swap=$(swapctl -sk 2>/dev/null | tr ' ' '_')
	tmpkb=$(df -k /tmp | awk 'NR == 2 { print $3 }')
	echo "$iso $now procs=$nproc threads=$nthr kern.nfiles=$(sysctl -n kern.nfiles) kern.nprocs=$(sysctl -n kern.nprocs) kern.nthreads=$(sysctl -n kern.nthreads) memory=$mem swap=$swap tmp_kB=$tmpkb maxdata=$maxd maxstack=$maxs maxfiles=$maxf maxfd=$maxfd" >>"$SUMMARY"
	next=$((next + INTERVAL))
	now=$(date +%s)
	[ "$next" -gt "$now" ] && sleep $((next - now))
done
