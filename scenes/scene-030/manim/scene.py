"""
scene-030 | manim | 397.46s -> 421.63s (24.17s)

"And look at how it behaves. Predict zero point nine nine when the car
really did sell, and the log is almost zero. Barely any penalty. Predict
zero point zero one when it really did sell, and the log is about minus
four point six. A savage penalty. As you approach being confident and
wrong, the loss runs away toward infinity."

The -log(y_hat) curve for the y=1 case draws in, then two dots mark the
two worked numbers the narration names: a confident-and-right prediction
(0.99, tiny penalty) and a confident-and-wrong one (0.01, ~4.6). A moving
values plot, so Manim rather than Remotion. Beats are pinned with
self.until() to the words scripts/sync_frames.py reports for scene-030:
'zero point nine nine' 2.71s, 'almost zero' 6.48s, 'zero point zero one'
10.69s, 'minus four point six' 14.64s, 'runs away toward infinity' 21.82s.
"""

import math

from manim import DashedLine, Dot, FadeIn, MathTex, Write, DOWN, LEFT, RIGHT, UP

from manim_lib import ExplainerScene, theme
from manim_lib.plot import axes as build_axes


def neg_log(p: float) -> float:
    return -math.log(max(1e-9, p))


class Scene030(ExplainerScene):
    def construct(self):
        ax = build_axes(self, x_range=[0, 1, 0.25], y_range=[0, 5, 1],
                         width_frac=0.62, height_frac=0.66)
        ax.shift(LEFT * self.fw * 0.06)

        x_label = theme.label("predicted probability  ŷ", theme.SIZE_AXIS,
                               theme.TEXT_MUTED)
        x_label.next_to(ax.x_axis, DOWN, buff=0.35)
        y_label = theme.label("loss  −log(ŷ)", theme.SIZE_AXIS, theme.TEXT_MUTED)
        y_label.rotate(math.pi / 2)
        y_label.next_to(ax.y_axis, LEFT, buff=0.35)

        self.play(FadeIn(ax), FadeIn(x_label), FadeIn(y_label),
                   run_time=self.until(1.4))

        curve = ax.plot(
            lambda p: min(5.0, neg_log(p)),
            x_range=[0.03, 1.0],
            color=theme.ACCENT,
            stroke_width=theme.STROKE,
        )
        self.play(Write(curve), run_time=self.until(2.71))

        # Confident and right: predict 0.99, it really did sell.
        p99 = 0.99
        dot99 = Dot(ax.c2p(p99, neg_log(p99)), radius=0.11, color=theme.SUCCESS)
        line99 = DashedLine(ax.c2p(p99, 0), ax.c2p(p99, neg_log(p99)),
                             color=theme.SUCCESS, stroke_width=theme.STROKE_THIN,
                             dash_length=0.08)
        self.play(FadeIn(line99), FadeIn(dot99, scale=0.4), run_time=self.until(6.48))

        label99 = theme.label("0.99 → almost zero", theme.SIZE_LABEL, theme.SUCCESS)
        label99.next_to(dot99, UP, buff=0.28).shift(RIGHT * 0.2)
        self.play(FadeIn(label99, shift=UP * 0.15), run_time=self.until(7.6))

        # Confident and wrong: predict 0.01, it really did sell.
        p01 = 0.01
        y01 = min(5.0, neg_log(p01))
        dot01 = Dot(ax.c2p(p01, y01), radius=0.11, color=theme.DANGER)
        line01 = DashedLine(ax.c2p(p01, 0), ax.c2p(p01, y01),
                             color=theme.DANGER, stroke_width=theme.STROKE_THIN,
                             dash_length=0.08)
        self.play(FadeIn(line01), FadeIn(dot01, scale=0.4), run_time=self.until(10.69))

        label01 = MathTex(
            r"0.01 \rightarrow -\log(0.01) \approx -4.6",
            font_size=theme.SIZE_MATH_SMALL, color=theme.DANGER,
        )
        label01.next_to(ax, UP, buff=0.3).shift(LEFT * self.fw * 0.02)
        self.play(Write(label01), run_time=self.until(14.64))

        infinity_note = theme.label(
            "confident and wrong runs the loss toward infinity",
            theme.SIZE_LABEL, theme.TEXT_DIM,
        )
        infinity_note.next_to(ax, DOWN, buff=0.85)
        self.play(FadeIn(infinity_note, shift=UP * 0.1), run_time=self.until(21.82))

        self.hold()
