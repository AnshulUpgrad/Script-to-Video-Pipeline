"""
scene-023 | manim | 275.53s -> 296.21s (20.68s) | mixed, right 60%

"Notice what just happened. We never went hunting for an S shaped curve.
[...] the sigmoid is simply what appeared. It is the inverse of the
logit, nothing more mysterious than that."

The Remotion left column carries the insight text. This half is the
evidence for it: the abstract z-space sigmoid drawing itself on, so the
claim ("it is simply what appeared") has a curve on screen while it is
being made rather than before or after it.

Renders at its own region width (60% of 1920 = 1152x1080), never full
frame -- see manim_lib/base.py.
"""

from manim import Create, FadeIn

from manim_lib import ExplainerScene, theme
from manim_lib.logistic import abstract_sigmoid, z_axes, z_axis_labels


class Scene023(ExplainerScene):
    def construct(self):
        ax = z_axes(self)
        x_label, y_label = z_axis_labels(ax)
        curve = abstract_sigmoid(ax)

        t_axes, t_labels = self.until(1.0), self.until(1.6)
        self.play(Create(ax), run_time=t_axes)
        self.play(FadeIn(x_label), FadeIn(y_label), run_time=t_labels)

        # "simply what appeared" (14.23s) -- the curve finishes drawing on
        # exactly as the narration names the moment.
        self.play(Create(curve), run_time=self.until(14.23))

        self.hold()
