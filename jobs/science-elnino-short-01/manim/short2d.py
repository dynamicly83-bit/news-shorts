# RES: 1080,1920
# 엘니뇨 쇼츠 설명 장면 (세로). 안전 영역: x -4.6~2.6, y -2.5~6.5 (아래 자막, 오른쪽 버튼)
import sys; sys.path.insert(0, "pipeline")
from flat2d import *
config.pixel_width, config.pixel_height = 1080, 1920
config.frame_height, config.frame_width = 18, 10.125
CX, CY = -1.0, 2.4
WARMC = "#FF5A3C"; DRY = "#8A5A2B"


def poly(pts, color=LANDC, op=1.0):
    return Polygon(*[[x, y, 0] for x, y in pts], fill_color=color, fill_opacity=op, stroke_width=0)


def korea(s=1.0, at=(0, 0)):
    pts = [(0.0, 1.6), (0.45, 1.5), (0.55, 1.0), (0.75, 0.4), (0.8, -0.3), (0.55, -0.95), (0.1, -1.1), (-0.3, -0.9),
           (-0.45, -0.35), (-0.35, 0.2), (-0.55, 0.6), (-0.35, 1.0), (-0.45, 1.4)]
    return poly([(at[0] + x * s, at[1] + y * s) for x, y in pts])


def panel():
    return RoundedRectangle(corner_radius=0.4, width=8.0, height=8.6, stroke_width=0, fill_color=BG, fill_opacity=0.0).move_to([CX, CY, 0])


class SJeju(Scene):
    def construct(self):
        vt = ValueTracker(0)
        num = always_redraw(lambda: T(f"{vt.get_value():.1f}℃", 150, NUM).move_to([CX, CY + 1.2, 0]))
        tag = card("12월 5일 · 제주", color=WHITE, size=40).move_to([CX, CY - 0.6, 0])
        self.add(num); self.play(FadeIn(tag), run_time=0.3)
        self.play(vt.animate.set_value(25.2), run_time=1.6)
        rec = card("90년 만의 12월 기록", color=WARMC, size=44).move_to([CX, CY - 2.2, 0])
        self.play(FadeIn(rec, scale=1.2), run_time=0.4)
        self.wait(1.4)


class SName(Scene):
    def construct(self):
        t = T("El Niño", 120, WHITE).move_to([CX, CY + 1.6, 0])
        star = Star(n=5, outer_radius=0.8, inner_radius=0.33, fill_color=NUM, fill_opacity=1, stroke_width=0).move_to([CX, CY - 0.2, 0])
        j = T("= 아기 예수", 80, NUM).move_to([CX, CY - 1.8, 0])
        self.play(Write(t), run_time=0.8)
        self.play(GrowFromCenter(star), FadeIn(j, shift=UP * 0.2), run_time=0.6)
        self.play(Flash(star, color=NUM, line_length=0.5, num_lines=14), run_time=0.5)
        self.wait(1.4)


class SFamine(Scene):
    def construct(self):
        y = card("1877년 세계 대기근", color=WHITE, size=44).move_to([CX, CY + 2.8, 0])
        grid = VGroup(*[Dot(radius=0.11, color=WHITE) for _ in range(100)]).arrange_in_grid(10, 10, buff=0.22).move_to([CX, CY, 0])
        self.play(FadeIn(y), FadeIn(grid), run_time=0.5)
        self.play(*[grid[i].animate.set_color(WARN).scale(1.4) for i in (0, 1, 2)], run_time=0.6)
        n = card("5,000만 명 · 세계 인구 3%", color=WARN, size=44).move_to([CX, CY - 2.6, 0])
        self.play(FadeIn(n, scale=1.2), run_time=0.4)
        self.wait(1.4)


class SRecord(Scene):
    def construct(self):
        tube = RoundedRectangle(corner_radius=0.25, width=0.6, height=5.6, stroke_color=WHITE, stroke_width=5).move_to([CX - 2.2, CY, 0])
        bulb = Circle(radius=0.5, stroke_color=WHITE, stroke_width=5, fill_color=WARN, fill_opacity=1).next_to(tube, DOWN, buff=-0.15)
        fill = Rectangle(width=0.4, height=0.05, stroke_width=0, fill_color=WARN, fill_opacity=1).move_to(tube.get_bottom() + UP * 0.1, aligned_edge=DOWN)
        y0 = tube.get_bottom()[1] + 0.1
        levels = VGroup(*[VGroup(Line([CX - 1.8, y0 + v * 1.5, 0], [CX - 1.3, y0 + v * 1.5, 0], color=c, stroke_width=5),
                                 T(s, 34, c).move_to([CX + 0.6, y0 + v * 1.5, 0])) for v, s, c in ((0.5, "약함 +0.5℃", "#FFD166"), (1.5, "강함 +1.5℃", HEAT), (2.0, "슈퍼 +2℃", WARN), (2.8, "2015 기록", WHITE))])
        self.play(FadeIn(tube), FadeIn(bulb), FadeIn(fill), FadeIn(levels), run_time=0.5)
        self.play(fill.animate.stretch_to_fit_height(3.11 * 1.5, about_edge=DOWN), run_time=1.8)
        r = card("+3.11℃ 역대 최고", color=WARN, size=46).move_to([CX, CY + 3.6, 0])
        self.play(FadeIn(r, scale=1.3), Flash(fill.get_top(), color=WARN), run_time=0.5)
        self.wait(1.2)


def east(scene):
    bg = Rectangle(width=10.2, height=9.0, stroke_width=0, fill_color="#0E3557", fill_opacity=0.9).move_to([CX, CY, 0])
    china = poly([(-5.1, 6.8), (-2.6, 6.6), (-2.8, 4.6), (-3.6, 2.6), (-4.2, 0.6), (-5.1, -2.0)])
    k = korea(1.2, (-1.6, 4.2))
    jp = poly([(-0.4, 1.8), (0.4, 2.6), (1.2, 3.6), (1.6, 4.8), (1.3, 5.0), (0.7, 3.9), (-0.1, 2.9), (-0.7, 2.1)])
    scene.add(bg, china, k, jp)
    return k


class SHigh(Scene):
    def construct(self):
        k = east(self)
        clouds = VGroup(*[puff(x, -0.6, 0.4) for x in (-3.0, -1.8, -0.6)])
        self.add(clouds)
        self.play(*[c.animate.scale(0.4).set_opacity(0.4) for c in clouds], run_time=0.8)
        ring = Circle(radius=0.6, stroke_color=WARMC, stroke_width=7, fill_color=WARMC, fill_opacity=0.2).move_to([1.6, 2.2, 0])
        h = T("H", 90, WARMC).move_to(ring)
        self.play(GrowFromCenter(ring), FadeIn(h), run_time=0.5)
        self.play(ring.animate.scale(2.6), run_time=1.0)
        self.play(FadeIn(card("고기압", color=WARMC, size=44).move_to([1.0, 5.9, 0])), run_time=0.3)
        self.wait(1.2)


class SWind(Scene):
    def construct(self):
        k = east(self)
        ring = Circle(radius=1.56, stroke_color=WARMC, stroke_width=7, fill_color=WARMC, fill_opacity=0.2).move_to([1.6, 2.2, 0])
        self.add(ring, T("H", 90, WARMC).move_to(ring))
        rot = VGroup(*[Arc(radius=1.9, start_angle=a, angle=-1.2, stroke_color=WARMC, stroke_width=8).add_tip(tip_length=0.3).move_arc_center_to([1.6, 2.2, 0]) for a in (PI / 2, PI / 2 - 2.1, PI / 2 - 4.2)])
        self.play(Create(rot), run_time=0.7)
        sw = Arrow([-0.6, -0.8, 0], [-1.5, 3.6, 0], color=WARMC, stroke_width=18, buff=0)
        self.play(GrowArrow(sw), run_time=0.9)
        self.play(FadeIn(card("따뜻하고 습한 바람", color=NUM, size=40).move_to([CX, 6.0, 0])), k.animate.set_fill(HEAT), run_time=0.5)
        self.wait(1.2)


class SCold(Scene):
    def construct(self):
        arc_ = VGroup(Circle(radius=1.1, stroke_color=WHITE, stroke_width=5, fill_color="#DCEBFF", fill_opacity=0.5), T("북극", 40, WHITE)).move_to([CX, CY + 3.0, 0])
        k = korea(1.4, (CX, CY - 1.2))
        down = Arrow([CX, CY + 1.8, 0], [CX, CY + 0.6, 0], color=COLD, stroke_width=16, buff=0)
        self.play(FadeIn(arc_), FadeIn(k), run_time=0.4)
        self.play(GrowArrow(down), k.animate.set_fill(COLD), run_time=0.8)
        self.play(FadeIn(card("1월 한파 주의", color=COLD, size=50).move_to([CX, CY - 3.4, 0]), scale=1.2), run_time=0.4)
        self.wait(1.2)


class SSnow(Scene):
    def construct(self):
        sea = Rectangle(width=10.2, height=1.6, stroke_width=0, fill_color="#1F5C7A", fill_opacity=1).move_to([CX, CY - 3.2, 0])
        self.add(sea)
        vap = VGroup(*[Line([x, CY - 2.4, 0], [x + 0.1, CY - 0.4, 0], color=VAPOR, stroke_width=5) for x in np.linspace(-4, 2, 9)])
        self.play(Create(vap), run_time=0.6)
        cl = VGroup(*[puff(x, CY + 0.8, 0.7, shade=True) for x in np.linspace(-4, 2, 5)])
        self.play(FadeIn(cl, shift=UP * 0.3), run_time=0.5)
        flakes = VGroup(*[Star(n=6, outer_radius=0.14, inner_radius=0.06, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to([x, CY, 0]) for x in np.linspace(-4.2, 2.2, 14)])
        self.play(FadeIn(flakes), flakes.animate.shift(DOWN * 1.6), run_time=1.0)
        self.play(FadeIn(card("따뜻한 바다 = 폭설 연료", color=WHITE, size=40).move_to([CX, CY + 3.0, 0])), run_time=0.4)
        self.wait(1.2)
