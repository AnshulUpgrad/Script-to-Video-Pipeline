"""
scene-041 | manim | 557.50s -> 572.04s (14.54s)

"If the coefficient on having a full service history is zero point seven,
then e to the zero point seven is about two, and you can say plainly that
a complete service history roughly doubles the odds of a quick sale,
everything else held equal."

The odds-ratio expression from scene-040 (e^beta) receives a concrete
substitution and resolves to a number, then a plain-language readout.
Beats pinned with self.until() to sync_frames.py: 'zero point seven'
2.76s, 'e to the zero point seven' 4.51s, 'is about two' 5.93s,
'roughly doubles the odds' 9.75s.
"""

from manim import FadeIn, FadeOut, TransformMatchingTex, Write, DOWN, UP

from manim_lib import ExplainerScene, theme


class Scene041(ExplainerScene):
    def construct(self):
        kicker = theme.label("WORKED EXAMPLE", theme.SIZE_LABEL, theme.ACCENT)
        kicker.to_edge(UP, buff=0.9)
        self.play(Write(kicker), run_time=self.until(0.5))

        feature = theme.label("full service history",
                                theme.SIZE_LABEL, theme.TEXT_DIM)
        feature.next_to(kicker, DOWN, buff=0.6)
        self.play(FadeIn(feature, shift=UP * 0.1), run_time=self.until(1.3))

        expr = theme.math_parts(
            r"\beta", r"=", r"0.7", size=theme.SIZE_MATH,
        )
        expr[0].set_color(theme.TEXT)
        expr[1].set_color(theme.TEXT_DIM)
        expr[2].set_color(theme.WARNING)
        expr.move_to([0, 0.5, 0])

        self.play(Write(expr), run_time=self.until(2.76))

        exponent = theme.math_parts(
            r"e^{\beta}", r"=", r"e^{0.7}", size=theme.SIZE_MATH,
        )
        exponent[0].set_color(theme.TEXT)
        exponent[1].set_color(theme.TEXT_DIM)
        exponent[2].set_color(theme.WARNING)
        exponent.move_to(expr.get_center())

        self.play(
            TransformMatchingTex(expr, exponent),
            run_time=self.until(4.51),
        )

        result = theme.math_parts(
            r"e^{0.7}", r"\approx", r"2", size=theme.SIZE_MATH,
        )
        result[0].set_color(theme.WARNING)
        result[1].set_color(theme.TEXT_DIM)
        result[2].set_color(theme.ACCENT_2)
        result.move_to(exponent.get_center())

        self.play(
            TransformMatchingTex(exponent, result),
            run_time=self.until(5.93),
        )

        claim = theme.label(
            "a complete service history roughly doubles the odds of a quick sale",
            theme.SIZE_LABEL, theme.ACCENT_2,
        )
        claim.next_to(result, DOWN, buff=0.8)
        self.play(FadeIn(claim, shift=UP * 0.1), run_time=self.until(9.75))

        caveat = theme.label("everything else held equal",
                              theme.SIZE_AXIS, theme.TEXT_MUTED)
        caveat.next_to(claim, DOWN, buff=0.4)
        self.play(FadeIn(caveat), run_time=self.until(12.0))

        self.hold()
