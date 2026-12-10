# RES: 1080,1920
# 2D 그림 애니메이션 시험: 태풍 엔진 원리 (롱폼 21~27줄) — 평면 일러스트 스타일
import sys; sys.path.insert(0, "pipeline")
from manim_theme import *
import random

config.pixel_width, config.pixel_height = 1080, 1920
config.frame_height, config.frame_width = 18, 10.125
config.background_color = "#0E1B33"
random.seed(3)

SEA_Y = -2.6
SKY1, SKY2 = "#16284A", "#2E5C8A"
SEA1, SEA2 = "#0B3A5C", "#06223A"
CLOUD_L, CLOUD_M, CLOUD_D = "#F4F1EA", "#D9D6CF", "#AEB4BF"
VAPOR, HEAT = "#59C8FF", "#FF8A3D"


def cloud_puff(x, y, r, shade=False):
    """겹친 원 3개로 만든 구름 한 덩이 (위는 밝고 아래는 그림자)."""
    g = VGroup()
    base = Circle(radius=r, stroke_width=0, fill_color=CLOUD_D if shade else CLOUD_M, fill_opacity=1).move_to([x, y - r * 0.12, 0])
    top = Circle(radius=r * 0.92, stroke_width=0, fill_color=CLOUD_L, fill_opacity=1).move_to([x - r * 0.08, y + r * 0.06, 0])
    g.add(base, top)
    return g


def cloud_column(side, z0=SEA_Y + 0.4, z1=5.2):
    """눈벽: 위로 갈수록 바깥으로 벌어지는 구름 기둥 + 꼭대기 모루."""
    g = VGroup()
    y = z0
    while y < z1:
        k = (y - z0) / (z1 - z0)
        x = side * (1.45 + 0.85 * k)
        for dx in (-0.26, 0.24):
            g.add(cloud_puff(x + side * dx + random.uniform(-0.1, 0.1), y + random.uniform(-0.1, 0.1), random.uniform(0.44, 0.54), shade=(side * dx < 0)))
        y += 0.55
    # 모루구름
    x = side * 2.4
    while abs(x) < 4.5:
        g.add(cloud_puff(x, z1 + 0.2 - 0.08 * abs(x), random.uniform(0.42, 0.52)))
        x += side * 0.45
    # 바깥 비구름 탑
    for cx, top in ((3.1, 0.2), (4.0, -0.8)):
        y = z0
        while y < top:
            g.add(cloud_puff(side * cx, y, random.uniform(0.36, 0.44), shade=True))
            y += 0.45
    return g


class Storm2D(Scene):
    def construct(self):
        # 하늘 (세로 그라데이션 띠)
        sky = VGroup(*[Rectangle(width=10.2, height=0.6, stroke_width=0,
                                 fill_color=interpolate_color(ManimColor(SKY2), ManimColor(SKY1), i / 22), fill_opacity=1).move_to([0, SEA_Y + 0.3 + i * 0.6, 0]) for i in range(23)])
        # 바다 (겹친 물결 띠)
        sea = VGroup()
        for i in range(7):
            y = SEA_Y - 0.15 - i * 0.95
            w = FunctionGraph(lambda t, i=i: 0.08 * np.sin(2.2 * t + i), x_range=[-5.2, 5.2])
            band = VMobject(stroke_width=0, fill_color=interpolate_color(ManimColor(SEA1), ManimColor(SEA2), i / 6), fill_opacity=1)
            pts = [w.point_from_proportion(a) for a in np.linspace(0, 1, 40)]
            band.set_points_as_corners([*[p + UP * y for p in pts], [5.2, y - 1.2, 0], [-5.2, y - 1.2, 0], pts[0] + UP * y])
            sea.add(band)
        # 따뜻한 바다 표시 (빛나는 띠)
        warm = Rectangle(width=10.2, height=0.35, stroke_width=0, fill_color=HEAT, fill_opacity=0.25).move_to([0, SEA_Y - 0.2, 0])
        self.add(sky, sea)
        wl = T("따뜻한 바다 26℃ 이상", 30, HEAT).move_to([0, SEA_Y - 1.0, 0])
        self.play(FadeIn(warm), FadeIn(wl, shift=UP * 0.2), run_time=0.8)

        # 수증기 솟아오름
        vapors = VGroup()
        for i in range(26):
            x = random.uniform(-4.6, 4.6)
            d = Dot([x, SEA_Y, 0], radius=0.07, color=VAPOR)
            vapors.add(d)
        self.play(LaggedStart(*[d.animate.shift(UP * random.uniform(0.6, 1.4)).set_opacity(0.9) for d in vapors], lag_ratio=0.04), run_time=1.0)

        # 구름 기둥이 쌓여 올라감
        left, right = cloud_column(-1), cloud_column(1)
        self.play(LaggedStart(*[GrowFromPoint(p, [p.get_x(), SEA_Y, 0]) for p in left], lag_ratio=0.03),
                  LaggedStart(*[GrowFromPoint(p, [p.get_x(), SEA_Y, 0]) for p in right], lag_ratio=0.03), run_time=1.8)
        eye = label_box("태풍의 눈", 28, WHITE).move_to([0, 3.0, 0])
        self.play(FadeIn(eye), run_time=0.4)

        # 흐름: 바다에서 빨려 들어와 → 눈벽 타고 상승(주황, 열) → 꼭대기에서 퍼짐
        def flow_path(side, off):
            return VMobject().set_points_smoothly([
                [side * 5.2, SEA_Y + 0.2 + off, 0], [side * 2.8, SEA_Y + 0.25 + off, 0], [side * 1.5, SEA_Y + 0.9, 0],
                [side * 1.75, 1.0, 0], [side * 2.15, 4.4, 0], [side * 3.2, 5.15, 0], [side * 5.3, 5.0, 0]])
        paths = [flow_path(s, o) for s in (-1, 1) for o in (0.0, 0.15, 0.3)]
        dots = VGroup()
        anims = []
        for i, pth in enumerate(paths):
            for j in range(5):
                d = Dot(radius=0.1, color=VAPOR); dots.add(d)
                start = (j / 5 + i * 0.07) % 1
                def upd(m, dt, pth=pth, st=[start]):
                    st[0] = (st[0] + dt * 0.22) % 1
                    m.move_to(pth.point_from_proportion(st[0]))
                    m.set_color(interpolate_color(ManimColor(VAPOR), ManimColor(HEAT), min(1, max(0, (st[0] - 0.35) / 0.2))))
                d.add_updater(upd)
        self.play(FadeOut(vapors), FadeIn(dots), run_time=0.4)
        heat = VGroup(*[T("열", 38, HEAT).move_to([s * 4.3, 2.9, 0]) for s in (-1, 1)])
        glow = VGroup(*[Ellipse(width=2.4, height=5.0, stroke_width=0, fill_color=HEAT, fill_opacity=0.0).move_to([s * 1.95, 2.2, 0]) for s in (-1, 1)])
        self.add(glow); self.bring_to_front(left, right, eye, dots)
        self.wait(1.0)
        self.play(FadeIn(heat, shift=UP * 0.2), glow.animate.set_fill(opacity=0.55), run_time=0.8)
        arrows = VGroup(*[Arrow([s * 4.6, SEA_Y + 0.9, 0], [s * 2.2, SEA_Y + 0.9, 0], color=VAPOR, stroke_width=8, buff=0) for s in (-1, 1)],
                        *[Arrow([s * 3.75, 1.4, 0], [s * 3.75, 3.6, 0], color=HEAT, stroke_width=8, buff=0) for s in (-1, 1)])
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2), run_time=1.0)
        self.wait(3.0)
