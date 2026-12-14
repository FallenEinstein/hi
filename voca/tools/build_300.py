"""Build top300.json (word list) and top300.test.json (diagnostic test) for the app.

Inputs are the raw files made by parse300.py and parse_test.py from the
'TOEFL frequent vocabulary 300' PDF. The book text itself is not in this repo.

usage: python3 -I build_300.py raw300.json test300.json OUT_DIR
"""
import sys, json, re, unicodedata

raw_p, test_p, out_dir = sys.argv[1:4]

# The PDF draws IPA with a custom font whose codes are ASCII stand-ins.
# Each code was checked against the rendered glyph. Italic (optional) sounds
# are written as plain letters, the same way the Day 3-5 data does.
IPA = {
    '!': 'á', '#': 'ɛ́', '$': 'ɑ́', '%': 'ǽ', '&': 'ɑ̀', "'": 'ɔ̀', '*': 'é', '+': 'è', '.': 'í', '/': 'ì',
    '0': 'ó', '1': 'a', '2': 'ə', '4': 'ò', '5': 'æ', '6': 'ʌ', '7': 'ú', '8': 'ù', '9': 'θ', '=': 'ʌ̀',
    '?': 'ʃ', '@': 'ə́', 'B': 'æ̀', 'C': 'ɔ́', 'D': 'd', 'E': 'ə', 'J': 'j', 'K': 'k', 'O': 'à', 'P': 'p',
    'R': 'r', 'S': 's', 'U': 'u', 'X': 'ʒ', '^': 'ʌ́', 'c': 'ɔ', 'y': 'ŋ', '{': 'ð', ' ': '', '[': '', ']': '',
}
PLAIN = set('abdefghijklmnoprstuvwz:()')
FIX_IPA = {23: 'tʃéindʒ'}  # 'change': the ʃ is drawn with the Symbol font, outside the IPA run


def ipa(n, raw):
    if n in FIX_IPA:
        return FIX_IPA[n]
    out = []
    for c in raw:
        if c in IPA:
            out.append(IPA[c])
        elif c in PLAIN:
            out.append(c)
        else:
            raise SystemExit(f'unknown IPA code {c!r} in #{n} {raw}')
    return unicodedata.normalize('NFC', ''.join(out))


flat = lambda s: re.sub(r'\s+', ' ', s.replace('\x08', ' ')).strip()
nospace = lambda s: re.sub(r'\s+', '', s)

raw = json.load(open(raw_p, encoding='utf-8'))
test = json.load(open(test_p, encoding='utf-8'))
test_ko = {t['w']: t['ko'] for t in test}
words, warn = [], []
for e in raw:
    m = re.match(r'^((?:adj|adv|v|n|phr|prep|conj)\.)\s*(.*)$', flat(e['syn_line']))
    if not m:
        raise SystemExit(f'bad synonym line #{e["n"]}: {e["syn_line"]}')
    pos, sd = m.group(1), m.group(2)
    syn = [x.strip() for x in re.split(r'[,;]', sd) if x.strip()]
    ko = flat(e['ko'])
    tk = test_ko.get(e['w'], '')
    if tk and nospace(tk) == nospace(ko):
        ko = tk  # the answer key prints each meaning on one line, so its spacing is reliable
    elif tk:
        warn.append((e['n'], e['w'], ko, tk))
    s = {'p': pos, 'ko': ko, 'syn': syn, 'sd': sd, 'k': 0, 'ex': flat(e['ex']), 'exKo': flat(e['exKo'])}
    if e['hl']:
        s['hl'] = re.sub(r'[^\w\s\'’-]+$', '', ' '.join(e['hl'])).strip()
    w = {'n': e['n'], 'w': e['w'], 'ipa': ipa(e['n'], e['ipa_raw']) if e['ipa_raw'] else '', 's': [s]}
    words.append(w)

by_n = {w['n']: w for w in words}
canon = lambda s: nospace(s).replace('•', '·')
items = []
for t in test:
    ko = t['ko']
    w = by_n.get(t['n'])
    if w and canon(w['s'][0]['ko']) == canon(ko):
        ko = w['s'][0]['ko']  # same meaning; prefer the word list's spacing and middle dot
    items.append({'q': t['q'], 'd': t['d'], 'n': t['n'], 'ko': ko})
for t in items:
    if t['n'] is None:
        raise SystemExit(f'test item {t["q"]} has no matching word')


def dump(path, rows):
    with open(path, 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in rows) + '\n]\n')


dump(f'{out_dir}/top300.json', words)
dump(f'{out_dir}/top300.test.json', items)
print(len(words), 'words,', len(items), 'test items')
for x in warn:
    print('meaning differs from answer key:', x)
