#!/bin/sh
# VT-032, step 2, WP-9: play a tone, and try a recording. Runs as root in the
# guest; 87-audio.py delivers and starts it (design rule 1), with an audio
# device whose output QEMU writes to a file of the host.
#
# 1. The audio device: the driver in the message buffer, audioctl(8).
# 2. perl(1) of the base system writes /tmp/tone.wav: a sine tone of
#    FREQUENCY Hz, LENGTH seconds, 48000 samples each second, 16 bits,
#    one channel.
# 3. aucat(1) plays it through sndiod(8), the sound server of the base
#    system. A playback that has not ended after LIMIT seconds is ended
#    (with the devices AC97 and ES1370 it did not end, O-47). Then the
#    interrupt counts of the devices (vmstat -i) and the counters of
#    audioctl(8).
# 4. aucat records for 3 seconds into /tmp/record.wav. The program prints the
#    size of the recording and its largest sample value.
#
# All output goes to the serial port, between "=== guest-tone begin" and
# "=== guest-tone end STATUS".

exec >/dev/cua00 2>&1
echo "=== guest-tone begin"
FREQUENCY=1000
LENGTH=3
LIMIT=30

echo "--- audio devices in the message buffer of the start"
grep -E '^(azalia|auich|ac97|eap|uaudio|audio)[0-9]' /var/run/dmesg.boot
echo "--- audioctl"
audioctl 2>&1
echo "--- sndiod"
rcctl check sndiod 2>&1

echo "--- tone: $FREQUENCY Hz, $LENGTH s"
perl -e '
	my ($f, $s, $rate) = @ARGV;
	my $n = $s * $rate;
	my $data = pack("s<*", map { int(12000 * sin(2 * 3.14159265358979 * $f * $_ / $rate)) } 0 .. $n - 1);
	print "RIFF", pack("V", 36 + length $data), "WAVEfmt ",
	    pack("VvvVVvv", 16, 1, 1, $rate, $rate * 2, 2, 16),
	    "data", pack("V", length $data), $data;
' "$FREQUENCY" "$LENGTH" 48000 >/tmp/tone.wav
ls -l /tmp/tone.wav
echo "--- interrupts before playing"
vmstat -i | grep -E 'auich|eap|uaudio|xhci'
echo "RIGTONE start"
aucat -i /tmp/tone.wav &
pid=$!
n=0
while kill -0 "$pid" 2>/dev/null && [ "$n" -lt "$LIMIT" ]; do
	sleep 1
	n=$((n + 1))
done
if kill -0 "$pid" 2>/dev/null; then
	echo "RIGTONE aucat still running after $LIMIT s: ended"
	kill "$pid"
fi
wait "$pid"
status=$?
echo "RIGTONE end $status after about $n s"
echo "--- interrupts after playing"
vmstat -i | grep -E 'auich|eap|uaudio|xhci'
echo "--- audioctl after playing"
audioctl play.bytes play.errors 2>&1

echo "--- recording, 3 s"
aucat -o /tmp/record.wav &
pid=$!
sleep 3
kill -INT "$pid"
wait "$pid"
echo "aucat ended with status $?"
ls -l /tmp/record.wav 2>&1
perl -e '
	local $/; open(my $fh, "<", $ARGV[0]) or die "no recording\n"; binmode $fh;
	my $d = <$fh>; my $i = index($d, "data");
	die "no data part\n" if $i < 0;
	my @s = unpack("s<*", substr($d, $i + 8));
	my $max = 0; for (@s) { my $a = abs $_; $max = $a if $a > $max }
	printf "RIGRECORD %d samples, largest value %d\n", scalar @s, $max;
' /tmp/record.wav 2>&1
echo "=== guest-tone end $status"
