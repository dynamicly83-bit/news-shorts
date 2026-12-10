# RES: 1080,1920
# 쇼츠 설명 장면 (세로, 2D 그림 애니메이션). 안전 영역: x -4.4~3.0, y -1.6~6.4 (아래는 자막, 오른쪽은 버튼)
import sys, os; sys.path.insert(0, "pipeline")
from flat2d import *
config.pixel_width, config.pixel_height = 1080, 1920
config.frame_height, config.frame_width = 18, 10.125
config.background_color = SKY1
DF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "durs.json")
CX = -0.6


def vsky(scene):
    scene.add(sky_bg(w=10.4, h=18.2, y0=-9.1, n=26))


class SBombs(Timed):
    LINES = [4]; DURS_FILE = DF
    def construct(self):
        vsky(self)
        clock = Circle(radius=1.3, stroke_color=WHITE, stroke_width=7).move_to([CX, 4.6, 0])
        hand = Line(clock.get_center(), clock.get_center() + UP * 1.1, stroke_width=8, color=NUM)
        cl = T("20분", 48, NUM).next_to(clock, RIGHT, buff=0.3)
        self.play(FadeIn(clock), FadeIn(hand), FadeIn(cl), run_time=0.4)
        icons = VGroup()
        for k in range(6):
            self.play(Rotate(hand, -TAU, about_point=clock.get_center()), run_time=0.55)
            ic = mushroom(1.3).move_to([CX - 2.4 + (k % 3) * 2.4, 1.9 - (k // 3) * 2.0, 0]); icons.add(ic)
            self.play(FadeIn(ic, scale=1.6), run_time=0.2)
        tag = card("10메가톤 × 20분마다", color=HEAT, size=44).move_to([CX, -0.9, 0])
        self.play(FadeIn(tag), run_time=0.3)
        self.finish()


class SShock(Timed):
    LINES = [7]; DURS_FILE = DF
    def construct(self):
        vsky(self)
        top = storm_top(2.2, center=[CX, 3.9, 0]); top.add_updater(lambda m, dt: m.rotate(0.6 * dt, about_point=[CX, 3.9, 0]))
        self.add(top)
        g = gauge(0.15, "태풍의 눈 기압", r=1.3).move_to([CX, 0.2, 0]); self.add(g)
        flash = Circle(radius=0.2, stroke_width=0, fill_color=GLOW, fill_opacity=1).move_to([CX, 3.9, 0])
        self.play(GrowFromCenter(flash), run_time=0.25)
        rings = VGroup(*[Circle(radius=0.3, stroke_color=WHITE, stroke_width=9).move_to([CX, 3.9, 0]) for _ in range(3)])
        self.play(FadeOut(flash), LaggedStart(*[r.animate.scale(8).set_stroke(opacity=0.2) for r in rings], lag_ratio=0.2),
                  Transform(g.needle, set_needle(g, 0.95)), run_time=1.0)
        self.play(*[r.animate.scale(2).set_stroke(opacity=0) for r in rings], run_time=0.6)
        self.play(Transform(g.needle, set_needle(g, 0.15)), run_time=0.8)
        lab = card("다시 낮은 기압 그대로", color=VAPOR, size=40).move_to([CX, -1.2, 0])
        self.play(FadeIn(lab), run_time=0.3)
        self.finish()


class SFill(Timed):
    LINES = [8]; DURS_FILE = DF
    def construct(self):
        vsky(self)
        cats = VGroup(*[RoundedRectangle(corner_radius=0.1, width=1.0, height=0.7, stroke_width=0,
                                         fill_color=interpolate_color(ManimColor(VAPOR), ManimColor(WARN), (k - 1) / 4), fill_opacity=1) for k in range(1, 6)]).arrange(RIGHT, buff=0.12).move_to([CX, 5.6, 0])
        cl = VGroup(*[T(str(k), 34, WHITE).move_to(cats[k - 1]) for k in range(1, 6)])
        ar = CurvedArrow(cats[4].get_bottom() + DOWN * 0.1, cats[1].get_bottom() + DOWN * 0.1, color=NUM, stroke_width=7, angle=-0.8)
        self.play(FadeIn(cats), FadeIn(cl), Create(ar), run_time=0.7)
        cx = CX
        bot, topy = -0.6, 3.2
        out = VGroup(Ellipse(width=4.4, height=1.0, stroke_color=WHITE, stroke_width=5).move_to([cx, bot, 0]),
                     Line([cx - 2.2, bot, 0], [cx - 2.2, topy, 0], color=WHITE, stroke_width=5), Line([cx + 2.2, bot, 0], [cx + 2.2, topy, 0], color=WHITE, stroke_width=5),
                     Ellipse(width=4.4, height=1.0, stroke_color=WHITE, stroke_width=5).move_to([cx, topy, 0]))
        el = T("태풍의 눈", 34, DIM).move_to([cx, topy + 0.85, 0])
        fill = Rectangle(width=4.4, height=0.05, stroke_width=0, fill_color=NUM, fill_opacity=0.55).move_to([cx, bot, 0], aligned_edge=DOWN)
        num = DecimalNumber(0, num_decimal_places=0, font_size=120, color=NUM).move_to([cx - 0.7, 1.3, 0])
        ul = T("억 톤", 60, NUM).next_to(num, RIGHT, buff=0.2)
        self.play(FadeIn(out), FadeIn(el), FadeIn(num), FadeIn(ul), run_time=0.5)
        self.play(fill.animate.stretch_to_fit_height(topy - bot, about_edge=DOWN), ChangeDecimalToValue(num, 5), run_time=2.0)
        self.finish()


class SFallout(Timed):
    LINES = [9]; DURS_FILE = DF
    def construct(self):
        self.add(Rectangle(width=10.4, height=18.2, stroke_width=0, fill_color=SEA1, fill_opacity=1))
        land = Polygon([1.4, 9.1, 0], [0.9, 5.5, 0], [1.6, 3.0, 0], [0.8, 0.5, 0], [1.5, -2.0, 0], [1.0, -9.1, 0], [5.2, -9.1, 0], [5.2, 9.1, 0],
                       stroke_color=CLOUD_D, stroke_width=4, fill_color=LANDC, fill_opacity=1)
        cities = VGroup(*[Dot([x, y, 0], radius=0.12, color=NUM) for x, y in ((2.2, 4.6), (1.9, 2.0), (2.2, -0.6))])
        self.add(land, cities)
        top = storm_top(1.5, center=[-2.6, 3.0, 0]); top.add_updater(lambda m, dt: m.rotate(0.8 * dt, about_point=top.get_center()))
        self.add(top)
        rnd = random.Random(4)
        rad = VGroup(*[Dot([-2.6 + rnd.uniform(-1.2, 1.2), 3.0 + rnd.uniform(-1.2, 1.2), 0], radius=0.09, color="#C6FF3D") for _ in range(40)])
        rl = card("방사능 낙진", color="#C6FF3D", size=40).move_to([CX, 6.0, 0])
        self.play(LaggedStart(*[FadeIn(d, scale=2) for d in rad], lag_ratio=0.02), FadeIn(rl), run_time=0.8)
        winds = VGroup(*[Arrow([-4.6, y, 0], [0.4, y + 0.1, 0], color=CLOUD_L, stroke_width=8, buff=0) for y in (0.8, 5.0)])
        self.play(LaggedStart(*[GrowArrow(a) for a in winds], lag_ratio=0.2), run_time=0.6)
        self.play(top.animate.shift(RIGHT * 3.2), *[d.animate.move_to([rnd.uniform(1.4, 3.0), rnd.uniform(-1.4, 5.5), 0]) for d in rad],
                  cities.animate.set_color(WARN), run_time=2.0)
        self.finish()
