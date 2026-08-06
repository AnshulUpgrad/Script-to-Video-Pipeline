"""
scene-006 | manim | 55.79s -> 74.58s (18.80s)

"The obvious failure. A line has no ceiling and no floor. Feed it a
nearly new car and it happily predicts a one point four probability of
selling. Feed it a wreck with three hundred thousand kilometres and it
predicts minus zero point three. Neither of those is a probability."

Same axes, dots and naive line as scene 004 (all from manim_lib.logistic),
continuing straight into the failure it sets up: two marked predictions
that land outside [0, 1], with dashed guides down to the axes.
"""

from manim import DOWN, UP, Dot, FadeIn

from manim_lib import ExplainerScene, cars, logistic, theme

# The two example predictions the narration names, read off the same
# naive line every scene in this run uses.
HIGH_PREDICTION = 1.4
LOW_PREDICTION = -0.3


class Scene006(ExplainerScene):
    def construct(self):
        ax = logistic.prob_axes(self)
        x_label, y_label = logistic.prob_axis_labels(ax)
        dots = logistic.binary_dots(ax)
        line = logistic.naive_line(ax)

        w, b = logistic._LINE_W, logistic._LINE_B
        x_high = (HIGH_PREDICTION - b) / w
        x_low = (LOW_PREDICTION - b) / w

        self.play(FadeIn(ax), FadeIn(x_label), FadeIn(y_label), run_time=self.until(0.8))
        self.play(FadeIn(dots), run_time=self.until(1.8))
        self.play(FadeIn(line), run_time=self.until(3.0))

        # 'one point four probability' lands at scene-local 7.40s.
        dot_high = Dot(ax.c2p(x_high, HIGH_PREDICTION), radius=0.11, color=theme.DANGER)
        cap_high = theme.label(f"{HIGH_PREDICTION:.1f}", theme.SIZE_LABEL, theme.DANGER)
        cap_high.next_to(dot_high, UP, buff=0.18)
        guide_high_x = cars.guide(ax, (x_high, HIGH_PREDICTION), (x_high, ax.y_range[0]), color=theme.DANGER)
        guide_high_y = cars.guide(ax, (x_high, HIGH_PREDICTION), (ax.x_range[0], HIGH_PREDICTION), color=theme.DANGER)

        self.play(
            FadeIn(dot_high, scale=0.4),
            FadeIn(cap_high),
            run_time=self.until(7.40),
        )
        self.play(FadeIn(guide_high_x), FadeIn(guide_high_y), run_time=self.until(9.0))

        # 'minus zero point three' lands at scene-local 13.87s.
        dot_low = Dot(ax.c2p(x_low, LOW_PREDICTION), radius=0.11, color=theme.DANGER)
        cap_low = theme.label(f"{LOW_PREDICTION:.1f}", theme.SIZE_LABEL, theme.DANGER)
        cap_low.next_to(dot_low, DOWN, buff=0.18)
        guide_low_x = cars.guide(ax, (x_low, LOW_PREDICTION), (x_low, ax.y_range[0]), color=theme.DANGER)
        guide_low_y = cars.guide(ax, (x_low, LOW_PREDICTION), (ax.x_range[0], LOW_PREDICTION), color=theme.DANGER)

        self.play(
            FadeIn(dot_low, scale=0.4),
            FadeIn(cap_low),
            run_time=self.until(13.87),
        )
        self.play(FadeIn(guide_low_x), FadeIn(guide_low_y), run_time=self.until(15.5))

        self.hold()
