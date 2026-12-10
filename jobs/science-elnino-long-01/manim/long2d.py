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
class Jeju(Timed):
    LINES = [1, 2, 3, 4]; DURS_FILE = DF
    def construct(self):
        th = thermo([-4.2, 0.6, 0]); fill = Rectangle(width=0.3, height=0.05, stroke_width=0, fill_color=WARMC, fill_opacity=1).move_to([-4.2, -0.95, 0], aligned_edge=DOWN)
        vt, num = fcount([0.6, 1.2, 0], 140, NUM)
        tag = card("12월 5일 · 제주", color=WHITE, size=36).move_to([0.6, -0.6, 0])
        self.play(FadeIn(th), FadeIn(fill), FadeIn(num), FadeIn(tag), run_time=0.5)
        self.play(vt.animate.set_value(25.2), fill.animate.stretch_to_fit_height(2.8, about_edge=DOWN), run_time=2.0)
        self.go(2)
        self.play(FadeOut(VGroup(th, fill, tag)), run_time=0.3)
        self.remove(num)
        base = Line([-3.5, -2.3, 0], [3.5, -2.3, 0], color=DIM, stroke_width=3)
        b1 = bar(23.3, 26, h=3.6, w=1.4, color=DIM, base_y=-2.3, x=-1.6); b2 = bar(25.2, 26, h=3.6, w=1.4, color=WARMC, base_y=-2.3, x=1.6)
        l1 = VGroup(T("23.3℃", 40, WHITE).next_to(b1, UP, buff=0.15), T("1936년", 30, DIM).next_to(base, DOWN, buff=0.15).set_x(-1.6))
        l2 = VGroup(T("25.2℃", 46, NUM).next_to(b2, UP, buff=0.15), T("2026년", 30, WHITE).next_to(base, DOWN, buff=0.15).set_x(1.6))
        self.play(Create(base), GrowFromEdge(b1, DOWN), FadeIn(l1), run_time=0.8)
        self.play(GrowFromEdge(b2, DOWN), FadeIn(l2), run_time=0.9)
        tag2 = card("90년 만의 새 기록", color=NUM, size=40).move_to([4.6, 2.6, 0])
        self.play(FadeIn(tag2, shift=LEFT * 0.3), run_time=0.4)
        self.go(3)
        self.play(FadeOut(VGroup(base, b1, b2, l1, l2, tag2)), run_time=0.3)
        k = korea(2.0, (-1.2, 0.3)); jj = Ellipse(width=0.6, height=0.28, fill_color=LANDC, fill_opacity=1, stroke_color="#BFE3C9", stroke_width=2).move_to([-1.7, -2.3, 0])
        self.play(FadeIn(k), FadeIn(jj), run_time=0.5)
        pins = [((-1.7, -2.2), "제주 25.2℃"), ((-1.45, -2.35), "성산 25.4℃"), ((0.3, -1.0), "울산 25.3℃")]
        labs = VGroup()
        for i, ((x, y), s) in enumerate(pins):
            p = Dot([x, y, 0], radius=0.13, color=WARN)
            l = card(s, color=WARMC, size=28).move_to([2.9, 1.4 - i * 1.0, 0])
            ln = Line([x, y, 0], l.get_left(), stroke_width=2, color=WARMC)
            self.play(GrowFromCenter(p), Create(ln), FadeIn(l), run_time=0.45); labs.add(p, ln, l)
        first = card("12월 25℃ 돌파, 관측 이래 처음", color=NUM, size=34).move_to([-1.0, 3.2, 0])
        self.play(FadeIn(first, shift=DOWN * 0.2), run_time=0.4)
        self.go(4)
        self.play(FadeOut(VGroup(k, jj, labs, first)), run_time=0.3)
        ax = Line([-4.5, -2.2, 0], [4.5, -2.2, 0], color=DIM, stroke_width=3)
        pad = VGroup(RoundedRectangle(corner_radius=0.2, width=1.3, height=1.5, fill_color=COLD, fill_opacity=1, stroke_width=0),
                     T("패딩", 30, WHITE)).arrange(DOWN, buff=0.15).move_to([-3.0, 0.6, 0])
        shorts = VGroup(RoundedRectangle(corner_radius=0.15, width=1.2, height=0.9, fill_color=HEAT, fill_opacity=1, stroke_width=0),
                        T("반바지", 30, WHITE)).arrange(DOWN, buff=0.15).move_to([0.2, -0.6, 0])
        bowl = VGroup(Arc(radius=0.6, start_angle=PI, angle=PI, stroke_color=WHITE, stroke_width=8),
                      T("냉면", 30, WHITE)).arrange(DOWN, buff=0.15).move_to([3.2, -0.6, 0])
        self.play(Create(ax), FadeIn(pad), FadeIn(shorts), FadeIn(bowl), run_time=0.5)
        dn = Arrow([-3.0, 1.8, 0], [-3.0, 0.9, 0], color=COLD, stroke_width=10, buff=0)
        self.play(pad.animate.shift(DOWN * 1.6), shorts.animate.shift(UP * 2.0), bowl.animate.shift(UP * 2.0), run_time=1.2)
        self.play(FadeIn(T("겨울인데?", 54, NUM).move_to([0, 3.0, 0]), scale=1.3), run_time=0.4)
        self.finish()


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


class Peru(Timed):
    LINES = [10, 11]; DURS_FILE = DF
    def construct(self):
        bg = ocean_bg(); sa = samerica(1.35, (2.2, 0.4)); self.add(bg)
        self.play(FadeIn(sa), run_time=0.5)
        dot = Dot([1.15, 0.6, 0], radius=0.16, color=WARN)
        lab = card("페루", color=WHITE, size=38).move_to([-1.4, 1.2, 0])
        boat = VGroup(poly([(-0.5, 0), (0.5, 0), (0.35, -0.22), (-0.35, -0.22)], "#8B5A3C", 1), Line([0, 0, 0], [0, 0.55, 0], color=WHITE, stroke_width=4),
                      Triangle(fill_color=WHITE, fill_opacity=1, stroke_width=0).scale(0.22).rotate(-PI / 2).move_to([0.17, 0.33, 0])).move_to([-1.4, -0.4, 0])
        self.play(GrowFromCenter(dot), FadeIn(lab), FadeIn(boat), run_time=0.6)
        fish_t = card("이름을 붙인 사람: 어부들", color=NUM, size=34).move_to([-2.8, 3.0, 0])
        self.play(FadeIn(fish_t), run_time=0.4)
        self.go(11)
        self.play(FadeOut(VGroup(bg, sa, dot, lab, boat, fish_t)), run_time=0.3)
        sec = peru_section(); self.add(sec)
        ups = VGroup(*[Arrow([x, -2.7, 0], [x + 0.4, 0.4, 0], color=COLD, stroke_width=8, buff=0) for x in (-3.5, -1.5, 0.5, 2.5)])
        self.play(LaggedStart(*[GrowArrow(a) for a in ups], lag_ratio=0.2), run_time=1.0)
        lab2 = card("차갑고 영양 많은 물이 위로", color=COLD, size=34).move_to([-2.4, 2.6, 0])
        self.play(FadeIn(lab2), run_time=0.4)
        fs = VGroup(*[fish([x, y, 0]) for x, y in ((-3.0, 0.1), (-2.2, -0.3), (-1.0, 0.2), (0.2, -0.2), (1.3, 0.15), (-0.4, -0.6), (2.2, -0.4))])
        self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.4) for f in fs], lag_ratio=0.1), run_time=0.9)
        self.play(fs.animate.shift(RIGHT * 0.5), run_time=1.0)
        self.finish()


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
class History(Timed):
    LINES = [16, 17, 18, 19, 20]; DURS_FILE = DF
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
        ship = VGroup(poly([(-0.9, 0), (0.9, 0), (0.6, -0.4), (-0.6, -0.4)], "#8B5A3C", 1),
                      Line([0, 0, 0], [0, 1.3, 0], color=WHITE, stroke_width=5),
                      poly([(0.05, 1.2), (0.9, 0.7), (0.05, 0.25)], CLOUD_L, 1), poly([(-0.05, 1.1), (-0.8, 0.6), (-0.05, 0.3)], CLOUD_L, 1)).move_to([-3.0, 0.2, 0])
        lab = card("1500년대, 유럽인의 아메리카 도착", color=NUM, size=34).move_to([2.4, 0.4, 0])
        self.play(FadeIn(ship, shift=RIGHT * 0.5), FadeIn(lab), run_time=0.7)
        self.go(18)
        self.play(FadeOut(VGroup(lab, ship, tl, marks, cur)), run_time=0.3)
        bg = ocean_bg(); sa = samerica(1.3, (3.2, 0.3)); self.add(bg, sa)
        ship.scale(0.55).move_to([1.2, 2.8, 0]); self.play(FadeIn(ship), run_time=0.3)
        winds = VGroup(*[Arrow([x, 3.4, 0], [x - 0.9, 1.6, 0], color=ACC, stroke_width=8, buff=0) for x in (-1.6, -0.2, 0.9)])
        self.play(LaggedStart(*[GrowArrow(w) for w in winds], lag_ratio=0.2), run_time=0.6)
        path = VMobject(stroke_color=NUM, stroke_width=5).set_points_smoothly([[1.2, 2.8, 0], [1.4, 1.2, 0], [1.6, -0.6, 0], [2.0, -2.2, 0]])
        tag = card("1525 피사로 원정", color=WHITE, size=32).move_to([-3.4, 0.6, 0])
        self.play(FadeIn(tag), MoveAlongPath(ship, path), Create(path), run_time=2.2)
        self.go(19)
        q = card("엘니뇨의 해?", color=WARMC, size=44).move_to([-3.4, -1.0, 0])
        self.play(FadeIn(q, scale=1.2), winds.animate.set_color(WARMC), run_time=0.6)
        self.go(20)
        self.play(FadeOut(VGroup(bg, sa, ship, winds, path, tag, q)), run_time=0.3)
        wave = FunctionGraph(lambda x: 0.8 * np.sin(1.6 * x) * (0.6 + 0.4 * np.sin(0.37 * x + 1)), x_range=[-6.5, 6.5], color=WARMC, stroke_width=6).shift(UP * 0.4)
        base = Line([-6.5, 0.4, 0], [6.5, 0.4, 0], color=DIM, stroke_width=2)
        lab3 = card("몇 년마다 돌아오는 지구의 리듬", color=NUM, size=38).move_to([0, 2.8, 0])
        self.play(Create(base), Create(wave), run_time=2.0); self.play(FadeIn(lab3), run_time=0.4)
        self.finish()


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


class Famine(Timed):
    LINES = [21, 22, 23, 24, 25, 26]; DURS_FILE = DF
    def construct(self):
        wave = FunctionGraph(lambda x: 0.6 * np.sin(1.6 * x), x_range=[-6.5, 6.5], color=DIM, stroke_width=5).shift(UP * 0.4)
        self.add(wave)
        peak = FunctionGraph(lambda x: 2.4 * np.exp(-((x - 0.98) ** 2) / 0.18), x_range=[0.2, 1.8], color=WARN, stroke_width=9).shift(UP * 0.4)
        self.play(Create(peak), run_time=0.8)
        self.play(FadeIn(card("재앙", color=WARN, size=48).move_to([1.0, 3.3, 0]), scale=1.3), run_time=0.4)
        self.go(22)
        self.clear()
        bg = ocean_bg(); land = world_blobs(); self.add(bg, land)
        pac = Ellipse(width=4.0, height=1.4, fill_color=WARMC, fill_opacity=0.0, stroke_width=0).move_to([-5.6, -0.6, 0])
        yr = card("1876 ~ 1878", color=NUM, size=48).move_to([0, 3.4, 0])
        self.play(FadeIn(yr), pac.animate.set_fill(opacity=0.7), run_time=1.0)
        self.go(23)
        targets = [(4, "인도"), (5, "중국"), (1, "브라질"), (3, "아프리카")]
        for idx, name in targets:
            self.play(land[idx].animate.set_fill(DRY), FadeIn(T(name, 28, WHITE).move_to(land[idx].get_center())), run_time=0.45)
        self.go(24)
        self.clear()
        ground = Rectangle(width=15, height=3.2, stroke_width=0, fill_color=DRY, fill_opacity=1).move_to([0, -1.6, 0])
        cracks = VGroup(*[VMobject(stroke_color="#4A2E14", stroke_width=5).set_points_as_corners([[x, -0.2, 0], [x + 0.4, -0.9, 0], [x - 0.1, -1.5, 0], [x + 0.3, -2.4, 0]]) for x in np.linspace(-6, 6, 9)])
        sun = Circle(radius=0.9, fill_color=NUM, fill_opacity=1, stroke_width=0).move_to([4.6, 2.4, 0])
        self.add(sky_bg(c1="#7A4A2A", c2="#D9A65A"))
        self.play(FadeIn(ground), GrowFromCenter(sun), run_time=0.5); self.play(Create(cracks), run_time=1.0)
        self.play(FadeIn(card("흉작 → 기근", color=WHITE, size=46).move_to([-2.0, 2.4, 0])), run_time=0.4)
        self.go(25)
        self.clear(); self.add(ocean_bg())
        india = card("인도", "1,200만 ~ 2,900만 명", color=WARMC, size=54).move_to([-3.3, 0.6, 0])
        china = card("중국", "1,900만 ~ 3,000만 명", color=WARMC, size=54).move_to([3.3, 0.6, 0])
        self.play(FadeIn(india, shift=UP * 0.3), run_time=0.6); self.play(FadeIn(china, shift=UP * 0.3), run_time=0.6)
        self.go(26)
        self.clear()
        grid = VGroup(*[person(WHITE, 0.9) for _ in range(100)]).arrange_in_grid(5, 20, buff=(0.22, 0.2)).move_to([0, 0.4, 0])
        self.play(FadeIn(grid), run_time=0.5)
        self.play(*[grid[i].animate.set_color(WARN) for i in (0, 1, 2)], run_time=0.6)
        self.play(FadeIn(card("5,000만 명 이상 · 세계 인구의 약 3%", color=WARN, size=44).move_to([0, 3.0, 0])), run_time=0.5)
        self.finish()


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


class Island(Timed):
    LINES = [30, 31, 32]; DURS_FILE = DF
    def construct(self):
        bg = ocean_bg(); isl = Ellipse(width=3.6, height=1.2, fill_color=SAND, fill_opacity=1, stroke_width=0).move_to([0, -0.8, 0])
        palm = VGroup(Line([0.6, -0.5, 0], [0.9, 0.9, 0], color="#6B4A2B", stroke_width=10), *[Arc(radius=0.6, start_angle=a, angle=0.9, stroke_color=LANDC, stroke_width=10).move_arc_center_to([0.9, 0.9, 0]) for a in (0.2, 1.6, 2.6)])
        lab = card("크리스마스섬 (태평양 한가운데)", color=WHITE, size=34).move_to([0, 3.2, 0])
        nests = VGroup(*[Ellipse(width=0.4, height=0.15, fill_color="#7A5A3A", fill_opacity=1, stroke_width=0).move_to([x, -0.7, 0]) for x in (-1.1, -0.5, 0.1)])
        birds = VGroup(*[VMobject(stroke_color=WHITE, stroke_width=5).set_points_smoothly([[x - 0.2, -0.45, 0], [x, -0.55, 0], [x + 0.2, -0.45, 0]]) for x in (-1.1, -0.5, 0.1, -0.8)])
        self.add(bg); self.play(FadeIn(isl), FadeIn(palm), FadeIn(nests), FadeIn(birds), FadeIn(lab), run_time=0.6)
        self.play(*[b.animate.shift(np.array([dx, 2.6, 0])).scale(1.5) for b, dx in zip(birds, (-4, -2, 3, 5))], run_time=1.6)
        self.play(FadeIn(card("새끼를 버리고 바다로", color=NUM, size=36).move_to([3.8, -2.0, 0])), run_time=0.4)
        self.go(31)
        fs = VGroup(*[fish([x, y, 0]) for x, y in ((-4.5, -2.0), (-3.2, -1.6), (3.0, -1.0), (4.4, -1.7), (-5.0, 0.4))])
        self.play(FadeIn(fs), run_time=0.3)
        self.play(bg.animate.set_fill(WARMC, opacity=0.75), fs.animate.set_opacity(0), run_time=1.2)
        self.go(32)
        self.clear()
        bg2 = ocean_bg(); self.add(bg2)
        eq = DashedLine([-6.4, 0.4, 0], [6.4, 0.4, 0], color=DIM, dash_length=0.2)
        self.play(Create(eq), FadeIn(T("적도", 28, DIM).move_to([-6.0, 0.8, 0])), run_time=0.4)
        buoys = VGroup(*[Dot([x, y, 0], radius=0.09, color=NUM) for x in np.linspace(-5.5, 5.5, 12) for y in (-0.8, 0.4, 1.6)])
        self.play(LaggedStart(*[GrowFromCenter(b) for b in buoys], lag_ratio=0.02), run_time=1.6)
        self.play(FadeIn(card("관측 부표를 줄줄이", color=NUM, size=40).move_to([0, 3.0, 0])), run_time=0.4)
        self.finish()


class Peru97(Timed):
    LINES = [35, 36]; DURS_FILE = DF
    def construct(self):
        bg = ocean_bg(); sa = samerica(1.35, (2.2, 0.4)); self.add(bg, sa)
        num = card("450명 이상 사망", "페루 · 에콰도르 (1997~98)", color=WARN, size=50).move_to([-2.8, 1.0, 0])
        drops = VGroup(*[Line([x, 3.8, 0], [x - 0.15, 3.2, 0], color=VAPOR, stroke_width=4) for x in np.linspace(0.5, 4.5, 12)])
        self.play(FadeIn(drops), run_time=0.3)
        self.play(drops.animate.shift(DOWN * 2.6).set_opacity(0.2), FadeIn(num, shift=UP * 0.3), run_time=1.0)
        self.go(36)
        self.clear()
        ring = Square(4.4, stroke_color=WHITE, stroke_width=6).move_to([0, 0.2, 0])
        ropes = VGroup(*[ring.copy().scale(0.9 - 0.08 * i).set_stroke(color=WARN if i % 2 else WHITE, width=3) for i in range(2)])
        hero = VGroup(Circle(radius=0.35, fill_color=WHITE, fill_opacity=1, stroke_width=0),
                      poly([(-0.9, 0.0), (0.9, 0.0), (0.7, -1.6), (-0.7, -1.6)], WARN, 1)).arrange(DOWN, buff=0.02).move_to([0, 0.4, 0])
        cape = T("EL NIÑO", 40, NUM).move_to([0, -0.4, 0])
        self.play(Create(ring), Create(ropes), run_time=0.6)
        self.play(FadeIn(hero, shift=UP * 0.3), FadeIn(cape), run_time=0.5)
        self.play(hero.animate.scale(1.1), rate_func=there_and_back, run_time=0.6)
        self.play(FadeIn(card("코미디 쇼의 프로레슬러 캐릭터", color=WHITE, size=34).move_to([0, 3.2, 0])), run_time=0.4)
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
        bg = ocean_bg(); self.add(bg)
        sa = samerica(0.9, (5.6, -0.4)); asia = poly([(-7.2, 3.0), (-5.0, 3.2), (-4.6, 1.2), (-5.6, -0.4), (-7.2, -0.6)], LANDC, 1)
        aus = poly([(-6.6, -1.8), (-4.8, -1.7), (-4.6, -3.0), (-6.4, -3.0)], LANDC, 1)
        eq = DashedLine([-7, 0.0, 0], [7, 0.0, 0], color=DIM, dash_length=0.2)
        box = Rectangle(width=4.6, height=1.3, stroke_color=NUM, stroke_width=6, fill_color=WARMC, fill_opacity=0.35).move_to([0.4, 0.0, 0])
        lab = card("적도 태평양 한가운데", "평소보다 몇 ℃ 뜨거운가?", color=NUM, size=38).move_to([0.4, 2.4, 0])
        self.play(FadeIn(sa), FadeIn(asia), FadeIn(aus), Create(eq), run_time=0.5)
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


class Korea(Timed):
    LINES = [45, 46, 47, 48, 49, 50, 51]; DURS_FILE = DF
    def construct(self):
        bg = ocean_bg(); sa = samerica(0.8, (6.0, -1.0)); kk = korea(0.7, (-5.2, 1.6))
        self.add(bg); self.play(FadeIn(sa), FadeIn(kk), run_time=0.4)
        pac = Ellipse(width=4.0, height=1.2, fill_color=WARMC, fill_opacity=0.6, stroke_width=0).move_to([2.0, -1.2, 0])
        path = DashedVMobject(VMobject(stroke_color=NUM, stroke_width=6).set_points_smoothly([[2.0, -1.2, 0], [-1.0, 0.6, 0], [-4.6, 1.6, 0]]), num_dashes=20)
        self.play(FadeIn(pac), run_time=0.4); self.play(Create(path), run_time=1.2)
        self.play(FadeIn(T("?", 120, NUM).move_to([-1.0, 2.4, 0])), run_time=0.3)
        self.go(46)
        self.clear()
        m = east_asia(); self.add(m)
        hs = H([-3.5, 3.4, 0], 70, COLD)
        nw = Arrow([-3.0, 3.0, 0], [-0.4, 1.2, 0], color=COLD, stroke_width=14, buff=0)
        self.play(FadeIn(hs), run_time=0.3); self.play(GrowArrow(nw), run_time=0.8)
        self.play(FadeIn(card("시베리아 찬 북서풍", color=COLD, size=34).move_to([-4.0, 0.6, 0])), run_time=0.4)
        self.go(47)
        clouds = VGroup(*[puff(x, y, 0.45) for x, y in ((-2.6, -1.8), (-1.6, -2.1), (-0.6, -1.7), (0.4, -2.2))])
        lab = card("열대 서태평양 구름", color=WHITE, size=30).move_to([4.2, -1.9, 0])
        self.play(FadeIn(clouds), FadeIn(lab), run_time=0.4)
        self.play(*[c.animate.scale(0.35).set_opacity(0.4) for c in clouds], run_time=1.2)
        self.go(48)
        hh = H([3.8, 1.2, 0], 90, WARMC)
        self.play(FadeOut(lab), GrowFromCenter(hh), run_time=0.6)
        self.play(hh[0].animate.scale(2.2), run_time=1.0)
        self.go(49)
        rot = VGroup(*[Arc(radius=1.7, start_angle=a, angle=-1.2, stroke_color=WARMC, stroke_width=8).add_tip(tip_length=0.3).move_arc_center_to([3.8, 1.2, 0]) for a in (PI / 2, PI / 2 - 2.1, PI / 2 - 4.2)])
        self.play(Create(rot), run_time=0.9)
        self.play(Rotate(rot, angle=-PI / 3, about_point=[3.8, 1.2, 0]), run_time=1.0)
        self.go(50)
        sw = Arrow([1.6, -2.4, 0], [-0.1, 0.9, 0], color=WARMC, stroke_width=16, buff=0)
        x = Cross(nw, stroke_color=WARN, stroke_width=8).scale(0.4)
        self.play(GrowArrow(sw), run_time=0.8)
        self.play(Create(x), nw.animate.set_opacity(0.4), FadeIn(card("따뜻하고 습한 남서풍", color=WARMC, size=34).move_to([4.4, -1.8, 0])), run_time=0.6)
        self.go(51)
        self.clear()
        sky = sky_bg(c1="#050B18", c2="#0E1A33"); ground = Rectangle(width=15, height=2.0, stroke_width=0, fill_color="#2C3B2F", fill_opacity=1).move_to([0, -2.4, 0])
        self.add(sky, ground)
        blanket = VGroup(*[puff(x, 1.8, 0.75, shade=True) for x in np.linspace(-6, 6, 10)])
        self.play(FadeIn(blanket, shift=DOWN * 0.3), run_time=0.6)
        ups = VGroup(*[Arrow([x, -1.3, 0], [x, 1.0, 0], color=HEAT, stroke_width=8, buff=0) for x in (-4, -1.5, 1, 3.5)])
        self.play(LaggedStart(*[GrowArrow(a) for a in ups], lag_ratio=0.15), run_time=0.8)
        self.play(*[a.animate.rotate(PI).shift(DOWN * 0.3) for a in ups], run_time=0.7)
        self.play(FadeIn(card("구름 이불 → 밤에도 따뜻", "서귀포 최저 18.3℃", color=NUM, size=40).move_to([0, -0.2, 0])), run_time=0.5)
        self.finish()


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
class Boat(Timed):
    LINES = [57]; DURS_FILE = DF
    def construct(self):
        sec = peru_section(); self.add(sec)
        boat = VGroup(poly([(-0.9, 0), (0.9, 0), (0.6, -0.4), (-0.6, -0.4)], "#8B5A3C", 1), Line([0, 0, 0], [0, 1.1, 0], color=WHITE, stroke_width=5),
                      poly([(0.05, 1.0), (0.8, 0.5), (0.05, 0.2)], CLOUD_L, 1)).move_to([-2.0, 1.3, 0])
        star = Star(n=5, outer_radius=0.5, inner_radius=0.2, fill_color=NUM, fill_opacity=1, stroke_width=0).move_to([3.0, 3.0, 0])
        self.play(FadeIn(boat), GrowFromCenter(star), run_time=0.6)
        warm = Rectangle(width=15, height=0.1, stroke_width=0, fill_color=WARMC, fill_opacity=0.7).move_to([-7.5, 0.95, 0], aligned_edge=LEFT + UP)
        self.play(warm.animate.stretch_to_fit_height(1.3, about_edge=UP), boat.animate.shift(RIGHT * 1.5), run_time=1.6)
        self.finish()
