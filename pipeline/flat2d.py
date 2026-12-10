# 2D 그림 애니메이션 공통 부품 (평면 일러스트 스타일) — 과학 영상 설명 장면용
# 사용: from flat2d import *   (manim_theme 위에 얹어 씀)
import json, os, random
from manim_theme import *

SKY1, SKY2 = "#14274A", "#2E5C8A"
SEA1, SEA2 = "#0B3A5C", "#05192C"
CLOUD_L, CLOUD_M, CLOUD_D = "#F4F1EA", "#D9D6CF", "#AEB4BF"
VAPOR, HEAT, COLD = "#59C8FF", "#FF8A3D", "#5B8CFF"
LANDC = "#3E7D5A"
GLOW = "#FFB067"


class Timed(Scene):
    """대사 길이에 맞춰 장면을 진행: self.go(줄번호) 로 그 줄이 시작하는 시각까지 기다림.
    durs.json (줄번호 → 화면 길이초) 은 장면 파일과 같은 폴더에 있음."""
    LINES = []          # 이 장면이 맡는 줄 번호들 (연속)
    DURS_FILE = None

    def setup(self):
        d = json.load(open(self.DURS_FILE, encoding="utf-8"))
        self.starts, t = {}, 0.0
        for ln in self.LINES:
            self.starts[ln] = t; t += d[str(ln)]
        self.total = t

    def go(self, ln):
        dt = self.starts[ln] - self.renderer.time
        if dt > 0.04:
            self.wait(dt)

    def finish(self):
        dt = self.total - self.renderer.time
        if dt > 0.04:
            self.wait(dt)


def sky_bg(w=15, h=8.2, y0=-4.1, c1=SKY2, c2=SKY1, n=20):
    return VGroup(*[Rectangle(width=w, height=h / n + 0.02, stroke_width=0,
                              fill_color=interpolate_color(ManimColor(c1), ManimColor(c2), i / (n - 1)), fill_opacity=1)
                    .move_to([0, y0 + h / n * (i + 0.5), 0]) for i in range(n)])


def sea_bands(top, bottom, w=15, n=6, amp=0.06):
    g = VGroup()
    h = (top - bottom) / n
    for i in range(n):
        y = top - i * h
        xs = np.linspace(-w / 2, w / 2, 50)
        pts = [[x, y + amp * np.sin(2.1 * x + i * 1.3), 0] for x in xs]
        band = VMobject(stroke_width=0, fill_color=interpolate_color(ManimColor(SEA1), ManimColor(SEA2), i / max(1, n - 1)), fill_opacity=1)
        band.set_points_as_corners([*pts, [w / 2, bottom - 0.1, 0], [-w / 2, bottom - 0.1, 0], pts[0]])
        g.add(band)
    return g


def puff(x, y, r, shade=False):
    base = Circle(radius=r, stroke_width=0, fill_color=CLOUD_D if shade else CLOUD_M, fill_opacity=1).move_to([x, y - r * 0.12, 0])
    top = Circle(radius=r * 0.92, stroke_width=0, fill_color=CLOUD_L, fill_opacity=1).move_to([x - r * 0.08, y + r * 0.06, 0])
    return VGroup(base, top)


def storm_section(cx=0, sea_y=-1.6, top=2.4, s=1.0, seed=3):
    """태풍 단면: 양쪽 눈벽 기둥 + 모루구름 + 바깥 비구름 탑. 반환 (left, right)."""
    rnd = random.Random(seed)
    def col(side):
        g = VGroup(); z0 = sea_y + 0.3 * s; y = z0
        while y < top:
            k = (y - z0) / (top - z0); x = cx + side * s * (1.0 + 0.7 * k)
            for dx in (-0.2, 0.2):
                g.add(puff(x + side * dx * s + rnd.uniform(-0.06, 0.06), y + rnd.uniform(-0.06, 0.06), rnd.uniform(0.34, 0.42) * s, shade=(side * dx < 0)))
            y += 0.4 * s
        x = cx + side * 1.7 * s
        while abs(x - cx) < 4.2 * s:
            g.add(puff(x, top + 0.15 * s - 0.05 * abs(x - cx), rnd.uniform(0.32, 0.4) * s)); x += side * 0.38 * s
        for ox, tt in ((2.5, sea_y + 1.9 * s), (3.3, sea_y + 1.2 * s)):
            y = z0
            while y < tt:
                g.add(puff(cx + side * ox * s, y, rnd.uniform(0.28, 0.33) * s, shade=True)); y += 0.36 * s
        return g
    return col(-1), col(1)


def storm_top(r=2.6, arms=4, center=ORIGIN):
    """위에서 본 태풍 (나선 팔 + 눈)."""
    g = VGroup()
    for a in range(arms):
        ph = a * TAU / arms
        f = ParametricFunction(lambda t, ph=ph: np.array([r * (0.18 + 0.82 * t) * np.cos(ph + 4.2 * t), r * (0.18 + 0.82 * t) * np.sin(ph + 4.2 * t), 0]),
                               t_range=[0, 1], stroke_color=CLOUD_L, stroke_width=26, stroke_opacity=0.85)
        g.add(f)
    disk = Circle(radius=r * 0.55, stroke_width=0, fill_color=CLOUD_M, fill_opacity=0.9)
    eye = Circle(radius=r * 0.12, stroke_width=0, fill_color=SEA1, fill_opacity=1)
    out = VGroup(disk, g, eye).move_to(center)
    return out


def mushroom(h=1.0, color=HEAT):
    stem = Rectangle(width=0.22 * h, height=0.7 * h, stroke_width=0, fill_color=color, fill_opacity=1).shift(DOWN * 0.15 * h)
    cap = Ellipse(width=0.9 * h, height=0.45 * h, stroke_width=0, fill_color=color, fill_opacity=1).shift(UP * 0.3 * h)
    ring = Ellipse(width=0.55 * h, height=0.16 * h, stroke_width=0, fill_color=color, fill_opacity=0.8).shift(DOWN * 0.05 * h)
    base = Ellipse(width=0.8 * h, height=0.18 * h, stroke_width=0, fill_color=color, fill_opacity=0.7).shift(DOWN * 0.5 * h)
    return VGroup(base, stem, ring, cap)


def gauge(val=0.5, label="기압", r=1.0):
    """반원 계기판. val 0~1. needle 은 g.needle."""
    arc = Arc(radius=r, start_angle=PI, angle=-PI, stroke_color=WHITE, stroke_width=6)
    ticks = VGroup(*[Line(r * 0.85 * np.array([np.cos(a), np.sin(a), 0]), r * np.array([np.cos(a), np.sin(a), 0]), stroke_width=4, color=WHITE)
                     for a in np.linspace(PI, 0, 6)])
    lab = T(label, 26, DIM).next_to(arc, DOWN, buff=0.15)
    hub = Dot(radius=0.07, color=WHITE)
    g = VGroup(arc, ticks, lab, hub)
    ang = PI * (1 - val)
    needle = Line(ORIGIN, r * 0.8 * np.array([np.cos(ang), np.sin(ang), 0]), stroke_width=7, color=WARN)
    g.add(needle); g.needle = needle; g.r = r
    return g


def set_needle(g, val):
    ang = PI * (1 - val)
    c = g[3].get_center()
    return Line(c, c + g.r * 0.8 * np.array([np.cos(ang), np.sin(ang), 0]), stroke_width=7, color=WARN)


def bar(value, maxv, h=3.2, w=0.9, color=HEAT, base_y=-1.6, x=0):
    hh = max(0.02, h * value / maxv)
    return Rectangle(width=w, height=hh, stroke_width=0, fill_color=color, fill_opacity=1).move_to([x, base_y + hh / 2, 0])


def card(text, sub=None, color=NUM, size=44):
    g = VGroup(T(text, size, color))
    if sub:
        g.add(T(sub, int(size * 0.62), WHITE, weight=NORMAL))
    g.arrange(DOWN, buff=0.2)
    box = RoundedRectangle(corner_radius=0.25, width=g.width + 0.9, height=g.height + 0.6, stroke_color=color, stroke_width=3,
                           fill_color="#08101F", fill_opacity=0.88)
    return VGroup(box, g)


def counter(pos, size=100, color=NUM, start=0):
    """LaTeX 없이 쓰는 숫자 카운터. (tracker, mobject) 반환. tracker.animate.set_value(n) 로 올림."""
    vt = ValueTracker(start)
    mob = always_redraw(lambda: T(f"{int(round(vt.get_value()))}", size, color).move_to(pos))
    return vt, mob


# ---------------- 실제 지도 (Natural Earth, 퍼블릭 도메인) ----------------
# 지도 장면은 손으로 그린 모양 대신 이것을 쓴다. pipeline/geo/ 의 데이터(지도 데이터 받기 워크플로).
_GEO = {}


def _geo(name):
    if name not in _GEO:
        import json as _j
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geo", name + ".json")
        _GEO[name] = _j.load(open(p, encoding="utf-8"))["countries"]
    return _GEO[name]


def geo_map(lon0, lon1, lat0, lat1, width=14.4, center=(0, 0), data=None, fill=LANDC, stroke="#BFE3C9",
            stroke_width=1.5, highlight=None, tol=0.02, sea=None):
    # 태평양 가운데 지도: lon1 을 180 보다 크게 주면(예: 100~300) 서경 쪽 땅을 +360 으로 옮겨 그린다.
    """경도 lon0~lon1, 위도 lat0~lat1 범위를 width(화면 단위) 폭으로 그린 지도.
    돌려주는 값: (지도 VGroup, P) — P(lon, lat) 는 그 지점의 화면 좌표.
    highlight={"KOR": "#FF5A3C", ...} 나라 코드(ISO3)별 색. data 생략 시 범위가 좁으면 동아시아 10m, 아니면 세계 50m.
    sea 를 주면 그 색 바다 사각형을 깐다(지도 범위 크기)."""
    import numpy as _np
    highlight = highlight or {}
    if data is None:
        data = "east_asia_10m" if (lon0 >= 100 and lon1 <= 160 and lat0 >= 15 and lat1 <= 60) else "world_50m"
    if lon1 > 180 and lon0 < 180:
        pass
    # 등장방형 투영: 가운데 위도에서 가로·세로 비율이 맞도록 경도 쪽을 cos(위도)로 줄인다
    latm = _np.radians((lat0 + lat1) / 2)
    sx = max(_np.cos(latm), 0.3)
    k = width / ((lon1 - lon0) * sx)
    cx0, cy0 = (lon0 + lon1) / 2, (lat0 + lat1) / 2

    def P(lon, lat):
        return _np.array([center[0] + (lon - cx0) * sx * k, center[1] + (lat - cy0) * k, 0])

    grp = VGroup()
    if sea:
        a, b = P(lon0, lat0), P(lon1, lat1)
        grp.add(Rectangle(width=abs(b[0] - a[0]), height=abs(b[1] - a[1]), stroke_width=0, fill_color=sea, fill_opacity=1).move_to((a + b) / 2))
    pad = 3
    for c in _geo(data):
        col = highlight.get(c["iso"], fill)
        for ring in c["rings"]:
            if lon1 > 180 and max(p[0] for p in ring) < lon0:
                ring = [[x + 360, y] for x, y in ring]
            xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
            if max(xs) < lon0 - pad or min(xs) > lon1 + pad or max(ys) < lat0 - pad or min(ys) > lat1 + pad:
                continue
            pts, last = [], None
            for lon, lat in ring:
                q = P(lon, lat)
                if last is None or abs(q[0] - last[0]) + abs(q[1] - last[1]) > tol:
                    pts.append(q); last = q
            if len(pts) < 3:
                continue
            poly = Polygon(*pts, fill_color=col, fill_opacity=1, stroke_color=stroke, stroke_width=stroke_width)
            poly.iso = c["iso"]
            grp.add(poly)
    return grp, P


def geo_country(map_grp, iso):
    """지도에서 한 나라(ISO3)의 조각들만 모은 VGroup (색 바꾸기·깜빡이기용)."""
    return VGroup(*[m for m in map_grp if getattr(m, "iso", None) == iso])
