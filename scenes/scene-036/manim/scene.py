"""
scene-036 | manim | 490.37s -> 509.65s (19.27s)

"Two things that matter in practice.

First, the boundary. The model outputs exactly one half when z equals
zero, which is a flat surface through the feature space. So logistic
regression draws a straight boundary. The sigmoid bends the output,
never the boundary."

Reuses the shared kilometres/sold-fast scatter from manim_lib.logistic
rather than inventing a new feature plane: the dots are coloured by class,
and the decision boundary is the same dashed vertical line already used
for the boundary elsewhere in the video, so this scene reads as the same
figure making its point rather than a new one. Beats pinned with
self.until() to sync_frames.py: 'flat surface through the feature space'
9.02s, 'straight boundary' 13.56s.
"""

from manim import Create, FadeIn, Write, UP

from manim_lib import ExplainerScene, theme
from manim_lib.logistic import (
    binary_dots,
    boundary_marker,
    prob_axes,
    prob_axis_labels,
)


class Scene036(ExplainerScene):
    def construct(self):
        kicker = theme.label("TWO THINGS THAT MATTER", theme.SIZE_LABEL, theme.ACCENT)
        kicker.to_edge(UP, buff=0.9)
        self.play(Write(kicker), run_time=self.until(0.6))

        ax = prob_axes(self)
        x_label, y_label = prob_axis_labels(ax)
        dots = binary_dots(ax)

        self.play(Create(ax), run_time=self.until(2.4))
        self.play(FadeIn(x_label), FadeIn(y_label), run_time=self.until(3.2))
        self.play(FadeIn(dots, lag_ratio=0.01), run_time=self.until(6.0))

        # "flat surface through the feature space" -- the boundary draws.
        boundary = boundary_marker(ax)
        self.play(Create(boundary), run_time=self.until(9.02))

        # "straight boundary" -- the split settles, restated in a caption.
        caption = theme.label(
            "the boundary is always a straight line",
            theme.SIZE_LABEL, theme.TEXT_DIM,
        )
        caption.next_to(ax, UP, buff=0.5)
        self.play(FadeIn(caption, shift=UP * 0.1), run_time=self.until(13.56))

        # "the sigmoid bends the output, never the boundary" -- restated.
        note = theme.label(
            "the sigmoid bends the output, never the boundary",
            theme.SIZE_LABEL, theme.ACCENT_2,
        )
        note.next_to(caption, UP, buff=0.35)
        self.play(FadeIn(note, shift=UP * 0.1), run_time=self.until(15.46))

        self.hold()
