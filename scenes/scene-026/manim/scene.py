"""
scene-026 | manim | 332.29s -> 345.30s (13.01s)

"...the model says the chance of selling is y hat, so the chance of not
selling is one minus y hat. We can write both cases as one expression by
using the outcome itself as an exponent."

Two small equations stack, one per outcome. Pure notation.
"""

from manim import FadeIn, Write, DOWN, UP

from manim_lib import ExplainerScene, theme


class Scene026(ExplainerScene):
    def construct(self):
        sell = theme.math_parts(
            r"P(\text{sell})", "=", r"\hat{y}",
            size=theme.SIZE_MATH_SMALL, color=theme.TEXT,
        )
        sell[2].set_color(theme.ACCENT)
        sell.move_to(UP * self.fh * 0.14)

        not_sell = theme.math_parts(
            r"P(\text{not sell})", "=", r"1-\hat{y}",
            size=theme.SIZE_MATH_SMALL, color=theme.TEXT,
        )
        not_sell[2].set_color(theme.WARNING)
        not_sell.next_to(sell, DOWN, buff=0.7)

        # "chance of selling is y hat" (1.65s) -- first equation writes in.
        self.play(Write(sell), run_time=self.until(1.65))

        # "chance of not selling" (4.04s) -- the label half of the second
        # equation arrives first, the value follows at "one minus y hat".
        self.play(FadeIn(not_sell[0], shift=UP * 0.15), FadeIn(not_sell[1]),
                  run_time=self.until(4.04))
        self.play(Write(not_sell[2]), run_time=self.until(5.31))

        # "using the outcome itself as an exponent" (11.51s) -- a quiet nod
        # toward the combined form scene 027 assembles from these two.
        hint = theme.label("one expression, using y as an exponent",
                            theme.SIZE_LABEL, theme.TEXT_MUTED)
        hint.next_to(not_sell, DOWN, buff=0.6)
        self.play(FadeIn(hint, shift=UP * 0.1), run_time=self.until(11.51))

        self.hold()
