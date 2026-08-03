"""
scene-002 | manim | 8.81s -> 11.88s (3.07s)

"The difference between them is called the loss."

Introduces notation and names the term. Equations are LaTeX, never
Remotion text (guidelines/typography.md).
"""

from manim import (
    Brace, FadeIn, FadeOut, ReplacementTransform, VGroup, Write,
    DOWN, LEFT, RIGHT, ORIGIN,
)

from manim_lib import ExplainerScene, theme


class Scene002(ExplainerScene):
    def construct(self):
        t_in, t_join, t_brace, t_label = self.budget(1.0, 1.3, 0.9, 1.0)

        pred = theme.math(r"\hat{y}", theme.SIZE_MATH, theme.SERIES[0])
        truth = theme.math(r"y", theme.SIZE_MATH, theme.SERIES[1])

        pred_cap = theme.label("prediction", theme.SIZE_LABEL, theme.SERIES[0])
        truth_cap = theme.label("correct answer", theme.SIZE_LABEL, theme.SERIES[1])

        left = VGroup(pred, pred_cap).arrange(DOWN, buff=0.35)
        right = VGroup(truth, truth_cap).arrange(DOWN, buff=0.35)

        left.move_to(LEFT * self.fw * 0.19)
        right.move_to(RIGHT * self.fw * 0.19)

        self.play(FadeIn(left, shift=RIGHT * 0.4), FadeIn(right, shift=LEFT * 0.4),
                  run_time=t_in)

        # The two symbols converge into the squared-difference expression.
        expr = theme.math(r"(\hat{y} - y)^2", theme.SIZE_MATH, theme.TEXT)
        expr[0][1:3].set_color(theme.SERIES[0])   # \hat{y}
        expr[0][4].set_color(theme.SERIES[1])     # y

        brace = Brace(expr, DOWN, color=theme.BORDER)
        name = theme.heading("loss", theme.SIZE_HEADING, theme.ACCENT)
        name.next_to(brace, DOWN, buff=0.34)

        # Centre the finished composition, not the equation on its own. The
        # brace and label hang below the expression, so centring expr alone
        # would leave the frame bottom-heavy.
        VGroup(expr, brace, name).move_to(ORIGIN)

        self.play(
            FadeOut(pred_cap, shift=DOWN * 0.2),
            FadeOut(truth_cap, shift=DOWN * 0.2),
            ReplacementTransform(VGroup(pred, truth), expr),
            run_time=t_join,
        )

        self.play(FadeIn(brace, shift=DOWN * 0.15), run_time=t_brace)
        self.play(Write(name), run_time=t_label)

        self.hold()
