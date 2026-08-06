"""
The subspace-and-projection picture, shared by the geometry act.

Scenes 036 through 043, plus 056 and 058, all draw the same figure: a flat
span with a target vector pointing out of it and a perpendicular dropped
onto it. Like the car chart, it has to be the same figure every time or
the cuts between those scenes will not read as one continuous diagram.

Drawn as a 2D oblique projection rather than with ThreeDScene. Three
reasons. Flat polygons match the palette rule against gradients and
shading; the same figure then composites identically in full-frame and
split scenes; and the depth axis can be chosen so that the out-of-span
direction lands exactly vertical on screen, which is what makes "drop a
perpendicular" look like dropping a perpendicular.

Coordinates are (a, b, c): a and b run inside the span, c runs out of it.
"""

from __future__ import annotations

import numpy as np
from manim import (
    Arrow, DashedLine, Dot, Line, Polygon, VGroup, VMobject, ORIGIN, DOWN,
)

from . import theme

# Screen directions for the three coordinate axes. The out-of-span axis is
# exactly vertical on purpose -- see the module docstring.
E1 = np.array([1.00, -0.20, 0.0])
E2 = np.array([0.62, 0.36, 0.0])
E3 = np.array([0.00, 1.00, 0.0])

#: Where the target vector sits. Scenes 039 to 043, 056 and 058 all draw it
#: here, so the figure is continuous across every cut in the geometry act.
TARGET = (0.85, 0.60, 1.55)

#: The same vector rotated further out of the span, for the failure case
#: in scene-043.
TARGET_FAR = (0.42, 0.30, 2.30)


class SpaceView:
    """One consistent placement of the figure inside a frame."""

    def __init__(self, scene, scale: float | None = None, origin=None):
        self.scale = scale if scale is not None else scene.fh * 0.215
        self.origin = ORIGIN + DOWN * scene.fh * 0.06 if origin is None else origin

    # --- coordinates -------------------------------------------------------

    def p(self, a: float, b: float = 0.0, c: float = 0.0) -> np.ndarray:
        return self.origin + self.scale * (a * E1 + b * E2 + c * E3)

    def foot(self, tip: tuple[float, float, float]) -> np.ndarray:
        """Where a point's perpendicular meets the span: its c set to zero."""
        a, b, _ = tip
        return self.p(a, b, 0.0)

    # --- the span ----------------------------------------------------------

    def span(self, a_half: float = 1.75, b_half: float = 1.35,
             color=None, fill_opacity: float = 0.16) -> Polygon:
        c = color or theme.ACCENT
        poly = Polygon(
            self.p(-a_half, -b_half), self.p(a_half, -b_half),
            self.p(a_half, b_half), self.p(-a_half, b_half),
            color=c, stroke_width=theme.STROKE_THIN,
        )
        poly.set_fill(c, opacity=fill_opacity)
        return poly

    def basis(self, a: float = 1.25, b: float = 1.05, tones=None) -> VGroup:
        """
        The two feature vectors that span the plane.

        Muted by default. In most of the act they are scaffolding -- what
        carries meaning is the target, the perpendicular and the
        projection, and giving the basis its own accents both breaks the
        two-accent rule in colour_palette.md and puts a feature vector in
        the same green as the projection. Scenes where the basis is itself
        the subject (037, 056) pass their own colours.
        """
        first, second = tones or (theme.TEXT_MUTED, theme.TEXT_MUTED)
        return VGroup(
            Arrow(self.origin, self.p(a, 0, 0), buff=0,
                  color=first, stroke_width=theme.STROKE_THIN,
                  max_tip_length_to_length_ratio=0.13),
            Arrow(self.origin, self.p(0, b, 0), buff=0,
                  color=second, stroke_width=theme.STROKE_THIN,
                  max_tip_length_to_length_ratio=0.13),
        )

    # --- the target and its projection --------------------------------------

    def vector(self, tip: tuple[float, float, float], color=None) -> Arrow:
        return Arrow(self.origin, self.p(*tip), buff=0,
                     color=color or theme.SERIES[3],
                     stroke_width=theme.STROKE,
                     max_tip_length_to_length_ratio=0.12)

    def perpendicular(self, tip: tuple[float, float, float],
                      color=None, dashed: bool = True):
        start, end = self.p(*tip), self.foot(tip)
        if dashed:
            return DashedLine(start, end, color=color or theme.WARNING,
                              stroke_width=theme.STROKE_THIN, dash_length=0.12)
        return Line(start, end, color=color or theme.WARNING,
                    stroke_width=theme.STROKE)

    def projection(self, tip: tuple[float, float, float], color=None) -> Arrow:
        a, b, _ = tip
        return Arrow(self.origin, self.p(a, b, 0.0), buff=0,
                     color=color or theme.ACCENT_2,
                     stroke_width=theme.STROKE,
                     max_tip_length_to_length_ratio=0.12)

    def foot_dot(self, tip: tuple[float, float, float], color=None) -> Dot:
        return Dot(self.foot(tip), radius=0.075,
                   color=color or theme.ACCENT_2, fill_opacity=1.0)

    def figure(self, tip: tuple[float, float, float] = TARGET) -> dict:
        """
        The finished construction from scene-041, as named parts.

        Scenes 042, 043, 056 and 058 all open on it and highlight different
        pieces. Built here so they cannot drift apart: the figure has to be
        identical at every one of those cuts.
        """
        plane = self.span()
        plane.set_z_index(-1)
        return {
            "plane": plane,
            "basis": self.basis(),
            "target": self.vector(tip),
            "perpendicular": self.perpendicular(tip),
            "corner": self.right_angle(tip),
            "projection": self.projection(tip),
            "foot": self.foot_dot(tip),
        }

    def right_angle(self, tip: tuple[float, float, float],
                    size: float = 0.26, color=None) -> VMobject:
        """
        The square corner where the perpendicular meets the span. Built from
        the two directions that actually meet there -- straight up, and the
        in-plane direction back toward the origin -- so it stays correct
        wherever the target vector is placed.
        """
        f = self.foot(tip)
        up = E3 * size * self.scale * 0.55

        along = f - self.origin
        norm = float(np.linalg.norm(along))
        inward = -along / norm * size * self.scale * 0.55 if norm > 1e-6 else E1 * size

        marker = VMobject(color=color or theme.WARNING,
                          stroke_width=theme.STROKE_THIN)
        marker.set_points_as_corners([f + up, f + up + inward, f + inward])
        return marker
