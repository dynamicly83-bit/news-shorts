# 롱폼 설명 장면 (가로 1920x1080, 2D 그림 애니메이션). 장면마다 맡은 대사 줄(LINES)에 맞춰 진행.
import sys, os; sys.path.insert(0, "pipeline")
from flat2d import *
config.background_color = SKY1
DF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "durs.json")
SEA = -1.7


def seascape(scene, sea_top=SEA):
    sky = sky_bg(); sea = sea_bands(sea_top, -4.2)
    scene.add(sky, sea)
    return sky, sea


# ---------------- 1. 잭 리드의 제안 (9~13) ----------------
class Reed(Timed):
    LINES = [9, 10, 11, 12, 13]; DURS_FILE = DF
    def construct(self):
        seascape(self)
        # 9: 폭발이 공기 기둥을 성층권까지 밀어 올림
        scale = VGroup(*[VGroup(Line([5.2, SEA + k * 1.4, 0], [5.5, SEA + k * 1.4, 0], color=WHITE, stroke_width=3),
                               T(f"{k*10}km", 24, DIM).move_to([6.2, SEA + k * 1.4, 0])) for k in range(4)])
        col = Rectangle(width=1.2, height=0.1, stroke_width=0, fill_color=GLOW, fill_opacity=0.9).move_to([0, SEA, 0], aligned_edge=DOWN)
        fire = Circle(radius=0.6, stroke_width=0, fill_color=HEAT, fill_opacity=1).move_to([0, SEA + 0.4, 0])
        self.play(FadeIn(scale), GrowFromCenter(fire), run_time=0.6)
        self.play(col.animate.stretch_to_fit_height(4.4, about_edge=DOWN), fire.animate.move_to([0, SEA + 4.4, 0]).scale(2.2), run_time=1.8)
        lab = card("공기 기둥 30km 이상", color=HEAT, size=34).move_to([-4.2, 1.6, 0])
        self.play(FadeIn(lab, shift=RIGHT * 0.3), run_time=0.4)
        # 10: 1959, 잭 리드
        self.go(10)
        self.play(FadeOut(VGroup(col, fire, lab, scale)), run_time=0.4)
        c10 = card("1959년", "샌디아 연구소 · 잭 리드의 제안", size=60).move_to([0, 0.8, 0])
        self.play(FadeIn(c10, scale=1.1), run_time=0.6)
        # 11: 잠수함이 태풍의 눈 아래로
        self.go(11)
        L, R = storm_section(0, SEA, 2.4)
        self.play(FadeOut(c10), LaggedStart(*[FadeIn(p) for p in [*L, *R]], lag_ratio=0.005), run_time=0.9)
        sub = VGroup(RoundedRectangle(corner_radius=0.15, width=1.1, height=0.32, stroke_width=0, fill_color="#2B3A4A", fill_opacity=1),
                     Rectangle(width=0.18, height=0.22, stroke_width=0, fill_color="#2B3A4A", fill_opacity=1).shift(UP * 0.22 + LEFT * 0.1)).move_to([-6.0, SEA - 0.9, 0])
        self.add(sub)
        self.play(sub.animate.move_to([0, SEA - 0.9, 0]), run_time=1.8)
        tag = T("핵미사일 발사", 30, WARN).next_to(sub, DOWN, buff=0.15)
        self.play(FadeIn(tag), run_time=0.3)
        # 12: 따뜻한 공기 위로 밀려나고 찬 공기가 채움
        self.go(12)
        flash = Circle(radius=0.3, stroke_width=0, fill_color=GLOW, fill_opacity=1).move_to([0, SEA + 0.3, 0])
        self.play(FadeOut(tag), GrowFromCenter(flash), run_time=0.3)
        warm = Circle(radius=0.6, stroke_width=0, fill_color=WARN, fill_opacity=0.75).move_to([0, SEA + 0.6, 0])
        self.play(FadeOut(flash), FadeIn(warm), run_time=0.3)
        colds = VGroup(*[Arrow([s * 4.5, y, 0], [s * 1.0, y, 0], color=COLD, stroke_width=9, buff=0) for s in (-1, 1) for y in (0.2, 1.4)])
        self.play(warm.animate.move_to([0, 3.4, 0]), LaggedStart(*[GrowArrow(a) for a in colds], lag_ratio=0.15), run_time=1.6)
        l1 = T("따뜻한 공기 ↑", 30, WARN).move_to([1.9, 3.3, 0]); l2 = T("찬 공기 →", 30, COLD).move_to([-3.6, 2.2, 0])
        self.play(FadeIn(l1), FadeIn(l2), run_time=0.4)
        # 13: 20메가톤이면 바람 절반
        self.go(13)
        self.play(FadeOut(VGroup(L, R, warm, colds, l1, l2, sub)), run_time=0.4)
        b = bar(100, 100, h=3.6, w=1.6, color=WARN, base_y=-1.8, x=0)
        v = T("최고 풍속 100노트", 34, WHITE).next_to(b, UP, buff=0.2)
        m = card("20메가톤이면?", color=NUM, size=40).move_to([-4.3, 1.2, 0])
        self.play(GrowFromEdge(b, DOWN), FadeIn(v), FadeIn(m), run_time=0.6)
        b2 = bar(50, 100, h=3.6, w=1.6, color=VAPOR, base_y=-1.8, x=0)
        v2 = T("50노트 (절반)", 34, VAPOR).next_to(b2, UP, buff=0.2)
        self.play(Transform(b, b2), Transform(v, v2), run_time=1.2)
        self.finish()


# ---------------- 2. 쏟아지는 편지 (16~17) ----------------
class Letters(Timed):
    LINES = [16, 17]; DURS_FILE = DF
    def construct(self):
        self.add(sky_bg())
        rnd = random.Random(5); envs = VGroup()
        for i in range(48):
            e = VGroup(Rectangle(width=1.0, height=0.62, stroke_width=2, stroke_color=CLOUD_D, fill_color=CLOUD_L, fill_opacity=1),
                       Polygon([-0.5, 0.31, 0], [0, -0.05, 0], [0.5, 0.31, 0], stroke_width=2, stroke_color=CLOUD_D, fill_opacity=0))
            e.rotate(rnd.uniform(-0.4, 0.4)).move_to([rnd.uniform(-5.5, 5.5), rnd.uniform(-2.0, 2.6), 0])
            envs.add(e)
        yr = T("1960", 60, NUM).move_to([0, 3.0, 0])
        self.add(yr)
        for k in range(6):
            self.play(LaggedStart(*[FadeIn(e, shift=DOWN * 0.6) for e in envs[k * 8:(k + 1) * 8]], lag_ratio=0.1),
                      Transform(yr, T(str(1960 + (k + 1) * 11), 60, NUM).move_to([0, 3.0, 0])), run_time=0.55)
        lab = card("“태풍에 핵을 쏘세요!”", color=WHITE, size=40).move_to([0, -0.2, 0])
        self.play(FadeIn(lab, scale=1.2), run_time=0.4)
        self.go(17)
        c = card("왜 태풍에 핵폭탄을 쓰지 않나요?", "미국 해양대기청(NOAA) 공식 답변 페이지", color=ACC, size=46).move_to([0, 0.4, 0])
        self.play(FadeOut(lab), envs.animate.set_opacity(0.25), FadeOut(yr), FadeIn(c, scale=1.1), run_time=0.7)
        self.finish()


# ---------------- 3. 태풍 엔진 (21~27) ----------------
class Engine(Timed):
    LINES = [21, 22, 23, 24, 25, 26, 27]; DURS_FILE = DF
    def construct(self):
        sky, sea = seascape(self)
        warm = Rectangle(width=15, height=0.3, stroke_width=0, fill_color=HEAT, fill_opacity=0.3).move_to([0, SEA - 0.15, 0])
        th = VGroup(RoundedRectangle(corner_radius=0.12, width=0.28, height=1.8, stroke_color=WHITE, stroke_width=3),
                    Circle(radius=0.24, stroke_color=WHITE, stroke_width=3, fill_color=WARN, fill_opacity=1).shift(DOWN * 1.0)).move_to([-5.6, 0.4, 0])
        merc = Rectangle(width=0.14, height=0.2, stroke_width=0, fill_color=WARN, fill_opacity=1).move_to(th[1].get_top() + UP * 0.1, aligned_edge=DOWN)
        tl = T("26℃ 이상", 34, HEAT).next_to(th, RIGHT, buff=0.2)
        self.play(FadeIn(warm), FadeIn(th), FadeIn(merc), run_time=0.5)
        self.play(merc.animate.stretch_to_fit_height(1.4, about_edge=DOWN), FadeIn(tl), run_time=0.8)
        rnd = random.Random(2)
        vap = VGroup(*[Dot([rnd.uniform(-4, 6), SEA, 0], radius=0.07, color=VAPOR) for _ in range(40)])
        self.play(LaggedStart(*[d.animate.shift(UP * rnd.uniform(1.2, 2.6)) for d in vap], lag_ratio=0.03), run_time=1.6)
        # 22: 높은 곳에서 식어 구름 → 숨은 열
        self.go(22)
        L, R = storm_section(0.6, SEA, 2.3, s=1.0)
        self.play(LaggedStart(*[GrowFromPoint(p, [p.get_x(), SEA, 0]) for p in [*L, *R]], lag_ratio=0.004), vap.animate.set_opacity(0), run_time=1.4)
        heat = VGroup(*[Circle(radius=0.3, stroke_color=HEAT, stroke_width=6).move_to([0.6 + s * 1.6, y, 0]) for s in (-1, 1) for y in (0.4, 1.4)])
        hl = T("숨은 열 방출!", 36, HEAT).move_to([0.6, 3.15, 0])
        self.play(*[c.animate.scale(2.4).set_stroke(opacity=0) for c in heat], FadeIn(hl), run_time=1.0)
        # 23: 데워진 공기가 다시 솟구침
        self.go(23)
        ups = VGroup(*[Arrow([0.6 + s * 2.6, -1.0, 0], [0.6 + s * 2.6, 2.0, 0], color=HEAT, stroke_width=10, buff=0) for s in (-1, 1)])
        self.play(FadeOut(hl), LaggedStart(*[GrowArrow(a) for a in ups], lag_ratio=0.3), run_time=0.9)
        # 24: 바다 위 기압 ↓
        self.go(24)
        g = gauge(0.7, "바다 위 기압", r=0.9).move_to([-4.4, -0.2, 0])
        self.play(FadeOut(VGroup(th, merc, tl)), FadeIn(g), run_time=0.4)
        self.play(Transform(g.needle, set_needle(g, 0.15)), run_time=1.0)
        lowl = T("기압 ↓", 40, WARN).next_to(g, UP, buff=0.2)
        self.play(FadeIn(lowl), run_time=0.3)
        # 25: 위에서 보면 — 공기가 빈자리로 빨려 들어옴
        self.go(25)
        self.play(FadeOut(VGroup(L, R, ups, g, lowl, warm)), run_time=0.4)
        top = storm_top(2.3, center=[0.6, 0.3, 0]).set_opacity(0.0)
        ins = VGroup(*[Arrow(np.array([0.6, 0.3, 0]) + 3.4 * np.array([np.cos(a), np.sin(a), 0]),
                             np.array([0.6, 0.3, 0]) + 1.2 * np.array([np.cos(a), np.sin(a), 0]), color=VAPOR, stroke_width=9, buff=0)
                       for a in np.linspace(0, TAU, 8, endpoint=False)])
        vtl = T("위에서 본 모습", 30, DIM).move_to([0.6, 3.1, 0])
        self.play(FadeIn(vtl), LaggedStart(*[GrowArrow(a) for a in ins], lag_ratio=0.08), run_time=1.0)
        # 26: 북반구는 시계 반대 방향
        self.go(26)
        self.play(top.animate.set_opacity(1), FadeOut(ins), run_time=0.6)
        top.add_updater(lambda m, dt: m.rotate(0.9 * dt, about_point=[0.6, 0.3, 0]))
        spin = VGroup(*[CurvedArrow(np.array([0.6, 0.3, 0]) + 3.0 * np.array([np.cos(a), np.sin(a), 0]),
                                    np.array([0.6, 0.3, 0]) + 3.0 * np.array([np.cos(a + 1.0), np.sin(a + 1.0), 0]), color=NUM, stroke_width=8, angle=0.9)
                        for a in (0.3, 2.4, 4.5)])
        nl = card("북반구: 시계 반대 방향", color=NUM, size=36).move_to([-4.6, 2.0, 0])
        self.play(LaggedStart(*[Create(a) for a in spin], lag_ratio=0.2), FadeIn(nl), run_time=1.0)
        # 27: 다시 수증기 → 열 → 상승 (순환)
        self.go(27)
        top.clear_updaters()
        self.play(FadeOut(VGroup(top, spin, nl, vtl)), run_time=0.4)
        L, R = storm_section(0.6, SEA, 2.3, s=1.0)
        self.add(L, R)
        dots = VGroup()
        for side in (-1, 1):
            for off in (0, 0.12, 0.24):
                pth = VMobject().set_points_smoothly([[0.6 + side * 6.5, SEA + 0.15 + off, 0], [0.6 + side * 2.6, SEA + 0.2 + off, 0], [0.6 + side * 1.1, SEA + 0.6, 0],
                                                      [0.6 + side * 1.4, 0.8, 0], [0.6 + side * 1.75, 2.1, 0], [0.6 + side * 3.0, 2.6, 0], [0.6 + side * 5.0, 2.5, 0]])
                for j in range(5):
                    d = Dot(radius=0.09, color=VAPOR); dots.add(d)
                    def upd(m, dt, pth=pth, st=[j / 5 + off]):
                        st[0] = (st[0] + dt * 0.2) % 1
                        m.move_to(pth.point_from_proportion(st[0]))
                        m.set_color(interpolate_color(ManimColor(VAPOR), ManimColor(HEAT), min(1, max(0, (st[0] - 0.35) / 0.2))))
                    d.add_updater(upd)
        self.add(dots)
        el = card("따뜻한 바다가 연료인 엔진", color=HEAT, size=36).move_to([-4.0, 3.0, 0])
        self.play(FadeIn(el), run_time=0.5)
        self.finish()


# ---------------- 4. 눈벽과 과녁 (30~31) ----------------
class Eye(Timed):
    LINES = [30, 31]; DURS_FILE = DF
    def construct(self):
        self.add(sea_bands(4.2, -4.2, n=8))
        top = storm_top(2.8, center=[0, 0.3, 0])
        top.add_updater(lambda m, dt: m.rotate(0.5 * dt, about_point=[0, 0.3, 0]))
        self.add(top)
        ring = Annulus(inner_radius=0.36, outer_radius=0.75, stroke_width=0, fill_color=WARN, fill_opacity=0).move_to([0, 0.3, 0])
        self.add(ring)
        lab = card("눈벽 — 가장 센 바람", color=WARN, size=36).move_to([4.3, 2.2, 0])
        self.play(ring.animate.set_fill(opacity=0.8), FadeIn(lab), run_time=0.8)
        self.play(ring.animate.scale(1.08), rate_func=there_and_back, run_time=0.8)
        self.go(31)
        tgt = VGroup(Circle(radius=0.5, stroke_color=NUM, stroke_width=6), Circle(radius=0.2, stroke_color=NUM, stroke_width=6),
                     *[Line([0, 0.3 + s * 0.85, 0], [0, 0.3 + s * 0.35, 0], color=NUM, stroke_width=6) for s in (-1, 1)],
                     *[Line([s * 0.85, 0.3, 0], [s * 0.35, 0.3, 0], color=NUM, stroke_width=6) for s in (-1, 1)])
        tgt[0].move_to([0, 0.3, 0]); tgt[1].move_to([0, 0.3, 0])
        self.play(FadeIn(tgt, scale=2.0), FadeOut(lab), run_time=0.6)
        self.play(tgt.animate.scale(0.9), rate_func=there_and_back, run_time=0.6)
        self.finish()


# ---------------- 5. 초당 열 (33) ----------------
class Watts(Timed):
    LINES = [33]; DURS_FILE = DF
    def construct(self):
        self.add(sky_bg())
        top = storm_top(2.0, center=[-3.8, 0.4, 0]); top.add_updater(lambda m, dt: m.rotate(0.6 * dt, about_point=[-3.8, 0.4, 0]))
        self.add(top)
        num = DecimalNumber(0, num_decimal_places=0, font_size=110, color=NUM).move_to([2.2, 0.9, 0])
        unit = T("조 와트 / 1초", 40, WHITE).next_to(num, DOWN, buff=0.3)
        self.add(num, unit)
        self.play(ChangeDecimalToValue(num, 50), run_time=1.2)
        rng = T("50조 ~ 200조 W", 54, HEAT).move_to([2.2, -1.2, 0])
        self.play(ChangeDecimalToValue(num, 200), FadeIn(rng), run_time=1.4)
        self.finish()


# ---------------- 6. 핵폭탄으로 환산 (35~38) ----------------
class Bombs(Timed):
    LINES = [35, 36, 37, 38]; DURS_FILE = DF
    def construct(self):
        self.add(sky_bg())
        # 35: 20분 타이머 돌 때마다 핵폭탄 하나
        clock = Circle(radius=1.2, stroke_color=WHITE, stroke_width=6).move_to([-4.2, 0.5, 0])
        hand = Line(clock.get_center(), clock.get_center() + UP * 1.0, stroke_width=7, color=NUM)
        cl = T("20분", 40, NUM).next_to(clock, DOWN, buff=0.25)
        self.play(FadeIn(clock), FadeIn(hand), FadeIn(cl), run_time=0.4)
        icons = VGroup()
        for k in range(4):
            self.play(Rotate(hand, -TAU, about_point=clock.get_center()), run_time=0.7)
            ic = mushroom(1.1).move_to([-1.0 + k * 1.3, 0.5, 0]); icons.add(ic)
            self.play(FadeIn(ic, scale=1.6), run_time=0.25)
        tag = T("10메가톤 × 20분마다", 40, HEAT).move_to([1.0, 2.3, 0])
        self.play(FadeIn(tag), run_time=0.3)
        # 36: 히로시마 1개 vs 600여 개
        self.go(36)
        self.play(FadeOut(VGroup(clock, hand, cl, icons, tag)), run_time=0.3)
        one = Dot([-4.6, 0.3, 0], radius=0.12, color=VAPOR); ol = T("히로시마 원폭", 30, VAPOR).next_to(one, DOWN, buff=0.3)
        grid = VGroup(*[Dot([-1.8 + (i % 30) * 0.23, 2.2 - (i // 30) * 0.23, 0], radius=0.075, color=HEAT) for i in range(600)])
        gl = T("10메가톤 = 600배 이상", 40, HEAT).move_to([1.6, -2.4, 0])
        self.play(FadeIn(one), FadeIn(ol), run_time=0.3)
        self.play(LaggedStart(*[FadeIn(d) for d in grid], lag_ratio=0.002), FadeIn(gl), run_time=1.5)
        # 37: 한 시간에 3발, 하루 72발
        self.go(37)
        self.play(FadeOut(VGroup(one, ol, grid, gl)), run_time=0.3)
        h1 = T("1시간 = 3발", 46, NUM).move_to([0, 2.5, 0])
        row = VGroup(*[mushroom(0.9).move_to([-1.2 + i * 1.2, 1.2, 0]) for i in range(3)])
        self.play(FadeIn(h1), LaggedStart(*[FadeIn(m, scale=1.5) for m in row], lag_ratio=0.2), run_time=0.8)
        many = VGroup(*[mushroom(0.42).move_to([-5.4 + (i % 18) * 0.64, 0.2 - (i // 18) * 0.6, 0]) for i in range(72)])
        h2 = T("하루 = 72발", 46, HEAT).move_to([0, 2.5, 0])
        self.play(Transform(h1, h2), FadeOut(row), LaggedStart(*[FadeIn(m) for m in many], lag_ratio=0.01), run_time=1.2)
        # 38: 1990년 인류 전체 에너지 < 20%
        self.go(38)
        self.play(FadeOut(VGroup(h1, many)), run_time=0.3)
        b1 = bar(100, 100, h=4.0, w=1.8, color=HEAT, base_y=-2.0, x=-1.6); b2 = bar(18, 100, h=4.0, w=1.8, color=VAPOR, base_y=-2.0, x=1.6)
        l1 = T("태풍 하나", 36, HEAT).next_to(b1, UP, buff=0.2); l2 = T("1990년 인류 전체", 32, VAPOR).next_to(b2, UP, buff=0.2)
        p2 = T("20% 미만", 40, NUM).next_to(l2, UP, buff=0.15)
        self.play(GrowFromEdge(b1, DOWN), FadeIn(l1), run_time=0.6)
        self.play(GrowFromEdge(b2, DOWN), FadeIn(l2), FadeIn(p2), run_time=0.7)
        self.finish()


# ---------------- 7. 20분짜리 간식 (40) ----------------
class Snack(Timed):
    LINES = [40]; DURS_FILE = DF
    def construct(self):
        self.add(sky_bg())
        b1 = bar(100, 100, h=4.4, w=2.4, color=HEAT, base_y=-2.0, x=-1.8)
        l1 = T("태풍 하루 에너지", 34, HEAT).next_to(b1, UP, buff=0.2)
        b2 = bar(1.4, 100, h=4.4, w=2.4, color=WARN, base_y=-2.0, x=2.0)
        mm = mushroom(0.8, WARN).next_to(b2, UP, buff=0.2)
        l2 = T("핵폭탄 한 발 = 20분어치", 34, WARN).next_to(mm, UP, buff=0.2)
        self.play(GrowFromEdge(b1, DOWN), FadeIn(l1), run_time=0.6)
        self.play(FadeIn(b2), FadeIn(mm, scale=1.5), FadeIn(l2), run_time=0.6)
        self.finish()


# ---------------- 8. 충격파와 공기 무게 (42~51) ----------------
class Shock(Timed):
    LINES = [42, 43, 44, 45, 46, 47, 48, 49, 50, 51]; DURS_FILE = DF
    def construct(self):
        self.add(sea_bands(4.2, -4.2, n=8))
        top = storm_top(2.4, center=[-2.2, 0.3, 0]); top.add_updater(lambda m, dt: m.rotate(0.5 * dt, about_point=[-2.2, 0.3, 0]))
        self.add(top)
        g = gauge(0.15, "태풍의 눈 기압", r=1.0).move_to([4.2, 0.3, 0]); self.add(g)
        flash = Circle(radius=0.2, stroke_width=0, fill_color=GLOW, fill_opacity=1).move_to([-2.2, 0.3, 0])
        self.play(GrowFromCenter(flash), run_time=0.3)
        rings = VGroup(*[Circle(radius=0.3, stroke_color=WHITE, stroke_width=8).move_to([-2.2, 0.3, 0]) for _ in range(3)])
        self.play(FadeOut(flash), LaggedStart(*[r.animate.scale(9).set_stroke(opacity=0.2) for r in rings], lag_ratio=0.25), run_time=1.4)
        # 43: 순간 압력 치솟음
        self.go(43)
        self.play(Transform(g.needle, set_needle(g, 0.95)), run_time=0.4)
        hi = T("순간 고압!", 36, WARN).next_to(g, UP, buff=0.2); self.play(FadeIn(hi), run_time=0.3)
        # 44: 지나가는 파도일 뿐
        self.go(44)
        self.play(*[r.animate.scale(2.5).set_stroke(opacity=0) for r in rings], run_time=1.0)
        # 45: 기압 원래대로
        self.go(45)
        self.play(Transform(g.needle, set_needle(g, 0.15)), FadeOut(hi), run_time=0.8)
        same = T("다시 낮은 기압", 34, VAPOR).next_to(g, UP, buff=0.2); self.play(FadeIn(same), run_time=0.3)
        # 46: 기압 = 머리 위 공기 무게
        self.go(46)
        top.clear_updaters()
        self.play(FadeOut(VGroup(top, g, same, rings)), run_time=0.4)
        ground = Line([-6, -2.0, 0], [6, -2.0, 0], color=CLOUD_D, stroke_width=6)
        person = VGroup(Circle(radius=0.22, stroke_width=0, fill_color=CLOUD_L, fill_opacity=1).move_to([0, -1.1, 0]),
                        RoundedRectangle(corner_radius=0.12, width=0.5, height=0.62, stroke_width=0, fill_color=CLOUD_L, fill_opacity=1).move_to([0, -1.68, 0]))
        colm = Rectangle(width=1.4, height=4.2, stroke_width=0, fill_color=VAPOR, fill_opacity=0.28).move_to([0, 1.0, 0])
        cl = T("머리 위 공기의 무게 = 기압", 36, WHITE).move_to([0, 3.4, 0])
        self.play(FadeIn(ground), FadeIn(person), GrowFromEdge(colm, DOWN), FadeIn(cl), run_time=0.9)
        # 47: 1㎡ 위 10톤
        self.go(47)
        self.play(FadeOut(VGroup(person, colm, cl)), run_time=0.3)
        sq = Polygon([-1.2, -2.0, 0], [1.2, -2.0, 0], [0.8, -1.6, 0], [-1.6, -1.6, 0], stroke_color=WHITE, stroke_width=3, fill_color=SEA1, fill_opacity=1).shift(LEFT * 2.6)
        sql = T("1㎡", 30, WHITE).next_to(sq, DOWN, buff=0.15)
        wt = RoundedRectangle(corner_radius=0.2, width=2.2, height=2.6, stroke_width=0, fill_color=CLOUD_D, fill_opacity=1).move_to([-2.8, -0.3, 0])
        wl = T("10톤", 54, SEA1).move_to(wt)
        norm = T("보통 땅 위", 32, DIM).next_to(wt, UP, buff=0.25)
        self.play(FadeIn(sq), FadeIn(sql), FadeIn(wt, shift=DOWN), FadeIn(wl), FadeIn(norm), run_time=0.8)
        # 48: 태풍의 눈은 9톤
        self.go(48)
        sq2 = sq.copy().shift(RIGHT * 5.4); sql2 = sql.copy().shift(RIGHT * 5.4)
        wt2 = RoundedRectangle(corner_radius=0.2, width=2.2, height=2.34, stroke_width=0, fill_color=CLOUD_D, fill_opacity=1).move_to([2.6, -0.43, 0])
        wl2 = T("9톤", 54, SEA1).move_to(wt2); eyel = T("가장 강한 태풍의 눈", 32, WARN).next_to(wt2, UP, buff=0.25)
        self.play(FadeIn(sq2), FadeIn(sql2), FadeIn(wt2, shift=DOWN), FadeIn(wl2), FadeIn(eyel), run_time=0.8)
        # 49: 1톤 차이
        self.go(49)
        diff = Rectangle(width=2.2, height=0.26, stroke_width=0, fill_color=WARN, fill_opacity=0.9).move_to([2.6, wt2.get_top()[1] + 0.13, 0])
        dl = card("1톤 차이 = 태풍의 힘", color=WARN, size=36).move_to([0, 3.0, 0])
        self.play(FadeIn(diff), FadeIn(dl), run_time=0.6)
        # 50: 5등급 → 2등급, +0.5톤
        self.go(50)
        self.play(FadeOut(VGroup(sq, sql, wt, wl, norm, dl)), run_time=0.3)
        cats = VGroup(*[RoundedRectangle(corner_radius=0.1, width=0.9, height=0.6, stroke_width=0,
                                         fill_color=interpolate_color(ManimColor(VAPOR), ManimColor(WARN), (k - 1) / 4), fill_opacity=1) for k in range(1, 6)]).arrange(RIGHT, buff=0.12).move_to([-3.2, 1.6, 0])
        cl5 = VGroup(*[T(str(k), 30, WHITE).move_to(cats[k - 1]) for k in range(1, 6)])
        ar = CurvedArrow(cats[4].get_top() + UP * 0.1, cats[1].get_top() + UP * 0.1, color=NUM, stroke_width=6, angle=0.8)
        cl = T("5등급 → 2등급", 36, NUM).next_to(cats, DOWN, buff=0.3)
        self.play(FadeIn(cats), FadeIn(cl5), Create(ar), FadeIn(cl), run_time=0.8)
        add = Rectangle(width=2.2, height=0.6, stroke_width=0, fill_color=NUM, fill_opacity=0.95).move_to([2.6, wt2.get_top()[1] + 0.3, 0])
        al = T("+0.5톤 / 1㎡", 34, SEA1).move_to(add)
        self.play(FadeIn(add, shift=DOWN * 0.8), FadeIn(al), run_time=0.7)
        # 51: 눈 전체 = 5억 톤
        self.go(51)
        self.play(FadeOut(VGroup(cats, cl5, ar, cl, sq2, sql2, wt2, wl2, eyel, diff, add, al)), run_time=0.4)
        cyl_out = Ellipse(width=4.6, height=1.0, stroke_color=WHITE, stroke_width=4).move_to([-1.5, -1.6, 0])
        cyl_l = Line([-3.8, -1.6, 0], [-3.8, 2.0, 0], color=WHITE, stroke_width=4); cyl_r = Line([0.8, -1.6, 0], [0.8, 2.0, 0], color=WHITE, stroke_width=4)
        cyl_t = Ellipse(width=4.6, height=1.0, stroke_color=WHITE, stroke_width=4).move_to([-1.5, 2.0, 0])
        rl = T("반지름 20km 태풍의 눈", 30, DIM).next_to(cyl_t, UP, buff=0.2)
        fill = Rectangle(width=4.6, height=0.05, stroke_width=0, fill_color=NUM, fill_opacity=0.55).move_to([-1.5, -1.6, 0], aligned_edge=DOWN)
        num = DecimalNumber(0, num_decimal_places=0, font_size=96, color=NUM).move_to([3.8, 0.6, 0])
        ul = T("억 톤", 48, NUM).next_to(num, RIGHT, buff=0.2)
        self.play(FadeIn(VGroup(cyl_out, cyl_l, cyl_r, cyl_t, rl)), FadeIn(num), FadeIn(ul), run_time=0.5)
        self.play(fill.animate.stretch_to_fit_height(3.6, about_edge=DOWN), ChangeDecimalToValue(num, 5), run_time=2.0)
        self.finish()


# ---------------- 9. 다시 돌아가는 엔진 (53~54) ----------------
class Refill(Timed):
    LINES = [53, 54]; DURS_FILE = DF
    def construct(self):
        seascape(self)
        L, R = storm_section(0, SEA, 2.4); self.add(L, R)
        warm = Circle(radius=0.6, stroke_width=0, fill_color=WARN, fill_opacity=0.75).move_to([0, SEA + 0.6, 0])
        self.play(FadeIn(warm), run_time=0.3)
        self.play(warm.animate.move_to([0, 3.6, 0]).set_opacity(0.2), L.animate.shift(LEFT * 0.4).set_opacity(0.55), R.animate.shift(RIGHT * 0.4).set_opacity(0.55), run_time=1.6)
        self.go(54)
        rnd = random.Random(9)
        vap = VGroup(*[Dot([rnd.uniform(-5, 5), SEA, 0], radius=0.08, color=VAPOR) for _ in range(30)])
        self.play(FadeOut(warm), LaggedStart(*[d.animate.shift(UP * rnd.uniform(1.5, 3.0)).set_color(HEAT) for d in vap], lag_ratio=0.03),
                  L.animate.shift(RIGHT * 0.4).set_opacity(1), R.animate.shift(LEFT * 0.4).set_opacity(1), run_time=1.8)
        lab = card("엔진 재가동", color=HEAT, size=40).move_to([-4.6, 2.9, 0])
        self.play(FadeIn(lab), run_time=0.4)
        self.finish()


def map_scene(scene):
    sea = Rectangle(width=15, height=8.2, stroke_width=0, fill_color=SEA1, fill_opacity=1)
    land = Polygon([3.2, 4.2, 0], [2.4, 2.2, 0], [3.0, 0.6, 0], [2.2, -0.8, 0], [2.9, -2.4, 0], [3.4, -4.2, 0], [7.2, -4.2, 0], [7.2, 4.2, 0],
                   stroke_color=CLOUD_D, stroke_width=3, fill_color=LANDC, fill_opacity=1)
    cities = VGroup(*[Dot([x, y, 0], radius=0.09, color=NUM) for x, y in ((3.6, 1.6), (3.4, -0.2), (3.8, -1.6))])
    scene.add(sea, land, cities)
    return land, cities


# ---------------- 10. 낙진이 육지로 (57~59) ----------------
class Fallout(Timed):
    LINES = [57, 58, 59]; DURS_FILE = DF
    def construct(self):
        land, cities = map_scene(self)
        top = storm_top(1.6, center=[-3.2, 0.2, 0]); top.add_updater(lambda m, dt: m.rotate(0.8 * dt, about_point=top.get_center()))
        self.add(top)
        rnd = random.Random(4)
        rad = VGroup(*[Dot([-3.2 + rnd.uniform(-1.2, 1.2), 0.2 + rnd.uniform(-1.2, 1.2), 0], radius=0.07, color="#C6FF3D") for _ in range(45)])
        rl = card("방사능 낙진", color="#C6FF3D", size=36).move_to([-3.2, 2.7, 0])
        self.play(LaggedStart(*[FadeIn(d, scale=2) for d in rad], lag_ratio=0.02), FadeIn(rl), run_time=1.0)
        # 58: 무역풍 따라 육지로
        self.go(58)
        winds = VGroup(*[Arrow([-6.4, y, 0], [-0.6, y + 0.15, 0], color=CLOUD_L, stroke_width=7, buff=0, max_tip_length_to_length_ratio=0.08) for y in (-1.6, 1.8)])
        wl = T("무역풍", 34, CLOUD_L).move_to([-4.6, -2.2, 0])
        self.play(LaggedStart(*[GrowArrow(a) for a in winds], lag_ratio=0.2), FadeIn(wl), FadeOut(rl), run_time=0.8)
        self.play(top.animate.shift(RIGHT * 3.6), *[d.animate.move_to([rnd.uniform(1.6, 4.6), rnd.uniform(-2.0, 2.4), 0]) for d in rad], run_time=2.2)
        # 59: 폭우가 땅으로 씻어 내림
        self.go(59)
        rain = VGroup(*[Line([x, y, 0], [x - 0.15, y - 0.5, 0], color=VAPOR, stroke_width=3) for x in np.arange(2.0, 6.8, 0.35) for y in (3.0, 1.6, 0.2, -1.2)])
        self.play(LaggedStart(*[FadeIn(r) for r in rain], lag_ratio=0.005), cities.animate.set_color(WARN), run_time=0.9)
        dl = card("방사능 비", color=WARN, size=40).move_to([-3.0, 2.6, 0])
        self.play(FadeIn(dl), rain.animate.shift(DOWN * 0.4), run_time=0.8)
        self.finish()


# ---------------- 11. 조약 150킬로톤 (62~63) ----------------
class Treaty(Timed):
    LINES = [62, 63]; DURS_FILE = DF
    def construct(self):
        self.add(sky_bg())
        doc = VGroup(RoundedRectangle(corner_radius=0.1, width=3.2, height=4.0, stroke_width=0, fill_color=CLOUD_L, fill_opacity=1),
                     *[Line([-1.2, 1.2 - i * 0.4, 0], [1.2, 1.2 - i * 0.4, 0], color=CLOUD_D, stroke_width=5) for i in range(6)]).move_to([-4.0, 0.4, 0])
        dt = T("평화적 핵폭발 조약", 30, SEA1).move_to(doc.get_top() + DOWN * 0.45)
        lim = card("150킬로톤 이하", "1990년 미국 비준", color=WARN, size=44).move_to([2.0, 0.6, 0])
        self.play(FadeIn(doc, shift=UP * 0.3), FadeIn(dt), run_time=0.6)
        self.play(FadeIn(lim, scale=1.1), run_time=0.5)
        self.go(63)
        self.play(FadeOut(VGroup(doc, dt, lim)), run_time=0.3)
        b1 = bar(150, 10000, h=4.5, w=1.6, color=VAPOR, base_y=-2.0, x=-2.0); b2 = bar(10000, 10000, h=4.5, w=1.6, color=WARN, base_y=-2.0, x=2.0)
        l1 = T("허용 150킬로톤", 32, VAPOR).next_to(b1, UP, buff=0.2); l2 = T("10메가톤 (=1만 킬로톤)", 32, WARN).next_to(b2, UP, buff=0.2)
        self.play(FadeIn(b1), FadeIn(l1), run_time=0.4)
        self.play(GrowFromEdge(b2, DOWN), FadeIn(l2), run_time=0.8)
        self.finish()


# ---------------- 12. 아기 태풍 80개 (65~68) ----------------
class Babies(Timed):
    LINES = [65, 66, 67, 68]; DURS_FILE = DF
    def construct(self):
        self.add(Rectangle(width=15, height=8.2, stroke_width=0, fill_color=SEA1, fill_opacity=1))
        ttl = T("대서양 · 해마다", 32, DIM).move_to([0, 3.3, 0]); self.add(ttl)
        rnd = random.Random(8); sw = VGroup()
        for i in range(80):
            c = VGroup(Circle(radius=0.16, stroke_color=CLOUD_L, stroke_width=4), Arc(radius=0.26, angle=PI * 0.9, stroke_color=CLOUD_L, stroke_width=4))
            c.move_to([rnd.uniform(-6.3, 6.3), rnd.uniform(-2.4, 2.8), 0]); sw.add(c)
        num = T("열대 요란 80개", 44, NUM).move_to([0, -2.9, 0])
        self.play(LaggedStart(*[FadeIn(c, scale=0.3) for c in sw], lag_ratio=0.02), FadeIn(num), run_time=1.6)
        # 66: 그중 5개만 태풍
        self.go(66)
        big = [sw[i] for i in (7, 19, 33, 52, 70)]
        self.play(*[c.animate.scale(2.4).set_color(WARN) for c in big], sw.animate.set_opacity(0.5), Transform(num, T("태풍으로 자라는 건 5개", 44, WARN).move_to([0, -2.9, 0])), run_time=0.9)
        # 67: 어느 게 자랄지 모름 → 전부 과녁
        self.go(67)
        tg = VGroup(*[Circle(radius=0.3, stroke_color=NUM, stroke_width=3).move_to(c) for c in sw])
        self.play(LaggedStart(*[Create(t) for t in tg], lag_ratio=0.01), Transform(num, T("미리 알 수 없으니 전부 공격?", 44, NUM).move_to([0, -2.9, 0])), run_time=1.2)
        # 68: 10%라 해도
        self.go(68)
        self.play(FadeOut(VGroup(sw, tg, ttl)), run_time=0.4)
        b1 = bar(100, 100, h=4.2, w=1.8, color=WARN, base_y=-2.0, x=-1.8); b2 = bar(10, 100, h=4.2, w=1.8, color=HEAT, base_y=-2.0, x=1.8)
        l1 = T("다 자란 태풍", 32, WARN).next_to(b1, UP, buff=0.2); l2 = T("아기 태풍 10%", 32, HEAT).next_to(b2, UP, buff=0.2)
        self.play(FadeOut(num), GrowFromEdge(b1, DOWN), FadeIn(l1), run_time=0.5)
        self.play(GrowFromEdge(b2, DOWN), FadeIn(l2), run_time=0.5)
        self.finish()


# ---------------- 13. 스톰퓨리 (71~74) ----------------
class Stormfury(Timed):
    LINES = [71, 72, 73, 74]; DURS_FILE = DF
    def construct(self):
        seascape(self)
        c = card("스톰퓨리 실험", "1962 ~ 1983 · 미국 정부", color=ACC, size=56).move_to([0, 0.6, 0])
        self.play(FadeIn(c, scale=1.1), run_time=0.6)
        # 72: 비행기가 눈벽 바깥에 요오드화은 살포
        self.go(72)
        L, R = storm_section(0, SEA, 2.4)
        self.play(FadeOut(c), FadeIn(L), FadeIn(R), run_time=0.5)
        plane = VGroup(Polygon([-0.6, 0, 0], [0.6, 0, 0], [0.7, 0.08, 0], [-0.5, 0.12, 0], stroke_width=0, fill_color=WHITE, fill_opacity=1),
                       Polygon([-0.1, 0.06, 0], [0.15, 0.06, 0], [-0.25, -0.4, 0], stroke_width=0, fill_color=WHITE, fill_opacity=1)).move_to([-6.8, 1.0, 0])
        self.add(plane)
        seeds = VGroup(*[Dot([sx * x, 1.0 + random.uniform(-0.15, 0.15), 0], radius=0.05, color=NUM, fill_opacity=0)
                         for sx in (-1, 1) for x in np.linspace(3.0, 5.0, 14)])
        seeds.add_updater(lambda g: [d.set_opacity(1 if d.get_x() < plane.get_x() else 0) for d in g])
        self.add(seeds)
        sl = T("요오드화은 살포 →", 32, NUM).move_to([-4.0, 3.0, 0])
        self.play(plane.animate.move_to([6.8, 1.0, 0]), FadeIn(sl), run_time=2.6, rate_func=linear)
        seeds.clear_updaters()
        self.play(seeds.animate.shift(DOWN * 0.8).set_opacity(0.6), run_time=0.5)
        # 73: 눈이 넓어지면 센 바람 약해짐
        self.go(73)
        self.play(FadeOut(sl), L.animate.shift(LEFT * 0.7), R.animate.shift(RIGHT * 0.7), run_time=1.0)
        b = bar(100, 100, h=2.6, w=1.0, color=WARN, base_y=-1.6, x=5.6); bl = T("최고 풍속", 28, WHITE).next_to(b, UP, buff=0.15)
        self.play(FadeIn(b), FadeIn(bl), run_time=0.3)
        self.play(Transform(b, bar(65, 100, h=2.6, w=1.0, color=VAPOR, base_y=-1.6, x=5.6)), bl.animate.shift(DOWN * 0.9), run_time=0.8)
        # 74: 4개 태풍 8일, 절반 최대 -30%
        self.go(74)
        self.play(FadeOut(VGroup(L, R, plane, seeds, b, bl)), run_time=0.4)
        days = VGroup(*[RoundedRectangle(corner_radius=0.1, width=1.1, height=1.1, stroke_color=WHITE, stroke_width=3, fill_color="#08101F", fill_opacity=0.9) for _ in range(8)]).arrange(RIGHT, buff=0.2).move_to([0, 1.2, 0])
        dl = VGroup(*[T(f"{i+1}일", 26, DIM).move_to(d) for i, d in enumerate(days)])
        tl = T("태풍 4개 · 8일 살포", 40, WHITE).move_to([0, 2.7, 0])
        self.play(FadeIn(days), FadeIn(dl), FadeIn(tl), run_time=0.5)
        self.play(LaggedStart(*[days[i].animate.set_fill(VAPOR, opacity=0.9) for i in (0, 2, 5, 7)], lag_ratio=0.2), run_time=0.8)
        res = card("절반의 날: 바람 최대 −30%", color=VAPOR, size=40).move_to([0, -0.9, 0])
        self.play(FadeIn(res), run_time=0.4)
        self.finish()


# ---------------- 14. 눈벽 교체 (76~77) ----------------
class EyewallSwap(Timed):
    LINES = [76, 77]; DURS_FILE = DF
    def construct(self):
        self.add(sea_bands(4.2, -4.2, n=8))
        top = storm_top(2.8, center=[-1.5, 0.3, 0]); top.add_updater(lambda m, dt: m.rotate(0.5 * dt, about_point=[-1.5, 0.3, 0]))
        self.add(top)
        inner = Annulus(inner_radius=0.36, outer_radius=0.7, stroke_width=0, fill_color=WARN, fill_opacity=0.8).move_to([-1.5, 0.3, 0])
        outer = Annulus(inner_radius=1.25, outer_radius=1.6, stroke_width=0, fill_color=WARN, fill_opacity=0).move_to([-1.5, 0.3, 0])
        self.add(inner, outer)
        lab = card("눈벽 교체", "태풍이 스스로 하는 자연 현상", color=NUM, size=40).move_to([4.2, 1.6, 0])
        self.play(FadeIn(lab), run_time=0.5)
        self.play(outer.animate.set_fill(opacity=0.8), run_time=1.0)
        self.play(inner.animate.set_fill(opacity=0), run_time=1.0)
        wk = T("이때 잠깐 약해짐", 36, VAPOR).next_to(lab, DOWN, buff=0.4); self.play(FadeIn(wk), run_time=0.4)
        self.go(77)
        st = VGroup(RoundedRectangle(corner_radius=0.15, width=3.6, height=1.4, stroke_color=WARN, stroke_width=8),
                    T("실험 중단", 60, WARN)).rotate(0.18).move_to([-1.5, 0.3, 0])
        self.play(FadeIn(st, scale=2.2), run_time=0.4)
        self.finish()


# ---------------- 15. 찬물 펌프 (79~81) ----------------
class Pumps(Timed):
    LINES = [79, 80, 81]; DURS_FILE = DF
    def construct(self):
        sky = sky_bg(); self.add(sky)
        deep = VGroup(*[Rectangle(width=15, height=0.7, stroke_width=0, fill_color=interpolate_color(ManimColor("#1D6E9E"), ManimColor("#061428"), i / 7), fill_opacity=1)
                        .move_to([0, 0.6 - i * 0.7, 0]) for i in range(8)])
        self.add(deep)
        warm = Rectangle(width=15, height=0.4, stroke_width=0, fill_color=HEAT, fill_opacity=0.35).move_to([0, 0.75, 0]); self.add(warm)
        dl = T("깊은 바다 = 차가운 물", 30, COLD).move_to([-4.0, -3.0, 0]); self.add(dl)
        pumps = VGroup()
        for x in (-3.0, 0.0, 3.0):
            p = VGroup(Rectangle(width=0.22, height=3.8, stroke_width=0, fill_color=CLOUD_D, fill_opacity=1).move_to([x, -1.0, 0]),
                       Ellipse(width=0.9, height=0.3, stroke_width=0, fill_color=CLOUD_L, fill_opacity=1).move_to([x, 0.95, 0]))
            pumps.add(p)
        tl = card("2011년 MIT · 파도의 힘으로 돌리는 펌프", color=ACC, size=34).move_to([0, 3.0, 0])
        self.play(FadeIn(pumps, shift=UP * 0.4), FadeIn(tl), run_time=0.7)
        cold = VGroup()
        for x in (-3.0, 0.0, 3.0):
            for k in range(4):
                d = Dot([x, -2.8, 0], radius=0.1, color=COLD); cold.add(d)
        self.play(LaggedStart(*[d.animate.move_to([d.get_x() + random.uniform(-0.8, 0.8), 0.85, 0]) for d in cold], lag_ratio=0.06), run_time=1.6)
        # 80: 1~1.5도만 식혀도
        self.go(80)
        self.play(warm.animate.set_fill(color=COLD, opacity=0.35), run_time=0.8)
        th = T("바다 표면 −1 ~ 1.5℃", 44, COLD).move_to([0, 1.9, 0])
        self.play(FadeOut(tl), FadeIn(th), run_time=0.4)
        b = bar(100, 100, h=1.6, w=0.8, color=WARN, base_y=1.0, x=5.4); bl = T("태풍", 26, WHITE).next_to(b, UP, buff=0.1)
        self.play(FadeIn(b), FadeIn(bl), run_time=0.3)
        self.play(Transform(b, bar(60, 100, h=1.6, w=0.8, color=VAPOR, base_y=1.0, x=5.4)), bl.animate.shift(DOWN * 0.65), run_time=0.8)
        # 81: 마이애미 앞바다, 해마다 1조 원 넘게
        self.go(81)
        self.play(FadeOut(VGroup(sky, deep, warm, dl, pumps, cold, th, b, bl)), run_time=0.4)
        land, cities = map_scene(self)
        ml = T("마이애미", 30, NUM).next_to(cities[1], RIGHT, buff=0.15)
        grid = VGroup(*[Dot([x, y, 0], radius=0.06, color=CLOUD_L) for x in np.arange(0.2, 2.1, 0.32) for y in np.arange(-1.6, 1.4, 0.32)])
        self.play(FadeIn(ml), LaggedStart(*[FadeIn(d) for d in grid], lag_ratio=0.01), run_time=1.0)
        cost = card("해마다 9억~15억 달러", "약 1조 원 이상", color=NUM, size=44).move_to([-3.4, 0.6, 0])
        self.play(FadeIn(cost, scale=1.1), run_time=0.5)
        self.finish()
