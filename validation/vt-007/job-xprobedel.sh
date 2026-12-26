#!/bin/sh
# VT-007, second part, question Q3 (row XK-7), outside the rows: what
# "pkg_delete -I -v" writes while it removes the package of the row, and what
# a program that watches the package database sees meanwhile. The run is made
# on a copy that is deleted.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
wait_relink
: >"$O/tool.out"
: >"$O/tool.err"
rm -f /mnt/follow.stop
perl "$DIR/follow.pl" /mnt/follow.stop o "$O/tool.out" e "$O/tool.err" &
_follow=$!
# one line for each change of the entries of vlc and of the number of the
# files of its list that exist
perl -e '
	use Time::HiRes qw(time sleep);
	$| = 1;
	my ($entry) = glob("/var/db/pkg/vlc-*");
	open(my $f, "<", "$entry/+CONTENTS") or die;
	my @files = grep { -e } map { chomp; "/usr/local/$_" } grep { !/^[@+]/ && !m{/$} } <$f>;
	my $last = "";
	until (-e "/mnt/follow.stop") {
		my $now = join(" ", (map { s{.*/}{}r } glob("/var/db/pkg/*vlc-*")),
		    scalar(grep { -e } @files), "of", scalar @files);
		print sprintf("RIGWATCH %.3f %s\n", time(), $now) if $now ne $last;
		$last = $now;
		sleep 0.005;
	}
' >"$O/watch.txt" &
_watch=$!
sleep 2
echo "RIGTOOL start"
as_daemon 'pkg_delete -I -v vlc' </dev/null >"$O/tool.out" 2>"$O/tool.err"
_status=$?
echo "RIGTOOL end $_status"
: >/mnt/follow.stop
wait "$_follow"
wait "$_watch"
cat "$O/watch.txt"
end_run 0
