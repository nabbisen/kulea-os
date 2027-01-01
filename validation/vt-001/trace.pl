# VT-001: reads the output of "kdump -f FILE" of a run that was traced with
# "ktrace -i -t xX", which records the argument vector and the environment of
# every execve(2) of the invocation and of all its descendants. Runs in the
# guest.
#
# usage: kdump -f FILE | perl trace.pl ARGVS MARKER...
#
# Prints the number of records, and for each MARKER in which records it is
# found, by the name of the program. ARGVS receives the argument vector of
# each execve, one a line, each different line once, with how often it was seen.
use strict;
use warnings;

my $argvs = shift @ARGV;
my @markers = @ARGV;
local $/;
my $text = <STDIN>;
# kdump breaks a long value with a backslash, a new line, and a tab
$text =~ s/\\\n\t//g;

my (%records, %found, %argv);
for my $record (split /^(?=\s*\d+\s+\S)/m, $text) {
	next unless $record =~ /^\s*\d+\s+(.{1,23}?)\s+(ARGS|ENV)\s*\n(.*)/s;
	my ($comm, $type, $body) = ($1, $2, $3);
	$records{$type}++;
	for my $m (@markers) {
		$found{$m}{"$type of $comm"}++ if index($body, $m) >= 0;
	}
	next unless $type eq "ARGS";
	my @args = $body =~ /^\t\[\d+\] = "(.*)"$/mg;
	$argv{join(" ", @args)}++;
}
printf "records of argument vectors: %d\n", $records{ARGS} // 0;
printf "records of environments: %d\n", $records{ENV} // 0;
for my $m (@markers) {
	print "marker $m: ";
	my $f = $found{$m} or do { print "in no record\n"; next };
	print join(", ", map { "$_ ($f->{$_})" } sort keys %$f), "\n";
}
open my $out, ">", $argvs or die "$argvs: $!\n";
print $out "$argv{$_}\t$_\n" for sort keys %argv;
close $out or die "$argvs: $!\n";
