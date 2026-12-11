# RES: 1080,1920
import sys; sys.path.insert(0, "pipeline")
from manim_theme import *

# 세로 쇼츠 (1080x1920). 안전 영역: x -4.6~2.6, y -2.5~6.5 (아래 자막, 오른쪽 버튼)
# 배경색(BG)은 렌더 때 투명 처리되어 뒤에 실제 플레이 영상이 깔린다.
config.pixel_width, config.pixel_height = 1080, 1920
config.frame_height, config.frame_width = 18, 10.125
CX = -0.9
KR = "#FF5A4E"; US = "#5AA0FF"; EU = "#9FB4D8"


def src(text):
    return T(text, 24, DIM, weight=NORMAL).move_to([CX, 0.3, 0])


def hbars(title, rows, unit, vmax, sub=None):
    """rows: [(이름, 값, 색, 강조)] → 가로 막대 그룹과 애니메이션 목록"""
    head = T(title, 52, WHITE).move_to([CX, 5.7, 0])
    items, anims = [], []
    y = 4.2
    for name, v, col, hi in rows:
        lab = T(name, 44 if hi else 38, col if hi else WHITE).move_to([-3.9, y, 0])
        w = 4.6 * v / vmax
        bar = Rectangle(width=w, height=0.75, fill_color=col, fill_opacity=1, stroke_width=0)
        bar.move_to([-3.0 + w / 2, y, 0])
        val = T(f"{v}{unit}", 46 if hi else 38, NUM if hi else WHITE).next_to(bar, RIGHT, buff=0.2)
        items.append(VGroup(lab, bar, val))
        anims.append((lab, bar, val))
        y -= 1.25
    return head, items, anims


def play_bars(scene, head, anims):
    scene.play(FadeIn(head, shift=DOWN * 0.2), run_time=0.4)
    for lab, bar, val in anims:
        scene.play(FadeIn(lab), GrowFromEdge(bar, LEFT), run_time=0.45)
        scene.play(FadeIn(val, shift=LEFT * 0.2), run_time=0.2)


class S02Age(Scene):
    def construct(self):
        y1 = T("2005년 와우 유저", 42, WHITE).move_to([CX, 5.9, 0])
        a1 = T("평균 28세", 84, ACC).move_to([CX, 4.8, 0])
        arr = Arrow([CX, 4.0, 0], [CX, 2.9, 0], color=NUM, stroke_width=10, buff=0)
        plus = label_box("+21년", 44, NUM).next_to(arr, RIGHT, buff=0.3)
        y2 = T("2026년 지금", 42, WHITE).move_to([CX, 2.4, 0])
        a2 = T("49세", 110, KR).move_to([CX, 1.25, 0])
        s = src("자료: Nick Yee 2005 와우 유저 조사").move_to([CX, 0.1, 0])
        self.play(FadeIn(y1), FadeIn(a1, shift=UP * 0.3), run_time=0.6)
        self.wait(0.8)
        self.play(GrowArrow(arr), FadeIn(plus, scale=1.3), run_time=0.6)
        self.play(FadeIn(y2), GrowFromCenter(a2), FadeIn(s), run_time=0.6)
        self.play(a2.animate.scale(1.12), rate_func=there_and_back, run_time=0.5)
        self.wait(1.5)


class S03Grow(Scene):
    def construct(self):
        head = T("한국 캐릭터 수", 52, WHITE).move_to([CX, 6.0, 0])
        sub = T("10레벨 이상", 30, DIM, weight=NORMAL).move_to([CX, 5.35, 0])
        base = 0.9
        b1 = Rectangle(width=1.6, height=1.6, fill_color=EU, fill_opacity=1, stroke_width=0).move_to([CX - 1.4, base + 0.8, 0])
        b2 = Rectangle(width=1.6, height=3.4, fill_color=KR, fill_opacity=1, stroke_width=0).move_to([CX + 1.4, base + 1.7, 0])
        v1 = T("15만", 46, WHITE).next_to(b1, UP, buff=0.15); v2 = T("32만", 56, NUM).next_to(b2, UP, buff=0.15)
        d1 = T("11월 11일", 32, WHITE, weight=NORMAL).next_to(b1, DOWN, buff=0.15)
        d2 = T("12월 11일", 32, WHITE, weight=NORMAL).next_to(b2, DOWN, buff=0.15)
        x2 = label_box("×2.1", 54, NUM).move_to([CX - 1.4, 4.15, 0])
        s = src("자료: Wythic 서버 집계").move_to([CX, -0.25, 0])
        self.play(FadeIn(head), FadeIn(sub), run_time=0.4)
        self.play(GrowFromEdge(b1, DOWN), FadeIn(d1), run_time=0.5)
        self.play(FadeIn(v1), run_time=0.2)
        self.wait(0.6)
        self.play(GrowFromEdge(b2, DOWN), FadeIn(d2), run_time=0.8)
        self.play(FadeIn(v2, shift=DOWN * 0.2), FadeIn(s), run_time=0.3)
        self.play(GrowFromCenter(x2), run_time=0.4)
        self.wait(1.5)


class S04Rank(Scene):
    def construct(self):
        b1 = label_box("복귀 유저 역대 최고", 50, NUM).move_to([CX, 5.6, 0])
        w1 = T("블리자드 공식 발표", 30, WHITE, weight=NORMAL).next_to(b1, DOWN, buff=0.25)
        r = T("9위", 130, KR).move_to([CX, 2.8, 0])
        w2 = T("국내 주간 게임 순위", 34, WHITE, weight=NORMAL).next_to(r, UP, buff=0.2)
        w3 = label_box("약 6년 만에 TOP 10", 42, ACC).next_to(r, DOWN, buff=0.3)
        s = src("자료: 블리자드, 게임메카 (11월)").move_to([CX, 0.1, 0])
        self.play(GrowFromCenter(b1), FadeIn(w1), run_time=0.6)
        self.wait(1.2)
        self.play(FadeIn(w2), FadeIn(r, scale=1.6), run_time=0.5)
        self.play(FadeIn(w3, shift=UP * 0.2), FadeIn(s), run_time=0.4)
        self.wait(1.5)


class S06Max(Scene):
    def construct(self):
        head, items, anims = hbars("만렙 60 캐릭터 비율",
                                   [("미국", 5.8, US, False), ("유럽", 7.9, EU, False), ("한국", 11.4, KR, True)], "%", 11.4)
        s = src("자료: Wythic 서버 집계 (12/11)")
        play_bars(self, head, anims)
        x2 = label_box("미국의 약 2배", 44, NUM).move_to([CX, 1.2, 0])
        self.play(GrowFromCenter(x2), FadeIn(s), run_time=0.4)
        self.wait(1.5)


class S07Login(Scene):
    def construct(self):
        head, items, anims = hbars("하루 접속률",
                                   [("미국", 35.3, US, False), ("유럽", 37.9, EU, False), ("한국", 45.7, KR, True)], "%", 45.7)
        sub = T("최근 24시간 안에 접속한 캐릭터", 28, DIM, weight=NORMAL).move_to([CX, 5.05, 0])
        s = src("자료: Wythic 서버 집계 (12/11)")
        self.add(sub)
        play_bars(self, head, anims)
        self.play(FadeIn(s), Indicate(items[2], color=NUM, scale_factor=1.06), run_time=0.6)
        self.wait(1.5)


class S08PvP(Scene):
    def construct(self):
        head = T("PvP 서버 비율", 52, WHITE).move_to([CX, 6.0, 0])
        self.play(FadeIn(head), run_time=0.4)

        def row(name, n, y, col):
            lab = T(name, 42, col).move_to([-3.9, y, 0])
            sq = VGroup(*[RoundedRectangle(corner_radius=0.08, width=0.46, height=0.62,
                                           fill_color=KR if k < n else "#3A4458", fill_opacity=1, stroke_width=0)
                          for k in range(10)]).arrange(RIGHT, buff=0.1)
            sq.next_to(lab, RIGHT, buff=0.35)
            cnt = T(f"10개 중 {n}개", 36, NUM if n > 5 else WHITE).move_to([CX + 0.3, y - 0.75, 0])
            return lab, sq, cnt

        for name, n, y, col in [("한국", 8, 4.5, KR), ("유럽", 4, 2.2, EU)]:
            lab, sq, cnt = row(name, n, y, col)
            self.play(FadeIn(lab), LaggedStart(*[GrowFromCenter(q) for q in sq], lag_ratio=0.08), run_time=0.8)
            self.play(FadeIn(cnt, shift=UP * 0.2), run_time=0.3)
            self.wait(0.3)
        leg = VGroup(Square(0.3, fill_color=KR, fill_opacity=1, stroke_width=0), T("PvP 서버 캐릭터", 26, WHITE, weight=NORMAL)).arrange(RIGHT, buff=0.15).move_to([CX, 0.85, 0])
        s = src("자료: Wythic 서버 집계").move_to([CX, 0.25, 0])
        self.play(FadeIn(leg), FadeIn(s), run_time=0.3)
        self.wait(1.5)


class S09Clock(Scene):
    def construct(self):
        c0 = np.array([CX, 3.9, 0])
        face = Circle(radius=1.9, stroke_color=WHITE, stroke_width=8, fill_color="#1C2740", fill_opacity=1).move_to(c0)
        ticks = VGroup(*[Line(c0 + 1.65 * np.array([np.sin(a), np.cos(a), 0]), c0 + 1.85 * np.array([np.sin(a), np.cos(a), 0]),
                              stroke_width=6, color=WHITE) for a in np.linspace(0, 2 * PI, 12, endpoint=False)])
        hour = Line(c0, c0 + 1.0 * UP, stroke_width=14, color=NUM)
        minute = Line(c0, c0 + 1.45 * UP, stroke_width=8, color=WHITE)
        self.play(FadeIn(face), FadeIn(ticks), FadeIn(hour), FadeIn(minute), run_time=0.4)
        # 10시로 돌리기
        self.play(Rotate(hour, angle=2 * PI / 12 * 2, about_point=c0), Rotate(minute, angle=-2 * PI * 2, about_point=c0),
                  run_time=1.0)
        big = T("밤 10시", 90, NUM).move_to([CX, 1.2, 0])
        lab = label_box("한국 접속 피크", 40, KR).move_to([CX, 6.4, 0])
        s = src("자료: Wythic 동시 접속 추정 (11월)").move_to([CX, 0.15, 0])
        self.play(FadeIn(big, scale=1.4), run_time=0.5)
        self.play(GrowFromCenter(lab), FadeIn(s), run_time=0.4)
        self.wait(1.5)


class S11End(Scene):
    def construct(self):
        t = T("팔로우하고", 56, WHITE).move_to([CX, 3.6, 0]); t2 = T("더 다양한 게임 소식", 52, ACC).move_to([CX, 2.5, 0])
        heart = label_box("FOLLOW", 48, NUM).move_to([CX, 0.9, 0])
        self.play(FadeIn(t, shift=UP * 0.3), FadeIn(t2, shift=UP * 0.3), run_time=0.6)
        self.play(GrowFromCenter(heart), run_time=0.5)
        self.play(heart.animate.scale(1.1), rate_func=there_and_back, run_time=0.6)
        self.wait(1.5)
