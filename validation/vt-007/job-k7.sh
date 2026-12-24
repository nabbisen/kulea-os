#!/bin/sh
# VT-007, row K-7: the package portslist, its size, and its index compared
# with index.txt of the package directory, by name and version.
DIR=$1
DEVICE=$2
. "$DIR/job-lib.sh"
. "$DIR/lib7.sh"
begin_run
wait_relink
echo "=== row K-7"
net_inv k7-install 'pkg_add -I -x portslist'
inv k7-size 'pkg_info -s portslist'
ls -l /usr/local/share/ports-INDEX /usr/local/share/sqlports.list | tee "$O/k7-files.txt"
ftp -Vo /mnt/index.txt "$SERVICE/pub/OpenBSD/8.0/packages/amd64/index.txt" >/dev/null 2>&1 || end_run 1
head -3 /usr/local/share/ports-INDEX >"$O/k7-ports-head.txt"
cat >/mnt/compare.pl <<'PL'
use strict;
use warnings;
sub stem_version { return $_[0] =~ /^(.*?)-(\d[^-]*)((?:-.*)?)$/ ? ("$1$3", $2) : ($_[0], '') }
my (%index, %ports);
open(my $f, '<', '/mnt/index.txt') or die;
while (<$f>) { $index{$1} = 1 if /(\S+)\.tgz\s*$/ }
open(my $g, '<', '/usr/local/share/ports-INDEX') or die;
while (<$g>) { chomp; my ($n) = split /\|/; $ports{$n} = 1 if $n }
my (%si, %sp);
push @{ $si{ (stem_version($_))[0] } }, (stem_version($_))[1] for keys %index;
push @{ $sp{ (stem_version($_))[0] } }, (stem_version($_))[1] for keys %ports;
my @equal = grep { $ports{$_} } keys %index;
printf "names in index.txt: %d\nnames in ports-INDEX: %d\nequal (name and version): %d\n",
    scalar(keys %index), scalar(keys %ports), scalar(@equal);
my @only_i = sort grep { !$sp{$_} } keys %si;
my @only_p = sort grep { !$si{$_} } keys %sp;
my @differ = sort grep { $sp{$_} && join(' ', sort @{ $si{$_} }) ne join(' ', sort @{ $sp{$_} }) } keys %si;
printf "only in index.txt: %d\nonly in ports-INDEX: %d\ndifferent version: %d\n",
    scalar(@only_i), scalar(@only_p), scalar(@differ);
print "--- only in index.txt\n", map({ "$_ @{ $si{$_} }\n" } @only_i);
print "--- only in ports-INDEX\n", map({ "$_ @{ $sp{$_} }\n" } @only_p);
print "--- different version (index.txt / ports-INDEX)\n", map({ "$_ @{ $si{$_} } / @{ $sp{$_} }\n" } @differ);
PL
perl /mnt/compare.pl >"$O/k7-compare.txt"
head -12 "$O/k7-compare.txt"
end_run 0
