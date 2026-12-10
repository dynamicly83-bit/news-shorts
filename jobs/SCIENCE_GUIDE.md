# 과학 영상 만들기 기준 (2026-12-09)

## 화면 구성
- **설명 장면 = 매님(Manim) 애니메이션**: 원리·숫자·그래프·단면도. 대사 한두 문장마다 하나씩, 원리를 설명하는 대목에는 반드시 넣는다.
- **분위기 장면 = NASA·NOAA·USGS 공공 영상**: 실제 지구, 폭풍, 화산 등.
- 비율 목표: 롱폼은 설명 장면 40% 이상. "영상 짜깁기"가 되지 않게.

## 매님 사용법
1. `jobs/<작업>/manim/<이름>.py` 에 장면(class ...(Scene)) 작성. 맨 위:
   `import sys; sys.path.insert(0, "pipeline"); from manim_theme import *`
2. 글자는 `T("한글", 크기, 색)`, 숫자 박스는 `label_box("시속 1,320km", 34, NUM)`, 지구 단면은 `earth(R)`, 상단 제목은 `title_card(...)`.
3. push 하면 자동 작업 '설명 애니메이션 만들기'가 `jobs/<작업>/manim_out/<장면>.mp4` (1920x1080, 30fps) 를 커밋.
   - 장면 파일이 바뀐 것만 다시 만든다. 한 장면 수십 초.
4. 화면 아래 1/4 은 비워 둔다 (대본 자막 자리). LaTeX 수식은 쓰지 않는다.
5. 롱폼에 넣기: `git pull` 후 manim_out 의 mp4 를 클립 폴더(`/mnt/user-data/uploads/뉴스쇼츠/클립/manim/`)에 복사하고
   plan.json sources 에 `{"file": "manim/<장면>.mp4", "credit": "그래픽: 못자쇼츠"}` 로 넣는다.
   장면 길이가 대사보다 짧으면 마지막 프레임이 이어진다(편집기 tpad).
6. 쇼츠(세로)는 game_render 의 cx 로 가운데를 자르면 글자가 잘리니, 세로용은 장면에 `config.pixel_width, config.pixel_height = 1080, 1920` 로 따로 만든다.

## 색 (썸네일과 같은 체계)
흰 글자 · 하늘색 ACC #5AD2FF · 노란 숫자 NUM #FFC83D · 빨강 WARN #FF5A4E · 배경 #0B1426

## 썸네일
`pipeline/science_thumb_style.py` 스타일 (왼쪽 어둡게 + 라벨 + 2단 제목 + 노란 숫자 박스).

## 실사풍 3D 지구 (pipeline/earth3d)
- `python3 pipeline/earth3d/render_earth.py <출력.mp4> <초> '{"lon0":127,"latView":22,"degPerSec":12,"stopAt":6,"stopDur":0.5}'`
- 헤드리스 크롬 WebGL, 이 작업 공간에서 바로 렌더 (1초 영상 ≈ 4초). 세로는 `"w":1080,"h":1920`.
- 실제 자전 반영: 북쪽 위 기준 지표가 왼쪽→오른쪽(서→동)으로 이동, 자전축 23.44°, 태양 방향 고정(낮밤 경계는 제자리).
  화면용으로 빠르게 돌린다 (실제 속도는 0.0042°/초, 1바퀴 23시간 56분). 영상 설명에 "속도는 연출" 표기.
- 텍스처: assets/earth/day.jpg(NASA 지표 합성), night2.jpg(NASA/NOAA DMSP 도시 불빛) — 퍼블릭 도메인. 구름은 절차적 노이즈.

## 대본 보고 형식 (대표 지시, 2026-12-09)
대본을 보고할 때 문장마다 화면 계획을 함께 적는다.
| 번호 | 대사 | 화면 종류 | 화면 내용 |
화면 종류: [3D] 실사풍 3D 지구·천체 / [설명] 매님 설명 애니메이션 / [실제] NASA·NOAA·USGS 영상·사진
- 설명 애니메이션은 장면 이름(예: EarthSpeed)과 무엇이 어떻게 움직이는지 한 줄로 적는다.
- 대본 승인 = 화면 계획 승인. 렌더 전에 바뀐 장면만 다시 보고.

## 배경음악 (대표 지시, 2026-12-10: 쇼츠 음악이 끊긴다)
- 쇼츠·롱폼 모두 `pipeline/mix_music.py` 로 넣는다. 예전 sidechaincompress(빠른 복귀) 방식은 대사 사이 짧은 틈마다
  음악이 확 커졌다 작아져 '끊기는' 느낌이 났다 (실측: 틈마다 음악이 약 15dB 출렁임).
- 새 방식: 목소리 구간을 찾아 1.5초 미만 틈은 이어 붙이고, 대사 중에는 음악을 일정하게 낮춘다(0.6초 경사).
  쇼츠: `python3 pipeline/mix_music.py 영상.mp4 music/곡.mp3 출력.mp4` (한 곡을 처음부터 끝까지, 잘라 붙이지 않음)
  롱폼: `python3 pipeline/mix_music.py 영상.mp4 jobs/<작업>/music.json 출력.mp4` (장별 곡, 곡 사이 2초 교차)
- 쇼츠는 롱폼 음악을 잘라 쓰지 않는다. 쇼츠 전체에 한 곡을 깐다.
- 크기: 대사 없을 때 목소리보다 9dB 작게, 대사 중 17dB 작게 (MUSIC_DB, DUCK_DB 로 조절).

## 2D 그림 애니메이션 (대표 선택, 2026-12-10)
- 설명 장면은 평면 일러스트 스타일 manim: `pipeline/flat2d.py` (하늘·바다 띠, 구름 덩어리, 태풍 단면·위에서 본 태풍, 게이지, 막대, 카드, 숫자 카운터).
- `Timed` 장면: 같은 폴더 durs.json(줄번호→화면 길이)에 맞춰 `self.go(줄)` 로 진행. 한 장면이 여러 줄을 맡고, 편집 계획의 ss 는 장면 안 시작 초.
- LaTeX 없음 → DecimalNumber 대신 `counter()` 사용. 세로 장면 파일은 첫 줄 `# RES: 1080,1920`.
- 블렌더 3D(`.github/workflows/blender.yml`)도 있지만 장면당 20분 이상 걸려 꼭 필요할 때만.
