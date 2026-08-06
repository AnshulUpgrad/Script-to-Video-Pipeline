"""
scene-034 | manim | 457.31s -> 470.96s (13.65s)

"Run that through the chain rule and the sigmoid derivative cancels
against the denominators coming from the log terms. Nearly everything
disappears, and what survives is the gradient equals y hat minus y,
times x."

The full chain-rule expression assembles, the matching numerator and
denominator terms fade together to mark the cancellation, and what
remains resolves to (y_hat - y) x. Live equation manipulation: always
Manim. Beats pinned with self.until() to sync_frames.py: 'chain rule'
0.74s, 'cancels against the denominators' 2.57s, 'nearly everything
disappears' 6.58s, 'y hat minus y' 10.55s.
"""

from manim import FadeIn, FadeOut, ReplacementTransform, Write, DOWN, UP

from manim_lib import ExplainerScene, theme


class Scene034(ExplainerScene):
    def construct(self):
        kicker = theme.label("THE CHAIN RULE", theme.SIZE_LABEL, theme.ACCENT)
        kicker.to_edge(UP, buff=0.9)
        self.play(Write(kicker), run_time=self.until(0.74))

        # The full derivative before cancellation: the sigmoid derivative
        # sitting over the log terms' own denominators.
        expr = theme.math_parts(
            r"\frac{\partial \mathcal{L}}{\partial w}",
            r"=",
            r"-\left(\frac{y}{\hat{y}} - \frac{1-y}{1-\hat{y}}\right)",
            r"\cdot \hat{y}(1-\hat{y})",
            r"\cdot x",
            size=theme.SIZE_MATH_SMALL,
        )
        expr.move_to([0, 0.3, 0])
        expr[0].set_color(theme.TEXT)
        expr[1].set_color(theme.TEXT_DIM)
        expr[2].set_color(theme.WARNING)
        expr[3].set_color(theme.WARNING)
        expr[4].set_color(theme.TEXT)

        self.play(Write(expr), run_time=self.until(2.57))

        # Matching numerator/denominator terms fade to mark the cancellation.
        self.play(
            expr[2].animate.set_opacity(0.2),
            expr[3].animate.set_opacity(0.2),
            run_time=self.until(4.6),
        )

        note = theme.label("nearly everything disappears",
                            theme.SIZE_LABEL, theme.TEXT_DIM)
        note.next_to(expr, DOWN, buff=0.7)
        self.play(FadeOut(expr[2]), FadeOut(expr[3]),
                   FadeIn(note, shift=UP * 0.1), run_time=self.until(6.58))

        final = theme.math_parts(
            r"\nabla", r"=", r"(\hat{y} - y)\,x", size=theme.SIZE_MATH,
        )
        final.move_to(expr.get_center())
        final[0].set_color(theme.TEXT)
        final[1].set_color(theme.TEXT_DIM)
        final[2].set_color(theme.ACCENT_2)

        self.play(
            ReplacementTransform(expr[0], final[0]),
            ReplacementTransform(expr[1], final[1]),
            ReplacementTransform(expr[4], final[2]),
            FadeOut(note),
            run_time=self.until(10.55),
        )

        self.hold()
