"""Chatterbox voice-clone TTS (run with the Chatterbox venv python).
Usage: python tts_cb.py lines.json OUTDIR VOICE_WAV
Settings from the apni-awaaz repo: exaggeration 0.5, cfg 0.3, then atempo 1.1.
Writes OUTDIR/voice_raw.wav (24 kHz mono) and OUTDIR/segments.json like tts.py.
"""
import json, subprocess, sys, tempfile, os
import numpy as np, soundfile as sf, torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS
torch.set_num_threads(os.cpu_count() or 2)
lines = json.load(open(sys.argv[1])); out = sys.argv[2]; ref = sys.argv[3]
m = ChatterboxTTS.from_pretrained(device="cpu")
SR = 24000; gap = int(0.32 * SR); parts = [np.zeros(int(0.35 * SR), np.float32)]; t = 0.35; seg = []
tmp = tempfile.mkdtemp()
for i, (sid, txt) in enumerate(lines):
    w = m.generate(txt, audio_prompt_path=ref, exaggeration=0.5, cfg_weight=0.3)
    raw = f"{tmp}/l{i}.wav"; fast = f"{tmp}/f{i}.wav"
    ta.save(raw, w, m.sr)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'atempo=1.1', '-ar', str(SR), '-ac', '1', fast], check=True)
    a, _ = sf.read(fast, dtype='float32')
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz): a = a[max(0, nz[0] - 240):nz[-1] + 480]
    d = len(a) / SR
    seg.append({'id': sid, 'text': txt, 'start': round(t, 3), 'end': round(t + d, 3)})
    parts += [a, np.zeros(gap, np.float32)]; t += d + gap / SR
    print(sid, round(d, 2), flush=True)
y = np.concatenate(parts)
sf.write(out + '/voice_raw.wav', y, SR)
json.dump(seg, open(out + '/segments.json', 'w'), indent=1)
print(round(len(y) / SR, 2))
