"""
scene-015 | manim | 186.86s -> 206.03s (19.18s)

"Step two, take the logarithm. Log of a number just above zero is a large
negative number. Log of one is zero. Log of something huge is a large
positive number. So log odds runs from minus infinity all the way to plus
infinity. The floor is gone too."

Continues the odds axis from scene-014 (floored at zero, open to the
right) and stretches it into a log-odds axis open at both ends. Built
fresh rather than shared, since scene-014 has no code yet to import from,
but kept to the same plain-number-line visual language: a line, a zero
tick, an arrow at the open end(s).

Sync:
  "large negative number"  4.85s -> axis re-centres, left side opens up
  "floor is gone too"     17.29s -> both ends reach infinity, holds
"""

from manim import Arrow, FadeIn, ReplacementTransform, VGroup, DOWN, LEFT, RIGHT, UP

from manim_lib import ExplainerScene, theme


class Scene015(ExplainerScene):
    def construct(self):
        w, _ = self.safe()
        half = w * 0.36

        # --- odds axis: floored at zero, open to the right only -----------
        odds_line = Arrow(
            LEFT * half * 0.55, RIGHT * half, color=theme.BORDER,
            stroke_width=theme.STROKE, buff=0, tip_length=0.22,
        )
        odds_line.move_to(UP * 0.25)
        zero_tick = theme.label("0", theme.SIZE_LABEL, theme.TEXT_DIM)
        zero_tick.next_to(odds_line.get_start(), DOWN, buff=0.22)
        odds_cap = theme.heading("odds", theme.SIZE_HEADING, theme.TEXT_DIM)
        odds_cap.next_to(odds_line, UP, buff=0.45)

        odds_group = VGroup(odds_line, zero_tick, odds_cap)

        self.play(FadeIn(odds_group, shift=UP * 0.15), run_time=self.until(1.1))

        # --- log-odds axis: recentred, open at both ends ------------------
        log_line = Arrow(LEFT * half, RIGHT * half, color=theme.ACCENT,
                          stroke_width=theme.STROKE, buff=0, tip_length=0.22)
        log_line.add(Arrow(RIGHT * half, LEFT * half, color=theme.ACCENT,
                            stroke_width=theme.STROKE, buff=0, tip_length=0.22))
        log_line.move_to(UP * 0.25)

        zero_tick_2 = theme.label("0", theme.SIZE_LABEL, theme.TEXT_DIM)
        zero_tick_2.next_to(log_line.get_center(), DOWN, buff=0.22)
        log_cap = theme.heading("log(odds)", theme.SIZE_HEADING, theme.TEXT)
        log_cap.next_to(log_line, UP, buff=0.45)

        neg_inf = theme.math(r"-\infty", theme.SIZE_MATH_SMALL, theme.DANGER)
        neg_inf.next_to(log_line.get_left(), LEFT, buff=0.35)

        self.play(
            ReplacementTransform(odds_line, log_line),
            ReplacementTransform(zero_tick, zero_tick_2),
            ReplacementTransform(odds_cap, log_cap),
            FadeIn(neg_inf, shift=LEFT * 0.2),
            run_time=self.until(4.85),
        )

        # --- both ends now reach infinity -----------------------------------
        pos_inf = theme.math(r"+\infty", theme.SIZE_MATH_SMALL, theme.ACCENT_2)
        pos_inf.next_to(log_line.get_right(), RIGHT, buff=0.35)

        floor_gone = theme.label("the floor is gone too", theme.SIZE_LABEL, theme.TEXT_DIM)
        floor_gone.next_to(VGroup(log_line, neg_inf, pos_inf), DOWN, buff=1.0)

        self.play(FadeIn(pos_inf, shift=RIGHT * 0.2), FadeIn(floor_gone),
                  run_time=self.until(17.29))

        self.hold()
