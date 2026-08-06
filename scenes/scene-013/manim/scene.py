"""
scene-013 | manim | 158.52s -> 173.18s (14.66s)

"Step one, odds. The probability it sells, divided by the probability it
does not. If the chance of selling is zero point eight, the chance of not
selling is zero point two, and the odds are four."

The odds formula writes in, then a concrete numeric substitution resolves
underneath it. The first of the two steps promised by scene-012.
"""

from manim import FadeIn, Write, DOWN, UP

from manim_lib import ExplainerScene, theme

#: Index of each addressable term in the odds formula.
EQ_ODDS, EQ_EQUALS, EQ_RATIO = range(3)

#: Index of each addressable term in the worked substitution.
SB_ODDS, SB_EQUALS1, SB_RATIO, SB_EQUALS2, SB_RESULT = range(5)


class Scene013(ExplainerScene):
    def construct(self):
        kicker = theme.label("STEP ONE", theme.SIZE_AXIS, theme.ACCENT)
        kicker.to_edge(UP, buff=1.1)

        formula = theme.math_parts(
            r"\text{odds}", "=", r"\dfrac{p}{1 - p}",
            size=theme.SIZE_MATH,
        )
        formula[EQ_RATIO].set_color(theme.ACCENT_2)
        formula.move_to(UP * self.fh * 0.16)

        self.play(FadeIn(kicker), run_time=self.until(0.6))

        # 'odds' -- the formula's name lands first.
        self.play(Write(formula[EQ_ODDS]), run_time=self.until(1.08))
        self.play(Write(formula[EQ_EQUALS]), run_time=self.until(2.3))

        # 'divided by' -- the ratio itself completes.
        self.play(Write(formula[EQ_RATIO]), run_time=self.until(4.25))

        subst = theme.math_parts(
            r"\text{odds}", "=", r"\dfrac{0.8}{0.2}", "=", "4",
            size=theme.SIZE_MATH_SMALL,
        )
        subst[SB_RATIO].set_color(theme.ACCENT_2)
        subst[SB_RESULT].set_color(theme.SUCCESS)
        subst.move_to(DOWN * self.fh * 0.22)

        p_caption = theme.label("chance of selling / chance of not",
                                 theme.SIZE_AXIS, theme.TEXT_MUTED)
        p_caption.next_to(subst, DOWN, buff=0.3)

        # 'zero point eight' -- the sold probability substitutes in.
        self.play(Write(subst[SB_ODDS]), Write(subst[SB_EQUALS1]), run_time=self.until(8.59))

        # 'zero point two' -- the ratio, with both numbers, lands beneath it.
        self.play(Write(subst[SB_RATIO]), FadeIn(p_caption), run_time=self.until(11.32))

        # 'the odds are four' -- the ratio resolves.
        self.play(Write(subst[SB_EQUALS2]), Write(subst[SB_RESULT]), run_time=self.until(12.98))

        self.hold()
