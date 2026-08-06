"""
scene-008 | manim | 90.00s -> 105.03s (15.02s)

"The subtler failure. Suppose you are cleverer than that. You wrap the
line in some S shaped squashing function so it can never escape zero and
one, then minimise squared error as before. The range problem is gone."

The failed straight-line fit from earlier scenes morphs into an S-shaped
curve bounded in [0, 1]. A "squared error" label names what is still being
minimised, and dashed bounds at 0 and 1 mark the range problem vanishing --
the setup for scene-009, where the cost surface this produces turns out
not to be convex.
"""

from manim import Create, DashedLine, FadeIn, ReplacementTransform, Write, LEFT, RIGHT, UP

from manim_lib import ExplainerScene, logistic, theme


class Scene008(ExplainerScene):
    def construct(self):
        ax = logistic.prob_axes(self)
        x_label, y_label = logistic.prob_axis_labels(ax)
        dots = logistic.binary_dots(ax)
        line = logistic.naive_line(ax, clip_y=(ax.y_range[0], ax.y_range[1]))

        self.play(Create(ax), FadeIn(x_label), FadeIn(y_label), run_time=self.until(1.2))
        self.play(FadeIn(dots), run_time=self.until(2.4))
        self.play(Create(line), run_time=self.until(3.6))

        # 'S shaped squashing function' -- the line becomes a bounded curve.
        curve = logistic.sigmoid_curve(ax)
        self.play(
            ReplacementTransform(line, curve),
            run_time=self.until(5.63),
        )

        cost_label = theme.label("squared error", theme.SIZE_LABEL, theme.TEXT_DIM)
        cost_label.next_to(ax, UP, buff=0.25).shift(LEFT * self.fw * 0.2)
        self.play(Write(cost_label), run_time=self.until(8.6))

        # 'range problem is gone' -- the [0, 1] band is called out explicitly.
        top = DashedLine(
            ax.c2p(logistic.X_MIN, 1), ax.c2p(logistic.X_MAX, 1),
            color=theme.ACCENT_2, stroke_width=theme.STROKE_THIN, dash_length=0.10,
        )
        bottom = DashedLine(
            ax.c2p(logistic.X_MIN, 0), ax.c2p(logistic.X_MAX, 0),
            color=theme.ACCENT_2, stroke_width=theme.STROKE_THIN, dash_length=0.10,
        )
        bound_caption = theme.label("bounded in [0, 1]", theme.SIZE_LABEL, theme.ACCENT_2)
        bound_caption.next_to(ax, UP, buff=0.25).shift(RIGHT * self.fw * 0.24)

        self.play(Create(top), Create(bottom), FadeIn(bound_caption), run_time=self.until(12.84))

        self.hold()
