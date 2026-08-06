"""
scene-028 | manim | 363.29s -> 386.86s (23.57s)

"Multiply that across every car and you have the likelihood of your
whole dataset. Take logarithms, so the product becomes a sum and no
numbers underflow. Flip the sign, because minimising is more convenient.
What you end up with is the negative average of, y times log y hat, plus
one minus y, times log of one minus y hat."

The per-car expression from scene 027 multiplies into a product, a log
turns the product into a sum, and a negative sign flips it into the final
loss. Live equation manipulation, always Manim.
"""

from manim import FadeOut, ReplacementTransform, Write, DOWN, UP

from manim_lib import ExplainerScene, theme


class Scene028(ExplainerScene):
    def construct(self):
        per_car = theme.math(
            r"\hat{y}^{\,y}\left(1-\hat{y}\right)^{1-y}",
            size=theme.SIZE_MATH_SMALL, color=theme.TEXT_DIM,
        )
        per_car.move_to(UP * self.fh * 0.28)
        self.play(Write(per_car), run_time=self.until(0.9))

        # "likelihood of your whole dataset" (2.38s) -- multiply across
        # every car: a product over i.
        likelihood = theme.math_parts(
            r"\mathcal{L}", "=", r"\prod_{i=1}^{n}\hat{y}_i^{\,y_i}\left(1-\hat{y}_i\right)^{1-y_i}",
            size=theme.SIZE_MATH, color=theme.TEXT,
        )
        likelihood[2].set_color(theme.ACCENT)
        likelihood.move_to(UP * self.fh * 0.1)

        self.play(
            ReplacementTransform(per_car, likelihood[2]),
            Write(likelihood[0]), Write(likelihood[1]),
            run_time=self.until(2.38),
        )

        # "take logarithms" (5.16s) -- log wraps the product.
        log_wrap = theme.math_parts(
            r"\log\mathcal{L}", "=", r"\log\prod_{i=1}^{n}\hat{y}_i^{\,y_i}\left(1-\hat{y}_i\right)^{1-y_i}",
            size=theme.SIZE_MATH, color=theme.TEXT,
        )
        log_wrap.move_to(likelihood)
        self.play(ReplacementTransform(likelihood, log_wrap), run_time=self.until(5.16))

        # "the product becomes a sum" (6.92s) -- the log of a product
        # becomes a sum over the same terms.
        as_sum = theme.math_parts(
            r"\log\mathcal{L}", "=",
            r"\sum_{i=1}^{n}\Big[y_i\log\hat{y}_i+(1-y_i)\log(1-\hat{y}_i)\Big]",
            size=theme.SIZE_MATH, color=theme.TEXT,
        )
        as_sum[2].set_color(theme.ACCENT_2)
        as_sum.move_to(log_wrap)
        self.play(ReplacementTransform(log_wrap, as_sum), run_time=self.until(6.92))

        # "flip the sign" (10.38s) -- minimising is more convenient than
        # maximising, so the sign flips.
        flipped = theme.math_parts(
            "-", r"\log\mathcal{L}", "=",
            r"-\sum_{i=1}^{n}\Big[y_i\log\hat{y}_i+(1-y_i)\log(1-\hat{y}_i)\Big]",
            size=theme.SIZE_MATH, color=theme.TEXT,
        )
        flipped[0].set_color(theme.WARNING)
        flipped[3].set_color(theme.ACCENT_2)
        flipped.move_to(as_sum)
        self.play(ReplacementTransform(as_sum, flipped), run_time=self.until(10.38))

        # "the negative average" (15.84s) -- the sum becomes a mean and the
        # final loss expression settles.
        loss = theme.math_parts(
            r"L", "=",
            r"-\frac{1}{n}\sum_{i=1}^{n}\Big[y_i\log\hat{y}_i+(1-y_i)\log(1-\hat{y}_i)\Big]",
            size=theme.SIZE_MATH, color=theme.TEXT,
        )
        loss[2].set_color(theme.ACCENT_2)
        loss.move_to(flipped)
        self.play(ReplacementTransform(flipped, loss), run_time=self.until(15.84))

        caption = theme.label("binary cross entropy", theme.SIZE_BODY, theme.ACCENT_2)
        caption.next_to(loss, DOWN, buff=0.6)
        self.play(Write(caption), run_time=self.until(17.0))

        self.hold()
