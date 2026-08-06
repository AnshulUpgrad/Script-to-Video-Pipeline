"""
scene-014 | manim | 173.18s -> 186.85s (13.68s)

"Four to one on. Now watch the range. As probability climbs toward one,
the odds run off to infinity. The ceiling is gone. But odds still cannot
go below zero."

An odds axis starting at 0. A marker slides right as the paired
probability climbs toward 1, running off the visible edge -- the ceiling
scene-011 named is gone -- while a fixed floor mark at 0 stays put.
"""

from manim import Arrow, Create, Dot, FadeIn, MoveAlongPath, VGroup, rate_functions, DOWN, UP

from manim_lib import ExplainerScene, theme

AXIS_MAX = 11.0


def odds(p: float) -> float:
    return p / (1.0 - p)


class Scene014(ExplainerScene):
    def construct(self):
        axis_y = 0.0
        left_x = -self.fw * 0.36
        right_x = self.fw * 0.36

        axis = Arrow(
            [left_x, axis_y, 0], [right_x, axis_y, 0],
            color=theme.BORDER, stroke_width=theme.STROKE_THIN, buff=0,
            tip_length=0.22,
        )
        floor_dot = Dot([left_x + 0.4, axis_y, 0], radius=0.09, color=theme.TEXT_DIM)
        floor_label = theme.label("odds = 0", theme.SIZE_AXIS, theme.TEXT_DIM)
        floor_label.next_to(floor_dot, DOWN, buff=0.3)

        start_caption = theme.label("odds = 4", theme.SIZE_LABEL, theme.ACCENT_2)

        def x_of(o: float) -> float:
            # Compress the unbounded odds value into the visible axis with a
            # saturating map, so "running to infinity" reads as running off
            # the drawn edge rather than as a number literally computed.
            frac = o / (o + 6.0)
            return left_x + 0.4 + frac * (right_x - left_x - 0.8)

        marker = Dot([x_of(4.0), axis_y, 0], radius=0.11, color=theme.ACCENT_2)
        start_caption.next_to(marker, UP, buff=0.3)

        self.play(Create(axis), run_time=self.until(0.9))
        self.play(FadeIn(floor_dot), FadeIn(floor_label), run_time=self.until(1.6))
        self.play(FadeIn(marker, scale=0.4), FadeIn(start_caption), run_time=self.until(2.11))

        range_label = theme.label("watch the range", theme.SIZE_LABEL, theme.TEXT_DIM)
        range_label.to_edge(UP, buff=1.1)
        self.play(FadeIn(range_label), run_time=self.until(3.0))

        # 'run off to infinity' -- the marker slides toward the right edge as
        # probability climbs toward 1.
        p_values = [0.90, 0.97, 0.993, 0.999]
        path = VGroup(*[
            Dot([x_of(odds(p)), axis_y, 0]) for p in p_values
        ])
        trail = Arrow([x_of(4.0), axis_y, 0], [x_of(odds(p_values[-1])), axis_y, 0],
                     color=theme.ACCENT_2, stroke_width=theme.STROKE, buff=0,
                     tip_length=0.16)

        self.play(
            MoveAlongPath(marker, trail, rate_func=rate_functions.ease_in_out_sine),
            FadeIn(trail),
            run_time=self.until(6.64),
        )

        infinity_label = theme.label("odds -> infinity", theme.SIZE_LABEL, theme.ACCENT_2)
        infinity_label.next_to(marker, UP, buff=0.3)
        ceiling_label = theme.label("the ceiling is gone", theme.SIZE_LABEL, theme.TEXT_DIM)
        ceiling_label.next_to(range_label, DOWN, buff=0.35)

        # 'the ceiling is gone'
        self.play(FadeIn(infinity_label), FadeIn(ceiling_label), run_time=self.until(8.81))

        # 'still cannot go below zero' -- the floor mark is called back out.
        floor_caption = theme.label("but never below zero", theme.SIZE_LABEL, theme.DANGER)
        floor_caption.next_to(floor_dot, UP, buff=0.3)
        self.play(FadeIn(floor_caption), run_time=self.until(11.46))

        self.hold()
