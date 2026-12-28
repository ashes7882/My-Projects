"""Puts the recordings into the game: python make.py  (needs ffmpeg and numpy)

lines.json says who says what. A line is either just its words (nobody has recorded it yet: it is shown, not heard) or
  {"text": ..., "file": "nim/no-refunds.mp3"}   the recording, in given/
  "lead":  where in the recording the word is that should land on the blow, in seconds (for the shout in an ultimate)
  "parts": [[seconds, words], ...]              when the words on screen should change half way
Lines under "waiting" are written but not used until they have been recorded.
Nothing is done to a recording except trimming the silence and setting the volume: pitch bending and squeezing make people sound like robots.
"""
import json, os, subprocess, base64, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SR = 44100; D = json.load(open(HERE + '/lines.json'))['lines']; LOUD = 0.158

def take(L):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', HERE + '/given/' + L['file'], '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.int16) / 32768
    e = np.convolve(np.abs(a), np.ones(882) / 882, 'same'); on = np.where(e > 0.02 * e.max())[0]; i, j = max(0, on[0] - int(0.03 * SR)), min(len(a), on[-1] + int(0.10 * SR)); a = a[i:j].copy(); a[:200] *= np.linspace(0, 1, 200); n = int(0.06 * SR); a[-n:] *= np.linspace(1, 0, n)
    speech = a[np.abs(a) > 0.02]; g = min(LOUD / np.sqrt((speech ** 2).mean()), 0.95 / np.abs(a).max()); a = a * g
    m = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '112k', '-f', 'mp3', '-'], input=(a * 32767).astype(np.int16).tobytes(), capture_output=True, check=True).stdout
    t = i / SR; return [L['text'], round(len(a) / SR, 2), base64.b64encode(m).decode(), round(max(0, L.get('lead', t) - t), 2), [[round(max(0, s - t), 2), w] for s, w in L.get('parts', [])]], 20 * np.log10(g)

V, n, quiet, size = {}, 0, 0, 0
for key, K in D.items():
    V[key] = {'who': K['who']}
    for part in ('say', 'a', 'b', 'c'):
        for L in K.get(part, []):
            if isinstance(L, str): V[key].setdefault(part, []).append([L, round(0.5 + 0.055 * len(L), 2), '']); quiet += 1; continue
            r, g = take(L); V[key].setdefault(part, []).append(r); n += 1; size += len(r[2]) * 3 // 4; print(f"{L['file']:34} {r[1]:.2f}s  volume {g:+.1f} dB  {L['text']}")
open(HERE + '/../../js/kept/voices.js', 'w').write('// What everybody says when they attack: [words, seconds, mp3, where the blow falls, parts]. Made by tools/voice/make.py from tools/voice/lines.json.\nwindow.VOICES = ' + json.dumps(V, separators=(',', ':')) + ';\n')
print(n, 'recorded,', quiet, 'still to record;', size // 1024, 'KB')
