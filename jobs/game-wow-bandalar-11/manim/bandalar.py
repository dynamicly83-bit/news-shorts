# RES: 1080,1920
import sys; sys.path.insert(0, "pipeline")
from manim_theme import *

# 세로 쇼츠. 배경색(BG)은 렌더 때 투명 처리되어 뒤에 실제 전투 영상이 깔린다.
config.pixel_width, config.pixel_height = 1080, 1920
config.frame_height, config.frame_width = 18, 10.125
CX = -0.9
GREEN = "#5BD16A"; BOSS = "#B5452F"


def src(text, y=0.2):
    return T(text, 24, DIM, weight=NORMAL).move_to([CX, y, 0])


def boss_icon(p, r=0.55):
    c = Circle(radius=r, fill_color=BOSS, fill_opacity=1, stroke_color=WHITE, stroke_width=5).move_to(p)
    t = T("보스", 26, WHITE).move_to(p)
    return VGroup(c, t)


def dot(p, col=ACC, r=0.17):
    return Dot(p, radius=r, color=col)


class S03Thorns(Scene):
    def construct(self):
        head = T("가시 오라", 60, GREEN).move_to([CX, 5.9, 0])
        sub = T("보스를 칠 때마다 자연 피해", 32, WHITE, weight=NORMAL).move_to([CX, 5.1, 0])
        c0 = np.array([CX, 2.5, 0])
        bg_ring = Circle(radius=1.8, stroke_color="#33405C", stroke_width=40).move_to(c0)
        arc = Arc(radius=1.8, start_angle=PI / 2, angle=-0.44 * TAU, color=WARN, stroke_width=40, arc_center=c0)
        pct = T("44%", 88, NUM).move_to(c0)
        cap = T("공대 전체 피해 중", 30, WHITE, weight=NORMAL).move_to(c0 + DOWN * 2.55)
        self.play(FadeIn(head, shift=DOWN * 0.2), FadeIn(sub), run_time=0.5)
        self.play(Create(bg_ring), run_time=0.3)
        self.play(Create(arc), FadeIn(pct, scale=1.3), run_time=1.0)
        self.play(FadeIn(cap), FadeIn(src("자료: 공략 사이트 초기 킬 기록", 0.0)), run_time=0.4)
        self.wait(1.5)


class S04Slash(Scene):
    def construct(self):
        head = T("거친 베기", 60, WARN).move_to([CX, 6.0, 0])
        sub = T("약 20초마다 · 앞쪽 15야드 부채꼴", 32, WHITE, weight=NORMAL).move_to([CX, 5.2, 0])
        b = np.array([CX, 2.6, 0])
        boss = boss_icon(b)
        cone = AnnularSector(inner_radius=0.6, outer_radius=2.6, angle=PI / 2.2, start_angle=PI / 2 - PI / 4.4,
                             fill_color=WARN, fill_opacity=0.55, stroke_width=0).move_arc_center_to(b)
        tank = dot(b + UP * 0.95, NUM, 0.22)
        tl = T("탱커", 26, NUM).next_to(tank, RIGHT, buff=0.15)
        raid = VGroup(*[dot(b + DOWN * 1.9 + RIGHT * (k - 2) * 0.55 + DOWN * (k % 2) * 0.4) for k in range(5)])
        rl = T("공대", 26, ACC).next_to(raid, DOWN, buff=0.15)
        self.play(FadeIn(head), FadeIn(sub), FadeIn(boss), FadeIn(tank), FadeIn(tl), FadeIn(raid), FadeIn(rl), run_time=0.5)
        self.play(FadeIn(cone, scale=0.6), run_time=0.5)
        self.play(cone.animate.set_fill(opacity=0.85), rate_func=there_and_back, run_time=0.5)
        ok = label_box("보스 등은 공대 쪽으로", 36, GREEN).move_to([CX, 0.3, 0])
        self.play(GrowFromCenter(ok), run_time=0.4)
        self.wait(1.5)


class S05Wrath(Scene):
    def construct(self):
        head = T("천상의 분노", 60, NUM).move_to([CX, 6.0, 0])
        sub = T("5초 뒤 폭발 · 반경 10야드", 32, WHITE, weight=NORMAL).move_to([CX, 5.2, 0])
        p = np.array([CX - 0.4, 2.6, 0])
        me = dot(p, NUM, 0.24)
        ring = Circle(radius=1.7, stroke_color=NUM, stroke_width=8, fill_color=NUM, fill_opacity=0.18).move_to(p)
        others = VGroup(*[dot(p + v) for v in [RIGHT * 0.8 + UP * 0.5, LEFT * 0.9 + DOWN * 0.4, RIGHT * 0.4 + DOWN * 0.9]])
        self.play(FadeIn(head), FadeIn(sub), FadeIn(me), FadeIn(others), FadeIn(ring), run_time=0.4)
        cnt = T("5", 90, WARN).move_to(p + UP * 2.2)
        self.add(cnt)
        for k in [4, 3, 2]:
            self.wait(0.22)
            self.remove(cnt); cnt = T(str(k), 90, WARN).move_to(p + UP * 2.2); self.add(cnt)
        target = p + RIGHT * 2.6 + DOWN * 0.6
        self.play(me.animate.move_to(target), ring.animate.move_to(target), run_time=0.6)
        boom = Circle(radius=1.7, fill_color=WARN, fill_opacity=0.6, stroke_width=0).move_to(target)
        self.remove(cnt)
        self.play(FadeIn(boom, scale=0.5), run_time=0.25)
        self.play(FadeOut(boom), run_time=0.3)
        ok = label_box("걸리면 바로 밖으로!", 38, GREEN).move_to([CX, 0.3, 0])
        self.play(GrowFromCenter(ok), run_time=0.4)
        self.wait(1.4)


class S08Roles(Scene):
    def construct(self):
        rows = [("탱커", "보스 돌리기 · 정령 모으기", ACC), ("힐러", "근접 딜러 피해 관리", GREEN), ("딜러", "분노 걸리면 10야드 밖", NUM)]
        y = 5.4
        for name, txt, col in rows:
            box = RoundedRectangle(corner_radius=0.25, width=7.4, height=1.35, fill_color="#121A33", fill_opacity=0.92,
                                   stroke_color=col, stroke_width=5).move_to([CX, y, 0])
            n = T(name, 42, col).move_to([CX - 2.75, y, 0])
            t = T(txt, 32, WHITE).move_to([CX + 0.75, y, 0])
            self.play(FadeIn(box, shift=LEFT * 0.4), FadeIn(n), FadeIn(t), run_time=0.45)
            y -= 1.65
        self.wait(1.5)


class S10End(Scene):
    def construct(self):
        t = T("팔로우하고", 56, WHITE).move_to([CX, 3.6, 0]); t2 = T("더 다양한 게임 소식", 52, ACC).move_to([CX, 2.5, 0])
        heart = label_box("FOLLOW", 48, NUM).move_to([CX, 0.9, 0])
        self.play(FadeIn(t, shift=UP * 0.3), FadeIn(t2, shift=UP * 0.3), run_time=0.6)
        self.play(GrowFromCenter(heart), run_time=0.5)
        self.play(heart.animate.scale(1.1), rate_func=there_and_back, run_time=0.6)
        self.wait(1.5)
