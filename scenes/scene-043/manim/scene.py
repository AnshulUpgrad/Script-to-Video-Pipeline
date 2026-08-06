"""
scene-043 | manim | 582.41s -> 603.60s (21.19s) | mixed, right 60%

"And one last thing. One half is a default threshold, not a law. The
model gives you a probability. Turning it into a decision is a separate
choice, governed by what your two kinds of mistake actually cost you.
Collapsing those two steps into one is among the most common mistakes in
applied classification."

The Remotion left column carries the two-kinds-of-mistake text; this half
is the evidence -- the standing sigmoid curve with its 0.5 threshold line,
which highlights at the moment the narration calls it a default rather
than a law, to visually decouple the line from the curve itself.

Renders at its own region width (60% of 1920 = 1152x1080), never full
frame -- see manim_lib/base.py. Beats pinned with self.until() to
sync_frames.py: 'default threshold' 2.67s, 'not a law' 4.18s, 'gives you
a probability' 6.06s.
"""

from manim import Create, FadeIn, DashedLine, UP

from manim_lib import ExplainerScene, theme
from manim_lib.logistic import abstract_sigmoid, threshold_line, z_axes, z_axis_labels


class Scene043(ExplainerScene):
    def construct(self):
        ax = z_axes(self)
        x_label, y_label = z_axis_labels(ax)
        curve = abstract_sigmoid(ax)
        line = threshold_line(ax, y=0.5)

        self.play(Create(ax), run_time=self.until(1.0))
        self.play(FadeIn(x_label), FadeIn(y_label), run_time=self.until(1.6))
        self.play(Create(curve), run_time=self.until(2.4))

        # "default threshold" -- the 0.5 line draws in, separate from the
        # curve, so it visually reads as a choice rather than a feature of
        # the curve itself.
        self.play(Create(line), run_time=self.until(2.67))

        label = theme.label("p = 0.5 · a default, not a law",
                             theme.SIZE_LABEL, theme.WARNING)
        label.next_to(line, UP, buff=0.25)

        # "not a law" -- highlight the line to mark it as a movable choice.
        self.play(line.animate.set_color(theme.WARNING), run_time=self.until(4.18))
        self.play(FadeIn(label, shift=UP * 0.1), run_time=self.until(6.06))

        self.hold()
