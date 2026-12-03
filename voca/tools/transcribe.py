import re, sys, json, numpy as np, soundfile as sf, sherpa_onnx
wav, sr = sf.read(sys.argv[1], dtype='float32')
sil = open(sys.argv[2]).read()
starts = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', sil)]
ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', sil)]
dur = len(wav)/sr
# speech segments = gaps between silences
segs = []; prev = 0.0
for s, e in zip(starts, ends):
    if s - prev > 0.05: segs.append((prev, s))
    prev = e
if dur - prev > 0.05: segs.append((prev, dur))
m = 'models/sherpa-onnx-whisper-base.en/'
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=m+'base.en-encoder.int8.onnx', decoder=m+'base.en-decoder.int8.onnx', tokens=m+'base.en-tokens.txt', num_threads=4)
out = []
for i,(a,b) in enumerate(segs):
    pad = 0.15
    chunk = wav[int(max(0,a-pad)*sr):int(min(dur,b+pad)*sr)]
    st = rec.create_stream(); st.accept_waveform(sr, chunk); rec.decode_stream(st)
    t = st.result.text.strip()
    out.append({'i':i,'start':round(a,3),'end':round(b,3),'text':t})
    print(f"{i:4d} {a:8.2f} {b:8.2f} {b-a:5.2f} | {t}", flush=True)
json.dump(out, open(sys.argv[3],'w'), ensure_ascii=False, indent=1)
