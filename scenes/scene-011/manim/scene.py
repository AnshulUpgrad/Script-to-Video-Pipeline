"""
scene-011 | manim | 133.86s -> 149.67s (15.81s)

"Here is the reframe. This is a mismatch of ranges. A probability is
trapped between zero and one. A straight line runs across every real
number there is. You cannot set those two things equal and expect it to
work."

Two number lines, stacked: a short [0, 1] segment above a full real line
that runs off both edges of frame. An equals sign between them draws in,
then is crossed out -- the two ranges cannot be set equal.
"""

from manim import Create, DashedLine, FadeIn, Line, Tex, Write, DOWN, LEFT, RIGHT, UP

from manim_lib import ExplainerScene, theme


class Scene011(ExplainerScene):
    def construct(self):
        seg_y = UP * self.fh * 0.22
        line_y = DOWN * self.fh * 0.20

        # The bounded probability segment.
        seg = Line(LEFT * self.fw * 0.16, RIGHT * self.fw * 0.16, color=theme.ACCENT_2,
                   stroke_width=theme.STROKE + 1.0)
        seg.move_to(seg_y)
        seg_left_tick = Line(seg.get_left() + UP * 0.12, seg.get_left() + DOWN * 0.12,
                             color=theme.ACCENT_2, stroke_width=theme.STROKE)
        seg_right_tick = Line(seg.get_right() + UP * 0.12, seg.get_right() + DOWN * 0.12,
                              color=theme.ACCENT_2, stroke_width=theme.STROKE)
        zero_label = theme.label("0", theme.SIZE_AXIS, theme.TEXT_DIM)
        zero_label.next_to(seg_left_tick, DOWN, buff=0.15)
        one_label = theme.label("1", theme.SIZE_AXIS, theme.TEXT_DIM)
        one_label.next_to(seg_right_tick, DOWN, buff=0.15)
        seg_caption = theme.label("probability", theme.SIZE_AXIS, theme.TEXT_MUTED)
        seg_caption.next_to(seg, UP, buff=0.22)

        # The unbounded line, running off both edges of the frame.
        full_line = Line(LEFT * self.fw * 0.62, RIGHT * self.fw * 0.62, color=theme.WARNING,
                         stroke_width=theme.STROKE)
        full_line.move_to(line_y)
        line_caption = theme.label("a straight line: every real number",
                                   theme.SIZE_AXIS, theme.TEXT_MUTED)
        line_caption.next_to(full_line, DOWN, buff=0.22)

        self.play(FadeIn(seg_caption), run_time=self.until(0.9))

        # 'trapped between zero and one' -- the short segment highlights.
        self.play(
            Create(seg), Create(seg_left_tick), Create(seg_right_tick),
            FadeIn(zero_label), FadeIn(one_label),
            run_time=self.until(5.49),
        )

        self.play(FadeIn(line_caption), run_time=self.until(7.0))

        # 'every real number there is' -- the full line draws off-frame.
        self.play(Create(full_line), run_time=self.until(9.46))

        # 'equal and expect' -- an equals sign appears between them, crossed.
        equals = Tex(r"$=$", font_size=110, color=theme.TEXT)
        equals.move_to((seg_y + line_y) / 2)
        cross = Line(equals.get_corner(DOWN + LEFT) + DOWN * 0.1 + LEFT * 0.1,
                    equals.get_corner(UP + RIGHT) + UP * 0.1 + RIGHT * 0.1,
                    color=theme.DANGER, stroke_width=theme.STROKE)

        self.play(Write(equals), run_time=self.until(11.6))
        self.play(Create(cross), run_time=self.until(13.32))

        self.hold()
