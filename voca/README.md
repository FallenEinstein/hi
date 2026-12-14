# TOEFL 보카 단어장 (모바일 단어 암기 웹앱)

Hackers Voca 교재(Day 3~5, 원어민 MP3 포함)와 「토플 빈출 어휘 300+미니 모의고사」 PDF로 만든 개인 학습용 웹앱입니다.

- 공유 링크(비공개 claude.ai artifact): https://claude.ai/artifact/SViovmU5H3pkX4ng3YKaiy
- 위쪽 버튼으로 전환: Day 3 · 4 · 5 · 빈출 300 · 모의고사 (단어장마다 외운 단어 진도가 따로 저장됨)
- 빈출 300: 300단어 전체(발음기호, 동의어, 예문, 해석). 원어민 MP3가 없어서 기기 음성(TTS)으로 읽음. 50개씩 번호 구간 선택
- 진단 TEST: 책의 300문항을 순서대로. 단어를 보면 뜻을 떠올리고 스스로 채점, 뜻을 보면 단어를 입력해 자동 채점
- 미니 모의고사: TASK 1(빈칸 철자 채우기)~TASK 3, 20문항. 채점하면 정답과 지문·문제 해석이 보임. 푼 내용은 기기에 저장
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
| `data/dayNN.src.json` | 책에서 옮겨 적은 단어 데이터 |
| `data/dayNN.segments.json` | Whisper로 인식한 음성 구간 |
| `dayNN.json` | 앱이 읽는 데이터 (src + 오디오 구간) |
| `audio/dayNN/NN-K.mp3` | 뜻 하나당 클립 1개 (Day마다 62개) |
| `top300.json`, `top300.test.json` | 빈출 300 단어와 진단 TEST |
| `mock.json` | 미니 모의고사 지문, 문제, 정답, 해석 |
| `data/raw300.json`, `data/test300.json` | PDF에서 뽑은 원본 |

`src.json`에서 쓰는 필드: `k`(핵심 동의어 개수, 또는 `[0,2]`처럼 위치 배열), 뜻별 `ipa`(품사마다 발음이 다를 때), `hl`(예문에서 강조할 형태, 예: sought), `tm: 1`(사진에 해석이 없어 직접 번역한 예문).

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
새 Day를 만든 뒤 `index.html`의 `const DAYS = [3, 4, 5];`에 번호를 추가하면 Day 버튼이 생깁니다.
주소 끝에 `#day4-cards`처럼 붙이면 특정 Day와 화면으로 바로 열립니다.

## 빈출 300 다시 만들기

```bash
pip install pymupdf
python3 tools/parse300.py 빈출어휘300.pdf data/raw300.json      # 글꼴로 단어·발음·동의어·예문·해석·뜻을 구분
python3 tools/parse_test.py 빈출어휘300.pdf data/raw300.json data/test300.json
python3 tools/build_300.py data/raw300.json data/test300.json .
```

PDF의 발음기호는 전용 글꼴의 ASCII 코드로 들어 있어서 `build_300.py`의 `IPA` 표로 바꿉니다.
표의 각 코드는 PDF에 그려진 글자 모양과 하나씩 대조해서 만들었습니다.
