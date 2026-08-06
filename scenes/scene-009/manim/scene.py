"""
scene-009 | manim | 105.03s -> 116.73s (11.71s)

"But the cost surface you get is not convex. It grows local dips, and
gradient descent can settle into one that is not the true minimum, with
nothing to tell you it happened."

A one-dimensional stand-in for the cost surface scene-008 built: several
dips, one shallow and near, one deep and far. A marker rolls downhill from
a starting point and stops in the shallow, wrong one -- gradient descent
has no way to tell it happened.
"""

import math

from manim import Create, Dot, FadeIn, MoveAlongPath, VGroup, rate_functions, DOWN, LEFT, UP

from manim_lib import ExplainerScene, plot, theme

X_START = -4.6

# A synthetic non-convex surface: one true minimum around x = 3.2, one
# shallower local dip around x = -2.0, positioned so a descent starting
# from the left settles in the shallow one.
_TRUE_MIN, _TRUE_DEPTH = 3.2, 0.15
_LOCAL_MIN, _LOCAL_DEPTH = -2.0, 0.55


def cost(x: float) -> float:
    return (
        1.35
        + 0.55 * math.exp(-((x - _LOCAL_MIN) ** 2) / (2 * _LOCAL_DEPTH))
        * -1.0
        + 0.95 * math.exp(-((x - _TRUE_MIN) ** 2) / (2 * _TRUE_DEPTH)) * -1.0
        + 0.010 * (x + 1.0) ** 2
    )


def cost_grad(x: float, h: float = 1e-3) -> float:
    return (cost(x + h) - cost(x - h)) / (2 * h)


def descent_path(x0: float, lr: float, steps: int) -> list[float]:
    xs = [x0]
    x = x0
    for _ in range(steps):
        x -= lr * cost_grad(x)
        xs.append(x)
    return xs


class Scene009(ExplainerScene):
    def construct(self):
        ax = plot.axes(self, x_range=[-6, 6, 2], y_range=[0.0, 1.8, 0.5],
                        width_frac=0.76, height_frac=0.58)
        ax.shift(DOWN * self.fh * 0.02)
        x_label, y_label = plot.names(ax, "model weight", "cost")

        self.play(FadeIn(ax), FadeIn(x_label), FadeIn(y_label), run_time=self.until(0.8))

        # 'not convex' -- the bumpy curve draws in.
        curve = ax.plot(cost, x_range=[-5.8, 5.8], color=theme.WARNING,
                         stroke_width=theme.STROKE)
        self.play(Create(curve), run_time=self.until(1.62))

        not_convex = theme.label("not convex", theme.SIZE_LABEL, theme.WARNING)
        not_convex.next_to(ax, UP, buff=0.2).shift(LEFT * self.fw * 0.18)
        self.play(FadeIn(not_convex), run_time=self.until(2.6))

        marker = Dot(ax.c2p(X_START, cost(X_START)), radius=0.1, color=theme.ACCENT_2)
        self.play(FadeIn(marker, scale=0.4), run_time=self.until(3.3))

        # 'local dips' -- the marker rolls downhill.
        xs = descent_path(X_START, 3.4, 7)
        trail = VGroup()
        n_steps = len(xs) - 1

        prev_t = self.elapsed()
        remaining_budget = 7.94 - prev_t
        weights = [1.0] * n_steps
        w_sum = sum(weights)
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            leg = ax.plot(cost, x_range=[min(a, b), max(a, b)],
                          color=theme.ACCENT_2, stroke_width=theme.STROKE + 1.0)
            marker_target = ax.c2p(b, cost(b))
            t_target = prev_t + remaining_budget * (weights[i] / w_sum)
            self.play(
                MoveAlongPath(marker, leg, rate_func=rate_functions.ease_in_out_sine),
                Create(leg),
                run_time=self.until(t_target),
            )
            marker.move_to(marker_target)
            trail.add(leg)
            prev_t = self.elapsed()

        local_label = theme.label("a local dip, not the true minimum",
                                   theme.SIZE_LABEL, theme.DANGER)
        local_label.next_to(marker, UP, buff=0.35)
        self.play(FadeIn(local_label), run_time=self.until(9.0))

        true_marker = Dot(ax.c2p(_TRUE_MIN, cost(_TRUE_MIN)), radius=0.08,
                          color=theme.TEXT_MUTED)
        true_label = theme.label("true minimum", theme.SIZE_AXIS, theme.TEXT_MUTED)
        true_label.next_to(true_marker, DOWN, buff=0.3)
        self.play(FadeIn(true_marker), FadeIn(true_label), run_time=self.until(10.4))

        self.hold()
