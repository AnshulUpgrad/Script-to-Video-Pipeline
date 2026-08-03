"""
Base class for every generated Manim scene.

Two jobs:

1. Duration contract. A Manim scene's length is normally whatever its
   animations happen to add up to. Here it must match the narration
   segment exactly, because Remotion has already reserved a frame range
   for it. Each scene reads its own scenes/scene-XXX/scene.json, and
   hold() pads the tail so the rendered asset lands on the planned
   duration. Overruns are reported loudly rather than silently clipped.

2. Geometry. Full-frame scenes render 16:9. Mixed scenes render only
   their region of the frame, so the pixel aspect is not 16:9 and Manim's
   frame_width changes underneath. Scenes therefore lay out against
   self.fw / self.fh instead of hardcoded coordinates.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from manim import Scene, config

from . import theme

ROOT = Path(__file__).resolve().parent.parent


class ExplainerScene(Scene):
    """Duration-aware, palette-aware Manim scene."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.plan = self._load_plan()
        self.target_duration = float(self.plan["duration"]) if self.plan else None

    def _load_plan(self) -> dict | None:
        m = re.match(r"Scene(\d{3})$", type(self).__name__)
        if not m:
            return None
        path = ROOT / "scenes" / f"scene-{m.group(1)}" / "scene.json"
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    # --- geometry ----------------------------------------------------------

    @property
    def fw(self) -> float:
        """Frame width in Manim units (varies for mixed-scene regions)."""
        return config.frame_width

    @property
    def fh(self) -> float:
        return config.frame_height

    def safe(self, fraction: float = 0.92) -> tuple[float, float]:
        """Usable width/height inside the margins from layout_rules.md."""
        return self.fw * fraction, self.fh * fraction

    # --- duration contract -------------------------------------------------

    def elapsed(self) -> float:
        return float(self.renderer.time)

    def hold(self, minimum: float = 0.3) -> None:
        """Pad the tail so the asset lands exactly on the planned duration."""
        if self.target_duration is None:
            self.wait(minimum)
            return

        # Overshoot by a couple of frames. Remotion has reserved an exact
        # frame range; a slightly long asset gets clipped invisibly, while a
        # slightly short one leaves a visible hole at the end of the scene.
        remaining = self.target_duration - self.elapsed() + 2.0 / config.frame_rate
        if remaining > 0.001:
            self.wait(remaining)
        elif remaining < -0.05:
            print(
                f"[duration] {type(self).__name__} overran its segment by "
                f"{-remaining:.2f}s (planned {self.target_duration:.2f}s, "
                f"animated {self.elapsed():.2f}s). Remotion will clip the tail; "
                f"shorten the animation or re-segment."
            )

    def budget(self, *weights: float) -> list[float]:
        """
        Split the segment duration across animation steps by weight,
        reserving a short hold at the end.

            a, b, c = self.budget(1, 2, 1)

        Every self.play() in the scene must draw its run_time from one call
        to this. Mixing budgeted run_times with hardcoded ones is what
        makes a scene overrun its segment.
        """
        total = (self.target_duration or 4.0) - 0.45
        s = sum(weights) or 1.0
        return [max(0.18, total * w / s) for w in weights]

    def fit(self, times: list[float], budget: float,
            floor: float | None = None) -> list[float]:
        """
        Scale a list of run_times to fit a budget without letting any of
        them fall below one frame.

        Needed where step count is driven by the maths rather than chosen:
        geometric descent produces steps that shrink toward zero, and
        clamping each to a minimum silently inflates the total.
        """
        floor = floor if floor is not None else 1.0 / config.frame_rate
        clamped = [max(floor, t) for t in times]
        total = sum(clamped)
        if total <= budget or total <= 0:
            return clamped

        # Only the headroom above the floor can be compressed.
        slack = total - floor * len(clamped)
        want = max(0.0, budget - floor * len(clamped))
        k = (want / slack) if slack > 0 else 0.0
        return [floor + (t - floor) * k for t in clamped]

    # --- shared furniture --------------------------------------------------

    def loss_axes(self, x_span: float = 3.4, width_frac: float = 0.82,
                  height_frac: float = 0.6):
        """
        The loss landscape used by scenes 004, 005, 007 and 008.

        Deliberately identical framing across those scenes so the curve
        reads as one continuous object the whole video refers back to.
        """
        from manim import Axes

        axes = Axes(
            x_range=[-x_span, x_span, 1],
            y_range=[0, 6, 2],
            x_length=self.fw * width_frac,
            y_length=self.fh * height_frac,
            axis_config={
                "color": theme.BORDER,
                "stroke_width": theme.STROKE_THIN,
                "include_ticks": False,
                "include_tip": False,
            },
        )

        # The weight axis is symmetric about zero, so Manim draws the loss
        # axis straight up the middle of the plot, where it reads as a stray
        # line cutting through the curve. The baseline alone carries the
        # framing; the vertical is only noise here.
        axes.get_y_axis().set_opacity(0)

        return axes

    @staticmethod
    def loss(x: float) -> float:
        """f(w) = 0.45 w^2 + 0.5 -- steep flanks, a readable basin."""
        return 0.45 * x * x + 0.5

    @staticmethod
    def loss_grad(x: float) -> float:
        return 0.9 * x

    def descent_path(self, x0: float, lr: float, steps: int) -> list[float]:
        """Real gradient descent iterates, not a hand-drawn approximation."""
        xs = [x0]
        x = x0
        for _ in range(steps):
            x = x - lr * self.loss_grad(x)
            xs.append(x)
        return xs

    def curve(self, axes, x_span: float = 3.4, color=None):
        return axes.plot(
            self.loss,
            x_range=[-x_span, x_span],
            color=color or theme.ACCENT,
            stroke_width=theme.STROKE,
        )
