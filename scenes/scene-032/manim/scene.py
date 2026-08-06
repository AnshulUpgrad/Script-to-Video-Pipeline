"""
scene-032 | manim | 427.86s -> 445.31s (17.45s)

"critically, this loss is convex. One minimum, and it is the global one.
Gradient descent will find it. That is exactly what we could not get from
squared error, and it is why cross entropy is the standard choice rather
than just a popular one."

A single smooth convex bowl draws in, a marker rolls straight down to its
one minimum, and a faded echo of the earlier bumpy squared-error surface
sits behind it for contrast. Contrasting two loss surfaces is a graph
comparison, so Manim. Beats pinned with self.until() to sync_frames.py:
'this loss is convex' 1.00s, 'gradient descent will find it' 6.50s,
'squared error' 11.07s.
"""

from manim import Dot, FadeIn, MoveAlongPath, VGroup, rate_functions, DOWN, LEFT, RIGHT, UP

from manim_lib import ExplainerScene, theme
from manim_lib.plot import axes as build_axes


def bowl(x: float) -> float:
    return 0.28 * (x - 0.4) ** 2 + 0.35


def bumpy(x: float) -> float:
    # A faded echo of the non-convex squared-error-on-a-squashed-line
    # surface from earlier scenes: several local dips, no single minimum.
    import math
    return (0.55 + 0.22 * math.sin(x * 2.3) + 0.05 * x
            + 0.10 * math.sin(x * 5.1 + 1.0))


class Scene032(ExplainerScene):
    def construct(self):
        ax = build_axes(self, x_range=[-3, 3, 1], y_range=[0, 3, 1],
                         width_frac=0.62, height_frac=0.6)
        ax.shift(UP * self.fh * 0.02)

        w_label = theme.label("weight", theme.SIZE_AXIS, theme.TEXT_MUTED)
        w_label.next_to(ax.x_axis, DOWN, buff=0.3)
        l_label = theme.label("loss", theme.SIZE_AXIS, theme.TEXT_MUTED)
        l_label.rotate(1.5708)
        l_label.next_to(ax.y_axis, LEFT, buff=0.3)

        heading = theme.heading("Convex: one minimum, the global one",
                                 theme.SIZE_HEADING, theme.TEXT)
        heading.to_edge(UP, buff=0.6)

        self.play(FadeIn(ax), FadeIn(w_label), FadeIn(l_label),
                   run_time=self.until(0.6))

        # Faded echo of the earlier non-convex surface, behind the bowl.
        echo = ax.plot(bumpy, x_range=[-2.8, 2.8],
                        color=theme.TEXT_MUTED, stroke_width=theme.STROKE_THIN)
        echo.set_opacity(0.35)
        self.play(FadeIn(echo), run_time=self.until(1.0))

        bowl_curve = ax.plot(bowl, x_range=[-2.6, 2.6],
                              color=theme.ACCENT_2, stroke_width=theme.STROKE)
        self.play(FadeIn(heading), FadeIn(bowl_curve), run_time=self.until(3.4))

        # Marker rolls straight down to the single global minimum.
        min_x = 0.4
        start_x = -2.3
        path = ax.plot(bowl, x_range=[start_x, min_x],
                        color=theme.ACCENT, stroke_width=theme.STROKE_THIN)
        marker = Dot(ax.c2p(start_x, bowl(start_x)), radius=0.11, color=theme.ACCENT)
        self.play(FadeIn(marker, scale=0.4), run_time=self.until(4.6))
        self.play(
            MoveAlongPath(marker, path, rate_func=rate_functions.ease_in_out_sine),
            run_time=self.until(6.5),
        )

        minimum_label = theme.label("the global minimum", theme.SIZE_LABEL, theme.ACCENT)
        minimum_label.next_to(marker, DOWN, buff=0.35)
        self.play(FadeIn(minimum_label, shift=UP * 0.1), run_time=self.until(8.0))

        contrast_label = theme.label(
            "squared error on the squashed line: several dips, no guarantee",
            theme.SIZE_LABEL, theme.TEXT_MUTED,
        )
        contrast_label.next_to(ax, DOWN, buff=0.9)
        self.play(FadeIn(contrast_label, shift=UP * 0.1), run_time=self.until(12.5))

        self.hold()
