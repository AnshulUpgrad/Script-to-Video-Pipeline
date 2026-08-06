"""
scene-040 | manim | 544.45s -> 557.50s (13.05s)

"Second, interpretation. Because the model lives in log odds space, each
coefficient is a change in log odds per unit of that feature. Exponentiate
it and you get an odds ratio."

The standing z = beta^T x expression settles, one coefficient term
highlights, and a label names what that term means. Beats pinned with
self.until() to sync_frames.py: 'log odds space' 4.04s, 'each coefficient
is a change in log odds' 5.48s, 'Exponentiate it' 9.79s, 'odds ratio'
11.37s.
"""

from manim import FadeIn, Write, DOWN, UP

from manim_lib import ExplainerScene, theme


class Scene040(ExplainerScene):
    def construct(self):
        kicker = theme.label("TWO THINGS THAT MATTER", theme.SIZE_LABEL, theme.ACCENT)
        kicker.to_edge(UP, buff=0.9)
        self.play(Write(kicker), run_time=self.until(0.5))

        heading = theme.heading("second: interpretation")
        heading.next_to(kicker, DOWN, buff=0.6)
        self.play(FadeIn(heading, shift=UP * 0.1), run_time=self.until(1.4))

        expr = theme.math_parts(
            r"z", r"=", r"\beta_1 x_1 + \beta_2 x_2 + \cdots",
            size=theme.SIZE_MATH,
        )
        expr[0].set_color(theme.TEXT)
        expr[1].set_color(theme.TEXT_DIM)
        expr[2].set_color(theme.TEXT)
        expr.move_to([0, -0.4, 0])

        self.play(Write(expr), run_time=self.until(4.04))

        # "log odds space" -- a caption names what z lives in.
        space_label = theme.label("z lives in log-odds space",
                                    theme.SIZE_LABEL, theme.TEXT_DIM)
        space_label.next_to(expr, UP, buff=0.6)
        self.play(FadeIn(space_label, shift=UP * 0.1), run_time=self.until(4.6))

        # "each coefficient is a change in log odds" -- one term highlights.
        self.play(expr[2][0:2].animate.set_color(theme.ACCENT_2),
                   run_time=self.until(5.48))

        note = theme.label("change in log odds per unit of the feature",
                            theme.SIZE_LABEL, theme.ACCENT_2)
        note.next_to(expr, DOWN, buff=0.7)
        self.play(FadeIn(note, shift=UP * 0.1), run_time=self.until(9.79))

        # "Exponentiate it and you get an odds ratio."
        ratio = theme.math_parts(
            r"e^{\beta_1}", r"=", r"\text{odds ratio}",
            size=theme.SIZE_MATH_SMALL,
        )
        ratio[0].set_color(theme.ACCENT_2)
        ratio[1].set_color(theme.TEXT_DIM)
        ratio[2].set_color(theme.TEXT)
        ratio.next_to(note, DOWN, buff=0.7)

        self.play(FadeIn(ratio, shift=UP * 0.1), run_time=self.until(11.37))

        self.hold()
