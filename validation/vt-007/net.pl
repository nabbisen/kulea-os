#!/usr/bin/perl
# VT-007: the bytes that the guest received for each request to the service of
# the rig, from a capture of tcpdump(8) on the interface of the guest.
#
#   perl net.pl CAPTURE
#
# The log of the service of the rig holds the requests and no sizes. The
# service answers one request for each connection (serve.py), so the bytes of
# one connection from the service are the answer to its request: the header of
# the answer and the content, as far as they arrived. A retransmitted segment
# is counted once. One line for each connection, in the order of the first
# request: the bytes received, and the request line. The last line is the sum.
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
    my ($sport, $dport, $seq) = unpack('n n N', $tcp);
    my $off = (ord(substr($tcp, 12, 1)) >> 4) * 4;
    my $flags = ord(substr($tcp, 13, 1));
    my $length = $total - $ihl - $off;
    my $from_service = $src eq '10.0.2.100';
    my $key = $from_service ? "$dport" : "$sport";
    # A SYN from the guest starts a new connection on its port.
    if (!$from_service && ($flags & 0x02) && !($flags & 0x10)) {
        my $c = { request => '-', seen => {}, bytes => 0 };
        push @order, $c;
        $conn{$key} = $c;
        next;
    }
    my $c = $conn{$key} or next;
    next if $length <= 0;
    if ($from_service) {
        # The segment covers the sequence numbers seq to seq+length-1.
        my $end = $c->{seen}{$seq} // 0;
        if ($length > $end) {
            $c->{bytes} += $length - $end;
            $c->{seen}{$seq} = $length;
        }
    } elsif ($c->{request} eq '-') {
        my $data = substr($tcp, $off, $length);
        $c->{request} = $1 if $data =~ /\A((?:GET|HEAD) [!-~]+)/;
    }
}

my ($sum, $count) = (0, 0);
for my $c (@order) {
    next if $c->{request} =~ m{ /(?:vt-007-mark|rig)/};
    print "$c->{bytes}\t$c->{request}\n";
    $sum += $c->{bytes};
    $count++;
}
print "sum: $sum bytes in $count connections\n";
