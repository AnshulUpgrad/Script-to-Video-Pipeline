"""
scene-021 | manim | 252.08s -> 267.53s (15.45s)

"Multiply across. P equals e to the z, minus p times e to the z.
Gather the p terms. P times the quantity one plus e to the z,
equals e to the z. Divide, then divide top and bottom by e to the z."

Continues the algebra from scene-020 (p/(1-p) = e^z), multiplying across,
gathering the p terms, then setting up the division that isolates p.

Sync:
  "multiply across"          0.00s -> ratio form multiplies across
  "gather the p terms"       5.45s -> p terms gather on one side
  "divide top and bottom"   12.53s -> division by e^z is named and applied
"""

from manim import DOWN, FadeIn, TransformMatchingTex

from manim_lib import ExplainerScene, theme


class Scene021(ExplainerScene):
    def construct(self):
        eq_ratio = theme.math(r"\frac{p}{1-p}=e^{z}", theme.SIZE_MATH)
        eq_ratio.move_to(0)
        self.play(FadeIn(eq_ratio), run_time=self.until(0.3))

        eq_multiplied = theme.math(r"p=e^{z}-p\,e^{z}", theme.SIZE_MATH)
        eq_multiplied.move_to(0)
        self.play(TransformMatchingTex(eq_ratio, eq_multiplied), run_time=self.until(3.0))

        eq_gathered = theme.math(r"p\left(1+e^{z}\right)=e^{z}", theme.SIZE_MATH)
        eq_gathered.move_to(0)
        self.play(TransformMatchingTex(eq_multiplied, eq_gathered), run_time=self.until(5.45))

        caption = theme.label("divide top and bottom by e^z", theme.SIZE_LABEL, theme.TEXT_DIM)
        caption.next_to(eq_gathered, DOWN, buff=0.9)
        self.play(FadeIn(caption, shift=DOWN * 0.15), run_time=self.until(9.0))

        eq_divided = theme.math(r"p=\frac{e^{z}}{1+e^{z}}", theme.SIZE_MATH)
        eq_divided.move_to(0)
        self.play(TransformMatchingTex(eq_gathered, eq_divided), run_time=self.until(12.53))

        self.hold()
