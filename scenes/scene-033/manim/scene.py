"""
scene-033 | manim | 445.31s -> 457.31s (12.00s)

"Differentiating it looks grim until you notice one identity. The
derivative of the sigmoid equals the sigmoid times one minus the sigmoid.
It is expressible in terms of itself."

sigma'(z) writes in on the left, then resolves to sigma(z)(1 - sigma(z))
on the right. Pure equation transformation: always Manim. Beats pinned
with self.until() to sync_frames.py: 'one identity' 2.28s, 'derivative of
the sigmoid' 4.15s, 'expressible in terms of itself' 9.24s.
"""

from manim import FadeIn, TransformMatchingTex, Write, DOWN, UP

from manim_lib import ExplainerScene, theme


class Scene033(ExplainerScene):
    def construct(self):
        kicker = theme.label("ONE IDENTITY", theme.SIZE_LABEL, theme.ACCENT)
        kicker.to_edge(UP, buff=0.9)

        self.play(FadeIn(kicker, shift=UP * 0.1), run_time=self.until(2.28))

        lhs = theme.math(r"\sigma'(z)", theme.SIZE_MATH, theme.TEXT)
        lhs.move_to([0, 0.3, 0])

        self.play(Write(lhs), run_time=self.until(4.15))

        full = theme.math_parts(
            r"\sigma'(z)", r"=", r"\sigma(z)\,\big(1 - \sigma(z)\big)",
            size=theme.SIZE_MATH,
        )
        full.move_to([0, 0.3, 0])
        full[0].set_color(theme.TEXT)
        full[1].set_color(theme.TEXT_DIM)
        full[2].set_color(theme.ACCENT_2)

        self.play(TransformMatchingTex(lhs, full), run_time=self.until(7.4))

        note = theme.label("expressible in terms of itself",
                            theme.SIZE_LABEL, theme.TEXT_DIM)
        note.next_to(full, DOWN, buff=0.9)
        self.play(FadeIn(note, shift=UP * 0.1), run_time=self.until(9.24))

        self.hold()
