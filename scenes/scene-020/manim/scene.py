"""
scene-020 | manim | 244.72s -> 252.08s (7.36s)

"Log of p over one minus p equals z. Exponentiate both sides.
P over one minus p equals e to the z."

The equation from scene-019 (log(p/(1-p)) = z) is already standing, then
transforms step by step into p/(1-p) = e^z.

Sync:
  "exponentiate both sides" 2.41s -> caption names the move
  "e to the z"               6.76s -> equation completes as ratio form
"""

from manim import DOWN, FadeIn, TransformMatchingTex

from manim_lib import ExplainerScene, theme


class Scene020(ExplainerScene):
    def construct(self):
        eq_log = theme.math(r"\log\left(\frac{p}{1-p}\right)=z", theme.SIZE_MATH)
        eq_log.move_to(0)

        self.play(FadeIn(eq_log), run_time=self.until(0.6))

        caption = theme.label("exponentiate both sides", theme.SIZE_LABEL, theme.TEXT_DIM)
        caption.next_to(eq_log, DOWN, buff=0.9)
        self.play(FadeIn(caption, shift=DOWN * 0.15), run_time=self.until(2.41))

        eq_ratio = theme.math(r"\frac{p}{1-p}=e^{z}", theme.SIZE_MATH)
        eq_ratio.move_to(0)

        self.play(TransformMatchingTex(eq_log, eq_ratio), run_time=self.until(6.76))

        self.hold()
