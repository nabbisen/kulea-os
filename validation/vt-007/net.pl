#!/usr/bin/perl
# VT-007: the bytes that the guest received for each request to the service of
# the rig, from a capture of tcpdump(8) on the interface of the guest.
#
#   perl net.pl CAPTURE
#
# The log of the service of the rig holds the requests and no sizes. The
# service answers one request for each connection (serve.py), so the bytes of
# one connection from the service are the answer to its request: the header of
# the answer and the content, as far as they arrived. They are taken from the
# sequence numbers, not added up over the captured segments: the capture loses
# packets under load, and a lost segment would lower a sum. One line for each
# connection, in the order of the first request: the bytes received, and the
# request line. The last line is the sum. A connection of which no request was
# captured has "-" for its line.
#
# The capture is the format of libpcap; the link type of vio(4) is Ethernet.

use strict;
use warnings;

my $file = shift or die "usage: net.pl CAPTURE\n";
open(my $f, '<:raw', $file) or die "$file: $!";
read($f, my $head, 24) == 24 or die "no capture\n";
my $magic = unpack('L', $head);
my $swap = $magic == 0xa1b2c3d4 ? 0 : $magic == 0xd4c3b2a1 ? 1 : die "not a capture\n";

my (%conn, @order);

# the highest sequence number known to have arrived, modulo 2^32
sub note_end {
    my ($c, $end) = @_;
    $c->{end} = $end if !defined $c->{end} || ($end - $c->{end}) % 2**32 < 2**31;
}
while (read($f, my $record, 16) == 16) {
    my (undef, undef, $caplen) = unpack($swap ? 'N4' : 'L4', $record);
    read($f, my $packet, $caplen) == $caplen or last;
    next if length($packet) < 54 || unpack('n', substr($packet, 12, 2)) != 0x0800;
    my $ip = substr($packet, 14);
    my $ihl = (ord($ip) & 0x0f) * 4;
    next if ord(substr($ip, 9, 1)) != 6;
    my $total = unpack('n', substr($ip, 2, 2));
    my ($src, $dst) = (join('.', unpack('C4', substr($ip, 12, 4))), join('.', unpack('C4', substr($ip, 16, 4))));
    my $tcp = substr($ip, $ihl);
    my ($sport, $dport, $seq, $ack) = unpack('n n N N', $tcp);
    my $off = (ord(substr($tcp, 12, 1)) >> 4) * 4;
    my $flags = ord(substr($tcp, 13, 1));
    my $length = $total - $ihl - $off;
    my $from_service = $src eq '10.0.2.100';
    my $key = $from_service ? "$dport" : "$sport";
    # A SYN from the guest starts a new connection on its port. A packet of a
    # port without a connection starts one too: its SYN was lost.
    if ((!$from_service && ($flags & 0x02) && !($flags & 0x10)) || !$conn{$key}) {
        my $c = { request => '-' };
        push @order, $c;
        $conn{$key} = $c;
    }
    my $c = $conn{$key};
    if ($from_service) {
        if ($flags & 0x02) {
            $c->{first} = ($seq + 1) % 2**32;
            next;
        }
        note_end($c, ($seq + $length) % 2**32) if $length > 0;
        $c->{fin} = ($seq + $length + 1) % 2**32 if $flags & 0x01;
        $c->{low} = $seq if $length > 0 && !defined $c->{low};
    } else {
        # What the guest acknowledges has arrived, captured or not.
        if ($flags & 0x10) {
            $c->{first} //= $ack;
            note_end($c, $ack);
        }
        if ($c->{request} eq '-' && $length > 0) {
            my $data = substr($tcp, $off, $length);
            $c->{request} = $1 if $data =~ /\A((?:GET|HEAD) [!-~]+)/;
        }
    }
}

my ($sum, $count) = (0, 0);
for my $c (@order) {
    next if $c->{request} =~ m{ /(?:vt-007-mark|rig)/};
    my $first = $c->{first} // $c->{low};
    my $bytes = 0;
    if (defined $first && defined $c->{end}) {
        $bytes = ($c->{end} - $first) % 2**32;
        # the FIN takes one sequence number and is no byte of the answer
        $bytes-- if defined $c->{fin} && $c->{end} == $c->{fin} && $bytes > 0;
        $bytes = 0 if $bytes >= 2**31;
    }
    next if $bytes == 0 && $c->{request} eq '-';
    print "$bytes\t$c->{request}\n";
    $sum += $bytes;
    $count++;
}
print "sum: $sum bytes in $count connections\n";
