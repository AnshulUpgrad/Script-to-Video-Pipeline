from manim import FadeIn, Text, VGroup, Square, RIGHT, DOWN
from manim_lib import ExplainerScene, theme

class Scene003(ExplainerScene):
    def construct(self):
        grid = VGroup(*[Square(side_length=0.55, stroke_color=theme.BORDER, fill_color=theme.ACCENT, fill_opacity=0.15) for _ in range(16)]).arrange_in_grid(4,4,buff=0.06)
        label = theme.math(r"d_k \uparrow", theme.SIZE_MATH, theme.ACCENT_2)
        caption = theme.label("variance grows  ·  gradients vanish", theme.SIZE_LABEL, theme.TEXT_DIM)
        group = VGroup(grid, label, caption).arrange(DOWN, buff=0.45)
        group.scale_to_fit_width(self.safe(0.8)[0]).move_to(0)
        t1,t2,t3 = self.budget(1,1,1)
        self.play(FadeIn(grid), run_time=t1)
        self.play(FadeIn(label), run_time=t2)
        self.play(FadeIn(caption), run_time=t3)
        self.hold()
