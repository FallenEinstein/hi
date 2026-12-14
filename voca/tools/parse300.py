"""Parse the 300 words (PDF pages 5-29) into raw JSON using font roles.
usage: python3 -I parse300.py src.pdf out.json
"""
import sys, json, re
import pymupdf

src, out = sys.argv[1], sys.argv[2]
doc = pymupdf.open(src)
entries = []
for pno in range(4, 29):
    spans = []
    for b in doc[pno].get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = ''.join(c['c'] for c in s['chars'])
                if not t.strip():
                    continue
                spans.append({'t': t, 'x': s['bbox'][0], 'y': s['bbox'][1], 'y1': s['bbox'][3], 'f': s['font'], 'z': round(s['size'], 1), 'bbox': s['bbox']})
    nums = sorted([s for s in spans if re.fullmatch(r'\d{3}', s['t'].strip()) and 'cLt' in s['f']], key=lambda s: s['y'])
    for i, nm in enumerate(nums):
        top = nm['y'] - 8
        bot = nums[i + 1]['y'] - 8 if i + 1 < len(nums) else 1e9
        mine = [s for s in spans if top <= s['y'] < bot and s is not nm and s['y'] < 690]
        mine.sort(key=lambda s: (round(s['y']), s['x']))
        e = {'n': int(nm['t']), 'page': pno + 1}
        e['w'] = ' '.join(s['t'].strip() for s in mine if 'HelveticaNeue' in s['f'] and s['z'] >= 9.5).strip()
        ip = [s for s in mine if 'myqfind' in s['f']]
        e['ipa_raw'] = ''.join(s['t'] for s in ip)
        e['ipa_bbox'] = [list(s['bbox']) for s in ip]
        e['syn_line'] = ' '.join(s['t'] for s in mine if 'dRg' in s['f'] and s['z'] >= 6.9).strip()
        ex = [s for s in mine if 'HelveticaNeue' in s['f'] and s['z'] < 9.5]
        def lines(ss):
            out, last = [], None
            for s in sorted(ss, key=lambda s: (round(s['y']), s['x'])):
                if last is not None and abs(s['y'] - last) > 3: out.append('\n')
                out.append(s['t']); last = s['y']
            return re.sub(r'[ \t\u2002]+', ' ', ''.join(out)).replace(' \n', '\n').replace('\n ', '\n').strip()
        e['ex'] = lines(ex)
        e['hl'] = [s['t'].strip() for s in ex if '-Bd' in s['f']]
        e['exKo'] = lines([s for s in mine if 'dRg' in s['f'] and s['z'] < 6.9 and s['t'] != '\x08'])
        e['ko'] = re.sub(r'\s+', ' ', ' '.join(s['t'].strip() for s in mine if 'fSb' in s['f'])).strip()
        e['other'] = [(s['f'], s['z'], s['t']) for s in mine if not any(k in s['f'] for k in ('HelveticaNeue', 'myqfind', 'dRg', 'fSb'))]
        entries.append(e)
entries.sort(key=lambda e: e['n'])
json.dump(entries, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(entries), [e['n'] for e in entries][:3], [e['n'] for e in entries][-3:])
missing = sorted(set(range(1, 301)) - {e['n'] for e in entries})
print('missing', missing)
for e in entries:
    probs = [k for k in ('w', 'ipa_raw', 'syn_line', 'ex', 'exKo', 'ko') if not e[k]]
    if probs or e['other'] or len(e['hl']) != 1:
        print('CHECK', e['n'], e['w'], probs, e['hl'], e['other'][:3])
