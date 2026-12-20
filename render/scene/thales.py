from manim import *

# --- Цветовая палитра в стиле твоих роликов ---
BG_COLOR = "#0B1020"       # глубокий тёмно-синий фон
CARD_COLOR = "#151D33"     # фон карточек
ACCENT_BLUE = "#38BDF8"    # первая секущая / акценты
ACCENT_GREEN = "#4ADE80"   # равные отрезки на 2-й прямой
ACCENT_YELLOW = "#FACC15"  # параллельные прямые / выделения
TEXT_COLOR = "#F1F5F9"     # основной светлый текст


class ThalesTheoremRU(Scene):
    def construct(self):
        self.camera.background_color = BG_COLOR

        # ==========================================
        # 1. ЗАГОЛОВОК
        # ==========================================
        title = Text("Теорема Фалеса", font_size=48, color=TEXT_COLOR, weight=BOLD)
        subtitle = Text("о параллельных прямых и равных отрезках", font_size=24, color=ACCENT_BLUE)
        subtitle.next_to(title, DOWN, buff=0.25)

        header = VGroup(title, subtitle)
        self.play(FadeIn(title, shift=UP * 0.3), FadeIn(subtitle, shift=UP * 0.2), run_time=1.0)
        self.wait(1.0)

        # Уводим заголовок вверх
        self.play(
            header.animate.scale(0.65).to_edge(UP, buff=0.35),
            run_time=0.8
        )

        # ==========================================
        # 2. ПОСТРОЕНИЕ ЧЕРТЕЖА
        # ==========================================
        # Левая секущая (через точки A, B, C)
        A = np.array([-3.2, 1.5, 0])
        B = np.array([-2.6, 0.0, 0])
        C = np.array([-2.0, -1.5, 0])

        line_a = Line(A + np.array([-0.3, 0.75, 0]), C + np.array([0.3, -0.75, 0]), color=ACCENT_BLUE, stroke_width=4)
        label_a = MathTex("a", color=ACCENT_BLUE).next_to(line_a.get_start(), LEFT, buff=0.15)

        # Правая секущая (через точки A1, B1, C1)
        A1 = np.array([1.2, 1.5, 0])
        B1 = np.array([2.0, 0.0, 0])
        C1 = np.array([2.8, -1.5, 0])

        line_b = Line(A1 + np.array([-0.4, 0.75, 0]), C1 + np.array([0.4, -0.75, 0]), color=ACCENT_GREEN, stroke_width=4)
        label_b = MathTex("b", color=ACCENT_GREEN).next_to(line_b.get_start(), RIGHT, buff=0.15)

        # Три параллельные прямые
        p1 = Line(np.array([-4.5, 1.5, 0]), np.array([4.0, 1.5, 0]), color=ACCENT_YELLOW, stroke_width=3)
        p2 = Line(np.array([-4.5, 0.0, 0]), np.array([4.0, 0.0, 0]), color=ACCENT_YELLOW, stroke_width=3)
        p3 = Line(np.array([-4.5, -1.5, 0]), np.array([4.0, -1.5, 0]), color=ACCENT_YELLOW, stroke_width=3)
        parallel_lines = VGroup(p1, p2, p3)

        # Точки и подписи
        dots_left = VGroup(Dot(A, color=WHITE), Dot(B, color=WHITE), Dot(C, color=WHITE))
        labels_left = VGroup(
            MathTex("A").next_to(A, UL, buff=0.15),
            MathTex("B").next_to(B, UL, buff=0.15),
            MathTex("C").next_to(C, DL, buff=0.15),
        )

        dots_right = VGroup(Dot(A1, color=WHITE), Dot(B1, color=WHITE), Dot(C1, color=WHITE))
        labels_right = VGroup(
            MathTex("A_1").next_to(A1, UR, buff=0.15),
            MathTex("B_1").next_to(B1, UR, buff=0.15),
            MathTex("C_1").next_to(C1, DR, buff=0.15),
        )

        # Рисуем секущие и параллельные прямые
        self.play(Create(line_a), Write(label_a), Create(line_b), Write(label_b), run_time=1.0)
        self.play(LaggedStart(*[Create(l) for l in parallel_lines], lag_ratio=0.25), run_time=1.2)
        self.play(
            FadeIn(dots_left), Write(labels_left),
            FadeIn(dots_right), Write(labels_right),
            run_time=0.8
        )
        self.wait(0.8)

        # ==========================================
        # 3. ВЫДЕЛЕНИЕ РАВНЫХ ОТРЕЗКОВ
        # ==========================================
        seg_AB = Line(A, B, color=ACCENT_BLUE, stroke_width=8)
        seg_BC = Line(B, C, color=ACCENT_BLUE, stroke_width=8)

        # Одинарные засечки на AB и BC
        tick_AB = self._make_tick(seg_AB, count=1, color=ACCENT_BLUE)
        tick_BC = self._make_tick(seg_BC, count=1, color=ACCENT_BLUE)

        cond_box = self._make_formula_card(
            MathTex(r"AB = BC", color=ACCENT_BLUE),
            position=DOWN * 2.5 + LEFT * 2.3
        )

        self.play(Create(seg_AB), Create(seg_BC), run_time=0.8)
        self.play(Create(tick_AB), Create(tick_BC), FadeIn(cond_box, shift=UP * 0.2), run_time=0.8)
        self.wait(1.0)

        # Показываем стрелку "=>", затем выделяем A1B1 = B1C1
        arrow = MathTex(r"\Longrightarrow", font_size=44, color=ACCENT_YELLOW).move_to(DOWN * 2.5)
        seg_A1B1 = Line(A1, B1, color=ACCENT_GREEN, stroke_width=8)
        seg_B1C1 = Line(B1, C1, color=ACCENT_GREEN, stroke_width=8)

        tick_A1B1 = self._make_tick(seg_A1B1, count=2, color=ACCENT_GREEN)
        tick_B1C1 = self._make_tick(seg_B1C1, count=2, color=ACCENT_GREEN)

        res_box = self._make_formula_card(
            MathTex(r"A_1B_1 = B_1C_1", color=ACCENT_GREEN),
            position=DOWN * 2.5 + RIGHT * 2.3
        )

        self.play(Write(arrow), run_time=0.6)
        self.play(
            Create(seg_A1B1), Create(seg_B1C1),
            Create(tick_A1B1), Create(tick_B1C1),
            FadeIn(res_box, shift=UP * 0.2),
            run_time=1.0
        )
        self.wait(1.5)

        # ==========================================
        # 4. ОБОБЩЁННАЯ ТЕОРЕМА (ПРОПОРЦИЯ)
        # ==========================================
        gen_card = self._make_formula_card(
            VGroup(
                Text("Обобщённая теорема:", font_size=22, color=ACCENT_YELLOW),
                MathTex(r"\frac{AB}{BC} = \frac{A_1B_1}{B_1C_1}", font_size=36, color=TEXT_COLOR)
            ).arrange(DOWN, buff=0.18),
            position=DOWN * 2.55,
            width=5.4, height=1.55
        )

        self.play(
            FadeOut(cond_box), FadeOut(arrow), FadeOut(res_box),
            FadeIn(gen_card, scale=0.95),
            run_time=0.9
        )
        self.wait(2.0)

        # ==========================================
        # 5. ФИНАЛЬНАЯ КАРТОЧКА «ПРОВЕРЬ СЕБЯ»
        # ==========================================
        everything = VGroup(
            line_a, label_a, line_b, label_b, parallel_lines,
            dots_left, labels_left, dots_right, labels_right,
            seg_AB, seg_BC, tick_AB, tick_BC,
            seg_A1B1, seg_B1C1, tick_A1B1, tick_B1C1,
            gen_card
        )

        quiz_card = RoundedRectangle(
            corner_radius=0.25, width=9.0, height=3.8,
            fill_color=CARD_COLOR, fill_opacity=0.95,
            stroke_color=ACCENT_BLUE, stroke_width=2.5
        ).move_to(ORIGIN)

        quiz_title = Text("Проверь себя!", font_size=36, color=ACCENT_YELLOW, weight=BOLD)
        quiz_text = Text(
            "Если AB = 4, BC = 6 и A₁B₁ = 8,\nчему равен отрезок B₁C₁?",
            font_size=28, color=TEXT_COLOR, line_spacing=1.35
        )
        quiz_hint = Text("Ответ пиши в комментариях!", font_size=28, color=ACCENT_GREEN)

        quiz_group = VGroup(quiz_title, quiz_text, quiz_hint).arrange(DOWN, buff=0.45).move_to(quiz_card)

        self.play(FadeOut(everything), FadeIn(quiz_card, scale=0.9), Write(quiz_group), run_time=1.0)
        self.wait(3.0)

    # Вспомогательные методы
    def _make_tick(self, segment: Line, count: int = 1, color=WHITE, length: float = 0.25):
        mid = segment.get_center()
        direction = segment.get_unit_vector()
        normal = np.array([-direction[1], direction[0], 0])
        ticks = VGroup()
        offsets = [0] if count == 1 else [-0.07, 0.07]
        for off in offsets:
            c = mid + direction * off
            ticks.add(Line(c - normal * length / 2, c + normal * length / 2, color=color, stroke_width=3))
        return ticks

    def _make_formula_card(self, content, position, width=3.4, height=1.1):
        bg = RoundedRectangle(
            corner_radius=0.18, width=width, height=height,
            fill_color=CARD_COLOR, fill_opacity=0.95,
            stroke_color=ACCENT_YELLOW, stroke_width=1.8
        )
        content.move_to(bg.get_center())
        return VGroup(bg, content).move_to(position)