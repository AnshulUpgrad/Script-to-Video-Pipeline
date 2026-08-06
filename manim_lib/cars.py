"""
The used-car chart, shared by every scene that draws it.

Scenes 005 through 023 and 049 through 054 all show the same data. They
have to agree exactly: the same cloud, in the same axes, at the same
position in frame, with the same fitted line. If each scene generated its
own points the cuts between them would flicker and the video would stop
reading as one continuous chart.

So the dataset is generated once, here, from a fixed seed, and the fit is
real least squares over those points rather than a hand-drawn line. The
numbers the narration quotes are made true by construction:
HIGHLIGHT is placed at the kilometres where the fitted line predicts
exactly 3.60 lakh, and its price is exactly 4.00 lakh, so the gap the
narration calls forty thousand really is forty thousand.

Units on screen: x is thousands of kilometres, y is lakh rupees. Both
axes are labelled, so the viewer never sees the raw numbers.
"""

from __future__ import annotations

import random

from manim import (
    Axes, DashedLine, Dot, Line, Square, VGroup, DOWN, LEFT, RIGHT, UP,
)

from . import theme

# --- the dataset -----------------------------------------------------------

N_CARS = 140
X_MIN, X_MAX = 0.0, 160.0
Y_MIN, Y_MAX = 0.0, 9.0

_W_TRUE, _B_TRUE = -0.0345, 8.05
_NOISE = 0.52


def _generate() -> list[tuple[float, float]]:
    rng = random.Random(7)
    points = []
    for _ in range(N_CARS):
        x = rng.uniform(9.0, 151.0)
        y = _B_TRUE + _W_TRUE * x + rng.gauss(0.0, _NOISE)
        points.append((x, max(0.75, min(8.6, y))))
    return points


def least_squares(points: list[tuple[float, float]]) -> tuple[float, float]:
    """Ordinary least squares slope and intercept. No library, no fudging."""
    n = len(points)
    mx = sum(p[0] for p in points) / n
    my = sum(p[1] for p in points) / n
    sxy = sum((p[0] - mx) * (p[1] - my) for p in points)
    sxx = sum((p[0] - mx) ** 2 for p in points)
    w = sxy / sxx
    return w, my - w * mx


POINTS = _generate()
W, B = least_squares(POINTS)

MEAN_X = sum(p[0] for p in POINTS) / len(POINTS)
MEAN_Y = sum(p[1] for p in POINTS) / len(POINTS)

# The car the narration follows. Its kilometres are chosen so the fitted
# line predicts 3.60 exactly; its price is 4.00. The gap is 0.40 by
# construction, which is the forty thousand rupees the narration quotes.
HIGHLIGHT_X = (3.60 - B) / W
HIGHLIGHT_Y = 4.00
HIGHLIGHT_PRED = 3.60

# Sales made for reasons outside the four features (scenes 049, 050).
OUTLIERS = [(46.0, 1.55), (63.0, 1.15)]

# Age in years for the same cars, for the collinearity scenes (053, 054).
# Generated from each car's kilometres rather than independently, because
# the whole point of those scenes is that the two features are not
# independent: older cars have usually been driven more.
AGE_PER_1000KM = 1.0 / 15.5
AGE_SPREAD = 0.55


def _ages() -> list[float]:
    rng = random.Random(11)
    return [
        max(0.4, min(12.0, x * AGE_PER_1000KM + rng.gauss(0.0, AGE_SPREAD)))
        for x, _ in POINTS
    ]


AGES = _ages()

#: (age in years, kilometres) for every car, as scenes 053 and 054 plot it.
AGE_KM = [(age, x) for age, (x, _) in zip(AGES, POINTS)]


def predict(x: float, w: float = W, b: float = B) -> float:
    return w * x + b


def residual(point: tuple[float, float], w: float = W, b: float = B) -> float:
    return point[1] - predict(point[0], w, b)


# --- the chart -------------------------------------------------------------

def axes(scene, width_frac: float = 0.74, height_frac: float = 0.58) -> Axes:
    """
    The canonical framing. Every chart scene calls this with the defaults
    so the axes land on the same pixels in every cut.

    Sized against scene.fw / scene.fh rather than constants, because a
    mixed scene renders only its 60% region and Manim's frame_width is
    smaller there.
    """
    ax = Axes(
        x_range=[X_MIN, X_MAX, 40],
        y_range=[Y_MIN, Y_MAX, 2],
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


def axis_labels(ax: Axes, x_text: str = "kilometres driven",
                y_text: str = "selling price") -> tuple:
    """Axis names, always smaller than the plot content (layout_rules.md)."""
    from manim import PI

    x_label = theme.label(x_text, theme.SIZE_AXIS, theme.TEXT_MUTED)
    x_label.next_to(ax.x_axis, DOWN, buff=0.30)

    y_label = theme.label(y_text, theme.SIZE_AXIS, theme.TEXT_MUTED)
    y_label.rotate(PI / 2)
    y_label.next_to(ax.y_axis, LEFT, buff=0.30)

    return x_label, y_label


#: Index of each addressable term in model_equation().
EQ_PRICE, EQ_EQUALS, EQ_W, EQ_TIMES, EQ_KM, EQ_PLUS, EQ_B = range(7)


def model_equation(scene):
    """
    price = w x kilometres + b, in the one position scenes 007, 008 and 009
    all place it. Those scenes cut straight into each other, so the equation
    must not move between them.
    """
    eq = theme.math_parts(
        r"\text{price}", "=", "w", r"\,\times\,", r"\text{kilometres}", "+", "b",
        size=theme.SIZE_MATH_SMALL,
    )
    eq[EQ_W].set_color(theme.ACCENT_2)
    eq[EQ_B].set_color(theme.ACCENT_2)
    if eq.width > scene.fw * 0.86:
        eq.scale_to_fit_width(scene.fw * 0.86)
    eq.move_to(UP * scene.fh * 0.38)
    return eq


def dots(ax: Axes, points: list[tuple[float, float]] | None = None,
         color=None, radius: float = 0.045, opacity: float = 0.85) -> VGroup:
    pts = POINTS if points is None else points
    return VGroup(*[
        Dot(ax.c2p(x, y), radius=radius,
            color=color or theme.SERIES[0], fill_opacity=opacity)
        for x, y in pts
    ])


def line(ax: Axes, w: float = W, b: float = B, color=None,
         stroke: float | None = None) -> Line:
    """The fitted line, clipped to the plot rectangle."""
    xs = X_MIN, X_MAX
    ys = [predict(x, w, b) for x in xs]

    # Clip to the visible y range so a steep candidate line cannot run off
    # the plot and past the axis labels.
    pts = []
    for x, y in zip(xs, ys):
        if y > Y_MAX:
            x, y = (Y_MAX - b) / w, Y_MAX
        elif y < Y_MIN:
            x, y = (Y_MIN - b) / w, Y_MIN
        pts.append(ax.c2p(x, y))

    return Line(pts[0], pts[1],
                color=color or theme.ACCENT_2,
                stroke_width=stroke or theme.STROKE)


def residual_lines(ax: Axes, w: float = W, b: float = B,
                   points: list[tuple[float, float]] | None = None,
                   color=None, stroke: float = 2.0) -> VGroup:
    pts = POINTS if points is None else points
    return VGroup(*[
        Line(ax.c2p(x, y), ax.c2p(x, predict(x, w, b)),
             color=color or theme.WARNING, stroke_width=stroke)
        for x, y in pts
    ])


def residual_squares(ax: Axes, w: float = W, b: float = B,
                     points: list[tuple[float, float]] | None = None,
                     color=None, opacity: float = 0.20) -> VGroup:
    """
    A literal square standing on each residual, with the residual as its
    side. Squares are drawn in screen units from the y-axis scale, so the
    areas on screen really are proportional to the squared error.
    """
    pts = POINTS if points is None else points
    unit = abs(ax.c2p(0, 1)[1] - ax.c2p(0, 0)[1])
    group = VGroup()

    for x, y in pts:
        r = y - predict(x, w, b)
        side = abs(r) * unit
        if side < 0.01:
            continue
        sq = Square(side_length=side,
                    color=color or theme.WARNING,
                    fill_color=color or theme.WARNING,
                    fill_opacity=opacity,
                    stroke_width=1.2)
        # Stand the square on the residual segment, opening to the right.
        top = max(y, predict(x, w, b))
        sq.move_to(ax.c2p(x, top) + DOWN * side / 2 + RIGHT * side / 2)
        group.add(sq)

    return group


#: Height of a column vector as a fraction of the frame. Scenes 033, 034
#: and 035 cut straight into each other, so the vector must not resize.
VECTOR_HEIGHT_FRAC = 0.55


def column_vector(symbol: str, values, shown: int = 5, decimals: int = 2,
                  size: int | None = None, color=None):
    """
    One column of the table, as a tall bracketed vector.

    Scenes 033 to 036 pass the target and the feature columns through this
    so all three are built the same way and stand at the same height -- the
    geometry only reads if the vectors are visibly the same kind of object.
    """
    rows = r"\\".join(f"{v:.{decimals}f}" for v in list(values)[:shown])
    return theme.math(
        rf"\mathbf{{{symbol}}} = \begin{{bmatrix}} {rows} \\ \vdots \end{{bmatrix}}",
        size if size is not None else theme.SIZE_MATH_SMALL,
        color if color is not None else theme.TEXT,
    )


def true_curve(ax: Axes):
    """
    The curved depreciation the straight line cannot represent: most of the
    value gone early, then a long flat tail (scene 011).
    """
    import math

    return ax.plot(
        lambda x: 2.35 + 5.75 * math.exp(-x / 42.0),
        x_range=[X_MIN + 0.5, X_MAX - 0.5],
        color=theme.SERIES[4],
        stroke_width=theme.STROKE,
    )


def guide(ax: Axes, start: tuple[float, float], end: tuple[float, float],
          color=None) -> DashedLine:
    return DashedLine(
        ax.c2p(*start), ax.c2p(*end),
        color=color or theme.BORDER,
        stroke_width=theme.STROKE_THIN,
        dash_length=0.10,
    )
