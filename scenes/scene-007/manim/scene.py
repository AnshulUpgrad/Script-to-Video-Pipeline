"""
scene-007 | mixed | 43.29s -> 55.32s (12.03s)

"If the learning rate is too small, training crawls, and progress takes far
too many steps. If it is too large, the updates overshoot the minimum and
the loss can diverge."

Renders only the right 60% of the frame; the Remotion half holds the
comparison table that must stay legible for the whole twelve seconds.

Both paths are genuine gradient descent on f(w) = 0.45w^2 + 0.5, differing
only in the learning rate:

    eta = 0.06  factor (1 - 0.9*eta) = 0.946  -> crawls
    eta = 2.60  factor (1 - 0.9*eta) = -1.34  -> oscillates outward

The divergence is not drawn by hand. It is what that step size actually
does, which is why the second path leaves the basin on its own.
"""

from manim import (
    Arrow, Create, Dot, FadeIn, FadeOut, VGroup,
    DOWN, LEFT, RIGHT, UP,
)

from manim_lib import ExplainerScene, theme

X_START = -2.6
LR_SMALL = 0.06
LR_LARGE = 2.60
STEPS_SMALL = 9
STEPS_LARGE = 4


class Scene007(ExplainerScene):
    def construct(self):
        total = self.target_duration or 12.0
        t_curve = 1.0
        t_small = (total - t_curve - 1.6) * 0.46
        t_large = (total - t_curve - 1.6) * 0.54

        axes = self.loss_axes(x_span=3.4, width_frac=0.8, height_frac=0.52)
        axes.shift(DOWN * 0.55)
        curve = self.curve(axes, color=theme.TEXT_MUTED)

        minimum = Dot(axes.c2p(0, self.loss(0)), radius=0.07, color=theme.TEXT_DIM)
        min_cap = theme.label("minimum", theme.SIZE_LABEL, theme.TEXT_MUTED)
        min_cap.next_to(minimum, DOWN, buff=0.2)

        self.play(Create(curve), FadeIn(axes), run_time=t_curve)
        self.play(FadeIn(minimum), FadeIn(min_cap), run_time=0.3)

        # --- too small: many tiny steps that never arrive -------------------

        head_small = theme.label("too small", theme.SIZE_BODY, theme.WARNING)
        head_small.to_edge(UP, buff=0.35).shift(LEFT * self.fw * 0.22)
        self.play(FadeIn(head_small, shift=DOWN * 0.12), run_time=0.3)

        xs = self.descent_path(X_START, LR_SMALL, STEPS_SMALL)
        dot = Dot(axes.c2p(xs[0], self.loss(xs[0])), radius=0.09,
                  color=theme.WARNING)
        self.play(FadeIn(dot, scale=0.5), run_time=0.25)

        per_step = max(0.16, (t_small - 0.55) / STEPS_SMALL)
        trail_small = VGroup()
        for a, b in zip(xs, xs[1:]):
            leg = axes.plot(self.loss, x_range=[a, b],
                            color=theme.WARNING, stroke_width=theme.STROKE + 1)
            self.play(FadeIn(leg), dot.animate.move_to(axes.c2p(b, self.loss(b))),
                      run_time=per_step)
            trail_small.add(leg)

        stalled = theme.label("still far away", theme.SIZE_LABEL, theme.WARNING)
        stalled.next_to(dot, UP, buff=0.35)
        self.play(FadeIn(stalled, shift=DOWN * 0.1), run_time=0.3)

        # --- too large: overshoot, then outward ----------------------------

        self.play(
            FadeOut(stalled),
            VGroup(trail_small, dot).animate.set_opacity(0.45),
            run_time=0.3,
        )

        head_large = theme.label("too large", theme.SIZE_BODY, theme.DANGER)
        head_large.to_edge(UP, buff=0.35).shift(RIGHT * self.fw * 0.22)
        self.play(FadeIn(head_large, shift=DOWN * 0.12), run_time=0.3)

        xl = self.descent_path(X_START, LR_LARGE, STEPS_LARGE)
        dot2 = Dot(axes.c2p(xl[0], self.loss(xl[0])), radius=0.09,
                   color=theme.DANGER)
        self.play(FadeIn(dot2, scale=0.5), run_time=0.25)

        per_jump = max(0.3, (t_large - 1.1) / STEPS_LARGE)
        span = axes.x_range[1]

        for a, b in zip(xl, xl[1:]):
            # Once an iterate leaves the plotted range the arrow points off
            # frame rather than being clamped back onto the curve, which
            # would read as convergence.
            if abs(b) > span:
                direction = RIGHT if b > 0 else LEFT
                escape = Arrow(
                    dot2.get_center(),
                    dot2.get_center() + direction * 1.5 + UP * 0.9,
                    color=theme.DANGER, buff=0.05,
                    stroke_width=theme.STROKE, max_tip_length_to_length_ratio=0.22,
                )
                label = theme.label("diverges", theme.SIZE_BODY, theme.DANGER)
                label.next_to(escape.get_end(), UP, buff=0.12)
                self.play(Create(escape), FadeIn(label), run_time=per_jump)
                break

            hop = Arrow(
                axes.c2p(a, self.loss(a)),
                axes.c2p(b, self.loss(b)),
                color=theme.DANGER, buff=0.05,
                stroke_width=theme.STROKE_THIN,
                max_tip_length_to_length_ratio=0.16,
            )
            self.play(
                Create(hop),
                dot2.animate.move_to(axes.c2p(b, self.loss(b))),
                run_time=per_jump,
            )

        self.hold()
