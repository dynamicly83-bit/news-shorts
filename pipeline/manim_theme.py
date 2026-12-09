"""과학 설명 애니메이션(매님) 공통 스타일.
장면 파일: jobs/<작업>/manim/*.py  →  자동 작업 '설명 애니메이션 만들기'가 jobs/<작업>/manim_out/<장면이름>.mp4 로 만든다.
장면 파일 맨 위에:  import sys; sys.path.insert(0, "pipeline"); from manim_theme import *
- 화면: 1920x1080, 30fps, 배경 짙은 남색 (롱폼 화면과 어울리게)
- 글자: 한글은 꼭 T() 로 (Noto Sans CJK KR). 수식(LaTeX)은 쓰지 않는다 — 설치가 무겁고 한글과 안 맞음
- 색: 흰 글자, 하늘색 포인트(ACC), 노란 숫자(NUM), 빨강 경고(WARN) — 썸네일 스타일과 같은 세 가지 색
- 자막은 넣지 않는다 (롱폼 편집기가 대본 자막을 따로 얹음). 화면 아래 1/4(y < -2.2)은 비워 둔다
"""
from manim import *

config.pixel_width, config.pixel_height, config.frame_rate = 1920, 1080, 30
config.background_color = "#0B1426"

BG = "#0B1426"
ACC = "#5AD2FF"     # 하늘색 포인트
NUM = "#FFC83D"     # 노란 숫자
WARN = "#FF5A4E"    # 빨강
OCEAN = "#2F7BD8"
LAND = "#3FA66B"
DIM = "#7A8AA6"
FONT = "Noto Sans CJK KR"


def T(text, size=40, color=WHITE, weight=BOLD, **kw):
    """한글 글자."""
    return Text(text, font=FONT, font_size=size, color=color, weight=weight, **kw)


def label_box(text, size=34, color=NUM, **kw):
    """숫자 강조 박스 (썸네일의 노란 숫자 박스와 같은 모양)."""
    t = T(text, size, color, **kw)
    box = RoundedRectangle(corner_radius=0.18, width=t.width + 0.6, height=t.height + 0.4,
                           stroke_color=color, stroke_width=3, fill_color="#08101F", fill_opacity=0.85)
    return VGroup(box, t)


def earth(radius=2.2, tilt=0):
    """단순한 지구 단면(바다 원 + 위도선). 사실적 그림이 아니라 원리 설명용."""
    sea = Circle(radius=radius, stroke_color=ACC, stroke_width=3, fill_color=OCEAN, fill_opacity=0.9)
    lines = VGroup()
    for lat in (-60, -30, 0, 30, 60):
        y = radius * np.sin(np.radians(lat)); w = radius * np.cos(np.radians(lat))
        lines.add(Line([-w, y, 0], [w, y, 0], stroke_color=WHITE, stroke_opacity=0.25 if lat else 0.6, stroke_width=2))
    axis = DashedLine([0, -radius * 1.25, 0], [0, radius * 1.25, 0], color=WHITE, stroke_opacity=0.5)
    g = VGroup(sea, lines, axis)
    if tilt:
        g.rotate(np.radians(tilt))
    return g


def title_card(text, sub=None):
    """장면 맨 위 작은 제목."""
    g = VGroup(T(text, 40, WHITE))
    if sub:
        g.add(T(sub, 26, DIM, weight=NORMAL))
    g.arrange(DOWN, buff=0.15).to_edge(UP, buff=0.5)
    return g
