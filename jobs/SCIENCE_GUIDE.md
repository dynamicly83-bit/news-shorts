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
