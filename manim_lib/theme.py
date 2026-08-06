"""
Manim side of guidelines/color_palette.md and guidelines/typography.md.

Manim's own defaults (WHITE, BLUE, YELLOW) are not in the palette and are
never used. Everything a Manim scene draws comes from here, so a graph
rendered by Manim sits on the same palette as the Remotion panel beside it.
"""

from __future__ import annotations

from manim import ManimColor

# --- guidelines/color_palette.md -------------------------------------------

BG = ManimColor("#0B0D12")
PANEL = ManimColor("#151923")
BORDER = ManimColor("#232A38")

TEXT = ManimColor("#F5F7FA")
TEXT_DIM = ManimColor("#AAB2C0")
TEXT_MUTED = ManimColor("#6B7484")

ACCENT = ManimColor("#6C8CFF")
ACCENT_2 = ManimColor("#52D3A5")

SUCCESS = ManimColor("#52D3A5")
WARNING = ManimColor("#F5B851")
DANGER = ManimColor("#F26B6B")

SERIES = [
    ManimColor("#6C8CFF"),
    ManimColor("#52D3A5"),
    ManimColor("#F5B851"),
    ManimColor("#F26B6B"),
    ManimColor("#B98CFF"),
]

# --- guidelines/typography.md ----------------------------------------------
# Manim's font_size is measured against its 8-unit frame height, not against
# output pixels. Manim's own defaults (48) are sized for dense mathematical
# plates, not for a 1080p explainer -- at 48 a hero equation renders about
# 70px tall, which fails the 24px floor's intent by a wide margin once you
# account for how much of the frame it should command.
#
# These are calibrated so a hero equation stands roughly 230px tall at 1080p
# and body labels land near the Remotion scale in typography.md. Because
# font_size is relative to frame height, and mixed-scene regions are cropped
# horizontally only, the same numbers hold in both full-frame and split
# scenes.

FONT = "Inter"
MONO = "JetBrains Mono"

SIZE_TITLE = 84
SIZE_HEADING = 64
SIZE_BODY = 48
SIZE_LABEL = 40
SIZE_AXIS = 30      # axis names: present but never competing with the plot
SIZE_MATH = 140
SIZE_MATH_SMALL = 90

# --- guidelines/animation_rules.md -----------------------------------------

FAST = 0.4
NORMAL = 0.7
SLOW = 1.1

STROKE = 4.0
STROKE_THIN = 2.5


def label(text: str, size: int = SIZE_LABEL, color: ManimColor = TEXT_DIM):
    """Palette- and typography-compliant plain text."""
    from manim import Text
    return Text(text, font=FONT, font_size=size, color=color, weight="MEDIUM")


def heading(text: str, size: int = SIZE_HEADING, color: ManimColor = TEXT):
    from manim import Text
    return Text(text, font=FONT, font_size=size, color=color, weight="SEMIBOLD")


def math(expr: str, size: int = SIZE_MATH, color: ManimColor = TEXT):
    from manim import MathTex
    return MathTex(expr, font_size=size, color=color)


def math_parts(*parts: str, size: int = SIZE_MATH, color: ManimColor = TEXT):
    """
    A multi-part equation whose pieces can be revealed separately.

    Scenes assemble equations term by term on the words that name each
    term, so they need the parts addressable rather than one glyph run.
    """
    from manim import MathTex
    return MathTex(*parts, font_size=size, color=color)


def chip(text: str, tone: ManimColor | None = None, lit: bool = True,
         size: int = SIZE_LABEL):
    """
    A bordered label. The video's unit of "one feature", and the Manim
    counterpart of Chip in remotion/src/components/explainer.tsx -- scenes
    005 and 025 hand the same row of chips back and forth between the two
    engines, so they have to look the same in both.
    """
    from manim import RoundedRectangle, VGroup

    accent = tone or ACCENT
    body = label(text, size, TEXT if lit else TEXT_DIM)
    box = RoundedRectangle(
        width=body.width + 0.60,
        height=body.height + 0.46,
        corner_radius=0.14,
        color=accent if lit else BORDER,
        stroke_width=STROKE_THIN,
        fill_color=accent,
        fill_opacity=0.10 if lit else 0.0,
    )
    box.move_to(body)
    return VGroup(box, body)
