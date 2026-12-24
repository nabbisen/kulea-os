#!/usr/bin/perl
# VT-007, row K-5: the comparison of KOS-ARC-06, section 4.5, item 2, and
# what each process loads.
#   perl restart.pl UPDATED PROCESSES LOADS
# UPDATED: the new names of the updated packages; PROCESSES: "pid comm args"
# of the session, read before the update; LOADS: per process its program and
# the files that ldd(1) lists, read before the update (that is, of the old
# versions).
use strict;
use warnings;
my ($updated, $processes, $loads) = @ARGV;

sub lines { open(my $f, '<', $_[0]) or die "$_[0]: $!"; chomp(my @l = <$f>); return @l; }
# the paths of the files of a package, from pkg_info(1)
sub files {
	my @out;
	for my $line (`pkg_info -L $_[0] 2>/dev/null`) {
		chomp $line;
		push @out, $line if $line =~ m{^/};
	}
	return @out;
}
sub requirers {
	my @out;
	for my $line (`pkg_info -R $_[0] 2>/dev/null`) {
		chomp $line;
		push @out, $line if $line =~ /^\S+-\d\S*$/;
	}
	return @out;
}

# the packages that depend on one, directly or through others
sub all_requirers {
	my %seen;
	my @todo = @_;
	while (my $p = shift @todo) {
		push @todo, grep { !$seen{$_}++ } requirers($p);
	}
	return sort keys %seen;
}
my @updated = lines($updated);
my (%named, %through, %owner, %files_of);
for my $p (@updated) {
	for my $pair ([ \%named, [ $p, requirers($p) ] ], [ \%through, [ $p, all_requirers($p) ] ]) {
		my ($into, $set) = @$pair;
		for my $q (@$set) {
			$files_of{$q} //= [ files($q) ];
			for my $path (@{ $files_of{$q} }) {
				(my $base = $path) =~ s{.*/}{};
				$into->{$base}{$p}++;
			}
		}
	}
	for my $path (files($p)) {
		# compare by the directory and the name without version numbers, so
		# that the file of the old version is found (library versions and the
		# directory names of versioned programs differ)
		(my $key = $path) =~ s/[0-9]+(\.[0-9]+)*/N/g;
		$owner{$key}{$p} = 1;
	}
}
print "updated packages: ", scalar(@updated), "\n";

my %uses;
my $current;
for my $line (lines($loads)) {
	if ($line =~ /^  loads: (\S+)/) {
		(my $key = $1) =~ s/[0-9]+(\.[0-9]+)*/N/g;
		$uses{$current}{$_} = 1 for keys %{ $owner{$key} || {} };
	} elsif ($line =~ /^(\d+) /) {
		$current = $1;
	}
}

print "pid\tcomm\tnamed by the rule, direct dependents (updated package)\t",
    "named with dependents of dependents\tloads files of (ldd)\n";
for my $line (lines($processes)) {
	my ($pid, $comm) = split ' ', $line;
	my $n = join(' ', sort keys %{ $named{$comm} || {} });
	my $t = join(' ', sort keys %{ $through{$comm} || {} });
	my $u = join(' ', sort keys %{ $uses{$pid} || {} });
	print "$pid\t$comm\t", ($n || '-'), "\t", ($t || '-'), "\t", ($u || '-'), "\n";
}
