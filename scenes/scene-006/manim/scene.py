"""
scene-006 | mixed | 34.67s -> 43.29s (8.62s)

"Each weight is updated by subtracting its gradient, scaled by the
learning rate."

Renders only the right 60% of the frame. The Remotion half carries the
term glossary; this half assembles the update rule in LaTeX.

The whole expression is laid out up front and revealed in pieces, so no
term ever shifts position as later terms arrive. Nothing reflows while the
viewer is reading it.
"""

from manim import (
    Circumscribe, FadeIn, Indicate, VGroup, DOWN, LEFT, ORIGIN, RIGHT, UP,
)

from manim_lib import ExplainerScene, theme


class Scene006(ExplainerScene):
    def construct(self):
        t_lhs, t_grad, t_minus, t_eta = self.budget(1.0, 1.2, 0.9, 1.3)

        rule = VGroup(
            theme.math(r"w", theme.SIZE_MATH, theme.TEXT),
            theme.math(r"\leftarrow", theme.SIZE_MATH, theme.TEXT_DIM),
            theme.math(r"w", theme.SIZE_MATH, theme.TEXT),
            theme.math(r"-", theme.SIZE_MATH, theme.DANGER),
            theme.math(r"\eta", theme.SIZE_MATH, theme.ACCENT_2),
            theme.math(r"\frac{\partial L}{\partial w}", theme.SIZE_MATH, theme.ACCENT),
        ).arrange(RIGHT, buff=0.22)

        w_new, arrow, w_old, minus, eta, grad = rule

        # Captions sit under their own term and are placed now, so they do
        # not nudge the equation when they appear.
        eta_cap = theme.label("learning rate", theme.SIZE_LABEL, theme.ACCENT_2)
        eta_cap.next_to(eta, DOWN, buff=0.9)
        grad_cap = theme.label("gradient", theme.SIZE_LABEL, theme.ACCENT)
        grad_cap.next_to(grad, DOWN, buff=0.7)

        # No heading here: the Remotion column already carries "The update
        # rule". Repeating it inside the Manim region would put the same words
        # on screen twice.
        #
        # Fit the assembled rule to the region and centre the whole
        # composition, captions included.
        group = VGroup(rule, eta_cap, grad_cap)
        usable_w, _ = self.safe(0.88)
        if group.width > usable_w:
            group.scale(usable_w / group.width)
        group.move_to(ORIGIN)

        # 1. Left side and the assignment.
        self.play(
            FadeIn(VGroup(w_new, arrow, w_old), shift=RIGHT * 0.25),
            run_time=t_lhs,
        )

        # 2. The gradient term.
        self.play(FadeIn(grad, shift=LEFT * 0.3), run_time=t_grad * 0.7)
        self.play(FadeIn(grad_cap, shift=UP * 0.15), run_time=t_grad * 0.3)

        # 3. Subtraction is the operative word in the narration here.
        self.play(FadeIn(minus, scale=1.6), run_time=t_minus * 0.5)
        self.play(Indicate(minus, color=theme.DANGER, scale_factor=1.35),
                  run_time=t_minus * 0.5)

        # 4. The learning rate scales the step.
        self.play(FadeIn(eta, shift=UP * 0.35), run_time=t_eta * 0.45)
        self.play(FadeIn(eta_cap, shift=UP * 0.15), run_time=t_eta * 0.2)
        self.play(
            Circumscribe(VGroup(eta, grad), color=theme.ACCENT_2,
                         stroke_width=theme.STROKE_THIN, buff=0.18),
            run_time=t_eta * 0.35,
        )

        self.hold()
