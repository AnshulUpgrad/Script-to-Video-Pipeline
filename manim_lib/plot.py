"""
Generic axes for the scenes that plot something other than the car data.

manim_lib/cars.py owns the one framing the car chart uses everywhere. Three
scenes plot different quantities -- cost against feature count (030), a
noise distribution (046), and kilometres against age (053) -- and they
should still look like the same video, so the axis styling lives in one
place rather than being retyped with slightly different stroke widths each
time.
"""

from __future__ import annotations

from manim import Axes, DOWN, LEFT, PI

from . import theme


def axes(scene, x_range: list[float], y_range: list[float],
         width_frac: float = 0.72, height_frac: float = 0.56,
         shift=None) -> Axes:
    ax = Axes(
        x_range=x_range,
        y_range=y_range,
        x_length=scene.fw * width_frac,
        y_length=scene.fh * height_frac,
        axis_config={
            "color": theme.BORDER,
            "stroke_width": theme.STROKE_THIN,
            "include_ticks": False,
            "include_tip": False,
        },
    )
    if shift is not None:
        ax.move_to(shift)
    return ax


def names(ax: Axes, x_text: str, y_text: str) -> tuple:
    """Axis names, always smaller than the plot content (layout_rules.md)."""
    x_label = theme.label(x_text, theme.SIZE_AXIS, theme.TEXT_MUTED)
    x_label.next_to(ax.x_axis, DOWN, buff=0.30)

    y_label = theme.label(y_text, theme.SIZE_AXIS, theme.TEXT_MUTED)
    y_label.rotate(PI / 2)
    y_label.next_to(ax.y_axis, LEFT, buff=0.30)

    return x_label, y_label
