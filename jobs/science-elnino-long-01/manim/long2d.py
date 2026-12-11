# 엘니뇨 롱폼 설명 장면 (가로 1920x1080, 2D 그림 애니메이션). 장면마다 맡은 대사 줄(LINES)에 맞춰 진행.
# 자막이 아래(y < -2.7)에 깔리므로 그림은 그 위에 둔다.
import sys, os; sys.path.insert(0, "pipeline")
from flat2d import *
config.background_color = SKY1
DF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "durs.json")
WARMC = "#FF5A3C"; SAND = "#C9A46A"; DRY = "#8A5A2B"


def fcount(pos, size=110, color=NUM, start=0.0, fmt="{:.1f}", suffix="℃"):
    vt = ValueTracker(start)
    mob = always_redraw(lambda: T(fmt.format(vt.get_value()) + suffix, size, color).move_to(pos))
    return vt, mob


def poly(pts, color=LANDC, op=1.0, stroke=0, sc=WHITE):
    return Polygon(*[[x, y, 0] for x, y in pts], fill_color=color, fill_opacity=op, stroke_width=stroke, stroke_color=sc)


def korea(s=1.0, at=(0, 0)):
    pts = [(0.0, 1.6), (0.45, 1.5), (0.55, 1.0), (0.75, 0.4), (0.8, -0.3), (0.55, -0.95), (0.1, -1.1), (-0.3, -0.9),
           (-0.45, -0.35), (-0.35, 0.2), (-0.55, 0.6), (-0.35, 1.0), (-0.45, 1.4)]
    return poly([(at[0] + x * s, at[1] + y * s) for x, y in pts], LANDC, 1, 3, "#BFE3C9")


def japan(s=1.0, at=(0, 0)):
    pts = [(-0.6, -1.3), (-0.2, -1.0), (0.3, -0.6), (0.8, 0.1), (1.1, 0.8), (1.25, 1.5), (1.05, 1.6), (0.7, 0.9),
           (0.3, 0.2), (-0.2, -0.45), (-0.7, -1.05)]
    return poly([(at[0] + x * s, at[1] + y * s) for x, y in pts], LANDC, 1, 2, "#BFE3C9")


def samerica(s=1.0, at=(0, 0)):
    pts = [(-0.6, 2.0), (0.2, 2.1), (1.0, 1.6), (1.7, 1.0), (1.9, 0.4), (1.5, -0.3), (1.0, -1.0), (0.5, -1.8),
           (0.1, -2.6), (-0.15, -2.7), (-0.25, -1.8), (-0.45, -0.8), (-0.9, 0.2), (-1.1, 0.9), (-0.9, 1.5)]
    return poly([(at[0] + x * s, at[1] + y * s) for x, y in pts], LANDC, 1, 3, "#BFE3C9")


def ocean_bg():
    return Rectangle(width=15, height=8.2, stroke_width=0, fill_color="#0E3557", fill_opacity=1)


def fish(at, c="#FFD166", s=1.0):
    body = Ellipse(width=0.42 * s, height=0.2 * s, fill_color=c, fill_opacity=1, stroke_width=0).move_to(at)
    tail = Triangle(fill_color=c, fill_opacity=1, stroke_width=0).scale(0.09 * s).rotate(-PI / 2).next_to(body, LEFT, buff=-0.03)
    return VGroup(body, tail)


def person(c=WHITE, s=1.0):
    head = Circle(radius=0.11 * s, fill_color=c, fill_opacity=1, stroke_width=0)
    body = RoundedRectangle(corner_radius=0.08 * s, width=0.26 * s, height=0.32 * s, fill_color=c, fill_opacity=1, stroke_width=0)
    return VGroup(head, body).arrange(DOWN, buff=0.03)


def thermo(at, h=3.2):
    tube = RoundedRectangle(corner_radius=0.2, width=0.45, height=h, stroke_color=WHITE, stroke_width=4).move_to(at)
    bulb = Circle(radius=0.38, stroke_color=WHITE, stroke_width=4, fill_color=WARMC, fill_opacity=1).next_to(tube, DOWN, buff=-0.12)
    return VGroup(tube, bulb)


def H(at, size=80, c=WARMC):
    ring = Circle(radius=0.55 * size / 80, stroke_color=c, stroke_width=6, fill_color=c, fill_opacity=0.18).move_to(at)
    return VGroup(ring, T("H", size, c).move_to(at))


def timeline(y=1.6):
    ln = Line([-6.2, y, 0], [6.2, y, 0], color=WHITE, stroke_width=4)
    return ln


# ---------------- 0. 이상한 12월 (1~4) ----------------
class Mystery(Timed):
    LINES = [6]; DURS_FILE = DF
    def construct(self):
        q = T("?", 260, NUM)
        c = card("범인의 이름은…", color=WHITE, size=46).move_to([0, -1.6, 0])
        self.play(FadeIn(q, scale=0.4), run_time=0.6)
        self.play(FadeIn(c, shift=UP * 0.3), q.animate.shift(UP * 0.8), run_time=0.5)
        self.play(q.animate.scale(1.12), rate_func=there_and_back, run_time=0.6)
        self.finish()


# ---------------- 1. 이름의 비밀 (8~9) ----------------
class Name(Timed):
    LINES = [8, 9]; DURS_FILE = DF
    def construct(self):
        t = T("El Niño", 170, WHITE).move_to([0, 0.8, 0])
        sub = T("엘니뇨", 60, ACC).next_to(t, DOWN, buff=0.3)
        self.play(Write(t), run_time=1.1); self.play(FadeIn(sub), run_time=0.4)
        self.go(9)
        self.play(VGroup(t, sub).animate.scale(0.55).move_to([-3.6, 1.6, 0]), run_time=0.6)
        boy = VGroup(T("el niño", 50, WHITE), T("= 남자아이", 40, DIM)).arrange(DOWN, buff=0.2).move_to([-3.6, -0.6, 0])
        star = Star(n=5, outer_radius=0.9, inner_radius=0.38, fill_color=NUM, fill_opacity=1, stroke_width=0).move_to([3.2, 1.6, 0])
        jesus = VGroup(T("El Niño", 56, NUM), T("= 아기 예수", 52, WHITE)).arrange(DOWN, buff=0.2).move_to([3.2, -0.6, 0])
        self.play(FadeIn(boy, shift=UP * 0.2), run_time=0.5)
        self.play(GrowFromCenter(star), FadeIn(jesus, shift=UP * 0.2), run_time=0.7)
        self.play(Flash(star, color=NUM, line_length=0.6, num_lines=16), run_time=0.6)
        self.finish()


# ---------------- 페루 앞바다 (10~11) ----------------
def peru_section():
    sky = sky_bg(); sea = Rectangle(width=15, height=4.0, stroke_width=0, fill_color=SEA1, fill_opacity=1).move_to([0, -0.9, 0])
    deep = Rectangle(width=15, height=1.8, stroke_width=0, fill_color=COLD, fill_opacity=0.55).move_to([0, -2.0, 0])
    coast = poly([(4.2, 1.1), (7.2, 1.1), (7.2, -2.9), (5.2, -2.9), (4.6, -0.6)], SAND, 1)
    return VGroup(sky, sea, deep, coast)


class PeruWarm(Timed):
    LINES = [13, 14, 15]; DURS_FILE = DF
    def construct(self):
        sec = peru_section(); self.add(sec)
        fs = VGroup(*[fish([x, y, 0]) for x, y in ((-3.0, -0.3), (-2.2, -0.6), (-1.0, -0.2), (0.2, -0.5), (1.3, -0.3), (-0.4, -0.9))])
        self.add(fs)
        warm = Rectangle(width=15, height=0.1, stroke_width=0, fill_color=WARMC, fill_opacity=0.75).move_to([-7.5, 0.95, 0], aligned_edge=LEFT + UP)
        self.play(warm.animate.stretch_to_fit_height(1.3, about_edge=UP), run_time=0.9)
        lab = card("따뜻한 물이 위를 덮음", color=WARMC, size=34).move_to([-2.4, 2.6, 0])
        self.play(FadeIn(lab), *[f.animate.shift(np.array([np.random.uniform(-3, 3), -3.5, 0])).set_opacity(0) for f in fs], run_time=1.2)
        cut = card("영양분 끊김 → 물고기 사라짐", color=WHITE, size=32).move_to([2.0, -1.8, 0])
        self.play(FadeIn(cut), run_time=0.4)
        self.go(14)
        self.play(FadeOut(VGroup(sec, warm, lab, cut)), run_time=0.3)
        cal = VGroup(RoundedRectangle(corner_radius=0.2, width=3.0, height=3.2, fill_color=WHITE, fill_opacity=1, stroke_width=0),
                     Rectangle(width=3.0, height=0.8, fill_color=WARN, fill_opacity=1, stroke_width=0)).move_to([-3.2, 0.6, 0])
        cal[1].align_to(cal[0], UP)
        mon = T("12월", 40, WHITE).move_to(cal[1]); day = T("25", 110, "#1A1A1A").move_to(cal[0].get_center() + DOWN * 0.35)
        self.play(FadeIn(cal), FadeIn(mon), FadeIn(day), run_time=0.5)
        cur = CurvedArrow([0.0, -1.2, 0], [4.6, 1.4, 0], color=WARMC, stroke_width=14, angle=-PI / 4)
        lab2 = card("따뜻한 해류 = 아기 예수", color=NUM, size=38).move_to([2.6, 2.9, 0])
        self.play(Create(cur), run_time=0.8); self.play(FadeIn(lab2), run_time=0.4)
        self.go(15)
        yr = T("2026", 34, WHITE).next_to(mon, LEFT, buff=0.15)
        self.play(FadeOut(day), FadeOut(lab2), FadeOut(cur), run_time=0.3)
        now = T("지금", 80, "#1A1A1A").move_to(cal[0].get_center() + DOWN * 0.35)
        self.play(FadeIn(now, scale=1.3), FadeIn(yr), run_time=0.5)
        season = card("엘니뇨가 찾아오는 계절", color=WARMC, size=40).move_to([2.4, 0.6, 0])
        self.play(FadeIn(season, shift=LEFT * 0.3), run_time=0.5)
        self.finish()


# ---------------- 2. 500년 전의 엘니뇨 (16~20) ----------------
# ---------------- 3. 1877년 대기근 (21~26) ----------------
def world_blobs():
    land = VGroup(
        poly([(-6.2, 1.8), (-4.6, 2.6), (-3.6, 2.0), (-3.9, 0.6), (-4.8, 0.2), (-5.8, 0.8)], LANDC, 1),            # 북미
        poly([(-4.4, -0.2), (-3.4, -0.4), (-3.0, -1.4), (-3.6, -2.6), (-4.2, -1.6)], LANDC, 1),                   # 남미(브라질)
        poly([(-1.6, 2.4), (0.4, 2.8), (2.8, 2.6), (3.6, 1.8), (2.2, 1.2), (0.2, 1.4), (-1.4, 1.6)], LANDC, 1),   # 유라시아
        poly([(-1.4, 1.1), (0.0, 1.1), (0.6, 0.0), (0.0, -1.6), (-0.8, -1.4), (-1.6, 0.2)], LANDC, 1),            # 아프리카
        poly([(1.4, 1.1), (2.1, 1.1), (1.8, 0.0)], LANDC, 1),                                                    # 인도
        poly([(2.4, 1.7), (3.4, 1.7), (3.3, 0.9), (2.5, 0.9)], LANDC, 1),                                        # 중국
        poly([(3.6, -1.0), (4.8, -0.9), (4.9, -1.8), (3.8, -1.9)], LANDC, 1))                                    # 호주
    return land


# ---------------- 4. 감시의 시작 (28) / 크리스마스섬 (30~32) / 1997 (35~36) ----------------
class Watch(Timed):
    LINES = [28]; DURS_FILE = DF
    def construct(self):
        tl = timeline(0.6)
        marks = VGroup(*[VGroup(Line([x, 0.45, 0], [x, 0.75, 0], color=WHITE, stroke_width=3), T(s, 34, DIM).move_to([x, 1.2, 0]))
                         for x, s in ((-4.5, "1877"), (4.5, "1982"))])
        cur = Triangle(fill_color=NUM, fill_opacity=1, stroke_width=0).scale(0.25).rotate(PI).move_to([-4.5, 0.15, 0])
        self.play(Create(tl), FadeIn(marks), FadeIn(cur), run_time=0.5)
        self.play(cur.animate.move_to([4.5, 0.15, 0]), run_time=1.4)
        self.play(FadeIn(card("100년 뒤에도 예측 불가", color=WHITE, size=44).move_to([0, -1.2, 0])), run_time=0.5)
        self.finish()


# ---------------- 5. 2026년 기록 (37~43) ----------------
class Record(Timed):
    LINES = [37, 38, 39, 40, 41, 42, 43]; DURS_FILE = DF
    def construct(self):
        tl = timeline(0.6); cur = Triangle(fill_color=NUM, fill_opacity=1, stroke_width=0).scale(0.25).rotate(PI).move_to([-5.0, 0.15, 0])
        y = T("2026", 140, WARMC).move_to([0, 2.4, 0])
        self.play(Create(tl), FadeIn(cur), run_time=0.3); self.play(cur.animate.move_to([5.0, 0.15, 0]), FadeIn(y, scale=0.6), run_time=0.9)
        self.go(38)
        self.clear()
        m, P = geo_map(100, 300, -30, 40, width=14.6, center=(0, 0.0), sea="#0E3557", stroke_width=0.8)
        self.add(m)
        eq = DashedLine(P(100, 0), P(300, 0), color=DIM, dash_length=0.2)
        box = Rectangle(width=abs(P(240, 0)[0] - P(190, 0)[0]), height=abs(P(0, 5)[1] - P(0, -5)[1]), stroke_color=NUM, stroke_width=6,
                        fill_color=WARMC, fill_opacity=0.35).move_to(P(215, 0))
        lab = card("적도 태평양 한가운데", "평소보다 몇 ℃ 뜨거운가?", color=NUM, size=36).move_to(P(215, 0) + UP * 2.0)
        self.play(Create(eq), run_time=0.4)
        self.play(Create(box), FadeIn(lab), run_time=0.8)
        self.go(39)
        self.clear()
        th = thermo([-4.5, 0.4, 0], 4.4); self.add(th)
        levels = [(0.5, "약한 엘니뇨", "#FFD166"), (1.5, "강한 엘니뇨", HEAT), (2.0, "슈퍼 엘니뇨", WARN)]
        y0, scale_ = -1.7, 1.1
        tags = VGroup()
        for v, s, c in levels:
            yy = y0 + v * scale_
            tick = Line([-4.1, yy, 0], [-3.4, yy, 0], color=c, stroke_width=5)
            t = VGroup(T(f"+{v}℃", 36, c), T(s, 36, WHITE)).arrange(RIGHT, buff=0.4).next_to(tick, RIGHT, buff=0.3)
            self.play(Create(tick), FadeIn(t), run_time=0.5); tags.add(tick, t)
        self.go(40)
        fill = Rectangle(width=0.3, height=0.05, stroke_width=0, fill_color=WARN, fill_opacity=1).move_to([-4.5, -1.75, 0], aligned_edge=DOWN)
        self.add(fill)
        self.play(fill.animate.stretch_to_fit_height(2.3 * scale_ + 0.05, about_edge=DOWN), run_time=2.0)
        self.play(Flash(fill.get_top(), color=WARN, line_length=0.4), run_time=0.4)
        self.go(41)
        self.clear()
        ax = VGroup(Line([-5.5, -2.3, 0], [5.5, -2.3, 0], color=DIM), Line([-5.5, -2.3, 0], [-5.5, 2.9, 0], color=DIM))
        def yv(v): return -2.3 + v * 1.4
        rec = DashedLine([-5.5, yv(2.8), 0], [5.5, yv(2.8), 0], color=WHITE, dash_length=0.15)
        recl = T("2015 최고 기록", 26, WHITE).next_to(rec, UP, buff=0.08).set_x(-3.6)
        def curve(peak, c, w=5):
            return FunctionGraph(lambda x: yv(peak * np.exp(-((x - 1.0) ** 2) / 6.0) * (1 if x < 1 else 1)), x_range=[-5.4, 4.0], color=c, stroke_width=w)
        c97 = curve(2.4, "#8FA3C2"); c15 = curve(2.8, HEAT); c26 = FunctionGraph(lambda x: yv(3.11 * np.exp(-((x - 1.0) ** 2) / 6.0)), x_range=[-5.4, 1.0], color=WARN, stroke_width=8)
        leg = VGroup(T("1997", 28, "#8FA3C2"), T("2015", 28, HEAT), T("2026", 32, WARN)).arrange(RIGHT, buff=0.6).move_to([2.8, 3.3, 0])
        self.play(Create(ax), Create(rec), FadeIn(recl), FadeIn(leg), run_time=0.5)
        self.play(Create(c97), Create(c15), run_time=1.0)
        self.play(Create(c26), run_time=1.2)
        pk = card("9월 21일 3.11℃", color=WARN, size=36).move_to([-1.6, yv(3.11) + 0.7, 0])
        self.play(FadeIn(pk, scale=1.2), Flash([1.0, yv(3.11), 0], color=WARN), run_time=0.6)
        self.go(42)
        fc = DashedLine([1.0, yv(3.11), 0], [2.6, yv(3.6), 0], color=WARN, dash_length=0.15, stroke_width=6)
        fl = card("12~2월 예보 3.6℃", color=NUM, size=32).move_to([4.0, yv(3.6) + 0.5, 0])
        self.play(Create(fc), FadeIn(fl), run_time=0.8)
        self.go(43)
        stamp = VGroup(Circle(radius=1.4, stroke_color=WARN, stroke_width=10), T("1950년 이후\n최강", 40, WARN)).rotate(0.25).move_to([-3.0, 1.0, 0])
        self.play(FadeIn(stamp, scale=1.8), run_time=0.4)
        self.play(stamp.animate.scale(1.06), rate_func=there_and_back, run_time=0.4)
        self.finish()


# ---------------- 6. 우리나라는 왜 따뜻했나 (45~51) ----------------
def east_asia():
    bg = ocean_bg()
    siberia = poly([(-7.2, 4.1), (7.2, 4.1), (7.2, 2.9), (2.0, 2.7), (-1.0, 2.5), (-7.2, 2.6)], "#3A6B57", 1)
    china = poly([(-7.2, 2.6), (-1.0, 2.5), (-1.3, 1.2), (-2.2, 0.2), (-2.8, -1.4), (-4.0, -2.8), (-7.2, -2.8)], LANDC, 1)
    k = korea(0.95, (-0.2, 1.0)); j = japan(1.1, (1.4, 0.2))
    return VGroup(bg, siberia, china, k, j)


# ---------------- 7. 반전 (52~55) ----------------
class Winter(Timed):
    LINES = [52, 53, 54, 55]; DURS_FILE = DF
    def construct(self):
        closet = Rectangle(width=4.0, height=4.6, stroke_color="#C9A46A", stroke_width=8, fill_color="#3A2A1C", fill_opacity=1).move_to([0, 0.6, 0])
        rod = Line([-1.8, 2.4, 0], [1.8, 2.4, 0], color=WHITE, stroke_width=5)
        pads = VGroup(*[RoundedRectangle(corner_radius=0.2, width=0.9, height=2.2, fill_color=c, fill_opacity=1, stroke_width=0).move_to([x, 1.2, 0]) for x, c in ((-1.1, COLD), (0.0, "#2B2B2B"), (1.1, "#7A2E2E"))])
        self.play(FadeIn(closet), Create(rod), FadeIn(pads), run_time=0.6)
        self.play(FadeIn(T("패딩 넣어도 될까?", 50, NUM).move_to([0, 3.5, 0])), run_time=0.4)
        self.go(53)
        self.clear()
        months = VGroup(*[card(m, s, color=c, size=46) for m, s, c in (("12월", "따뜻", WARMC), ("1월", "한파 가능", COLD), ("2월", "따뜻", WARMC))]).arrange(RIGHT, buff=0.7).move_to([0, -0.6, 0])
        self.play(LaggedStart(*[FadeIn(mm, shift=UP * 0.3) for mm in months], lag_ratio=0.3), run_time=1.0)
        arc_ = VGroup(Circle(radius=0.9, stroke_color=WHITE, stroke_width=4, fill_color="#DCEBFF", fill_opacity=0.4).move_to([0, 2.7, 0]), T("북극", 28, WHITE).move_to([0, 2.7, 0]))
        down = Arrow([0, 1.8, 0], [0, 0.4, 0], color=COLD, stroke_width=12, buff=0)
        self.play(FadeIn(arc_), GrowArrow(down), months[1].animate.scale(1.12), run_time=0.8)
        self.go(54)
        self.clear()
        sky = sky_bg(c1="#2A3550", c2="#5B6B8C"); sea = Rectangle(width=15, height=2.4, stroke_width=0, fill_color="#1F5C7A", fill_opacity=1).move_to([0, -2.2, 0])
        self.add(sky, sea)
        cold = VGroup(*[Arrow([x, 3.6, 0], [x + 1.0, 2.4, 0], color=COLD, stroke_width=10, buff=0) for x in (-5, -2.5, 0)])
        self.play(LaggedStart(*[GrowArrow(c) for c in cold], lag_ratio=0.2), FadeIn(T("찬 공기", 34, COLD).move_to([-5.5, 3.6, 0])), run_time=0.6)
        vap = VGroup(*[Line([x, -1.0, 0], [x + 0.1, 0.6, 0], color=VAPOR, stroke_width=4) for x in np.linspace(-5, 4, 14)])
        self.play(Create(vap), FadeIn(T("따뜻한 바다 → 수증기", 34, VAPOR).move_to([3.5, -1.6, 0])), run_time=0.8)
        cl = VGroup(*[puff(x, 1.4, 0.7, shade=True) for x in np.linspace(-5, 5, 7)])
        self.play(FadeIn(cl, shift=UP * 0.3), run_time=0.6)
        flakes = VGroup(*[Star(n=6, outer_radius=0.12, inner_radius=0.05, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to([x, 0.6, 0]) for x in np.linspace(-5.5, 5.5, 20)])
        self.play(FadeIn(flakes), flakes.animate.shift(DOWN * 1.2), run_time=1.0)
        self.play(FadeIn(card("폭설의 연료", color=WHITE, size=44).move_to([0, 3.2, 0])), run_time=0.4)
        self.go(55)
        self.clear()
        ax = Line([-6, 0, 0], [6, 0, 0], color=DIM)
        g = FunctionGraph(lambda x: 1.6 * np.sin(1.3 * x) + 0.6 * np.sin(3.1 * x + 1), x_range=[-6, 6], color=NUM, stroke_width=7)
        self.play(Create(ax), Create(g), run_time=1.4)
        self.play(FadeIn(card("따뜻한 겨울에도 한파·폭설", color=WHITE, size=42).move_to([0, 3.0, 0])), run_time=0.4)
        self.finish()


# ---------------- 8. 마무리 (57) ----------------

LAND = LANDC; SEA = "#0E3557"


# ---------------- 0. 12월 기록 (2~4): 1행은 제주 사진 ----------------
class Jeju(Timed):
    LINES = [2, 3, 4]; DURS_FILE = DF
    def construct(self):
        base = Line([-3.5, -2.3, 0], [3.5, -2.3, 0], color=DIM, stroke_width=3)
        b1 = bar(23.3, 26, h=3.6, w=1.4, color=DIM, base_y=-2.3, x=-1.6); b2 = bar(25.2, 26, h=3.6, w=1.4, color=WARMC, base_y=-2.3, x=1.6)
        l1 = VGroup(T("23.3℃", 40, WHITE).next_to(b1, UP, buff=0.15), T("1936년", 30, DIM).next_to(base, DOWN, buff=0.15).set_x(-1.6))
        l2 = VGroup(T("25.2℃", 46, NUM).next_to(b2, UP, buff=0.15), T("2026년", 30, WHITE).next_to(base, DOWN, buff=0.15).set_x(1.6))
        self.play(Create(base), GrowFromEdge(b1, DOWN), FadeIn(l1), run_time=0.8)
        self.play(GrowFromEdge(b2, DOWN), FadeIn(l2), run_time=0.9)
        tag2 = card("12월 최고기온 · 제주", "90년 만의 새 기록", color=NUM, size=38).move_to([4.6, 2.4, 0])
        self.play(FadeIn(tag2, shift=LEFT * 0.3), run_time=0.4)
        self.go(3)
        self.play(FadeOut(VGroup(base, b1, b2, l1, l2, tag2)), run_time=0.3)
        m, P = geo_map(124.0, 131.6, 32.6, 39.0, width=7.2, center=(-2.6, 0.4), sea=SEA, highlight={"KOR": "#5FB37F"})
        self.play(FadeIn(m), run_time=0.6)
        pins = [((126.53, 33.50), "제주 25.2℃"), ((126.93, 33.46), "성산 25.4℃"), ((129.38, 35.50), "울산 장생포 25.3℃")]
        for i, ((lo, la), txt) in enumerate(pins):
            p = Dot(P(lo, la), radius=0.12, color=WARN)
            l = card(txt, color=WARMC, size=30).move_to([4.2, 1.6 - i * 1.1, 0])
            ln = Line(P(lo, la), l.get_left(), stroke_width=2, color=WARMC)
            self.play(GrowFromCenter(p), Create(ln), FadeIn(l), run_time=0.45)
        self.play(FadeIn(card("12월 25℃ 돌파, 관측 이래 처음", color=NUM, size=34).move_to([3.6, -1.9, 0])), run_time=0.4)
        self.go(4)
        self.clear()
        ax = Line([-4.5, -2.2, 0], [4.5, -2.2, 0], color=DIM, stroke_width=3)
        pad = VGroup(RoundedRectangle(corner_radius=0.2, width=1.3, height=1.5, fill_color=COLD, fill_opacity=1, stroke_width=0), T("패딩", 30, WHITE)).arrange(DOWN, buff=0.15).move_to([-3.0, 0.6, 0])
        shorts = VGroup(RoundedRectangle(corner_radius=0.15, width=1.2, height=0.9, fill_color=HEAT, fill_opacity=1, stroke_width=0), T("반바지", 30, WHITE)).arrange(DOWN, buff=0.15).move_to([0.2, -0.6, 0])
        bowl = VGroup(Arc(radius=0.6, start_angle=PI, angle=PI, stroke_color=WHITE, stroke_width=8), T("냉면", 30, WHITE)).arrange(DOWN, buff=0.15).move_to([3.2, -0.6, 0])
        self.play(Create(ax), FadeIn(pad), FadeIn(shorts), FadeIn(bowl), run_time=0.5)
        self.play(pad.animate.shift(DOWN * 1.6), shorts.animate.shift(UP * 2.0), bowl.animate.shift(UP * 2.0), run_time=1.2)
        self.play(FadeIn(T("겨울인데?", 54, NUM).move_to([0, 3.0, 0]), scale=1.3), run_time=0.4)
        self.finish()


# ---------------- 페루 앞바다 원리 (11) : 10행은 어부 사진 ----------------
class Peru(Timed):
    LINES = [11]; DURS_FILE = DF
    def construct(self):
        sec = peru_section(); self.add(sec)
        ups = VGroup(*[Arrow([x, -2.7, 0], [x + 0.4, 0.4, 0], color=COLD, stroke_width=8, buff=0) for x in (-3.5, -1.5, 0.5, 2.5)])
        self.play(LaggedStart(*[GrowArrow(a) for a in ups], lag_ratio=0.2), run_time=1.0)
        self.play(FadeIn(card("차갑고 영양 많은 물이 위로", color=COLD, size=34).move_to([-2.4, 2.6, 0])), run_time=0.4)
        fs = VGroup(*[fish([x, y, 0]) for x, y in ((-3.0, 0.1), (-2.2, -0.3), (-1.0, 0.2), (0.2, -0.2), (1.3, 0.15), (-0.4, -0.6), (2.2, -0.4))])
        self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.4) for f in fs], lag_ratio=0.1), run_time=0.9)
        self.play(fs.animate.shift(RIGHT * 0.5), run_time=1.0)
        self.finish()


# ---------------- 2. 500년 전 (16~17) : 18행은 피사로 초상화 ----------------
class History(Timed):
    LINES = [16, 17]; DURS_FILE = DF
    def construct(self):
        tl = timeline(2.6); self.add(tl)
        marks = VGroup(*[VGroup(Line([x, 2.45, 0], [x, 2.75, 0], color=WHITE, stroke_width=3), T(s, 26, DIM).move_to([x, 3.1, 0]))
                         for x, s in ((-5.5, "1500"), (-2.75, "1700"), (0, "1800"), (2.75, "1900"), (5.5, "2026"))])
        cur = Triangle(fill_color=NUM, fill_opacity=1, stroke_width=0).scale(0.22).rotate(PI).move_to([5.5, 2.2, 0])
        self.play(FadeIn(marks), FadeIn(cur), run_time=0.5)
        no = T("요즘 생긴 현상? NO", 56, WARN).move_to([0, 0.6, 0])
        self.play(cur.animate.move_to([-1.0, 2.2, 0]), FadeIn(no), run_time=1.2)
        self.go(17)
        self.play(cur.animate.move_to([-5.5, 2.2, 0]), FadeOut(no), run_time=0.8)
        self.play(FadeIn(card("1500년대", "유럽인이 아메리카에 처음 도착", color=NUM, size=40).move_to([0, 0.2, 0]), shift=UP * 0.3), run_time=0.6)
        self.finish()


# ---------------- 피사로 항로 지도 + 리듬 (19~20) ----------------
class HistMap(Timed):
    LINES = [19, 20]; DURS_FILE = DF
    def construct(self):
        m, P = geo_map(-100, -55, -22, 14, width=8.0, center=(1.6, 0.3), sea=SEA, highlight={"PER": "#C98A4B"})
        self.add(m)
        route = VMobject(stroke_color=NUM, stroke_width=6).set_points_smoothly([P(-79.5, 8.8), P(-80.5, 4.0), P(-81.2, 0.0), P(-80.5, -3.6), P(-79.8, -7.5)])
        winds = VGroup(*[Arrow(P(lo + 3, la + 3), P(lo, la), color=WARMC, stroke_width=8, buff=0) for lo, la in ((-84, 5), (-85, 0), (-84, -5))])
        lab = card("1525년 피사로 원정", "엘니뇨 해의 바람을 타고 남쪽으로", color=WHITE, size=32).move_to([-4.2, 1.6, 0])
        self.play(FadeIn(lab), Create(route), run_time=1.4)
        self.play(LaggedStart(*[GrowArrow(w) for w in winds], lag_ratio=0.2), run_time=0.8)
        self.play(FadeIn(card("페루", color="#C98A4B", size=32).move_to(P(-74, -9))), run_time=0.3)
        self.go(20)
        self.clear()
        wave = FunctionGraph(lambda x: 0.8 * np.sin(1.6 * x) * (0.6 + 0.4 * np.sin(0.37 * x + 1)), x_range=[-6.5, 6.5], color=WARMC, stroke_width=6).shift(UP * 0.4)
        base = Line([-6.5, 0.4, 0], [6.5, 0.4, 0], color=DIM, stroke_width=2)
        self.play(Create(base), Create(wave), run_time=2.0)
        self.play(FadeIn(card("몇 년마다 돌아오는 지구의 리듬", color=NUM, size=38).move_to([0, 2.8, 0])), run_time=0.4)
        self.finish()


# ---------------- 3. 1877 대기근 (21~23) : 24·25행은 당시 기록 그림 ----------------
class Famine(Timed):
    LINES = [21, 22, 23]; DURS_FILE = DF
    def construct(self):
        wave = FunctionGraph(lambda x: 0.6 * np.sin(1.6 * x), x_range=[-6.5, 6.5], color=DIM, stroke_width=5).shift(UP * 0.4)
        self.add(wave)
        peak = FunctionGraph(lambda x: 2.4 * np.exp(-((x - 0.98) ** 2) / 0.18), x_range=[0.2, 1.8], color=WARN, stroke_width=9).shift(UP * 0.4)
        self.play(Create(peak), run_time=0.8)
        self.play(FadeIn(card("재앙", color=WARN, size=48).move_to([1.0, 3.3, 0]), scale=1.3), run_time=0.4)
        self.go(22)
        self.clear()
        m, P = geo_map(-20, 340, -50, 62, width=14.6, center=(0, 0.1), sea=SEA, stroke_width=0.8)
        self.add(m)
        pac = Ellipse(width=3.6, height=1.0, fill_color=WARMC, fill_opacity=0.0, stroke_width=0).move_to(P(235, -2))
        self.play(FadeIn(card("1876 ~ 1878", color=NUM, size=46).move_to([0, 3.35, 0])), pac.animate.set_fill(opacity=0.75), run_time=1.0)
        self.go(23)
        groups = [("IND", "인도", (78, 22)), ("CHN", "중국", (112, 36)), ("BRA", "브라질", (312, -10)), ("ETH", "아프리카", (18, -8))]
        for iso, name, (lo, la) in groups:
            part = geo_country(m, iso)
            extra = VGroup()
            if iso == "ETH":
                for x in ("ZAF", "SDN", "SOM", "KEN", "MOZ", "ZWE"):
                    extra.add(*geo_country(m, x))
            self.play(VGroup(part, extra).animate.set_fill(DRY), FadeIn(card(name, color=WHITE, size=28).move_to(P(lo, la) + UP * 0.45)), run_time=0.45)
        self.finish()


class Famine2(Timed):
    LINES = [26]; DURS_FILE = DF
    def construct(self):
        grid = VGroup(*[person(WHITE, 0.9) for _ in range(100)]).arrange_in_grid(5, 20, buff=(0.22, 0.2)).move_to([0, 0.4, 0])
        self.play(FadeIn(grid), run_time=0.5)
        self.play(*[grid[i].animate.set_color(WARN) for i in (0, 1, 2)], run_time=0.6)
        self.play(FadeIn(card("5,000만 명 이상 · 세계 인구의 약 3%", color=WARN, size=44).move_to([0, 3.0, 0])), run_time=0.5)
        self.finish()


# ---------------- 6. 우리나라는 왜 따뜻했나 (45~51) : 실제 지도 ----------------
class Korea(Timed):
    LINES = [45, 46, 47, 48, 49, 50, 51]; DURS_FILE = DF
    def construct(self):
        m, P = geo_map(100, 300, -28, 52, width=14.6, center=(0, 0.2), sea=SEA, highlight={"KOR": WARMC}, stroke_width=0.8)
        self.add(m)
        box = Rectangle(width=abs(P(240, 0)[0] - P(190, 0)[0]), height=abs(P(0, 5)[1] - P(0, -5)[1]), stroke_color=NUM, stroke_width=5,
                        fill_color=WARMC, fill_opacity=0.55).move_to(P(215, 0))
        path = DashedVMobject(VMobject(stroke_color=NUM, stroke_width=6).set_points_smoothly([P(215, 0), P(170, 22), P(128, 36)]), num_dashes=24)
        self.play(FadeIn(box), run_time=0.4); self.play(Create(path), run_time=1.2)
        self.play(FadeIn(T("?", 110, NUM).move_to(P(165, 32))), run_time=0.3)
        self.go(46)
        self.clear()
        m2, Q = geo_map(100, 160, 23, 51, width=14.6, center=(0, 0.2), sea=SEA, highlight={"KOR": "#5FB37F"})
        self.add(m2)
        hs = H(Q(108, 47), 70, COLD)
        nw = Arrow(Q(113, 46), Q(126, 37.5), color=COLD, stroke_width=14, buff=0)
        self.play(FadeIn(hs), run_time=0.3); self.play(GrowArrow(nw), run_time=0.8)
        self.play(FadeIn(card("시베리아 찬 북서풍", color=COLD, size=34).move_to(Q(110, 41))), run_time=0.4)
        self.go(47)
        down = card("남쪽 열대 서태평양 구름 ↓ 약해짐", color=WHITE, size=30).move_to(Q(143, 25))
        clouds = VGroup(*[puff(Q(lo, 24.5)[0], Q(lo, 24.5)[1], 0.4) for lo in (132, 137, 142, 147)])
        self.play(FadeIn(clouds), run_time=0.4)
        self.play(*[c.animate.scale(0.35).set_opacity(0.4) for c in clouds], FadeIn(down), run_time=1.2)
        self.go(48)
        hh = H(Q(144, 36), 90, WARMC)
        self.play(FadeOut(down), GrowFromCenter(hh), run_time=0.6)
        self.play(hh[0].animate.scale(2.2), run_time=1.0)
        self.go(49)
        rot = VGroup(*[Arc(radius=1.7, start_angle=a, angle=-1.2, stroke_color=WARMC, stroke_width=8).add_tip(tip_length=0.3).move_arc_center_to(Q(144, 36)) for a in (PI / 2, PI / 2 - 2.1, PI / 2 - 4.2)])
        self.play(Create(rot), run_time=0.9)
        self.play(Rotate(rot, angle=-PI / 3, about_point=Q(144, 36)), run_time=1.0)
        self.go(50)
        sw = Arrow(Q(124, 25), Q(127.5, 36), color=WARMC, stroke_width=16, buff=0)
        x = Cross(nw, stroke_color=WARN, stroke_width=8).scale(0.4)
        self.play(GrowArrow(sw), run_time=0.8)
        self.play(Create(x), nw.animate.set_opacity(0.4), FadeIn(card("따뜻하고 습한 남서풍", color=WARMC, size=34).move_to(Q(116, 29))), run_time=0.6)
        self.go(51)
        self.clear()
        sky = sky_bg(c1="#050B18", c2="#0E1A33"); ground = Rectangle(width=15, height=2.0, stroke_width=0, fill_color="#2C3B2F", fill_opacity=1).move_to([0, -2.4, 0])
        self.add(sky, ground)
        blanket = VGroup(*[puff(x, 1.8, 0.75, shade=True) for x in np.linspace(-6, 6, 10)])
        self.play(FadeIn(blanket, shift=DOWN * 0.3), run_time=0.6)
        ups = VGroup(*[Arrow([x, -1.3, 0], [x, 1.0, 0], color=HEAT, stroke_width=8, buff=0) for x in (-4, -1.5, 1, 3.5)])
        self.play(LaggedStart(*[GrowArrow(a) for a in ups], lag_ratio=0.15), run_time=0.8)
        self.play(*[a.animate.rotate(PI).shift(DOWN * 0.3) for a in ups], run_time=0.7)
        self.play(FadeIn(card("구름 이불 → 밤에도 따뜻", color=NUM, size=40).move_to([0, -0.2, 0])), run_time=0.5)
        self.finish()
