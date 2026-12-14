#!/bin/sh
# VT-015: test in the session: rows A-1 to A-5 and A-7 (A-6 and A-8 are shown
# by facts of the root job). Runs through in_session of job-lib.sh. usage: sh
# test.sh OUTDIR. The tones are files that this test makes: one frequency for
# each program, so that the host reads from audio.wav (what the guest played)
# which program played, in which order. Every wait has its end in its call.
out=$1
py=$(command -v python3 || command -v python3.14)
R=$out/audio.txt
dl=$HOME/Downloads
mkdir -p "$dl"

hostcall() {
	touch "$out/signal-$1"
	n=0
	while [ ! -f "$out/ack-$1" ] && [ "$n" -lt 150 ]; do sleep 1; n=$((n + 1)); done
}
say() { echo "$@" >>"$R"; }
mark() { say "MARK $(date +%s) $*"; }

# tone FILE FREQUENCY SECONDS AMPLITUDE: a 16-bit stereo WAV at 44100 Hz
tone() {
	"$py" - "$1" "$2" "$3" "$4" <<'PY'
import math, struct, sys, wave
name, freq, seconds, amp = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
rate = 44100
w = wave.open(name, "wb")
w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate)
for i in range(int(rate * seconds)):
    v = int(32767 * amp * math.sin(2 * math.pi * freq * i / rate))
    w.writeframes(struct.pack("<hh", v, v))
w.close()
PY
}

n=0
until pgrep -x xfce4-panel >/dev/null || [ "$n" -ge 120 ]; do sleep 1; n=$((n + 1)); done
sleep 10
say "=== the audio device and the sound server"
ls -l /dev/audio0 /dev/audioctl0 2>&1 >>"$R"
sndioctl 2>&1 >>"$R"
ps -axo user,pid,args | grep sndiod | grep -v grep >>"$R"
say "tones: firefox 440 Hz, mpv 523 Hz, vlc 659 Hz, parole 784 Hz, panel test 880 Hz, volume keys 988 Hz"
tone "$dl/tone-ff.wav" 440 12 0.5
tone "$dl/tone-mpv.wav" 523 6 0.5
tone "$dl/tone-vlc.wav" 659 6 0.5
tone "$dl/tone-parole.wav" 784 8 0.5
tone "$dl/tone-panel.wav" 880 45 0.5
tone "$dl/tone-keys.wav" 988 30 0.5
cat >"$dl/tone-ff.html" <<'HTML'
<html><head><title>tone page</title></head><body><p>A tone made by the test.</p>
<audio src="tone-ff.wav" autoplay></audio></body></html>
HTML
cat >"$dl/mic.html" <<'HTML'
<html><head><title>mic: waiting</title></head><body><p>Microphone test.</p>
<script>
navigator.mediaDevices.getUserMedia({audio: true}).then(function (s) {
  document.title = "mic-result: stream with " + s.getAudioTracks().length + " track";
}).catch(function (e) { document.title = "mic-result: " + e.name; });
</script></body></html>
HTML
mkdir -p "$HOME/ffprofile"
cat >"$HOME/ffprofile/user.js" <<'JS'
user_pref("media.autoplay.default", 0);
user_pref("media.autoplay.blocking_policy", 0);
user_pref("media.navigator.permission.disabled", true);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("app.update.auto", false);
user_pref("app.update.enabled", false);
user_pref("browser.aboutwelcome.enabled", false);
JS

# the titles of the windows of the session (xprop reads _NET_WM_NAME, which is UTF-8)
windows() {
	for id in $(xprop -root _NET_CLIENT_LIST 2>/dev/null | sed 's/^[^#]*# //; s/,//g'); do
		xprop -id "$id" _NET_WM_NAME 2>/dev/null | sed 's/^[^=]*= //'
	done
}

say "=== A-1: a page with sound in the browser"
mark ff-start
firefox-esr --no-remote --profile "$HOME/ffprofile" "file://$dl/tone-ff.html" >"$out/firefox-a1.log" 2>&1 &
ff=$!
w=0
until windows | grep -Eqi "mozilla|tone page" || [ "$w" -ge 120 ]; do sleep 2; w=$((w + 2)); done
say "browser window after $w s: $(windows | grep -Ei 'mozilla|tone page' | head -2 | tr '\n' ' ')"
sleep 6
say "sound streams during the playback (sndioctl):"
sndioctl 2>&1 >>"$R"
ps -axo pid,args | grep -E "firefox" | grep -v grep | head -3 | cut -c1-110 >>"$R"
sleep 8
mark ff-end
hostcall capture-firefox
kill $ff 2>/dev/null; sleep 3; pkill -u "$(id -un)" -x firefox-esr 2>/dev/null; pkill -u "$(id -un)" -x firefox 2>/dev/null
sleep 3

say "=== A-2: mpv, vlc, parole"
mark mpv-start
mpv --no-video --really-quiet "$dl/tone-mpv.wav" >"$out/mpv.log" 2>&1 &
p=$!
sleep 3
sndioctl 2>&1 >>"$R"
wait $p
say "mpv status $?"
mark mpv-end
mark vlc-start
cvlc --play-and-exit -vv "$dl/tone-vlc.wav" >"$out/vlc.log" 2>&1 &
p=$!
n=0; while kill -0 $p 2>/dev/null && [ "$n" -lt 40 ]; do sleep 1; n=$((n + 1)); done
kill $p 2>/dev/null
say "vlc ran $n s; audio output module lines:"
grep -iE "aout|sndio" "$out/vlc.log" | head -6 | cut -c1-140 >>"$R"
mark vlc-end
mark parole-start
parole "$dl/tone-parole.wav" >"$out/parole.log" 2>&1 &
p=$!
sleep 5
sndioctl 2>&1 >>"$R"
sleep 6
say "parole processes: $(ps -axo pid,args | grep parole | grep -v grep | head -2 | cut -c1-100 | tr '\n' ' ')"
kill $p 2>/dev/null; pkill -u "$(id -un)" -x parole 2>/dev/null
mark parole-end
sleep 2

say "=== A-3: volume and mute of the panel"
say "sndioctl before: $(sndioctl output.level output.mute 2>&1 | tr '\n' ' ')"
mark panel-start
mpv --no-video --really-quiet "$dl/tone-panel.wav" >"$out/mpv-panel.log" 2>&1 &
p=$!
sleep 6
mark panel-mixer-start
# real pointer events of the host (the usb tablet of the guest): a click on the
# volume control of the panel, the wheel over it, the middle button over it
hostcall panel-click-volume
sleep 2
hostcall capture-volume-popup
say "sndioctl with the popup open: $(sndioctl output.level output.mute 2>&1 | tr '\n' ' ')"
hostcall close-menu-volume
sleep 1
hostcall panel-wheel-down
sleep 2
say "sndioctl after the wheel down (3 steps): $(sndioctl output.level output.mute 2>&1 | tr '\n' ' ')"
hostcall panel-wheel-up
sleep 2
say "sndioctl after the wheel up (3 steps): $(sndioctl output.level output.mute 2>&1 | tr '\n' ' ')"
hostcall panel-middle-1
sleep 2
say "sndioctl after the middle button: $(sndioctl output.level output.mute 2>&1 | tr '\n' ' ')"
hostcall panel-middle-2
sleep 2
say "sndioctl after the middle button again: $(sndioctl output.level output.mute 2>&1 | tr '\n' ' ')"
hostcall panel-right-click
sleep 2
hostcall capture-volume-menu
hostcall close-menu-volume-menu
sleep 1
# the entries of the menu: Properties (does it present the device control?) and
# Run Audio Mixer (does a mixer program of its own open?)
hostcall panel-right-click-2
sleep 2
hostcall panel-menu-properties
sleep 4
hostcall capture-properties
"$py" "$HOME/.rig/in/t-dialog.py" "$out/properties-dialog.txt" >>"$R" 2>&1
say "elements of the dialog of Properties: $(wc -l < "$out/properties-dialog.txt" | tr -d ' ') lines in properties-dialog.txt"
hostcall close-menu-properties
sleep 2
hostcall panel-right-click-3
sleep 2
hostcall panel-menu-run-mixer
sleep 6
hostcall capture-run-mixer
say "after Run Audio Mixer, programs of the user with mixer in the name: $(ps -U "$(id -un)" -o pid,args | grep -i mixer | grep -v grep | cut -c1-100 | tr '\n' ' ')"
say "after Run Audio Mixer, the titles of the windows: $(windows | tr '\n' ' ')"
"$py" "$HOME/.rig/in/t-dialog.py" "$out/run-mixer-dialog.txt" all >>"$R" 2>&1
say "elements after Run Audio Mixer: $(wc -l < "$out/run-mixer-dialog.txt" | tr -d ' ') lines in run-mixer-dialog.txt"
say "all controls of the audio server (sndioctl), to compare with the tracks of the mixer:"
sndioctl 2>&1 | sed 's/=.*//' >>"$R"
# the sound card list and the dialog of the controls of the mixer program
hostcall mixer-card-combo
sleep 2
hostcall capture-card-combo
"$py" "$HOME/.rig/in/t-dialog.py" "$out/card-combo.txt" >>"$R" 2>&1
hostcall close-menu-card-combo
sleep 1
hostcall mixer-select-controls
sleep 3
hostcall capture-select-controls
"$py" "$HOME/.rig/in/t-dialog.py" "$out/select-controls.txt" all >>"$R" 2>&1
hostcall close-menu-select-controls
sleep 2
hostcall mixer-quit
sleep 3
say "after Quit, programs of the user with mixer in the name: $(ps -U "$(id -un)" -o pid,args | grep -i mixer | grep -v grep | cut -c1-100 | tr '\n' ' ')"
mark panel-mixer-end
say "sndioctl after the panel: $(sndioctl output.level output.mute 2>&1 | tr '\n' ' ')"
sleep 6
kill $p 2>/dev/null
mark panel-end
sleep 2

say "=== A-4: what the mixer presents; the device that receives the playback"
say "sndiod: $(ps -axo args | grep '^/usr/bin/sndiod' | head -1) ; flags in rc.conf.local: $(grep sndiod /etc/rc.conf.local 2>&1)"
say "audio devices: $(ls /dev/audio[0-9]* | tr '\n' ' ')"
audioctl -f /dev/audioctl0 name mode 2>&1 >>"$R"

say "=== A-5: the volume keys with the USB audio device"
say "sndioctl before: $(sndioctl output.level output.mute 2>&1 | tr '\n' ' ')"
mark keys-start
mpv --no-video --really-quiet "$dl/tone-keys.wav" >"$out/mpv-keys.log" 2>&1 &
p=$!
sleep 4
hostcall volume-keys-down
say "sndioctl after the keys down: $(sndioctl output.level output.mute 2>&1 | tr '\n' ' ')"
sleep 4
hostcall volume-keys-up
say "sndioctl after the keys up: $(sndioctl output.level output.mute 2>&1 | tr '\n' ' ')"
sleep 4
hostcall volume-key-mute
say "sndioctl after the key mute: $(sndioctl output.level output.mute 2>&1 | tr '\n' ' ')"
sleep 4
kill $p 2>/dev/null
mark keys-end

say "=== A-7: microphone capture in the browser"
record_try() {
	rm -f /tmp/rec.wav
	aucat -o /tmp/rec.wav >/tmp/rec.err 2>&1 &
	r=$!
	sleep 3
	kill $r 2>/dev/null
	wait $r 2>/dev/null
	say "aucat recording, $1: file $(ls -l /tmp/rec.wav 2>&1 | awk '{print $5}') bytes; messages: $(head -2 /tmp/rec.err | tr '\n' ' ')"
	say "aucat recording, $1: bytes that are not zero after the first 100 bytes (the header): $(tail -c +101 /tmp/rec.wav 2>/dev/null | tr -d '\000' | wc -c | tr -d ' ')"
}
say "kern.audio.record: $(sysctl -n kern.audio.record)"
for step in before after; do
	[ "$step" = after ] && { hostcall record-on; say "kern.audio.record after the administrator: $(sysctl -n kern.audio.record)"; }
	firefox-esr --no-remote --profile "$HOME/ffprofile" "file://$dl/mic.html" >"$out/firefox-mic-$step.log" 2>&1 &
	ff=$!
	w=0
	until windows | grep -q "mic-result" || [ "$w" -ge 120 ]; do sleep 2; w=$((w + 2)); done
	say "mic $step: $(windows | grep -i 'mic' | head -2 | tr '\n' ' ')"
	hostcall capture-mic-$step
	kill $ff 2>/dev/null; sleep 3; pkill -u "$(id -un)" -x firefox-esr 2>/dev/null; pkill -u "$(id -un)" -x firefox 2>/dev/null
	sleep 3
	record_try "$step the administrator, kern.audio.record $(sysctl -n kern.audio.record)"
done

say "--- the end of the test"
