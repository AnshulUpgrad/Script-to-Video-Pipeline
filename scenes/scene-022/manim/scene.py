"""
scene-022 | manim | 267.53s -> 275.53s (8.01s)

"And out comes. P equals one, over one plus e to the minus z. The
sigmoid function."

The algebra that scene 021 was mid-way through resolves to its final,
named form here. Nothing new is derived -- the equation settles, grows
slightly and is labelled. Purely notation, so Manim.
"""

from manim import FadeIn, VGroup, DOWN, UP

from manim_lib import ExplainerScene, theme


class Scene022(ExplainerScene):
    def construct(self):
        equation = theme.math_parts(
            "p", "=", r"\frac{1}{1+e^{-z}}",
            size=theme.SIZE_MATH, color=theme.TEXT,
        )
        equation[2].set_color(theme.ACCENT)
        equation.move_to(UP * self.fh * 0.06)

        label = theme.label("the sigmoid function", theme.SIZE_BODY, theme.ACCENT_2)
        label.next_to(equation, DOWN, buff=0.6)

        # "one plus e" (3.49s) -- the resolved formula appears.
        self.play(FadeIn(equation, scale=0.92), run_time=self.until(3.49))

        # A small settle: the formula grows slightly and centres before the
        # name is attached to it.
        self.play(
            equation.animate.scale(1.08).move_to(UP * self.fh * 0.1),
            run_time=self.until(4.6),
        )

        # "sigmoid function" (6.05s) -- the label fades in beneath it.
        self.play(FadeIn(label, shift=UP * 0.2), run_time=self.until(6.05))

        self.hold()
