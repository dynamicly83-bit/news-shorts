import sys; sys.path.insert(0, "pipeline")
from manim_theme import *


class EarthSpeed(Scene):
    """시험 장면: 위도별 자전 속도 (적도 1,670 / 서울 1,320 / 극점 0 km/h)."""
    def construct(self):
        R = 2.1
        head = title_card("위도에 따라 다른 자전 속도", "지구는 하루에 한 바퀴")
        e = earth(R).shift(LEFT * 3.0 + DOWN * 0.45)
        self.play(FadeIn(head, shift=DOWN * 0.2), DrawBorderThenFill(e[0]), run_time=1.2)
        self.play(Create(e[1]), Create(e[2]), run_time=0.8)
        # 자전 방향 화살표
        spin = CurvedArrow(e.get_center() + [-1.2, -R - 0.25, 0], e.get_center() + [1.2, -R - 0.25, 0],
                           angle=PI / 4, color=ACC)
        self.play(Create(spin), run_time=0.6)
        rows = [(0, "적도", "1,670", WARN), (37.5, "서울", "1,320", NUM), (90, "극점", "0", ACC)]
        c = e.get_center()
        prev = None
        for lat, name, v, col in rows:
            y = R * np.sin(np.radians(lat)); x = R * np.cos(np.radians(lat))
            p = c + [x, y, 0]
            dot = Dot(p, color=col, radius=0.09)
            L = 0.12 + 2.2 * (np.cos(np.radians(lat)))
            arr = Arrow(p, p + RIGHT * L, buff=0, color=col, stroke_width=8, max_tip_length_to_length_ratio=0.18) if L > 0.2 else None
            lab = VGroup(T(name, 30, WHITE), label_box(f"시속 {v}km", 34, col)).arrange(RIGHT, buff=0.3)
            lab.next_to(c + [R + 2.5, y, 0], RIGHT, buff=0.1)
            anims = [GrowFromCenter(dot), FadeIn(lab, shift=LEFT * 0.3)]
            if arr:
                anims.append(GrowArrow(arr))
            self.play(*anims, run_time=0.9)
            self.wait(0.4)
        note = T("극지방으로 갈수록 느려집니다", 30, DIM, weight=NORMAL).move_to([2.9, -1.9, 0])
        self.play(FadeIn(note), run_time=0.6)
        self.wait(1.5)
