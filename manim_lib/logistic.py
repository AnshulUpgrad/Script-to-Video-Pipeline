"""
The used-car classification dataset and sigmoid/logit figures, shared by
every logistic-regression scene.

Reuses the same 140 cars and the same kilometres feature from cars.py --
this video is explicit that it is the same data, only the target has
changed. Rather than an independent synthetic dataset, the binary "sold
within 30 days" outcome is derived deterministically from each car's
existing price residual, so cars that sold above the fitted price line
(a good deal) are more likely to have sold quickly. That keeps every
number the narration quotes true by construction instead of hand-picked.

Scenes 004 through 043 all touch some part of this: the raw 0/1 scatter,
the failed line fit, the sigmoid curve, the logit transform, the decision
boundary. They must agree exactly on axes and points, so all of it lives
here once.
"""

from __future__ import annotations

import math
import random

from manim import Axes, Dot, Line, VGroup, DOWN, LEFT, RIGHT, UP

from . import cars, theme

# --- the binary target -----------------------------------------------------

# Kilometres are already in cars.POINTS as (km, price). Derive "sold within
# 30 days" from how good a deal the car was (negative residual = underpriced
# relative to the fitted line = sells fast), plus noise, so the boundary is
# real and imperfect rather than a clean split.
_rng = random.Random(23)


def _sold_fast(km: float, price: float) -> int:
    resid = cars.residual((km, price))  # actual - predicted
    # Underpriced cars (negative residual) sell faster. Scale so the
    # logistic curve has a visible, not-instant transition across the
    # kilometres range.
    z = -resid * 2.1 - (km - cars.MEAN_X) * 0.012 + _rng.gauss(0.0, 0.9)
    p = 1.0 / (1.0 + math.exp(-z))
    return 1 if _rng.random() < p else 0


LABELS = [_sold_fast(km, price) for km, price in cars.POINTS]

#: (kilometres, 0-or-1) pairs, the raw classification data on one feature.
KM_LABEL = [(km, LABELS[i]) for i, (km, _) in enumerate(cars.POINTS)]


def _logistic_fit(points: list[tuple[float, int]], iters: int = 4000, lr: float = 0.08):
    """Plain gradient descent on binary cross entropy. No library."""
    xs = [p[0] for p in points]
    mean_x = sum(xs) / len(xs)
    std_x = (sum((x - mean_x) ** 2 for x in xs) / len(xs)) ** 0.5
    w, b = 0.0, 0.0
    n = len(points)
    for _ in range(iters):
        gw = gb = 0.0
        for x, y in points:
            xn = (x - mean_x) / std_x
            z = w * xn + b
            p = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))
            err = p - y
            gw += err * xn
            gb += err
        w -= lr * gw / n
        b -= lr * gb / n
    # Convert back from standardised x to raw kilometres: w*xn + b
    # = w*(x - mean)/std + b = (w/std)*x + (b - w*mean/std)
    w_raw = w / std_x
    b_raw = b - w * mean_x / std_x
    return w_raw, b_raw


LOGIT_W, LOGIT_B = _logistic_fit(KM_LABEL)


def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


def logit_z(km: float, w: float = LOGIT_W, b: float = LOGIT_B) -> float:
    return w * km + b


def predict_p(km: float, w: float = LOGIT_W, b: float = LOGIT_B) -> float:
    return sigmoid(logit_z(km, w, b))


#: kilometres at which p == 0.5, i.e. z == 0 -- the decision boundary.
BOUNDARY_KM = -LOGIT_B / LOGIT_W

# A bad candidate straight-line fit to the 0/1 data (least squares, not
# logistic), for the "obvious failure" scenes -- it really does run below 0
# and above 1 at the ends of the kilometres range, by construction.
_LINE_W, _LINE_B = cars.least_squares(KM_LABEL)

# --- charts ------------------------------------------------------------

X_MIN, X_MAX = cars.X_MIN, cars.X_MAX


def prob_axes(scene, width_frac: float = 0.74, height_frac: float = 0.58,
              y_min: float = -0.5, y_max: float = 1.5):
    """
    Axes for plots whose vertical axis is a probability (or a naive linear
    stand-in for one) rather than a price. y range extends past 0/1 so the
    "obvious failure" scenes can show the line escaping the box.
    """
    ax = Axes(
        x_range=[X_MIN, X_MAX, 40],
        y_range=[y_min, y_max, 0.5],
        x_length=scene.fw * width_frac,
        y_length=scene.fh * height_frac,
        axis_config={
            "color": theme.BORDER,
            "stroke_width": theme.STROKE_THIN,
            "include_ticks": False,
            "include_tip": False,
        },
    )
    ax.move_to(DOWN * scene.fh * 0.035)
    return ax


def prob_axis_labels(ax: Axes, x_text: str = "kilometres driven",
                      y_text: str = "sold within 30 days"):
    x_label = theme.label(x_text, theme.SIZE_AXIS, theme.TEXT_MUTED)
    x_label.next_to(ax.x_axis, DOWN, buff=0.30)

    y_label = theme.label(y_text, theme.SIZE_AXIS, theme.TEXT_MUTED)
    from manim import PI
    y_label.rotate(PI / 2)
    y_label.next_to(ax.y_axis, LEFT, buff=0.30)
    return x_label, y_label


def binary_dots(ax: Axes, points: list[tuple[float, int]] | None = None,
                 radius: float = 0.045, opacity: float = 0.85) -> VGroup:
    """0/1 scatter, coloured by class (sold fast vs. did not)."""
    pts = KM_LABEL if points is None else points
    return VGroup(*[
        Dot(ax.c2p(x, y), radius=radius,
            color=theme.SUCCESS if y == 1 else theme.DANGER,
            fill_opacity=opacity)
        for x, y in pts
    ])


def naive_line(ax: Axes, color=None, stroke: float | None = None,
               clip_y: tuple[float, float] | None = None) -> Line:
    """The failed straight-line fit to 0/1 data, unclipped by default so it
    visibly runs above 1 and below 0 at the ends of the range."""
    ys_range = clip_y or (ax.y_range[0], ax.y_range[1])
    xs = X_MIN, X_MAX
    pts = []
    for x in xs:
        y = _LINE_W * x + _LINE_B
        y = max(ys_range[0], min(ys_range[1], y))
        pts.append(ax.c2p(x, y))
    return Line(pts[0], pts[1], color=color or theme.WARNING,
                stroke_width=stroke or theme.STROKE)


def sigmoid_curve(ax: Axes, w: float = LOGIT_W, b: float = LOGIT_B,
                   color=None, stroke: float | None = None):
    return ax.plot(
        lambda x: predict_p(x, w, b),
        x_range=[X_MIN + 0.5, X_MAX - 0.5],
        color=color or theme.ACCENT_2,
        stroke_width=stroke or theme.STROKE,
    )


def boundary_marker(ax: Axes, color=None) -> VGroup:
    """Dashed vertical line at the decision boundary (p = 0.5)."""
    from manim import DashedLine
    top = ax.c2p(BOUNDARY_KM, ax.y_range[1])
    bot = ax.c2p(BOUNDARY_KM, ax.y_range[0])
    line_ = DashedLine(bot, top, color=color or theme.TEXT_DIM,
                        stroke_width=theme.STROKE_THIN, dash_length=0.10)
    return VGroup(line_)


def threshold_line(ax: Axes, y: float = 0.5, color=None) -> Line:
    left = ax.c2p(ax.x_range[0], y)
    right = ax.c2p(ax.x_range[1], y)
    return Line(left, right, color=color or theme.TEXT_MUTED,
                stroke_width=theme.STROKE_THIN)


# --- generic sigmoid-in-z-space (for the pure-math scenes) -----------------

def z_axes(scene, x_range=(-6, 6, 2), y_range=(-0.2, 1.2, 0.5),
           width_frac: float = 0.7, height_frac: float = 0.55):
    """Axes over abstract z (not kilometres), for the sigmoid/logit algebra
    scenes that reason about z directly rather than about a specific car."""
    ax = Axes(
        x_range=list(x_range),
        y_range=list(y_range),
        x_length=scene.fw * width_frac,
        y_length=scene.fh * height_frac,
        axis_config={
            "color": theme.BORDER,
            "stroke_width": theme.STROKE_THIN,
            "include_ticks": False,
            "include_tip": False,
        },
    )
    ax.move_to(DOWN * scene.fh * 0.03)
    return ax


def z_axis_labels(ax: Axes, x_text: str = "z", y_text: str = "p"):
    x_label = theme.label(x_text, theme.SIZE_AXIS, theme.TEXT_MUTED)
    x_label.next_to(ax.x_axis, DOWN, buff=0.25)
    y_label = theme.label(y_text, theme.SIZE_AXIS, theme.TEXT_MUTED)
    y_label.next_to(ax.y_axis, UP, buff=0.20)
    return x_label, y_label


def abstract_sigmoid(ax: Axes, color=None, stroke: float | None = None):
    return ax.plot(
        lambda z: 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z)))),
        x_range=[ax.x_range[0] + 0.1, ax.x_range[1] - 0.1],
        color=color or theme.ACCENT_2,
        stroke_width=stroke or theme.STROKE,
    )
