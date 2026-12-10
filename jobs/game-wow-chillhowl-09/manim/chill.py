# RES: 1080,1920
import sys; sys.path.insert(0, "pipeline")
from manim_theme import *

# 세로 쇼츠 (1080x1920). 안전 영역: x -4.6~2.6, y -2.5~6.5 (아래 자막, 오른쪽 버튼)
config.pixel_width, config.pixel_height = 1080, 1920
config.frame_height, config.frame_width = 18, 10.125
CX, CY = -0.9, 2.3
ICE = "#9FE3FF"; GREEN = "#4BD37B"; TANK = "#5AA0FF"; HEAL = "#4BD37B"; DPS = "#FF7A6E"


def boss(at, s=1.0):
    body = Circle(radius=0.55 * s, fill_color="#EAF6FF", fill_opacity=1, stroke_color=ICE, stroke_width=6).move_to(at)
    eyes = VGroup(Dot(at + np.array([-0.18, 0.1, 0]) * s, radius=0.06 * s, color=BG), Dot(at + np.array([0.18, 0.1, 0]) * s, radius=0.06 * s, color=BG))
    return VGroup(body, eyes)


def room():
    r = Circle(radius=3.2, stroke_color=ICE, stroke_width=8, fill_color="#14304A", fill_opacity=0.35).move_to([CX, CY, 0])
    return r


def dot(p, c, r=0.16):
    return Dot(p, radius=r, color=c)


class S02Comp(Scene):
    def construct(self):
        head = T("10인 구성", 54, WHITE).move_to([CX, 5.6, 0])
        self.play(FadeIn(head, shift=DOWN * 0.2), run_time=0.4)
        rows = []
        specs = [("탱커 2", TANK, 2), ("힐러 2", HEAL, 2), ("딜러 6", DPS, 6)]
        y = 4.2
        for name, col, n in specs:
            lab = T(name, 42, col).move_to([CX - 2.6, y, 0])
            ds = VGroup(*[Circle(radius=0.3, fill_color=col, fill_opacity=1, stroke_color=WHITE, stroke_width=3) for _ in range(n)]).arrange(RIGHT, buff=0.18)
            ds.next_to(lab, RIGHT, buff=0.45)
            self.play(FadeIn(lab), LaggedStart(*[GrowFromCenter(d) for d in ds], lag_ratio=0.12), run_time=0.6)
            rows.append(VGroup(lab, ds)); y -= 1.3
        t = label_box("전투 3~5분", 52, NUM).move_to([CX, 0.0, 0])
        self.play(GrowFromCenter(t), run_time=0.5)
        self.wait(1.2)


class S03Tank(Scene):
    def construct(self):
        b = boss(np.array([CX, CY + 1.6, 0]), 1.3)
        t1 = dot([CX - 0.9, CY + 0.1, 0], TANK, 0.24); t2 = dot([CX + 1.4, CY - 0.6, 0], TANK, 0.24)
        l1 = T("탱1", 30, TANK).next_to(t1, DOWN, buff=0.15); l2 = T("탱2", 30, TANK).next_to(t2, DOWN, buff=0.15)
        self.play(FadeIn(b), FadeIn(t1), FadeIn(t2), FadeIn(l1), FadeIn(l2), run_time=0.5)
        stack = None
        for k in range(1, 4):
            hit = Line(b.get_center(), t1.get_center(), stroke_width=10, color=ICE)
            new = T(f"+{2*k}%", 44 + 4 * k, WARN).next_to(t1, UP, buff=0.3)
            self.play(Create(hit), run_time=0.2)
            self.play(FadeOut(hit), Flash(t1, color=ICE, line_length=0.3), Transform(stack, new) if k > 1 else FadeIn(new), run_time=0.35)
            if k == 1: stack = new
        arrow = CurvedArrow(t1.get_center() + [0.2, -0.3, 0], t2.get_center() + [-0.3, -0.1, 0], color=NUM, stroke_width=8)
        swap = label_box("탱 교대", 48, NUM).move_to([CX, -0.6, 0])
        self.play(Create(arrow), FadeIn(swap, scale=1.3), run_time=0.6)
        hit2 = Line(b.get_center(), t2.get_center(), stroke_width=10, color=ICE)
        self.play(Create(hit2), t1.animate.set_opacity(0.5), run_time=0.4)
        self.wait(1.2)


class S04Snow(Scene):
    def construct(self):
        me = dot([CX, CY - 0.3, 0], GREEN, 0.22); others = VGroup(dot([CX - 0.7, CY - 0.1, 0], DPS), dot([CX + 0.6, CY - 0.7, 0], HEAL))
        ring = Circle(radius=1.4, stroke_color=WARN, stroke_width=8, fill_color=WARN, fill_opacity=0.18).move_to(me)
        lab5 = T("5m", 40, WARN).next_to(ring, UP + RIGHT, buff=-0.1)
        ball = Circle(radius=0.45, fill_color=WHITE, fill_opacity=1, stroke_color=ICE, stroke_width=5).move_to([CX, 6.0, 0])
        self.play(FadeIn(me), FadeIn(others), run_time=0.3)
        self.play(GrowFromCenter(ring), FadeIn(lab5), FadeIn(ball), run_time=0.5)
        out = label_box("5m 밖으로", 46, GREEN).move_to([CX, 5.6, 0])
        self.play(ball.animate.move_to([CX, CY + 2.2, 0]), me.animate.shift(RIGHT * 2.3 + DOWN * 0.4), FadeIn(out), run_time=0.9)
        self.play(ball.animate.move_to(ring.get_center()).scale(0.6), run_time=0.35)
        self.play(Flash(ring.get_center(), color=WHITE, line_length=0.8, num_lines=16), FadeOut(ball),
                  others[0].animate.shift(LEFT * 1.6 + UP * 0.8), others[1].animate.shift(RIGHT * 0.4 + DOWN * 1.8),
                  ring.animate.set_fill(opacity=0.45), run_time=0.5)
        bad = T("남아 있으면 넉백", 36, WARN).move_to([CX, CY - 2.6, 0])
        self.play(FadeIn(bad), run_time=0.4)
        self.wait(1.2)


class S05Stalag(Scene):
    def construct(self):
        b = boss(np.array([CX, CY + 2.6, 0]), 0.9)
        left = VGroup(*[dot([CX - 1.6 + dx, CY - 0.4 + dy, 0], DPS) for dx, dy in ((0, 0), (0.35, 0.2), (-0.3, 0.25), (0.15, -0.3))])
        self.play(FadeIn(b), FadeIn(left), run_time=0.4)
        path = VMobject(stroke_color=ICE, stroke_width=10).set_points_smoothly([b.get_center(), [CX - 0.6, CY + 1.2, 0], [CX - 1.5, CY + 0.4, 0], left[0].get_center()])
        self.play(Create(path), run_time=0.7)
        boom = Circle(radius=0.95, stroke_color=WARN, fill_color=WARN, fill_opacity=0.35).move_to(left[0])
        self.play(GrowFromCenter(boom), *[d.animate.set_color(WARN) for d in left], run_time=0.4)
        x = T("뭉치면 같이 맞음", 34, WARN).next_to(boom, DOWN, buff=0.2)
        self.play(FadeIn(x), run_time=0.3)
        self.play(FadeOut(VGroup(path, boom, x)), *[d.animate.set_color(DPS) for d in left], run_time=0.3)
        spots = [[CX - 2.4, CY - 0.2, 0], [CX - 0.6, CY - 0.9, 0], [CX + 1.2, CY - 0.2, 0], [CX + 0.3, CY + 0.9, 0]]
        self.play(*[d.animate.move_to(p) for d, p in zip(left, spots)], run_time=0.6)
        path2 = VMobject(stroke_color=ICE, stroke_width=10).set_points_smoothly([b.get_center(), [CX + 0.2, CY + 1.6, 0], left[3].get_center()])
        self.play(Create(path2), run_time=0.5)
        boom2 = Circle(radius=0.95, stroke_color=WARN, fill_color=WARN, fill_opacity=0.35).move_to(left[3])
        self.play(GrowFromCenter(boom2), left[3].animate.set_color(WARN), run_time=0.35)
        ok = label_box("서로 5m씩", 46, GREEN).move_to([CX, -0.6, 0])
        self.play(FadeIn(ok, scale=1.2), run_time=0.4)
        self.wait(1.2)


class S07Smash(Scene):
    def construct(self):
        b = boss(np.array([CX, CY, 0]), 1.0)
        big = Circle(radius=2.6, stroke_color=WARN, stroke_width=8, fill_color=WARN, fill_opacity=0.12).move_to(b)
        lab = T("20m", 44, WARN).move_to([CX + 2.0, CY + 2.3, 0])
        ang = np.linspace(0, 2 * PI, 8, endpoint=False)
        ds = VGroup(*[dot(b.get_center() + 1.0 * np.array([np.cos(a), np.sin(a), 0]), DPS if i % 3 else HEAL) for i, a in enumerate(ang)])
        self.play(FadeIn(b), FadeIn(ds), GrowFromCenter(big), FadeIn(lab), run_time=0.6)
        go = label_box("20m 밖으로!", 50, NUM).move_to([CX, 5.8, 0])
        self.play(FadeIn(go, scale=1.3), *[d.animate.move_to(b.get_center() + 3.1 * np.array([np.cos(a), np.sin(a), 0])) for d, a in zip(ds, ang)], run_time=1.0)
        self.play(big.animate.set_fill(opacity=0.6), Flash(b.get_center(), color=WARN, line_length=1.2, num_lines=20, flash_radius=1.2), run_time=0.5)
        self.play(big.animate.set_fill(opacity=0.12), run_time=0.4)
        self.wait(1.2)


class S08Puddle(Scene):
    def construct(self):
        r = room(); self.play(FadeIn(r), run_time=0.3)
        edge = [CX + 2.4, CY + 0.6, 0]
        b = boss(np.array(edge), 0.8); tk = dot([CX + 1.5, CY + 0.3, 0], TANK, 0.22)
        self.play(FadeIn(b), FadeIn(tk), run_time=0.3)
        puds = VGroup()
        for a in (0.35, 0.0, -0.4, -0.8):
            p = Ellipse(width=1.3, height=0.8, fill_color=ICE, fill_opacity=0.55, stroke_color=WHITE, stroke_width=3)
            p.move_to([CX + 2.3 * np.cos(a), CY + 2.3 * np.sin(a), 0])
            puds.add(p)
        lab = label_box("가장자리에서", 44, ICE).move_to([CX, 5.7, 0])
        self.play(FadeIn(lab), LaggedStart(*[GrowFromCenter(p) for p in puds], lag_ratio=0.3), run_time=1.2)
        mid = Circle(radius=1.4, stroke_color=GREEN, stroke_width=8, fill_color=GREEN, fill_opacity=0.18).move_to([CX - 0.6, CY, 0])
        ok = T("가운데는 비워 두기", 40, GREEN).move_to([CX - 0.6, CY - 2.0 - 1.4, 0])
        self.play(GrowFromCenter(mid), FadeIn(ok), run_time=0.6)
        self.wait(1.4)


class S10End(Scene):
    def construct(self):
        t = T("팔로우하고", 56, WHITE).move_to([CX, 3.6, 0]); t2 = T("더 다양한 게임 소식", 52, ACC).move_to([CX, 2.5, 0])
        heart = label_box("FOLLOW", 48, NUM).move_to([CX, 0.9, 0])
        self.play(FadeIn(t, shift=UP * 0.3), FadeIn(t2, shift=UP * 0.3), run_time=0.6)
        self.play(GrowFromCenter(heart), run_time=0.5)
        self.play(heart.animate.scale(1.1), rate_func=there_and_back, run_time=0.6)
        self.wait(1.5)
