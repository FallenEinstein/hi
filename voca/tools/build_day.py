"""Cut a Hackers-Voca style day recording into one clip per meaning block.

Usage: python3 build_day.py SRC_JSON DAY_MP3 SEGMENTS_JSON OUT_DIR DAY
  SRC_JSON       word data typed from the book (see day03.src.json)
  DAY_MP3        the day's original MP3
  SEGMENTS_JSON  output of transcribe.py (speech segments + Whisper text)
  OUT_DIR        app folder (writes dayNN.json and audio/dayNN/*.mp3)

Each block in the recording is: headword -> Korean meaning -> synonyms -> example.
A second meaning of the same word repeats the headword, so every sense is one block.
"""
import json, re, sys, subprocess, difflib, os

src, mp3, segp, out, day = sys.argv[1:6]
day = int(day)
words = json.load(open(src, encoding='utf-8'))
segs = json.load(open(segp, encoding='utf-8'))

def norm(t):
    return re.sub(r'[^a-z0-9 ]', '', t.lower().replace('-', ' ')).split()

def ratio(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()

# segment 0 is the "Day N" announcement
pos = 1 if norm(segs[0]['text'])[:1] == ['day'] else 0
blocks = []
for w in words:
    for si, s in enumerate(w['s']):
        head = segs[pos]
        best, bj = 0, None
        for j in range(pos + 1, min(pos + 14, len(segs))):
            r = ratio(segs[j]['text'], s['ex'])
            if r > best:
                best, bj = r, j
        if best < 0.6:
            sys.exit(f"no sentence match for {w['w']} sense {si+1}: best {best:.2f}")
        hr = difflib.SequenceMatcher(None, w['w'].lower(), head['text'].lower().strip('. ')).ratio()
        print(f"{w['n']:2d}-{si+1} {w['w']:16s} head='{head['text']}' ({hr:.2f})  sent={best:.2f}")
        blocks.append((w, si, pos, bj))
        pos = bj + 1

adir = os.path.join(out, 'audio', f'day{day:02d}')
os.makedirs(adir, exist_ok=True)
for k, (w, si, hi, sj) in enumerate(blocks):
    prev_end = segs[blocks[k-1][3]]['end'] if k else 0.0
    next_start = segs[blocks[k+1][2]]['start'] if k + 1 < len(blocks) else segs[-1]['end'] + 1
    a = max(prev_end + 0.05, segs[hi]['start'] - 0.15)
    b = min(next_start - 0.05, segs[sj]['end'] + 0.35)
    d = b - a
    name = f"{w['n']:02d}-{si+1}.mp3"
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', f'{a:.3f}', '-i', mp3,
                    '-t', f'{d:.3f}', '-map', '0:a', '-ac', '1', '-ar', '44100', '-b:a', '56k',
                    '-af', f'afade=t=in:d=0.02,afade=t=out:st={d-0.04:.3f}:d=0.04',
                    os.path.join(adir, name)], check=True)
    r = lambda x: round(x - a, 2)
    w['s'][si]['au'] = {'f': f'audio/day{day:02d}/{name}', 'w': [0, r(segs[hi]['end'] + 0.12)],
                        'x': [r(segs[sj]['start'] - 0.1), round(d, 2)], 'd': round(d, 2)}

with open(os.path.join(out, f'day{day:02d}.json'), 'w', encoding='utf-8') as f:
    f.write('[\n' + ',\n'.join(json.dumps(w, ensure_ascii=False) for w in words) + '\n]\n')
print(f'{len(blocks)} clips -> {adir}')
