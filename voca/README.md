# Day 3 단어장 (모바일 단어 암기 웹앱)

Hackers Voca 교재의 단어와 원어민 MP3로 만든 개인 학습용 웹앱입니다.

- 공유 링크(비공개 claude.ai artifact): https://claude.ai/artifact/SViovmU5H3pkX4ng3YKaiy
- 단어장: 단어마다 원어민 발음, 예문 음성, 전체 낭독(단어 → 뜻 → 동의어 → 예문). 뜻 가리기와 영어 가리기(빨간 셀로판지 방식), 검색, 필터
- 카드: 탭하면 뒤집히고, 옆으로 밀면 이전/다음 카드. 알아요/모름 버튼으로 외운 단어를 표시
- 퀴즈: 뜻 고르기, 동의어 고르기(TOEFL 유형), 듣고 고르기
- 하단 플레이어: 연속 재생(전체 낭독 또는 단어만), 재생 속도 0.8×/1×/1.25×
- 외운 단어 표시는 기기마다 브라우저에 따로 저장됩니다(친구와 진도가 섞이지 않음)

## 저장소에 없는 파일

교재 본문과 음성은 저작권이 있어서 이 공개 저장소에는 올리지 않았습니다(`.gitignore` 참고).
전체 앱(데이터와 음성 포함)은 위의 비공개 artifact에 보관되어 있습니다.

| 파일 | 내용 |
|---|---|
| `data/day03.src.json` | 책에서 옮겨 적은 단어 데이터 |
| `data/day03.segments.json` | Whisper로 인식한 음성 구간 |
| `day03.json` | 앱이 읽는 데이터 (src + 오디오 구간) |
| `audio/day03/NN-K.mp3` | 뜻 하나당 클립 1개 (62개) |

## 다른 Day 추가하기

```bash
pip install sherpa-onnx soundfile
# Whisper base.en 모델 (GitHub 릴리스)
curl -L -o m.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 && tar xjf m.tar.bz2
mkdir -p models && mv sherpa-onnx-whisper-base.en models/

# 1) 무음 구간 찾기 → 2) 구간별 음성 인식 (models/ 폴더가 있는 위치에서 실행)
ffmpeg -i Day04.mp3 -af silencedetect=noise=-40dB:d=0.35 -f null - 2>&1 | grep silence_ > silences.txt
ffmpeg -i Day04.mp3 -vn -ac 1 -ar 16000 day04_16k.wav
python3 tools/transcribe.py day04_16k.wav silences.txt data/day04.segments.json

# 3) day04.src.json을 day03.src.json 형식으로 작성한 뒤 클립 자르기
python3 tools/build_day.py data/day04.src.json Day04.mp3 data/day04.segments.json . 4
```

`build_day.py`는 예문 텍스트로 각 블록의 위치를 찾고, 블록마다 표제어 구간과 예문 구간의 시간을 기록합니다.
현재 `index.html`은 `day03.json`만 읽습니다. 다른 Day를 추가하면 Day 선택 기능을 함께 넣어야 합니다.
