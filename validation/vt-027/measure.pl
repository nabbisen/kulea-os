#!/usr/bin/perl
# VT-027: measurement of the objects of an installed OpenBSD system.
#
# This program runs in the guest, as root, with the perl of the base system.
# It reports facts. It knows no reference and decides no result: the host
# compares (H-001-03, section 5, design rule 1).
#
#   perl measure.pl LABEL
#       every object of every local filesystem (type ffs that mount(8)
#       lists). Symbolic links are not followed, and a walk does not leave its
#       filesystem.
#   perl measure.pl --tree DIR LISTFILE LABEL
#       the objects that LISTFILE names, one path per line relative to DIR,
#       as the files of an extracted archive. Used for the base patches.
#
# Output, on standard output: the line "=== measurement begin LABEL", the
# records of validation/vt-027/records.py (fields separated by one space),
# the line "=== measurement end", and then the two lines "lines N" and
# "sha256 HEX": the number of the lines between the markers and the SHA-256
# of those lines, each ended by a newline.
#
# A line that begins with "#" is a note. A line that begins with "x" carries
# the content of a small file named in @CARRY: "x PATH CONTENT", both encoded.
# A line that begins with "v" carries a value that a base tool reports:
# "v NAME VALUE", where VALUE is encoded and "-" stands for an empty value.
# The values are the first line of kern.version and the SHA-256 of the three
# files that pwd_mkdb(8) makes from /etc/master.passwd in a temporary
# directory (removed afterwards, after the walk).

use strict;
use warnings;
use Digest::SHA;
use Fcntl qw(:mode);

$| = 1;

# Files whose content the host needs for a check of a rule. Small files only.
my @CARRY = (
    '/var/db/kernel.SHA256',
    '/etc/master.passwd',
    '/etc/passwd',
    '/etc/group',
    '/etc/motd',
);

my $sha = Digest::SHA->new(256);
my $count = 0;

sub encode {
    my ($raw) = @_;
    $raw =~ s/([^\x21-\x5b\x5d-\x7e])/sprintf("\\%03o", ord($1))/ge;
    return $raw;
}

sub emit {
    my ($line) = @_;
    print $line, "\n";
    $sha->add($line . "\n");
    $count++;
}

sub sha256_of {
    my ($path) = @_;
    open(my $fh, '<:raw', $path) or return undef;
    my $d = Digest::SHA->new(256);
    $d->addfile($fh);
    close($fh);
    return $d->hexdigest;
}

# Report one object. $shown is the path that is written, $real the path that
# is read. Returns the result of lstat, or nothing.
sub report {
    my ($shown, $real) = @_;
    my @st = lstat($real);
    unless (@st) {
        emit('# vanished ' . encode($shown));
        return;
    }
    my $m = $st[2];
    my ($type, $size, $hash, $target, $rdev) = ('?', '-', '-', '-', '-');
    if (S_ISREG($m)) {
        $type = 'f';
        $size = $st[7];
        $hash = sha256_of($real);
        unless (defined $hash) {
            emit('# unreadable ' . encode($shown));
            return @st;
        }
    } elsif (S_ISDIR($m)) {
        $type = 'd';
    } elsif (S_ISLNK($m)) {
        $type = 'l';
        my $t = readlink($real);
        $target = defined $t ? (length $t ? encode($t) : '-') : '-';
    } elsif (S_ISCHR($m) || S_ISBLK($m)) {
        $type = S_ISCHR($m) ? 'c' : 'b';
        my $r = $st[6];
        $rdev = sprintf('%d:%d', ($r >> 8) & 0xff,
            ($r & 0xff) | (($r & 0xffff0000) >> 8));
    } elsif (S_ISFIFO($m)) {
        $type = 'p';
    } elsif (S_ISSOCK($m)) {
        $type = 's';
    }
    emit(join(' ', $type, encode($shown), sprintf('%04o', $m & 07777),
        $st[4], $st[5], $size, $hash, $target, $rdev));
    return @st;
}

# Walk the tree below $path, which is on the device $dev.
sub walk {
    my ($path, $dev) = @_;
    my $dh;
    unless (opendir($dh, $path)) {
        emit('# unreadable directory ' . encode($path));
        return;
    }
    my @names = sort grep { $_ ne '.' && $_ ne '..' } readdir($dh);
    closedir($dh);
    for my $name (@names) {
        my $child = $path eq '/' ? "/$name" : "$path/$name";
        my @st = lstat($child);
        unless (@st) {
            emit('# vanished ' . encode($child));
            next;
        }
        if (S_ISDIR($st[2]) && $st[0] != $dev) {
            # The root of another filesystem. A local one is walked on its
            # own; another one is noted and left out.
            emit('# other device ' . encode($child));
            next;
        }
        report($child, $child);
        walk($child, $dev) if S_ISDIR($st[2]);
    }
}

sub mount_points {
    my @points;
    open(my $m, '-|', 'mount') or die "mount: $!";
    while (my $line = <$m>) {
        push @points, $1 if $line =~ m{^\S+ on (/\S*) type ffs };
    }
    close($m);
    return @points;
}

sub carry {
    for my $path (@CARRY) {
        open(my $fh, '<:raw', $path) or next;
        local $/;
        my $content = <$fh>;
        close($fh);
        emit('x ' . encode($path) . ' ' . (length $content ? encode($content) : '-'));
    }
}

sub value {
    my ($name, $v) = @_;
    emit('v ' . $name . ' ' . ((defined $v && length $v) ? encode($v) : '-'));
}

# Values of base tools. The temporary directory is made after the walk and
# removed before the end marker.
sub guest_values {
    my $kv = `sysctl -n kern.version`;
    $kv = (split /\n/, $kv)[0];
    value('kern.version', $kv);
    my $dir = "/tmp/vt027-pw.$$";
    if (mkdir($dir, 0700)) {
        if (system('cp', '/etc/master.passwd', "$dir/master.passwd") == 0 &&
            system('pwd_mkdb', '-p', '-d', $dir, 'master.passwd') == 0) {
            for my $f ('pwd.db', 'spwd.db', 'passwd') {
                value("pwd_mkdb.$f", sha256_of("$dir/$f"));
            }
        } else {
            emit('# pwd_mkdb failed');
        }
        unlink glob("$dir/*");
        rmdir($dir);
    } else {
        emit('# no temporary directory');
    }
}

my ($label, $tree, $list);
if (@ARGV == 4 && $ARGV[0] eq '--tree') {
    (undef, $tree, $list, $label) = @ARGV;
} elsif (@ARGV == 1) {
    $label = $ARGV[0];
} else {
    die "usage: measure.pl LABEL | measure.pl --tree DIR LISTFILE LABEL\n";
}

print "=== measurement begin $label\n";
if (defined $tree) {
    open(my $lf, '<', $list) or die "$list: $!";
    while (my $name = <$lf>) {
        chomp $name;
        $name =~ s{^\./}{};
        $name =~ s{/$}{};
        next if $name eq '' || $name eq '.';
        report('/' . $name, "$tree/$name");
    }
    close($lf);
} else {
    for my $mp (sort(mount_points())) {
        my @st = report($mp, $mp);
        next unless @st;
        walk($mp, $st[0]);
    }
    carry();
    guest_values();
}
print "=== measurement end\n";
printf "lines %d\n", $count;
printf "sha256 %s\n", $sha->hexdigest;
