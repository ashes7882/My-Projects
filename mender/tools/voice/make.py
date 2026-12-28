"""Records every line in lines.json and packs them into js/kept/voices.js.

    WORK=<folder> python make.py record nim soot     each line eight ways; the liveliest take that is understood is kept
    WORK=<folder> python make.py pack                all the chosen takes, as small mp3s, into the game

WORK holds kokoro.onnx and voices.bin (github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0; model and voices are
Apache 2.0) and asr/ (github.com/k2-fsa/sherpa-onnx, release asr-models, whisper-base.en). Needs: kokoro-onnx, sherpa-onnx,
praat-parselmouth, scipy, lameenc. Nothing of these ends up in the game, only the recordings.
"""
import sys, os, json, base64, re, difflib, numpy as np, warnings; warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get('WORK', '.'); SR = 24000; D = json.load(open(HERE + '/lines.json')); OUT = W + '/takes/'; os.makedirs(OUT, exist_ok=True)
letters = lambda t: re.sub('[^a-z]', '', t.lower())
loudly = lambda t: '!' in t

def booth():
    import onnxruntime as ort, sherpa_onnx; from kokoro_onnx import Kokoro
    o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get('THREADS', '1')); K = Kokoro.from_session(ort.InferenceSession(W + '/kokoro.onnx', o, providers=['CPUExecutionProvider']), W + '/voices.bin'); A = W + '/asr/base.en-'
    R = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=A + 'encoder.int8.onnx', decoder=A + 'decoder.int8.onnx', tokens=A + 'tokens.txt', num_threads=1, language='en', task='transcribe'); return K, R

def heard(R, a):
    from scipy.signal import resample_poly
    x = np.concatenate([np.zeros(4000), resample_poly(a, 2, 3), np.zeros(9000)]).astype(np.float32); s = R.create_stream(); s.accept_waveform(16000, x); R.decode_stream(s); return s.result.text.strip()

def trim(a, floor=0.012):
    e = np.convolve(np.abs(a), np.ones(240) / 240, 'same'); i = np.where(e > floor * max(1e-6, e.max()) * 4)[0]; a = a[max(0, i[0] - 360):i[-1] + 1400].copy() if len(i) else a; n = min(len(a) // 4, 900); a[:96] *= np.linspace(0, 1, 96); a[-n:] *= np.linspace(1, 0, n) ** 1.5; return a

def tune(a, c, up):
    import parselmouth; from parselmouth.praat import call
    s = parselmouth.Sound(a, SR); p = s.to_pitch(0.01, 60, 700).selected_array['frequency']; p = p[p > 0]; med = float(np.median(p)) if len(p) else 200.0
    return call(s, 'Change gender', 60, 700, c['size'], med * c['pitch'] * up, c['range'], 1.0).values[0]

def range_of(a):
    import parselmouth
    p = parselmouth.Sound(a, SR).to_pitch(0.01, 60, 700).selected_array['frequency']; p = p[p > 0]; m = np.median(p) if len(p) else 1; p = p[(p > 0.6 * m) & (p < 1.8 * m)]; return (12 * np.log2(np.percentile(p, 95) / np.percentile(p, 6)), len(p) * 0.01) if len(p) > 6 else (0, 0)

def shape(a, c, loud):
    from scipy.signal import butter, sosfilt, sosfiltfilt
    f = lambda x, lo, hi, k: sosfilt(butter(k, [lo, hi], 'band', fs=SR, output='sos'), x)
    if c.get('beast'): # something very large: a second voice an octave under the first, and gravel
        import parselmouth; from parselmouth.praat import call
        s = parselmouth.Sound(a, SR); p = s.to_pitch(0.01, 50, 500).selected_array['frequency']; p = p[p > 0]; m = float(np.median(p)) if len(p) else 130; low = call(s, 'Change gender', 50, 500, 0.80, m * 0.55, 1.0, 1.0).values[0]; n = min(len(a), len(low)); t = np.arange(n) / SR; a = a[:n] + 0.45 * low[:n] * (1 + 0.45 * np.sin(2 * np.pi * 31 * t)); a = a / max(1e-6, np.abs(a).max())
    a = sosfiltfilt(butter(2, 55 if c.get('beast') else 95, 'high', fs=SR, output='sos'), a); a = a + (0.9 if loud else 0.35) * f(a, 2300, 5200, 1) # a raised voice is a brighter one
    e = np.sqrt(np.maximum(1e-9, sosfiltfilt(butter(1, 14, 'low', fs=SR, output='sos'), a * a))); e = np.maximum(e, 0.02 * e.max()); a = a * (e / e.max()) ** (-0.45 if loud else -0.30); a = a / np.abs(a).max(); a = np.tanh(a * (1.9 if loud else 1.2)); a = trim(a)
    q = np.abs(a); act = a[np.convolve(q, np.ones(480) / 480, 'same') > 0.05]; a = a * (0.215 if loud else 0.165) / max(1e-6, np.sqrt((act ** 2).mean())); m = np.abs(a).max(); return a if m < 0.97 else np.tanh(a / m * 1.5) / np.tanh(1.5) * 0.97

def record(who):
    K, R = booth(); import soundfile as sf
    for key, L in D['lines'].items():
        if L['who'] not in who: continue
        c = D['cast'][L['who']]; mix = c['mix']; v = sum(w * K.get_voice_style(n) for n, w in mix.items()) / sum(mix.values())
        for part in ('say', 'a', 'b', 'c'):
            for i, text in enumerate(L.get(part, [])):
                old = OUT + f'{key}-{part}{i}.json'
                if os.path.exists(old) and json.load(open(old))['text'] == text: continue # already in the can
                loud = loudly(text); T = []
                for roll, sp in ((0, 1), (4, 1), (9, 1.05), (15, 0.96), (22, 1), (32, 1.04), (44, 0.98), (60, 1)):
                    a, _ = K.create(text, voice=np.roll(v, -roll, axis=0).astype(np.float32), speed=c['speed'] * sp * (0.80 if part == 'c' else 1), lang=c['lang']); a = trim(a.astype(np.float64)); r, voiced = range_of(a)
                    T.append(((min(r, 17) if loud and not c.get('calm') else -abs(r - 7)) - 3 * max(0, len(a) / SR - 1.9), a, r, roll))
                T.sort(key=lambda t: -t[0]); best = None
                for k, (sc, a, r, roll) in enumerate(T):
                    b = shape(tune(a, c, (1.17 if part == 'c' else 1.10) if loud and not c.get('calm') else 1.0), c, loud); h = heard(R, b); ok = difflib.SequenceMatcher(None, letters(text), letters(h)).ratio()
                    if best is None or ok > best[0] + 0.08: best = (ok, b, h, r, roll)
                    if best[0] > 0.86 or (k >= 4 and best[0] > 0.7): break
                ok, b, h, r, roll = best; sf.write(OUT + f'{key}-{part}{i}.wav', b, SR); json.dump({'text': text, 'heard': h, 'ok': round(ok, 2), 'len': round(len(b) / SR, 2)}, open(OUT + f'{key}-{part}{i}.json', 'w')); print(f"{L['who']:7}{key:14}{part}{i} {len(b)/SR:.2f}s range {r:4.1f} take {roll:2} {ok:.2f}  {text}  <<{h}>>", flush=True)

def pack():
    import lameenc, soundfile as sf
    V, n, size = {}, 0, 0
    for key, L in D['lines'].items():
        V[key] = {'who': L['who']}
        for part in ('say', 'a', 'b', 'c'):
            for i, text in enumerate(L.get(part, [])):
                a, _ = sf.read(OUT + f'{key}-{part}{i}.wav'); e = lameenc.Encoder(); e.set_bit_rate(56); e.set_in_sample_rate(SR); e.set_channels(1); e.set_quality(2); e.silence(); m = bytes(e.encode((a * 32767).astype(np.int16).tobytes()) + e.flush()); V[key].setdefault(part, []).append([re.sub(r'\b([A-Z]{2,})\b', lambda w: w.group(1), text), round(len(a) / SR, 2), base64.b64encode(m).decode()]); n += 1; size += len(m)
    open(HERE + '/../../js/kept/voices.js', 'w').write('// What everybody says when they attack: [words, seconds, mp3]. Made by tools/voice/make.py from tools/voice/lines.json.\nwindow.VOICES = ' + json.dumps(V, separators=(',', ':')) + ';\n'); print(n, 'lines', round(size / 1024), 'KB')

if __name__ == '__main__': record(sys.argv[2:]) if sys.argv[1] == 'record' else pack()
