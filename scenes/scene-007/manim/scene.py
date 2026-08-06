"""
scene-007 | manim | 74.58s -> 90.00s (15.42s)

"You could clip the output at zero and one, but then the function is
flat in those regions, and a flat function has no slope, and an
optimiser that follows slopes now has nothing to follow. You would be
fixing the output by breaking the training."

Continues straight from scenes 004 and 006: the same naive line, on the
same axes and dots (manim_lib.logistic), transforms into its clipped
version -- flat at 0 and 1 -- and the flat regions are marked with a
zero-slope indicator.
"""

from manim import UP, DashedLine, FadeIn, Line, ReplacementTransform, VGroup

from manim_lib import ExplainerScene, logistic, theme

CLIP_LOW, CLIP_HIGH = 0.0, 1.0


class Scene007(ExplainerScene):
    def construct(self):
        ax = logistic.prob_axes(self)
        x_label, y_label = logistic.prob_axis_labels(ax)
        dots = logistic.binary_dots(ax)
        line = logistic.naive_line(ax)

        w, b = logistic._LINE_W, logistic._LINE_B
        x_at_high = (CLIP_HIGH - b) / w  # where the line crosses y = 1
        x_at_low = (CLIP_LOW - b) / w    # where the line crosses y = 0

        self.play(FadeIn(ax), FadeIn(x_label), FadeIn(y_label), run_time=self.until(0.15))
        self.play(FadeIn(dots), FadeIn(line), run_time=self.until(0.33))

        # 'clip the output' lands at scene-local 0.33s -- effectively the
        # scene's opening beat, so the overshooting ends bend flat almost
        # immediately.
        flat_left = Line(
            ax.c2p(logistic.X_MIN, CLIP_HIGH), ax.c2p(x_at_high, CLIP_HIGH),
            color=theme.WARNING, stroke_width=theme.STROKE,
        )
        middle = Line(
            ax.c2p(x_at_high, CLIP_HIGH), ax.c2p(x_at_low, CLIP_LOW),
            color=theme.ACCENT_2, stroke_width=theme.STROKE,
        )
        flat_right = Line(
            ax.c2p(x_at_low, CLIP_LOW), ax.c2p(logistic.X_MAX, CLIP_LOW),
            color=theme.WARNING, stroke_width=theme.STROKE,
        )
        clipped = VGroup(flat_left, middle, flat_right)

        self.play(ReplacementTransform(line, clipped), run_time=self.until(2.6))

        # Warning-coloured flat regions hold on screen so the failure reads
        # before the slope indicator lands on 'no slope' at 6.50s.
        self.wait_until(4.5)

        mid_x = (x_at_low + logistic.X_MAX) / 2
        slope_tick = DashedLine(
            ax.c2p(x_at_low, CLIP_LOW),
            ax.c2p(logistic.X_MAX, CLIP_LOW),
            color=theme.TEXT_DIM,
            stroke_width=theme.STROKE_THIN,
            dash_length=0.08,
        )
        slope_cap = theme.label("slope = 0", theme.SIZE_LABEL, theme.TEXT_DIM)
        slope_cap.next_to(ax.c2p(mid_x, CLIP_LOW), UP, buff=0.28)

        # 'no slope' lands at scene-local 6.50s.
        self.play(FadeIn(slope_tick), FadeIn(slope_cap), run_time=self.until(6.50))

        self.hold()
