# RES: 1080,1920
import sys; sys.path.insert(0, "pipeline")
from manim_theme import *

# 세로 쇼츠 (1080x1920). 1단위 ≈ 107px. 안전 영역: x -4.6~2.6, y -2.5~6.5 (아래는 자막, 오른쪽은 버튼)
config.pixel_width, config.pixel_height = 1080, 1920
config.frame_height, config.frame_width = 18, 10.125
CX, CY = -0.7, 2.2          # 둥지 평면도 중심
FIRE = "#FF7A2F"; GREEN = "#4BD37B"; TANK = "#5AA0FF"


def lair():
    """오닉시아 둥지 평면도 (위가 북쪽 벽, 아래가 입구). 양옆 동굴에 알."""
    room = Ellipse(width=6.2, height=6.6, stroke_color="#C9A27E", stroke_width=9, fill_color="#2A1C18", fill_opacity=0).move_to([CX, CY, 0])
    wall = Text("북쪽 벽", font=FONT, font_size=30, color="#C9A27E").next_to(room, UP, buff=0.12)
    door = Rectangle(width=1.1, height=0.35, fill_color=BG, fill_opacity=1, stroke_width=0).move_to(room.get_bottom())
    eggs = VGroup()
    for sx in (-1, 1):
        cave = Ellipse(width=1.1, height=2.4, stroke_color="#C9A27E", stroke_width=5, fill_color="#20140F", fill_opacity=0)
        cave.move_to([CX + sx * 3.3, CY + 0.2, 0])
        dots = VGroup(*[Dot([CX + sx * 3.3 + dx, CY + 0.2 + dy, 0], radius=0.07, color="#D9C59A")
                        for dx in (-0.2, 0.15) for dy in (-0.7, -0.2, 0.3, 0.8)])
        eggs.add(VGroup(cave, dots))
    return VGroup(eggs, room, door, wall)


def boss(at, angle=PI / 2, scale=1.0):
    """보스 (빨간 삼각형, 머리 방향 = angle)."""
    t = Triangle(color=WARN, fill_color=WARN, fill_opacity=1).scale(0.42 * scale).rotate(angle - PI / 2).move_to(at)
    return t


def hp_bar(val, y=6.3):
    frame = RoundedRectangle(width=6.4, height=0.42, corner_radius=0.2, stroke_color=WHITE, stroke_width=2).move_to([CX, y, 0])
    fill = Rectangle(width=6.3 * val, height=0.34, fill_color=WARN, fill_opacity=1, stroke_width=0)
    fill.align_to(frame, LEFT).shift(RIGHT * 0.05).set_y(y)
    txt = T(f"{int(val*100)}%", 32, WHITE).next_to(frame, RIGHT, buff=0.15)
    return VGroup(frame, fill, txt)


class S01Title(Scene):
    def construct(self):
        glow = Circle(radius=2.4, stroke_width=0, fill_color=WARN, fill_opacity=0.18).move_to([CX, 3.2, 0])
        dragon = VGroup(
            Polygon([-2.4, 0.2, 0], [-0.6, 0.9, 0], [0, 0.2, 0], [0.6, 0.9, 0], [2.4, 0.2, 0], [0.8, -0.2, 0], [0, -1.2, 0], [-0.8, -0.2, 0],
                    stroke_color=WARN, stroke_width=5, fill_color="#3A0F0F", fill_opacity=1)).move_to([CX, 3.3, 0])
        t1 = T("WoW 포에버", 40, ACC).move_to([CX, 5.6, 0])
        t2 = T("오닉시아", 96, WHITE).move_to([CX, 0.9, 0])
        t3 = label_box("1분 공략", 52, NUM).move_to([CX, -0.4, 0])
        self.play(FadeIn(glow, scale=0.6), DrawBorderThenFill(dragon), FadeIn(t1, shift=DOWN * 0.2), run_time=1.0)
        self.play(FadeIn(t2, scale=1.3), run_time=0.5)
        self.play(GrowFromCenter(t3), Flash(t3, color=NUM, line_length=0.4), run_time=0.6)
        self.play(glow.animate.scale(1.15).set_opacity(0.3), run_time=1.2, rate_func=there_and_back)
        self.wait(1.0)


class S02Immune(Scene):
    def construct(self):
        head = T("포에버에서 달라진 점", 44, WHITE).move_to([CX, 5.7, 0])
        b = boss([CX - 1.6, 3.0, 0], scale=2.2)
        shield = Circle(radius=1.15, stroke_color=FIRE, stroke_width=8).move_to(b)
        lab = T("화염 면역", 36, FIRE).next_to(shield, DOWN, buff=0.25)
        self.play(FadeIn(head), FadeIn(b), Create(shield), FadeIn(lab), run_time=0.8)
        cross = VGroup(Line(shield.get_corner(UL), shield.get_corner(DR)), Line(shield.get_corner(UR), shield.get_corner(DL))).set_stroke(WARN, 12)
        self.play(Create(cross), run_time=0.5)
        self.play(FadeOut(shield), lab.animate.set_opacity(0.4), run_time=0.4)
        fb = VGroup(*[Dot(radius=0.18, color=FIRE).move_to([2.2, 1.5 + i * 1.1, 0]) for i in range(3)])
        self.play(LaggedStart(*[d.animate.move_to(b.get_center()) for d in fb], lag_ratio=0.25), run_time=1.0)
        self.play(Flash(b, color=FIRE, line_length=0.5, num_lines=14), b.animate.set_color(FIRE), run_time=0.5)
        ok = label_box("화염 공격 OK", 40, GREEN).move_to([CX, 0.0, 0])
        self.play(FadeIn(ok, shift=UP * 0.2), run_time=0.4)
        self.wait(1.2)


class S03Positions(Scene):
    def construct(self):
        L = lair(); hp = hp_bar(1.0)
        self.play(FadeIn(L), FadeIn(hp), run_time=0.6)
        b = boss([CX, CY - 1.2, 0], angle=-PI / 2); tk = Dot([CX, CY - 2.2, 0], radius=0.2, color=TANK)
        raid = VGroup(*[Dot([CX + x, CY - 2.5 + y, 0], radius=0.15, color=GREEN) for x in (-0.6, -0.3, 0, 0.3, 0.6) for y in (0, -0.3)])
        self.play(FadeIn(b), FadeIn(tk), FadeIn(raid), run_time=0.4)
        # 탱커가 북쪽 벽으로 끌고 감
        self.play(b.animate.move_to([CX, CY + 1.9, 0]).rotate(PI), tk.animate.move_to([CX, CY + 0.95, 0]), run_time=1.2)
        lt = VGroup(*raid[:5]); rt = VGroup(*raid[5:])
        tgtL = [[CX - 1.9 + 0.25 * (i % 2), CY + 2.2 - 0.35 * i, 0] for i in range(5)]
        tgtR = [[CX + 1.9 - 0.25 * (i % 2), CY + 2.2 - 0.35 * i, 0] for i in range(5)]
        self.play(*[d.animate.move_to(p) for d, p in zip(lt, tgtL)], *[d.animate.move_to(p) for d, p in zip(rt, tgtR)], run_time=1.0)
        tag = VGroup(T("탱커", 34, TANK).next_to(tk, DOWN, buff=0.12), T("양옆", 36, GREEN).move_to([CX - 2.0, CY + 0.2, 0]), T("양옆", 36, GREEN).move_to([CX + 2.0, CY + 0.2, 0]))
        self.play(FadeIn(tag), run_time=0.4)
        self.play(hp[1].animate.stretch_to_fit_width(6.3 * 0.65).align_to(hp[0], LEFT).shift(RIGHT * 0.05), Transform(hp[2], T("65%", 32, WHITE).move_to(hp[2])), run_time=1.0)
        self.wait(1.0)


class S04Cones(Scene):
    def construct(self):
        L = lair(); b = boss([CX, CY + 1.9, 0], angle=-PI / 2); tk = Dot([CX, CY + 0.95, 0], radius=0.2, color=TANK)
        side = VGroup(*[Dot([CX + s * (1.9 - 0.25 * (i % 2)), CY + 2.2 - 0.35 * i, 0], radius=0.15, color=GREEN) for s in (-1, 1) for i in range(5)])
        self.add(L, b, tk, side)
        front = Sector(radius=2.3, angle=PI / 2, start_angle=-3 * PI / 4, fill_color=FIRE, fill_opacity=0.55, stroke_width=0).move_arc_center_to(b.get_center())
        back = Sector(radius=1.4, angle=PI / 2, start_angle=PI / 4, fill_color=WARN, fill_opacity=0.55, stroke_width=0).move_arc_center_to(b.get_center())
        l1 = T("화염 숨결·날개치기", 36, FIRE).move_to([CX, CY - 1.8, 0]); l2 = T("꼬리치기", 36, WARN).move_to([CX + 1.3, CY + 3.05, 0])
        self.play(FadeIn(front), FadeIn(l1), run_time=0.6)
        self.play(front.animate.set_opacity(0.85), rate_func=there_and_back, run_time=0.6)
        self.play(FadeIn(back), FadeIn(l2), run_time=0.6)
        safe = VGroup(*[Circle(radius=0.75, stroke_color=GREEN, stroke_width=5).move_to([CX + s * 1.8, CY + 1.5, 0]) for s in (-1, 1)])
        self.play(Create(safe), *[Flash(c, color=GREEN) for c in safe], run_time=0.8)
        self.wait(1.4)


class S05Threat(Scene):
    def construct(self):
        head = T("도발 안 통함", 48, WARN).move_to([CX, 5.6, 0])
        no = VGroup(T("도발", 34, WHITE), T("✕", 40, WARN)).arrange(RIGHT, buff=0.2).next_to(head, DOWN, buff=0.3)
        self.play(FadeIn(head), FadeIn(no), run_time=0.6)
        base = -0.6; W = 1.1
        bars = VGroup(); labs = VGroup()
        for i, (name, col) in enumerate([("탱커", TANK), ("딜러", NUM)]):
            x = CX - 1.0 + i * 2.0
            bars.add(Rectangle(width=W, height=0.01, fill_color=col, fill_opacity=1, stroke_width=0).move_to([x, base, 0], aligned_edge=DOWN))
            labs.add(T(name, 32, col).move_to([x, base - 0.45, 0]))
        line = DashedLine([CX - 2.2, base, 0], [CX + 2.2, base, 0], color=DIM)
        self.play(FadeIn(labs), Create(line), run_time=0.4)
        self.play(bars[0].animate.stretch_to_fit_height(3.6, about_edge=DOWN), bars[1].animate.stretch_to_fit_height(1.6, about_edge=DOWN), run_time=1.2)
        self.play(bars[1].animate.stretch_to_fit_height(3.3, about_edge=DOWN), run_time=0.9)
        warn = label_box("딜러는 참기!", 40, WARN).move_to([CX, 4.0, 0])
        self.play(FadeIn(warn, scale=1.2), bars[1].animate.set_color(WARN), run_time=0.5)
        self.play(bars[1].animate.stretch_to_fit_height(2.2, about_edge=DOWN).set_color(NUM), run_time=0.8)
        self.wait(1.0)


class S06Whelps(Scene):
    def construct(self):
        L = lair(); hp = hp_bar(0.65)
        b = boss([CX, CY + 1.9, 0], angle=-PI / 2)
        self.add(L, hp, b)
        self.play(Transform(hp[2], T("65%", 32, NUM).move_to(hp[2])), hp[1].animate.set_color(NUM), run_time=0.3)
        shadow = Ellipse(width=0.9, height=0.35, fill_color=BLACK, fill_opacity=0.5, stroke_width=0).move_to(b)
        self.add_foreground_mobject(b)
        self.play(FadeIn(shadow), b.animate.scale(1.5).shift(UP * 0.3), run_time=0.8)
        up = T("날아오름!", 36, NUM).next_to(b, RIGHT, buff=0.3)
        self.play(FadeIn(up), run_time=0.3)
        whelps = VGroup()
        for s in (-1, 1):
            for k in range(7):
                d = Dot([CX + s * 3.3, CY + 0.2 + (k - 3) * 0.3, 0], radius=0.14, color="#FF9A6A"); whelps.add(d)
        self.play(LaggedStart(*[FadeIn(w, scale=2) for w in whelps], lag_ratio=0.05), run_time=0.8)
        tgt = [[CX + s * 1.3 + np.random.uniform(-0.3, 0.3), CY - 0.6 + np.random.uniform(-0.4, 0.4), 0] for s in (-1, 1) for _ in range(7)]
        self.play(*[w.animate.move_to(p) for w, p in zip(whelps, tgt)], run_time=1.0)
        aoe = VGroup(*[Circle(radius=0.75, stroke_color=ACC, stroke_width=5, fill_color=ACC, fill_opacity=0.25).move_to([CX + s * 1.3, CY - 0.6, 0]) for s in (-1, 1)])
        self.play(GrowFromCenter(aoe), run_time=0.4)
        self.play(FadeOut(whelps, scale=0.2), FadeOut(aoe), run_time=0.6)
        self.wait(0.8)


class S07Breath(Scene):
    def construct(self):
        L = lair(); b = boss([CX - 2.0, CY + 2.0, 0], angle=-PI / 4, scale=1.5)
        raid = VGroup(*[Dot(p, radius=0.15, color=GREEN) for p in
                        [[CX - 0.6, CY + 0.6, 0], [CX, CY + 0.1, 0], [CX + 0.6, CY - 0.4, 0], [CX - 1.6, CY - 0.6, 0], [CX + 1.6, CY + 1.0, 0], [CX - 0.2, CY - 1.6, 0], [CX + 1.0, CY + 1.9, 0]]])
        self.add(L, raid, b)
        msg = label_box("“깊게 숨을 들이쉽니다…”", 34, NUM).move_to([CX, 6.0, 0])
        self.play(FadeIn(msg, shift=DOWN * 0.2), b.animate.scale(1.15), run_time=0.6)
        end = np.array([CX + 2.0, CY - 2.1, 0])
        lane = Line(b.get_center(), end, stroke_width=70, color=FIRE, stroke_opacity=0.35)
        self.play(Create(lane), run_time=0.6)
        # 경로 안의 사람들 옆으로 피함
        perp = np.array([0.7, 0.7, 0]) / 1.0
        moves = []
        for d in raid:
            p = d.get_center(); a = b.get_center(); v = (end - a) / np.linalg.norm(end - a)
            off = (p - a) - np.dot(p - a, v) * v
            if np.linalg.norm(off) < 0.6:
                s = 1 if np.cross(v, p - a)[2] >= 0 else -1
                n = np.array([-v[1], v[0], 0]) * s
                moves.append(d.animate.move_to(p + n * (1.0 - np.linalg.norm(off))))
        self.play(*moves, run_time=0.6)
        self.play(b.animate.move_to(end), lane.animate.set_stroke(opacity=0.85), run_time=1.0)
        safe = label_box("직선에서 벗어나기!", 40, GREEN).move_to([CX, -0.6, 0])
        self.play(FadeIn(safe, scale=1.2), run_time=0.4)
        self.wait(1.2)


class S08Death(Scene):
    def construct(self):
        L = lair(); lane = Line([CX - 2.0, CY + 2.0, 0], [CX + 2.0, CY - 2.1, 0], stroke_width=70, color=FIRE, stroke_opacity=0.85)
        vic = Dot([CX, CY - 0.05, 0], radius=0.14, color=GREEN)
        self.add(L, lane, vic)
        self.play(vic.animate.set_color(WARN).scale(1.6), run_time=0.4)
        self.play(Flash(vic, color=FIRE, line_length=0.6, num_lines=16), FadeOut(vic, scale=2.5), run_time=0.6)
        big = label_box("거의 즉사", 96, WARN).move_to([CX, CY - 0.2, 0])
        self.play(FadeIn(big, scale=1.6), run_time=0.35)
        self.play(big.animate.scale(1.08), rate_func=there_and_back, run_time=0.5)
        self.wait(1.0)


class S09Phase3(Scene):
    def construct(self):
        L = lair(); hp = hp_bar(0.65)
        b = boss([CX, CY + 1.9, 0], angle=-PI / 2); tk = Dot([CX, CY + 0.95, 0], radius=0.2, color=TANK)
        self.add(L, hp, b, tk)
        self.play(hp[1].animate.stretch_to_fit_width(6.3 * 0.4).align_to(hp[0], LEFT).shift(RIGHT * 0.05), Transform(hp[2], T("40%", 32, WHITE).move_to(hp[2])), run_time=0.7)
        cracks = VGroup()
        for i, x in enumerate((-1.8, -0.6, 0.6, 1.8)):
            pts = [[CX + x + 0.25 * np.sin(k * 1.7 + i), CY - 2.6 + k * 0.65, 0] for k in range(8)]
            cracks.add(VMobject(stroke_color=FIRE, stroke_width=7).set_points_smoothly(pts))
        self.play(Create(cracks), run_time=0.7)
        roar = Circle(radius=0.3, stroke_color=WHITE, stroke_width=6).move_to(b)
        self.play(roar.animate.scale(14).set_stroke(opacity=0), run_time=0.7)
        fear = label_box("포효 → 공포", 34, WHITE).move_to([CX + 1.6, CY + 2.6, 0])
        self.play(FadeIn(fear), cracks.animate.set_stroke(width=16, color=WARN), run_time=0.4)
        self.play(cracks.animate.set_stroke(width=7, color=FIRE), run_time=0.3)
        safe = VGroup(*[Rectangle(width=0.7, height=4.0, stroke_width=0, fill_color=GREEN, fill_opacity=0.28).move_to([CX + x, CY - 0.4, 0]) for x in (-1.2, 0.0, 1.2)])
        lab = label_box("균열 사이에 서기", 38, GREEN).move_to([CX, -0.6, 0])
        self.play(FadeIn(safe), FadeIn(lab, shift=UP * 0.2), run_time=0.6)
        self.wait(1.2)


class S10Check(Scene):
    def construct(self):
        head = T("3단계 필수", 48, WHITE).move_to([CX, 5.6, 0])
        rows = VGroup(
            VGroup(Square(0.55, stroke_color=WHITE), T("주술사: 진동 토템", 36, WHITE)).arrange(RIGHT, buff=0.35),
            VGroup(Square(0.55, stroke_color=WHITE), T("사제: 탱커에게 공포 보호", 36, WHITE)).arrange(RIGHT, buff=0.35),
        ).arrange(DOWN, buff=0.7, aligned_edge=LEFT).move_to([CX, 3.3, 0])
        self.play(FadeIn(head), FadeIn(rows), run_time=0.6)
        for r in rows:
            chk = VMobject(stroke_color=GREEN, stroke_width=10).set_points_as_corners([r[0].get_left() + [0.1, 0, 0], r[0].get_bottom() + [0, 0.12, 0], r[0].get_corner(UR) + [0.15, 0.15, 0]])
            self.play(Create(chk), r[1].animate.set_color(GREEN), run_time=0.5)
        win = label_box("오닉시아 처치!", 56, NUM).move_to([CX, 0.4, 0])
        self.play(GrowFromCenter(win), Flash(win, color=NUM, line_length=0.5, num_lines=16), run_time=0.7)
        self.wait(1.4)


class S11End(Scene):
    def construct(self):
        t = T("팔로우하고", 56, WHITE).move_to([CX, 3.6, 0]); t2 = T("더 다양한 게임 소식", 52, ACC).move_to([CX, 2.5, 0])
        heart = label_box("FOLLOW", 48, NUM).move_to([CX, 0.9, 0])
        self.play(FadeIn(t, shift=UP * 0.3), FadeIn(t2, shift=UP * 0.3), run_time=0.6)
        self.play(GrowFromCenter(heart), run_time=0.5)
        self.play(heart.animate.scale(1.1), rate_func=there_and_back, run_time=0.6)
        self.wait(1.5)
