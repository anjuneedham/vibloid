"""build.py: OpenAI funding video, animated sections.

  python3 build.py script            write input/script.txt (the voiceover to record) + a section list
  python3 build.py estimate          make a placeholder timeline from word counts (no audio yet)
  python3 build.py shots             time every shot to timeline/words.json and write story/shots.json

Run from the studio root:  python3 projects/openai-funding/build.py <step>
After the real voiceover exists:  python3 tools/transcribe.py --project projects/openai-funding --script projects/openai-funding/input/script.txt
then run the 'shots' step again. The pictures re-time themselves to the new audio.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from spec import SECTIONS
from common import load_json, save_json, norm_word

WPS = 2.5          # estimated words per second for the placeholder timeline
LEAD = 0.15
SEC_GAP = 1.2      # pause between sections in the placeholder timeline


def toks(s): return s.split()


def beats():
    for si, sec in enumerate(SECTIONS):
        for bi, bt in enumerate(sec['beats']):
            yield si, bi, sec, bt


def write_script():
    lines = []
    for sec in SECTIONS:
        lines.append(f"# {sec['title']}")
        lines += [b['l'] for b in sec['beats']]
        lines.append('')
    open(os.path.join(HERE, 'input', 'script.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
    n = sum(len(toks(b['l'])) for _, _, _, b in beats())
    print(f"script.txt written: {n} words, about {n / 2.5 / 60:.1f} min at a calm pace, {sum(len(s['beats']) for s in SECTIONS)} beats")


def estimate():
    words, t = [], 0.0
    for si, sec in enumerate(SECTIONS):
        for bt in sec['beats']:
            for w in toks(bt['l']):
                d = 1 / WPS * (0.8 + 0.05 * len(w)) ; d = max(0.18, d)
                words.append(dict(word=w, start=round(t, 3), end=round(t + d * 0.9, 3))); t += d
                if re.search(r'[.?!:]$', w): t += 0.25
        t += SEC_GAP
    os.makedirs(os.path.join(HERE, 'timeline'), exist_ok=True)
    save_json(os.path.join(HERE, 'timeline', 'words.json'), dict(source='estimate', words=words))
    print(f"estimated timeline: {words[-1]['end']:.1f}s")
    return words[-1]['end']


def find_start(words, toks_, cur):
    """index of the first word of a beat, searching forward from cur; tolerant of small wording changes"""
    want = [norm_word(x) for x in toks_[:3]]
    for i in range(cur, min(len(words), cur + 60)):
        if all(i + j < len(words) and norm_word(words[i + j]['word']) == want[j] for j in range(min(2, len(want)))): return i
    for i in range(cur, min(len(words), cur + 60)):
        if norm_word(words[i]['word']) == want[0]: return i
    return None


def make_shots():
    cfg = load_json(os.path.join(HERE, 'config.json')); words = load_json(os.path.join(HERE, 'timeline', 'words.json'))['words']
    items, cur, miss = [], 0, 0
    for si, bi, sec, bt in beats():
        tk = toks(bt['l']); i = find_start(words, tk, cur)
        if i is None:
            i = min(cur, len(words) - 1); miss += 1   # fall back to the cursor: keeps order if the wording changed
        n = len(tk); cur = min(len(words), i + n)
        start = words[i]['start']; end_w = words[min(i + n, len(words)) - 1]['end']
        items.append(dict(si=si, bi=bi, sec=sec, bt=bt, i=i, n=n, start=start, end_w=end_w))
    shots = []
    for idx, it in enumerate(items):
        nxt = items[idx + 1]['start'] if idx + 1 < len(items) else None
        it['t0'] = 0.0 if idx == 0 else max(0.0, it['start'] - LEAD)
        it['t1'] = None
    for idx, it in enumerate(items):
        it['t1'] = items[idx + 1]['t0'] if idx + 1 < len(items) else it['end_w'] + 1.5
    # split long beats that carry a "then" shot, at a comma or at ~55% of the words
    for it in items:
        bt = it['bt']; parts = [(it['t0'], it['t1'], {k: v for k, v in bt.items() if k not in ('then', 'l')})]
        if 'then' in bt and it['t1'] - it['t0'] > 3.2:
            tk = toks(bt['l']); cut = None
            for j in range(3, len(tk) - 2):
                if tk[j - 1].endswith((',', ':')) and abs(j - len(tk) * 0.55) < len(tk) * 0.3: cut = j; break
            cut = cut or max(3, int(len(tk) * 0.55)); wi = min(it['i'] + cut, len(words) - 1)
            ts = max(it['t0'] + 1.2, min(words[wi]['start'] - 0.1, it['t1'] - 1.2))
            base = {k: v for k, v in bt.items() if k not in ('then', 'l')}
            parts = [(it['t0'], ts, base), (ts, it['t1'], {**{k: v for k, v in base.items() if k in ('br',)}, **bt['then']})]
        for ps, pe, params in parts:
            shots.append(dict(sec=it['sec'], start=ps, end=pe, line=bt['l'], params=params))
    out = []
    for n, s in enumerate(shots, 1):
        p = dict(s['params']); k = p['k']; br = p.pop('br', 'wide' if k in ('scene', 'face') else ('wide' if k == 'card' and p.get('bg', 'void') != 'void' else 'none'))
        amb = {'office': 'roomtone', 'street': 'city', 'bank': 'hum'}.get(p.get('set') or p.get('bg'), None)
        sh = dict(id=f"s{n:03d}", start=round(s['start'], 3), end=round(s['end'], 3), line=s['line'], scene=k, set=p.get('set') or p.get('bg'), bars=br, **{'in': {'type': 'cut'}}, sfx=[], notes='', params=p)
        if amb: sh['amb'] = dict(name=amb, gain=-28)
        if k in ('stat', 'stat2'): sh['sfx'] = [dict(at=0.4, name='pop', gain=-12)]
        if p.get('stamp'): sh['sfx'] = sh['sfx'] + [dict(at=1.0, name='impact', gain=-14)]
        if k == 'card': sh['sfx'] = [dict(at=0.15, name='blip', gain=-16)]
        out.append(sh)
    # contiguous, first starts at 0; dip transition at the start of each section
    for a, b2 in zip(out, out[1:]): a['end'] = b2['start'] = round(max(a['start'] + 0.4, b2['start']), 3)
    seen = set()
    for s in out:
        sid = id(s)
    first = {}
    for s, src in zip(out, shots):
        if src['sec']['id'] not in first: first[src['sec']['id']] = s; s['in'] = {'type': 'dip', 'dur': 0.6} if s['start'] > 0 else {'type': 'cut'}
    total = out[-1]['end']; out[-1]['end'] = round(max(out[-1]['end'], total), 3)
    # music plan from section spans
    music = []
    for sec in SECTIONS:
        ss = [s for s, src in zip(out, shots) if src['sec']['id'] == sec['id']]
        music.append(dict(start=ss[0]['start'], end=ss[-1]['end'], mood=sec['music'][0], intensity=sec['music'][1]))
    music[0]['start'] = 0.0
    story = dict(title=cfg.get('title'), duration=round(out[-1]['end'], 3), shots=out, music=music)
    save_json(os.path.join(HERE, 'story', 'shots.json'), story)
    # section map: where each animated section starts and ends in the voiceover timeline
    secmap = [dict(id=sec['id'], title=sec['title'], start=min(s['start'] for s, src in zip(out, shots) if src['sec']['id'] == sec['id']), end=max(s['end'] for s, src in zip(out, shots) if src['sec']['id'] == sec['id'])) for sec in SECTIONS]
    save_json(os.path.join(HERE, 'story', 'sections.json'), secmap)
    d = [s['end'] - s['start'] for s in out]
    print(f"{len(out)} shots | avg {sum(d)/len(d):.1f}s  min {min(d):.1f}s  max {max(d):.1f}s | total {story['duration']:.1f}s | unmatched beats {miss}")


if __name__ == '__main__':
    step = sys.argv[1] if len(sys.argv) > 1 else 'script'
    os.makedirs(os.path.join(HERE, 'input'), exist_ok=True); os.makedirs(os.path.join(HERE, 'story'), exist_ok=True)
    {'script': write_script, 'estimate': estimate, 'shots': make_shots}[step]()
