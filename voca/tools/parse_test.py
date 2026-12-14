"""Parse the 300-item diagnostic test (pages 31-38) and its answer key (39-46).
usage: python3 -I parse_test.py src.pdf raw300.json out.json
"""
import sys, json, re
import pymupdf

src, rawp, out = sys.argv[1:4]
doc = pymupdf.open(src)


def cells(pno, mid):
    spans = []
    for b in doc[pno].get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = ''.join(c['c'] for c in s['chars'])
                if t.strip() and 100 < s['bbox'][1] < 690:
                    spans.append((s['bbox'][1], s['bbox'][0], s['font'], round(s['size'], 1), t.strip()))
    res = {}
    for side in (0, 1):
        col = [s for s in spans if (s[1] < mid) == (side == 0)]
        nums = sorted([s for s in col if re.fullmatch(r'\d{2,3}', s[4]) and s[3] < 6.5], key=lambda s: s[0])
        for i, nm in enumerate(nums):
            top, bot = nm[0] - 12, (nums[i + 1][0] - 12 if i + 1 < len(nums) else 1e9)
            mine = sorted([s for s in col if top <= s[0] < bot and s is not nm], key=lambda s: (round(s[0]), s[1]))
            w = ' '.join(s[4] for s in mine if 'Helvetica' in s[2])
            m = ' '.join(s[4] for s in mine if 'Gothic' in s[2] and s[3] >= 6.9)
            res[int(nm[4])] = (w, m)
    return res


Q, A = {}, {}
for p in range(30, 38):
    Q.update(cells(p, 285))
for p in range(38, 46):
    A.update(cells(p, 280))
E = {e['w']: e['n'] for e in json.load(open(rawp, encoding='utf-8'))}
items, probs = [], []
for n in range(1, 301):
    qw, qm = Q.get(n, ('', ''))
    aw, am = A.get(n, ('', ''))
    d = 'w' if qw and not qm else 'm' if qm and not qw else '?'
    if d == '?' or not aw or not am:
        probs.append((n, Q.get(n), A.get(n)))
    if d == 'w' and qw != aw: probs.append(('word differs', n, qw, aw))
    if d == 'm' and qm != am: probs.append(('meaning differs', n, qm, am))
    items.append({'q': n, 'd': d, 'w': aw, 'ko': am, 'n': E.get(aw)})
json.dump(items, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('items', len(items), 'ask-meaning', sum(i['d'] == 'w' for i in items), 'ask-word', sum(i['d'] == 'm' for i in items))
print('problems', probs)
print('not in 300 list', [(i['q'], i['w']) for i in items if i['n'] is None])
print('dupe words', sorted({i['w'] for i in items if [j['w'] for j in items].count(i['w']) > 1}))
