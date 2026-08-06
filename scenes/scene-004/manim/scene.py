"""
scene-004 | manim | 39.06s -> 49.00s (9.94s)

"The tempting move is to reuse what we already built. Fit a straight
line to those ones and zeros, and read the output as the probability of
a quick sale."

The 0/1 scatter and the naive least-squares line through it, both from
manim_lib.logistic so this and the two scenes that follow (006, 007)
draw the identical cloud and the identical failed line -- the cuts
between them have to read as one continuing graph, not three redraws.
"""

from manim import Create, FadeIn

from manim_lib import ExplainerScene, logistic


class Scene004(ExplainerScene):
    def construct(self):
        ax = logistic.prob_axes(self)
        x_label, y_label = logistic.prob_axis_labels(ax)
        dots = logistic.binary_dots(ax)
        line = logistic.naive_line(ax)

        # Only one word-level sync moment here ('fit a straight line'), so
        # the whole scene reads off the real elapsed clock via until()
        # rather than a weighted budget.
        self.play(FadeIn(ax), FadeIn(x_label), FadeIn(y_label), run_time=self.until(0.9))
        self.play(FadeIn(dots), run_time=self.until(2.1))

        # 'fit a straight line' lands at scene-local 3.60s.
        self.play(Create(line), run_time=self.until(3.60))

        self.hold()
