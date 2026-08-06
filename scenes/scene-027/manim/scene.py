"""
scene-027 | manim | 345.30s -> 363.29s (17.99s)

"Y hat to the power y, times one minus y hat, to the power one minus y.
If y is one, the second factor becomes one and you are left with y hat.
If y is zero, the first factor becomes one. Two cases, one formula."

The combined likelihood expression assembles, then each substitution
(y=1, y=0) is checked in turn against the two equations from scene 026.
"""

from manim import FadeOut, Indicate, Write, DOWN, UP

from manim_lib import ExplainerScene, theme


class Scene027(ExplainerScene):
    def construct(self):
        formula = theme.math_parts(
            r"\hat{y}^{\,y}", r"\left(1-\hat{y}\right)^{1-y}",
            size=theme.SIZE_MATH, color=theme.TEXT,
        )
        formula[0].set_color(theme.ACCENT)
        formula[1].set_color(theme.WARNING)
        formula.move_to(UP * self.fh * 0.16)

        # "power y" (0.69s) then "power one minus y" (3.93s) -- the two
        # factors assemble in the order the narration names them.
        self.play(Write(formula[0]), run_time=self.until(0.69))
        self.play(Write(formula[1]), run_time=self.until(3.93))

        # y = 1 case: the second factor collapses to one, leaving y hat.
        case_one = theme.math_parts(
            "y=1", ":", r"\hat{y}^{1}(1-\hat{y})^{0}", "=", r"\hat{y}",
            size=theme.SIZE_MATH_SMALL, color=theme.TEXT_DIM,
        )
        case_one[4].set_color(theme.ACCENT)
        case_one.next_to(formula, DOWN, buff=0.75)

        # "second factor becomes one" (7.42s).
        self.play(Write(case_one[:3]), Indicate(formula[1], color=theme.ACCENT),
                  run_time=self.until(7.42))
        # "left with y hat" (9.37s).
        self.play(Write(case_one[3:]), run_time=self.until(9.37))
        self.play(FadeOut(case_one), run_time=self.until(9.9))

        # y = 0 case: the first factor collapses to one, leaving 1 - y hat.
        case_zero = theme.math_parts(
            "y=0", ":", r"\hat{y}^{0}(1-\hat{y})^{1}", "=", r"1-\hat{y}",
            size=theme.SIZE_MATH_SMALL, color=theme.TEXT_DIM,
        )
        case_zero[4].set_color(theme.WARNING)
        case_zero.next_to(formula, DOWN, buff=0.75)

        # "first factor becomes one" (12.78s).
        self.play(Write(case_zero[:3]), Indicate(formula[0], color=theme.WARNING),
                  run_time=self.until(12.78))
        self.play(Write(case_zero[3:]), run_time=self.until(14.0))

        # "two cases, one formula" (15.23s) -- the closing caption.
        caption = theme.label("two cases, one formula", theme.SIZE_BODY, theme.TEXT_DIM)
        caption.next_to(case_zero, DOWN, buff=0.55)
        self.play(Write(caption), run_time=self.until(15.23))

        self.hold()
