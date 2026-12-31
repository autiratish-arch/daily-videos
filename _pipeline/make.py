#!/usr/bin/env python3
"""Daily affiliate short builder: one command -> 9:16 + 16:9 MP4.
Usage: python3 make.py [--date YYYY-MM-DD] [--work DIR]
Each date gets a different script combo, colour theme, font pair, pattern and title.
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
PY = sys.executable

HOOKS = [
 dict(scene='door', line="We have all walked into a room, and forgot why.", t=["Walked into a room,", "and forgot why?"], w=["walked", "and"]),
 dict(scene='page', line="Reading the same line, again and again.", t=["Reading the same line", "again and again?"], w=["reading", "again"]),
 dict(scene='phone', line="Opened the phone, and forgot what for.", t=["Opened the phone,", "and forgot what for?"], w=["opened", "and"]),
]
PROBS = [
 dict(scene='keys', line="Keys go missing again. A familiar name slips away.", t=["Keys missing again?", "A name slips away?"], w=["keys", "familiar"]),
 dict(scene='work', line="Focus drifts in the middle of work. Plans slip away.", t=["Focus drifting?", "Plans slipping away?"], w=["focus", "plans"]),
]
FOGS = [
 dict(line="Brain fog can make simple days feel hard.", t=["Brain fog?", "Simple days feel hard."], w0="brain", w=["brain", "simple"]),
 dict(line="When the mind feels cloudy, even small tasks feel heavy.", t=["Cloudy mind?", "Small tasks feel heavy."], w0="when", w=["cloudy", "small"]),
]
HABITS = ["That's why more people are adding one simple habit for brain health.",
          "That's why many people are adding one simple habit for brain health."]
FIXED = [("tab", "Just one tablet a day."),
 ("ing", "Made with ingredients like saffron, olive leaf, Ceylon cinnamon, and Sicilian red orange."),
 ("sup", "Made to support memory, focus, and mental clarity."),
 ("clean", "Non GMO. Stimulant free. And not habit forming."),
 ("guar", "Plus, it comes with a sixty day money back guarantee."),
 ("cta", "For more info, check the description and bio.")]

CTA_SCENE = dict(id='cta', line="Want more brain tips? Check the description and bio, for more info.", t=["Want more brain tips?"], w=["want"], top=300, code="")

def th(name, bgA, bgB, acc, deep, ink, ok, pattern, dark=False):
    def mix(a, b, p):
        A = [int(a[i:i+2], 16) for i in (1, 3, 5)]; B = [int(b[i:i+2], 16) for i in (1, 3, 5)]
        return '#' + ''.join(f"{round(x+(y-x)*p):02x}" for x, y in zip(A, B))
    if dark:
        warm = (mix(bgA, acc, .18), bgB); okc = (mix(bgA, ok, .18), bgB); fog = ('#3A4256', '#1A1F33'); sub = '#B8BED0'
    else:
        warm = (mix(acc, '#ffffff', .9), mix(acc, '#ffffff', .62)); okc = (mix(ok, '#ffffff', .9), mix(ok, '#ffffff', .7)); fog = ('#E4E7EB', '#B9C0C9'); sub = '#5B6470'
    return dict(name=name, bgA=bgA, bgB=bgB, acc=acc, deep=deep, ink=ink, ok=ok, pattern=pattern, dark=dark,
                warmA=warm[0], warmB=warm[1], okA=okc[0], okB=okc[1], fogA=fog[0], fogB=fog[1], sub=sub)
THEMES = [
 th('Orange Cream', '#FFFDF8', '#FBE7CF', '#E8792B', '#1F3A5F', '#1F3A5F', '#3BAA5C', 'dots'),
 th('Ocean', '#F2FAFF', '#CFE8F7', '#0E8FD8', '#0B2545', '#0B2545', '#13A89E', 'waves'),
 th('Berry', '#FFF5F8', '#F9D3E0', '#D6336C', '#3B1F4A', '#3B1F4A', '#2F9E44', 'rings'),
 th('Midnight', '#232A4D', '#0C1024', '#FFB547', '#FFFFFF', '#1B1F33', '#38D39F', 'grid', dark=True),
 th('Forest', '#F4FBF4', '#CFE9D2', '#2E9E5B', '#173B2A', '#173B2A', '#E0A100', 'confetti'),
 th('Lavender', '#F8F5FF', '#DCD2FA', '#7C4DFF', '#2A1B5C', '#2A1B5C', '#12B886', 'dots'),
 th('Sunset', '#FFF6EE', '#FFD2BF', '#F0543C', '#3D1F14', '#3D1F14', '#F2A900', 'waves'),
 th('Teal Coral', '#F0FBFA', '#C9EEEA', '#FF6B5A', '#0E4C5A', '#0E4C5A', '#17A398', 'grid'),
 th('Plum Night', '#3A1F45', '#160B1C', '#FF7AB6', '#FFFFFF', '#2A1530', '#7BE0AD', 'rings', dark=True),
]
FONTS = [  # (headline file, body family, headline px, uppercase)
 ('dm-serif-display-latin-400-normal', 'poppins', 104, False),
 ('playfair-display-latin-800-normal', 'montserrat', 98, False),
 ('fraunces-latin-800-normal', 'nunito', 100, False),
 ('oswald-latin-600-normal', 'raleway', 100, True),
 ('lora-latin-700-normal', 'poppins', 96, False),
 ('montserrat-latin-800-normal', 'nunito', 88, False),
]
VOICES = ['Aoede', 'Callirrhoe', 'Charon', 'Fenrir', 'Gacrux', 'Kore', 'Leda', 'Orus', 'Puck', 'Zephyr']  # cycles every 10 days

TITLES = {
 'door': ["Walked Into a Room and Forgot Why?", "Forgot Why We Walked In? Watch This", "That 'Why Am I Here?' Moment"],
 'page': ["Reading the Same Line Twice?", "Same Line, Again and Again? Watch This", "Read It Again... and Again?"],
 'phone': ["Opened the Phone and Forgot Why?", "Phone in Hand, Mind Gone Blank?", "Unlocked Your Phone... Then What?"],
}
TAILS = ["One Simple Daily Habit", "A Simple Brain Health Habit", "Daily Focus Support", "For Memory, Focus and Clarity"]

def slugify(title):
    s = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
    if len(s) > 60: s = s[:60].rsplit('-', 1)[0]
    return s

def plan(date):
    d = (date - datetime.date(2027, 1, 1)).days % 10000
    hook = HOOKS[d % 3]; prob = PROBS[(d // 3) % 2]; fog = FOGS[(d // 2) % 2]
    theme = THEMES[d % len(THEMES)]; font = FONTS[(d * 5) % len(FONTS)]
    title = f"{TITLES[hook['scene']][(d // 3) % 3]} | {TAILS[d % len(TAILS)]}"
    slug = slugify(title)
    lines = [("hook", hook['line']), ("keys", prob['line']), ("fog", fog['line']), ("habit", HABITS[d % 2])] + FIXED
    t = dict(theme); t['hsize'] = font[2]; t['hcase'] = font[3]
    cfg = dict(hook=hook, prob=prob, fog=fog, theme=t, fonts=dict(h=font[0], b=font[1]))
    return d, title, slug, lines, cfg

def run(cmd, **kw):
    print('+', ' '.join(map(str, cmd)) if isinstance(cmd, list) else cmd, flush=True)
    subprocess.run(cmd, check=True, **kw)

def sfx_and_mix(work, T, words, cfg):
    import numpy as np, soundfile as sf
    SR = 48000; N = int(SR * T); rng = np.random.default_rng(int(T * 100)); sfx = np.zeros(N)
    def wt(seg, w):
        c = [x['t'] for x in words if x['seg'] == seg and x['w'].lower().strip(".,?!'").replace("'", "").startswith(w)]
        return c[0] if c else None
    def add(at, sig, g):
        if at is None: return
        a = int(at * SR); z = min(N, a + len(sig))
        if 0 <= a < N: sfx[a:z] += g * sig[:z - a]
    def whoosh(d=.45):
        n = int(d * SR); x = np.convolve(rng.standard_normal(n), np.ones(30) / 30, 'same'); return x * np.hanning(n)
    def pop(f0=600):
        n = int(.12 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * (f0 + 900 * tt / .12) * tt) * np.exp(-tt * 28)
    def thud():
        n = int(.6 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * (50 + 70 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 6)
    def chime():
        n = int(SR); tt = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * tt) for f in [1046, 1318, 1568]) * np.exp(-tt * 4) / 3
    segs = json.load(open(work / 'vo/segments.json'))
    for s in segs[1:]:
        add(s['start'] - .35, whoosh(), .45)
    for x in [1.5, 1.8, 2.1]: add(x, pop(700), .3)
    add(wt('habit', 'one'), chime(), .35); add(wt('tab', 'tablet'), pop(900), .35)
    for w in ['saffron', 'olive', 'ceylon', 'sicilian']: add(wt('ing', w), pop(650), .3)
    for w in ['memory', 'focus', 'clarity']: add(wt('sup', w), pop(800), .3)
    for w in ['non', 'stimulant', 'habit']: add(wt('clean', w), pop(700), .3)
    for s in cfg.get('scenes', []):
        for w in s.get('w', [])[1:]: add(wt(s['id'], w), pop(750), .3)
    add(wt('cta', 'check'), pop(1000), .35)
    g = wt('guar', 'sixty'); add(g + .25 if g else None, thud(), .7); l = wt('cta', 'check'); add(l + .1 if l else None, pop(1000), .35)
    sfx /= max(1, np.abs(sfx).max()); sf.write(work / 'out/sfx.wav', (sfx * .6).astype(np.float32), SR)
    run([PY, str(HERE / 'music.py'), str(T), '2.8'], cwd=work)
    run(['ffmpeg', '-v', 'error', '-y', '-i', 'vo/voice_raw.wav', '-i', 'out/music.wav', '-i', 'out/sfx.wav', '-filter_complex',
         f"[0:a]aresample=48000,apad=whole_dur={T},asplit=2[v][sc];[1:a]volume=0.4,afade=t=out:st={T-1.5}:d=1.5[m];[m][sc]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=300[md];[v][md][2:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11",
         '-ar', '48000', 'out/mix.wav'], cwd=work)

def render(work, fmt, T):
    W, H = (1080, 1920) if fmt == '916' else (1920, 1080)
    env = dict(os.environ, WORK=str(work), FILM=f'film_{fmt}.html', T=str(T), W=str(W), H=str(H), SUBDIR=f'sub_{fmt}', OUTV=f'out/video_{fmt}.mp4')
    n = int(T * 30); h = n // 2
    p1 = subprocess.Popen([PY, str(HERE / 'render.py'), 'frames', '0', str(h)], env=env)
    run([PY, str(HERE / 'render.py'), 'frames', str(h), str(n)], env=env)
    if p1.wait() != 0: raise SystemExit('render chunk failed')
    run([PY, str(HERE / 'render.py'), 'encode'], env=env)

def main():
    ap = argparse.ArgumentParser()
    ist = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=5, minutes=30)
    ap.add_argument('--date', default=ist.date().isoformat())
    ap.add_argument('--work', default='/tmp/dailyvid')
    ap.add_argument('--script', help='JSON file with a fresh script: {title, hook:{line,t,w,code}, prob:{line,t,w,code}, fog?, habit?}')
    ap.add_argument('--style', default='problem-solution', help='script style used today (logged to history)')
    ap.add_argument('--voice', help='one of VOICES, or kokoro; default = 10-day cycle by date')
    ap.add_argument('--probe', action='store_true', help='only render preview stills')
    a = ap.parse_args()
    date = datetime.date.fromisoformat(a.date)
    d, title, slug, lines, cfg = plan(date)
    if a.script:
        sc = json.load(open(a.script))
        for k in ['hook', 'prob', 'fog']:
            if k in sc: cfg[k] = dict(cfg[k], **sc[k]) if k == 'fog' else sc[k]
        if 'fog' in sc and 'w0' not in cfg['fog']: cfg['fog']['w0'] = cfg['fog']['w'][0]
        title = sc.get('title', title)
        slug = slugify(title)
        L = dict(lines); L['hook'] = cfg['hook']['line']; L['keys'] = cfg['prob']['line']; L['fog'] = cfg['fog']['line']
        if 'habit' in sc: L['habit'] = sc['habit']
        lines = [(k, L[k]) for k, _ in lines]
        if sc.get('scenes'):  # education / free mode: fully custom scenes + fixed CTA
            cfg['scenes'] = sc['scenes'] + [CTA_SCENE]
            lines = [(s['id'], s['line']) for s in cfg['scenes']]
    work = Path(a.work) / a.date; shutil.rmtree(work, ignore_errors=True); (work / 'vo').mkdir(parents=True); (work / 'out').mkdir()
    for x in ['fonts', 'bottle_hd.png']: os.symlink(HERE / x, work / x)
    json.dump(lines, open(work / 'lines.json', 'w'))
    print('PLAN', json.dumps(dict(day=d, title=title, theme=cfg['theme']['name'], font=cfg['fonts'], hook=cfg['hook']['scene'], prob=cfg['prob']['scene'])), flush=True)
    voice = a.voice or VOICES[d % len(VOICES)]
    vdir = Path(os.environ.get('VOICES_DIR', '/home/claude/apni-awaaz/affiliate-voices'))
    cbpy = os.environ.get('CB_PY', '/home/claude/cbv/bin/python')
    used = 'kokoro:am_michael'
    if voice != 'kokoro' and (vdir / f'{voice}.wav').exists() and Path(cbpy).exists():
        try:
            run([cbpy, str(HERE / 'tts_cb.py'), 'lines.json', 'vo', str(vdir / f'{voice}.wav')], cwd=work); used = voice
        except Exception as e:
            print('CHATTERBOX FAILED, falling back to Kokoro:', e, flush=True)
    if used.startswith('kokoro'):
        run([PY, str(HERE / 'tts.py'), 'lines.json', 'vo'], cwd=work)
    print('VOICE', used, flush=True)
    run(['ffmpeg', '-v', 'error', '-y', '-i', 'vo/voice_raw.wav', '-ar', '16000', '-ac', '1', 'vo/v16.wav'], cwd=work)
    run([PY, str(HERE / 'words.py')], cwd=work)
    words = json.load(open(work / 'vo/words.json'))
    import soundfile as sf
    T = round(sf.info(str(work / 'vo/voice_raw.wav')).duration + 3.0, 2)
    tplname = 'film_edu.html' if cfg.get('scenes') else 'film_tpl.html'
    tpl = open(HERE / tplname).read().replace('__WORDS__', json.dumps(words))
    for fmt in ['916', '169']:
        c = dict(cfg, fmt=fmt)
        open(work / f'film_{fmt}.html', 'w').write(tpl.replace('__CFG__', json.dumps(c)))
    if a.probe:
        for fmt in ['916', '169']:
            W, H = (1080, 1920) if fmt == '916' else (1920, 1080)
            env = dict(os.environ, WORK=str(work), FILM=f'film_{fmt}.html', T=str(T), W=str(W), H=str(H))
            run([PY, str(HERE / 'render.py'), 'probe'] + [f'{T*f:.2f}' for f in [.03,.08,.14,.2,.27,.35,.45,.55,.65,.75,.86,.95]], env=env)
            shutil.move(str(work / 'probe/sheet.png'), str(work / f'probe_{fmt}.png'))
        print('PROBES', work / 'probe_916.png', work / 'probe_169.png'); return
    sfx_and_mix(work, T, words, cfg)
    outs = {}
    for fmt in ['916', '169']:
        render(work, fmt, T)
        name = f"{a.date}_{slug}_{'9x16' if fmt == '916' else '16x9'}.mp4"
        run(['ffmpeg', '-v', 'error', '-y', '-i', f'out/video_{fmt}.mp4', '-i', 'out/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18',
             '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-color_range', 'tv', '-colorspace', 'bt709',
             '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', f'out/{name}'], cwd=work)
        outs[fmt] = str(work / 'out' / name)
        shutil.rmtree(work / f'sub_{fmt}', ignore_errors=True)
    res = dict(date=a.date, title=title, voice=used, theme=cfg['theme']['name'], file_9x16=outs['916'], file_16x9=outs['169'])
    json.dump(res, open(work / 'result.json', 'w'), indent=1)
    with open(HERE / 'history.jsonl', 'a') as h:
        h.write(json.dumps(dict(date=a.date, style=a.style, voice=used, title=title, theme=cfg['theme']['name'], hook=cfg['hook']['line'], prob=cfg['prob']['line'], fog=cfg['fog']['line'], scenes=[s['line'] for s in cfg.get('scenes', [])])) + '\n')
    print('RESULT', json.dumps(res))

if __name__ == '__main__':
    main()
