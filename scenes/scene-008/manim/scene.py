"""
scene-008 | manim | 55.32s -> 61.30s (5.98s)

"A well chosen learning rate moves quickly at first, and then settles
smoothly into the valley."

eta = 0.62 gives factor (1 - 0.9*eta) = 0.442. The shrinking steps are not
staged: geometric decay is what this step size does on this curve, so the
early steps are large and the late ones are small for free.

Same framing as scenes 005 and 007 so the three learning rates read as
three attempts at the same problem.
"""

from manim import Create, Dot, Flash, FadeIn, VGroup, DOWN, LEFT, UP

from manim_lib import ExplainerScene, theme

X_START = -2.8
LR = 0.62
STEPS = 6


class Scene008(ExplainerScene):
    def construct(self):
        t_curve, t_head, t_dot, t_steps, t_flash, t_valley = self.budget(
            0.8, 0.3, 0.25, 3.3, 0.45, 0.3
        )

        axes = self.loss_axes(width_frac=0.78, height_frac=0.6)
        axes.shift(DOWN * 0.4)
        curve = self.curve(axes, color=theme.TEXT_MUTED)

        head = theme.label("well chosen", theme.SIZE_BODY, theme.SUCCESS)
        head.to_edge(UP, buff=0.5)

        self.play(Create(curve), FadeIn(axes), run_time=t_curve)
        self.play(FadeIn(head, shift=DOWN * 0.12), run_time=t_head)

        xs = self.descent_path(X_START, LR, STEPS)
        dot = Dot(axes.c2p(xs[0], self.loss(xs[0])), radius=0.1,
                  color=theme.SUCCESS)
        self.play(FadeIn(dot, scale=0.5), run_time=t_dot)

        # Step run_times shrink with the steps themselves, so the motion
        # decelerates into the basin instead of stepping at a fixed cadence.
        # fit() keeps the geometric tail from inflating the total once the
        # shortest steps hit the one-frame floor.
        lengths = [abs(b - a) for a, b in zip(xs, xs[1:])]
        span = sum(lengths) or 1.0
        step_times = self.fit([t_steps * L / span for L in lengths], t_steps)
        trail = VGroup()

        for (a, b), t_step in zip(zip(xs, xs[1:]), step_times):
            leg = axes.plot(self.loss, x_range=[a, b],
                            color=theme.SUCCESS, stroke_width=theme.STROKE + 1)
            self.play(
                Create(leg),
                dot.animate.move_to(axes.c2p(b, self.loss(b))),
                run_time=t_step,
            )
            trail.add(leg)

        valley = theme.label("minimum", theme.SIZE_LABEL, theme.TEXT_DIM)
        valley.next_to(axes.c2p(0, self.loss(0)), DOWN, buff=0.3)

        self.play(Flash(dot, color=theme.SUCCESS, line_length=0.18,
                        flash_radius=0.32, num_lines=10), run_time=t_flash)
        self.play(FadeIn(valley), run_time=t_valley)

        self.hold()
