#!/usr/bin/perl
# VT-007, second part, control runs only: when the files of each item were
# written, by the clock of the guest, so that a point can be placed between
# two events that the rig observes. It reads and changes nothing else.
#
#   perl times.pl TOOL STAMPFILE
#
# syspatch   for each patch with a rollback archive: the time of the archive,
#            and the first and last time of the files that the archive names
# pkg_add    for each package entry that is newer than STAMPFILE: the time of
#            the entry, and the first and last time of the files of its list
# fw_update  the same for the firmware entry and /etc/firmware

use strict;
use warnings;
use Time::HiRes ();

my ($tool, $stamp) = @ARGV;
my $from = (Time::HiRes::stat($stamp))[9];

# the time of the last change of the inode, with fractions
sub changed {
    my @s = Time::HiRes::lstat($_[0]);
    return @s ? $s[10] : undef;
}

sub span {
    my ($label, $own, @files) = @_;
    my @times = sort { $a <=> $b } grep { defined } map { changed($_) } @files;
    printf "%s entry %s files %d first %s last %s\n", $label,
        defined $own ? sprintf('%.3f', $own) : '-', scalar @times,
        @times ? sprintf('%.3f', $times[0]) : '-',
        @times ? sprintf('%.3f', $times[-1]) : '-';
    # each time, with the number of files of that time (a file that the relink
    # writes again at the end of a run stands apart)
    my %at;
    $at{ sprintf('%.2f', $_) }++ for @times;
    print "$label at ", join(' ', map { "$_:$at{$_}" } sort keys %at), "\n" if %at;
}

if ($tool eq 'syspatch') {
    for my $dir (sort glob('/var/syspatch/80-*')) {
        my $archive = "$dir/rollback.tgz";
        next unless -f $archive;
        open(my $tar, '-|', 'tar', '-tzf', $archive) or die "tar: $!";
        my @files;
        while (my $name = <$tar>) {
            chomp $name;
            $name =~ s{^\./}{};
            push @files, "/$name" if length $name && -f "/$name";
        }
        close($tar);
        (my $patch = $dir) =~ s{.*/80-}{};
        span("patch $patch", changed($archive), @files);
    }
} else {
    for my $entry (sort glob('/var/db/pkg/*')) {
        my $own = changed($entry);
        next unless defined $own && $own > $from;
        my ($cwd, @files) = ('/usr/local');
        if (open(my $list, '<', "$entry/+CONTENTS")) {
            while (my $line = <$list>) {
                chomp $line;
                if ($line =~ /^\@cwd (.*)/) { $cwd = $1 }
                elsif ($line =~ /^\@(?:bin|lib|so|static-lib|static-pie|man|info|shell|rcscript|font) (.*)/) {
                    push @files, $1 =~ m{^/} ? $1 : "$cwd/$1";
                } elsif ($line !~ /^\@/ && $line !~ m{/$} && $line !~ /^\+/) {
                    push @files, $line =~ m{^/} ? $line : "$cwd/$line";
                }
            }
            close($list);
        }
        (my $name = $entry) =~ s{.*/}{};
        span("package $name", $own, @files);
    }
}
