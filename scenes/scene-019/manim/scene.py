"""
scene-019 | manim | 237.23s -> 244.72s (7.49s)

"Of course we want an actual probability back out. So invert it.
Call the linear part z."

The standing equation from scene-016 (log(p/(1-p)) = beta^T x) is already
on screen, then relabels its right side as z to set up the inversion.

Sync:
  "invert it"              3.89s -> equation highlights, ready to invert
  "call the linear part z" 5.34s -> right side relabels to z
"""

from manim import FadeIn, Indicate, ReplacementTransform

from manim_lib import ExplainerScene, theme


class Scene019(ExplainerScene):
    def construct(self):
        eq = theme.math_parts(
            r"\log\left(\frac{p}{1-p}\right)", "=", r"\boldsymbol{\beta}^{T}\mathbf{x}",
            size=theme.SIZE_MATH,
        )
        eq.move_to(0)
        left, equals, right = eq

        self.play(FadeIn(eq), run_time=self.until(0.6))
        self.play(Indicate(eq, color=theme.ACCENT, scale_factor=1.03),
                  run_time=self.until(3.89))

        z_label = theme.math("z", theme.SIZE_MATH, theme.ACCENT_2)
        z_label.move_to(right)

        self.play(ReplacementTransform(right, z_label), run_time=self.until(5.34))

        self.hold()
