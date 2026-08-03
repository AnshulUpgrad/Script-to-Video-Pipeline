"""
scene-005 | manim | 25.61s -> 34.67s (9.07s)

"The gradient is the slope of the loss surface at the model's current
position. Gradient descent uses that slope to take a small step downhill."

The tangent tracks a marker down the curve. Continuous geometric motion
driven by the function itself, which Remotion cannot express cleanly.

Same axes framing as scenes 004, 007 and 008 so the curve reads as one
object the video keeps returning to.
"""

from manim import (
    Create, Dot, FadeIn, MoveAlongPath, VGroup, always_redraw,
    DOWN, LEFT, RIGHT, UP, rate_functions,
)

from manim_lib import ExplainerScene, theme

X_START = -2.8
LR = 0.62
STEPS = 5
TANGENT_HALF_WIDTH = 0.95


class Scene005(ExplainerScene):
    def construct(self):
        # Every play() below draws from this one call, including the
        # descent steps, so the run_times cannot sum past the segment.
        (t_curve, t_axlabels, t_marker, t_tangent,
         t_slopecap, t_steps) = self.budget(1.0, 0.22, 0.5, 0.6, 0.22, 4.4)
        step_times = self.fit([t_steps / STEPS] * STEPS, t_steps)

        axes = self.loss_axes(width_frac=0.78, height_frac=0.62)
        axes.shift(DOWN * 0.35)
        curve = self.curve(axes)

        w_label = theme.label("weight", theme.SIZE_AXIS, theme.TEXT_MUTED)
        w_label.next_to(axes, DOWN, buff=0.22)
        l_label = theme.label("loss", theme.SIZE_AXIS, theme.TEXT_MUTED)
        l_label.next_to(axes, LEFT, buff=0.18).rotate(90 * 3.14159 / 180)

        self.play(Create(curve), FadeIn(axes), run_time=t_curve)
        self.play(FadeIn(w_label), FadeIn(l_label), run_time=t_axlabels)

        # A tracker the tangent reads from, so the slope is always the true
        # derivative at the marker rather than a drawn approximation.
        x_now = [X_START]
        marker = Dot(axes.c2p(X_START, self.loss(X_START)),
                     radius=0.1, color=theme.ACCENT_2)

        def tangent_line():
            x = x_now[0]
            m = self.loss_grad(x)
            half = TANGENT_HALF_WIDTH / max(1.0, abs(m) * 0.45)
            return axes.plot(
                lambda t: self.loss(x) + m * (t - x),
                x_range=[x - half, x + half],
                color=theme.WARNING,
                stroke_width=theme.STROKE,
            )

        self.play(FadeIn(marker, scale=0.4), run_time=t_marker)

        tangent = always_redraw(tangent_line)
        slope_cap = theme.label("slope", theme.SIZE_LABEL, theme.WARNING)
        slope_cap.next_to(axes, UP, buff=0.1).shift(LEFT * self.fw * 0.24)

        # Create() needs a concrete mobject, but that one is a snapshot: it
        # would stay frozen at the starting slope while always_redraw drew a
        # second, moving tangent over it. Hand off explicitly.
        first = tangent_line()
        self.play(Create(first), run_time=t_tangent)
        self.remove(first)
        self.add(tangent)
        self.play(FadeIn(slope_cap), run_time=t_slopecap)

        # Real gradient descent iterates, stepped one at a time.
        xs = self.descent_path(X_START, LR, STEPS)
        trail = VGroup()

        for (a, b), t_step in zip(zip(xs, xs[1:]), step_times):
            leg = axes.plot(
                self.loss,
                x_range=[min(a, b), max(a, b)],
                color=theme.ACCENT_2,
                stroke_width=theme.STROKE + 1.5,
            )
            x_now[0] = b
            marker.move_to(axes.c2p(b, self.loss(b)))
            self.play(
                MoveAlongPath(marker, leg, rate_func=rate_functions.ease_in_out_sine),
                Create(leg),
                run_time=t_step,
            )
            trail.add(leg)
            marker.move_to(axes.c2p(b, self.loss(b)))

        self.remove(tangent)
        self.add(tangent_line())

        self.hold()
