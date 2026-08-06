"""
scene-024 | manim | 296.21s -> 311.94s (15.73s)

"Check the ends. At z equals zero, p is one half. Push z far positive and
p approaches one. Far negative and it approaches zero. Bounded by
construction, with no clipping anywhere."

A graph with moving values traced against the abstract z-space sigmoid
from scene 023 -- three checks, each landing on the word that names it.
"""

import math

from manim import Create, DashedLine, Dot, FadeIn, Write, DOWN, UP

from manim_lib import ExplainerScene, theme
from manim_lib.logistic import abstract_sigmoid, z_axes, z_axis_labels


class Scene024(ExplainerScene):
    def construct(self):
        ax = z_axes(self)
        x_label, y_label = z_axis_labels(ax)
        curve = abstract_sigmoid(ax)

        t_axes = self.until(0.8)
        self.play(Create(ax), FadeIn(x_label), FadeIn(y_label), run_time=t_axes)
        self.play(Create(curve), run_time=self.until(2.0))

        # "p is one half" (3.44s) -- z = 0 marked at p = 0.5.
        mid_dot = Dot(ax.c2p(0, 0.5), radius=0.09, color=theme.ACCENT)
        mid_guide = DashedLine(ax.c2p(0, ax.y_range[0]), ax.c2p(0, 0.5),
                                color=theme.TEXT_DIM, stroke_width=theme.STROKE_THIN,
                                dash_length=0.09)
        mid_label = theme.label("z = 0, p = 1/2", theme.SIZE_LABEL, theme.ACCENT)
        mid_label.next_to(mid_dot, UP, buff=0.25)

        self.play(Create(mid_guide), FadeIn(mid_dot, scale=0.4),
                  run_time=self.until(3.44))
        self.play(Write(mid_label), run_time=self.until(4.2))

        # "approaches one" (7.11s) -- the right tail traces toward p = 1.
        right_tail = ax.plot(
            lambda z: 1.0 / (1.0 + math.exp(-min(30.0, z))),
            x_range=[0.2, ax.x_range[1] - 0.1],
            color=theme.SUCCESS, stroke_width=theme.STROKE + 1.5,
        )
        right_dot = Dot(ax.c2p(ax.x_range[1] - 0.1, 1.0), radius=0.07,
                         color=theme.SUCCESS).set_opacity(0.85)
        self.play(Create(right_tail), FadeIn(right_dot), run_time=self.until(7.11))

        # "approaches zero" (9.86s) -- the left tail traces toward p = 0.
        left_tail = ax.plot(
            lambda z: 1.0 / (1.0 + math.exp(-max(-30.0, z))),
            x_range=[ax.x_range[0] + 0.1, -0.2],
            color=theme.DANGER, stroke_width=theme.STROKE + 1.5,
        )
        left_dot = Dot(ax.c2p(ax.x_range[0] + 0.1, 0.0), radius=0.07,
                        color=theme.DANGER).set_opacity(0.85)
        self.play(Create(left_tail), FadeIn(left_dot), run_time=self.until(9.86))

        # "no clipping anywhere" (13.69s) -- the bound caption settles.
        caption = theme.label("bounded by construction, no clipping",
                               theme.SIZE_BODY, theme.TEXT_DIM)
        caption.next_to(ax, DOWN, buff=0.5)
        self.play(FadeIn(caption, shift=UP * 0.15), run_time=self.until(13.69))

        self.hold()
