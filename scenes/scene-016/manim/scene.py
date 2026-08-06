"""
scene-016 | manim | 206.03s -> 215.61s (9.58s)

"Now the ranges finally match, and we can write the model honestly.
Log of p over one minus p, equals beta transpose x."

The finished equation assembles centred in frame, term by term, closing
on the definition of logistic regression.

Sync:
  "write the model honestly"  2.63s -> left side (log-odds) writes in
  "beta transpose x"          7.33s -> right side completes the equation
"""

from manim import FadeIn, RIGHT, Write

from manim_lib import ExplainerScene, theme


class Scene016(ExplainerScene):
    def construct(self):
        eq = theme.math_parts(
            r"\log\left(\frac{p}{1-p}\right)", "=", r"\boldsymbol{\beta}^{T}\mathbf{x}",
            size=theme.SIZE_MATH,
        )
        eq.move_to(0)
        left, equals, right = eq

        self.play(Write(left), run_time=self.until(2.63))
        self.play(FadeIn(equals, shift=RIGHT * 0.1), run_time=self.until(4.6))
        self.play(Write(right), run_time=self.until(7.33))

        self.hold()
