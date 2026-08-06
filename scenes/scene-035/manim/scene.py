"""
scene-035 | manim | 470.96s -> 490.37s (19.41s)

"The error, times the input. Which is precisely the gradient we had for
linear regression. Different model, different loss, same structure
underneath. That is not a coincidence, and it is why so much of classical
machine learning looks like the same update rule wearing different
clothes."

The logistic-regression gradient settles on the left, the linear-
regression gradient (recalled from earlier in the video) settles on the
right, and matching terms in both highlight together. Placing two
formulas side by side for direct comparison is notation: always Manim.
Beats pinned with self.until() to sync_frames.py: 'error, times the
input' 0.16s, 'gradient we had for linear regression' 3.82s, 'same
structure underneath' 9.07s.
"""

from manim import FadeIn, Indicate, VGroup, DOWN, LEFT, RIGHT, UP

from manim_lib import ExplainerScene, theme


class Scene035(ExplainerScene):
    def construct(self):
        logistic_kicker = theme.label("LOGISTIC REGRESSION", theme.SIZE_LABEL,
                                       theme.ACCENT)
        logistic_grad = theme.math_parts(
            r"\nabla", r"=", r"(\hat{y} - y)\,x", size=theme.SIZE_MATH_SMALL,
        )
        logistic_grad[0].set_color(theme.TEXT)
        logistic_grad[1].set_color(theme.TEXT_DIM)
        logistic_grad[2].set_color(theme.ACCENT_2)

        logistic_group = VGroup(logistic_kicker, logistic_grad).arrange(DOWN, buff=0.5)
        logistic_group.move_to(LEFT * self.fw * 0.24)

        self.play(FadeIn(logistic_kicker, shift=UP * 0.1),
                   FadeIn(logistic_grad, shift=UP * 0.1),
                   run_time=self.until(0.16))

        linear_kicker = theme.label("LINEAR REGRESSION (recalled)", theme.SIZE_LABEL,
                                     theme.TEXT_MUTED)
        linear_grad = theme.math_parts(
            r"\nabla", r"=", r"(\hat{y} - y)\,x", size=theme.SIZE_MATH_SMALL,
        )
        linear_grad[0].set_color(theme.TEXT)
        linear_grad[1].set_color(theme.TEXT_DIM)
        linear_grad[2].set_color(theme.WARNING)

        linear_group = VGroup(linear_kicker, linear_grad).arrange(DOWN, buff=0.5)
        linear_group.move_to(RIGHT * self.fw * 0.24)

        divider = theme.label("=", theme.SIZE_HEADING, theme.TEXT_DIM)
        divider.move_to([0, logistic_grad.get_center()[1], 0])

        self.play(FadeIn(linear_kicker, shift=UP * 0.1),
                   FadeIn(linear_grad, shift=UP * 0.1),
                   FadeIn(divider), run_time=self.until(3.82))

        # Matching terms in both align and highlight together.
        self.play(
            Indicate(logistic_grad[2], color=theme.ACCENT_2, scale_factor=1.08),
            Indicate(linear_grad[2], color=theme.WARNING, scale_factor=1.08),
            run_time=self.until(6.0),
        )

        note = theme.label("same structure underneath, different model and loss",
                            theme.SIZE_LABEL, theme.TEXT_DIM)
        note.next_to(VGroup(logistic_group, linear_group), DOWN, buff=1.0)
        self.play(FadeIn(note, shift=UP * 0.1), run_time=self.until(9.07))

        self.hold()
