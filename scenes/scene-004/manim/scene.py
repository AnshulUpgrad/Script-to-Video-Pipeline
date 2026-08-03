"""
scene-004 | manim | 16.05s -> 25.61s (9.55s)

"To improve, the network needs to know how the loss would change if each
weight changed slightly. That is exactly what a gradient tells us."

A secant ratio collapsing into partial-derivative notation. Procedural
mathematical transformation, which is the Manim case.
"""

from manim import (
    Create, DashedLine, Dot, FadeIn, FadeOut, ReplacementTransform,
    Transform, VGroup, Write, DOWN, LEFT, RIGHT, UP,
)

from manim_lib import ExplainerScene, theme

X0 = -2.0
DX = 0.85


class Scene004(ExplainerScene):
    def construct(self):
        (t_curve, t_axlabels, t_point, t_dx, t_dy,
         t_ratio, t_deriv, t_caption) = self.budget(
            1.1, 0.25, 0.7, 1.2, 1.2, 1.4, 1.5, 0.4
        )

        axes = self.loss_axes(width_frac=0.6, height_frac=0.58)
        axes.shift(RIGHT * self.fw * 0.16 + DOWN * 0.3)
        curve = self.curve(axes)

        w_label = theme.label("weight", theme.SIZE_AXIS, theme.TEXT_MUTED)
        w_label.next_to(axes, DOWN, buff=0.25)
        l_label = theme.label("loss", theme.SIZE_AXIS, theme.TEXT_MUTED)
        l_label.next_to(axes, LEFT, buff=0.2).rotate(90 * 3.14159 / 180)

        self.play(Create(curve), FadeIn(axes), run_time=t_curve)
        self.play(FadeIn(w_label), FadeIn(l_label), run_time=t_axlabels)

        # The current weight, sitting on the curve.
        p0 = axes.c2p(X0, self.loss(X0))
        p1 = axes.c2p(X0 + DX, self.loss(X0 + DX))
        dot = Dot(p0, radius=0.09, color=theme.ACCENT_2)

        self.play(FadeIn(dot, scale=0.4), run_time=t_point)

        # A small horizontal nudge to the weight.
        h_line = DashedLine(p0, [p1[0], p0[1], 0],
                           color=theme.WARNING, stroke_width=theme.STROKE_THIN,
                           dash_length=0.09)
        dw = theme.math(r"\Delta w", theme.SIZE_MATH_SMALL, theme.WARNING)
        dw.next_to(h_line, DOWN, buff=0.16)

        self.play(Create(h_line), FadeIn(dw, shift=UP * 0.15), run_time=t_dx)

        # The resulting vertical change in loss.
        v_line = DashedLine([p1[0], p0[1], 0], p1,
                            color=theme.SERIES[4], stroke_width=theme.STROKE_THIN,
                            dash_length=0.09)
        dl = theme.math(r"\Delta L", theme.SIZE_MATH_SMALL, theme.SERIES[4])
        dl.next_to(v_line, RIGHT, buff=0.16)
        dot2 = Dot(p1, radius=0.07, color=theme.ACCENT_2).set_opacity(0.55)

        self.play(Create(v_line), FadeIn(dl, shift=LEFT * 0.15), FadeIn(dot2),
                  run_time=t_dy)

        # The two deltas become a ratio, parked on the left.
        ratio = theme.math(r"\frac{\Delta L}{\Delta w}", theme.SIZE_MATH, theme.TEXT)
        ratio.move_to(LEFT * self.fw * 0.29)
        ratio[0][0:2].set_color(theme.SERIES[4])
        ratio[0][3:5].set_color(theme.WARNING)

        self.play(
            ReplacementTransform(dl.copy(), ratio[0][0:2]),
            ReplacementTransform(dw.copy(), ratio[0][3:5]),
            FadeIn(ratio[0][2]),
            run_time=t_ratio,
        )

        # As the nudge shrinks, the ratio becomes the partial derivative.
        deriv = theme.math(r"\frac{\partial L}{\partial w}", theme.SIZE_MATH, theme.ACCENT)
        deriv.move_to(ratio)
        caption = theme.label("the gradient", theme.SIZE_BODY, theme.ACCENT)
        caption.next_to(deriv, DOWN, buff=0.4)

        tangent = axes.plot(
            lambda x: self.loss(X0) + self.loss_grad(X0) * (x - X0),
            x_range=[X0 - 1.15, X0 + 1.15],
            color=theme.WARNING,   # must not read as part of the curve
            stroke_width=theme.STROKE,
        )

        self.play(
            Transform(ratio, deriv),
            FadeOut(h_line), FadeOut(v_line), FadeOut(dw), FadeOut(dl),
            FadeOut(dot2),
            Create(tangent),
            run_time=t_deriv,
        )
        self.play(Write(caption), run_time=t_caption)

        self.hold()
