#!/usr/bin/perl
# VT-007, second part: sends what a tool writes into its output files to the
# standard output of the job, which is the serial port, as it is written. The
# tool itself keeps the conditions of a run: it writes into files.
#
#   perl follow.pl STOPFILE TAG FILE [TAG FILE...]
#
# Each new piece of FILE is one line:
#   RIGOUT TAG GUESTTIME TEXT
# GUESTTIME is the clock of the guest in seconds, TEXT the piece with every
# byte that is not printable ASCII, and the backslash, as \ooo. A line that
# the tool has not ended yet is sent as far as it is. The program ends after
# it has read the files once more when STOPFILE exists.

use strict;
use warnings;
use Time::HiRes qw(time sleep);

my $stop = shift @ARGV;
my @files;
while (@ARGV) {
    my ($tag, $path) = splice(@ARGV, 0, 2);
    push @files, { tag => $tag, path => $path, at => 0 };
}
$| = 1;

sub look {
    for my $f (@files) {
        my $size = -s $f->{path};
        next unless defined $size;
        $f->{at} = 0 if $size < $f->{at};
        next if $size == $f->{at};
        open(my $h, '<:raw', $f->{path}) or next;
        seek($h, $f->{at}, 0);
        my $got = read($h, my $data, $size - $f->{at});
        close($h);
        next unless $got;
        $f->{at} += $got;
        while (length $data) {
            my $piece = substr($data, 0, 160, '');
            $piece =~ s/([^\x20-\x5b\x5d-\x7e])/sprintf("\\%03o", ord($1))/ge;
            syswrite(STDOUT, sprintf("RIGOUT %s %.3f %s\n", $f->{tag}, time(), $piece));
        }
    }
}

until (-e $stop) {
    look();
    sleep(0.005);
}
look();
