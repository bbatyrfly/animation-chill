"""
Общий модуль серии «НИШ: Натуральные числа и делимость» (3 ролика, YouTube 16:9).
Подключается во всех роликах серии:  from nish_div_common import *

Что здесь есть:
  - формат 1920x1080, фон #0f1420 (оба персонажа), шрифт Comfortaa;
  - тайминги по тексту озвучки (метки {xx}, паузы {~2}) или по записи (audio/timings_<lang>.json);
  - NishScene: шапка, персонажи, облачка (не больше одного), «Стоп!»-ловушка,
    карточки A/B/C/D (отсев — розовым и «улетают»), сумма цифр «стекает» вниз,
    решето Эратосфена 1–50, узлы дерева множителей, линия времени для НОК,
    «Нажми паузу и реши», мини-итог, заставка и список серии.

Разметка «доска»: левые ~2/3 кадра (x от -6.8 до 2.3) — чертёж и вычисления,
справа — Мистер Икс (x=3.75) и Миссис Игрек (x=5.95), облачки только в полосе x 2.5…7.0.
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from manim import *
try:                                    # \cancel — зачёркивание при сокращении дробей
    config.tex_template = TexTemplate()
    config.tex_template.add_to_preamble(r"\usepackage{cancel}")
    config.tex_template.add_to_preamble(r"\newcommand{\tg}{\operatorname{tg}}\newcommand{\ctg}{\operatorname{ctg}}\newcommand{\arctg}{\operatorname{arctg}}\newcommand{\arcctg}{\operatorname{arcctg}}")
except Exception:
    pass
try:
    config.disable_caching = True      # кэш пропускает запись кадров — часы по кадрам сбились бы
except Exception:
    pass

for _p in Path(__file__).resolve().parents:          # корень проекта, где лежит mister_x.py
    if (_p / "mister_x.py").exists():
        sys.path.insert(0, str(_p))
        break
from mister_x import MisterX  # noqa: E402
from mrs_y import MrsY  # noqa: E402

# ---------------------------------------------------------------- формат
# 16:9 — стандарт Manim (frame 14.22 × 8); разрешение задаёт флаг качества (-ql 480p15, -qm 720p30, -qh 1080p60)

BG = "#0f1420"
FONTS = {"ru": "Comfortaa", "kz": "Comfortaa"}
RATE = {"ru": 2.2, "kz": 1.9}                       # слов в секунду для оценки до записи

# ---------------------------------------------------------------- цвета серии
C_DIGIT = YELLOW          # проверяемые цифры
C_PRIME = "#69DB7C"       # простые — зелёные
C_COMP = "#FFA94D"        # составные — оранжевые
C_COMMON = "#66D9E8"      # общие множители — голубые
C_OUT = "#E64980"         # отсеянные варианты теста — розовые
C_ERR = "#FF6B6B"         # ошибка
C_OK = "#51CF66"          # верно
C_TITLE = BLUE_B
C_CARD = "#1b2333"

# ---------------------------------------------------------------- разметка
BOARD_L, BOARD_R = -6.8, 2.3
BOARD_CX = (BOARD_L + BOARD_R) / 2                  # -2.25
BOARD_W = BOARD_R - BOARD_L                         # 9.1
X_POS = np.array([3.75, -2.6, 0.0])
Y_POS = np.array([5.95, -2.6, 0.0])
CHAR_H = 1.8
BUBBLE_L, BUBBLE_R = 2.5, 7.0

COMMON_TX = {
    "ru": dict(stop="Стоп!", pause="Нажми паузу и реши", screenshot="Сделай скриншот!",
               comments="Пиши ответы в комментариях!", series_head="Серия:", summary_head="Мини-итог",
               hw="Домашнее задание", pause_word="(пауза)"),
    "kz": dict(stop="Тоқта!", pause="Кідіртіп, өзің шығар", screenshot="Скриншот жаса!",
               comments="Жауабын пікірге жаз!", series_head="Серия:", summary_head="Қысқаша қорытынды",
               hw="Үй тапсырмасы", pause_word="(кідіріс)"),
}

# ---------------------------------------------------------------- тайминги
TAG = re.compile(r"\{(~[\d.]+|\w+)\}")


def _token_weight(tok):
    """Сколько «слов» звучит в токене. Числа читаются несколькими словами (2 346 → 5)."""
    digits = re.sub(r"\D", "", tok)
    if digits:
        return float(min(len(digits), 4))
    core = tok.strip(".,;:!?«»()\"'")
    if not core or re.fullmatch(r"[—–\-…]+", core):
        return 0.0
    return 1.0                                       # слова и знаки «+», «=», «·», «*»


def _words(s):
    return sum(_token_weight(w) for w in s.split())


def parse_narration(text, rate):
    """-> (beats {имя: секунда}, длина речи с паузами)."""
    beats, t, pos = {}, 0.0, 0
    for m in TAG.finditer(text):
        t += _words(text[pos:m.start()]) / rate
        name = m.group(1)
        if name.startswith("~"):
            t += float(name[1:])
        else:
            beats[name] = round(t, 2)
        pos = m.end()
    t += _words(text[pos:]) / rate
    return beats, t


def clean_narration(text, lang):
    """Чистый текст для диктора: без меток; паузы — пометкой «(пауза)»."""
    pw = COMMON_TX[lang]["pause_word"]
    s = TAG.sub(lambda m: f" {pw} " if m.group(1).startswith("~") else "", text)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" ([,.!?;:])", r"\1", s)
    return s.strip()


def chapter_timing(text, lang, tail=2.0, project=None, ch=None):
    beats, speech = parse_narration(text, RATE[lang])
    # первое действие главы не раньше, чем уедет заголовок (иначе «отставание» на коротком вступлении)
    beats = {k: (max(v, 1.3) if k != "title" else v) for k, v in beats.items()}
    last = max(beats.values(), default=0.0)
    end = float(max(math.ceil(speech / 0.85), math.ceil(last + tail)))
    if project is not None:                          # реальные тайминги с записи, если есть
        f = Path(project) / "audio" / f"timings_{lang}.json"
        if f.exists():
            data = json.loads(f.read_text(encoding="utf-8")).get(ch)
            if data:
                beats.update(data.get("beats", {}))
                end = float(data.get("end", end))
    return beats, end


# ---------------------------------------------------------------- простые фигуры
def digits_mob(s, size=72, color=WHITE):
    """Число по цифрам (каждая цифра — отдельный объект). Пробел — разрыв разрядов, * — звёздочка."""
    items, gaps = [], []
    for ch in s:
        if ch == " ":
            gaps.append(len(items))
            continue
        items.append(MathTex(r"\ast" if ch == "*" else ch, font_size=size, color=color))
    g = VGroup(*items).arrange(RIGHT, buff=0.05 * size / 72, aligned_edge=DOWN)
    for k in gaps:
        for m in items[k:]:
            m.shift(RIGHT * 0.2 * size / 72)
    ref = [m for m in items if m.tex_string != r"\ast"]
    for m in items:                                   # звёздочка — по центру высоты цифр
        if m.tex_string == r"\ast" and ref:
            m.set_y(ref[0].get_y())
    g.chars = [c for c in s if c != " "]
    return g


def check_mark(color=C_OK, size=40):
    return MathTex(r"\checkmark", font_size=size, color=color)


def x_mark(color=C_ERR, size=40):
    return MathTex(r"\times", font_size=size + 6, color=color)


def friend_icon(color=BLUE_C, h=0.7):
    head = Circle(radius=h * 0.18, fill_color=color, fill_opacity=1, stroke_width=0)
    body = RoundedRectangle(corner_radius=h * 0.18, width=h * 0.6, height=h * 0.45,
                            fill_color=color, fill_opacity=1, stroke_width=0)
    head.next_to(body, UP, buff=h * 0.05)
    return VGroup(head, body)


def calculator_icon(h=0.8):
    body = RoundedRectangle(corner_radius=0.06, width=h * 0.62, height=h, fill_color=GREY_D,
                            fill_opacity=1, stroke_color=GREY_B, stroke_width=2)
    screen = Rectangle(width=h * 0.48, height=h * 0.2, fill_color="#c3fae8", fill_opacity=1,
                       stroke_width=0).move_to(body.get_top() + DOWN * h * 0.17)
    keys = VGroup(*[Square(side_length=h * 0.1, fill_color=GREY_A, fill_opacity=1, stroke_width=0)
                    for _ in range(9)]).arrange_in_grid(3, 3, buff=h * 0.05)
    keys.next_to(screen, DOWN, buff=h * 0.08)
    return VGroup(body, screen, keys)


def fit(mob, width=BOARD_W - 0.2):
    if mob.width > width:
        mob.scale_to_fit_width(width)
    return mob


def on_board(mob, y, x=None):
    """Поставить объект на доску: по центру доски (или с левого края x) на высоте y."""
    fit(mob)
    if x is None:
        mob.move_to([BOARD_CX, y, 0])
    else:
        mob.move_to([x, y, 0], aligned_edge=LEFT)
    return mob


class OptionCard(VGroup):
    """Карточка варианта теста: «A)» + содержимое."""

    def __init__(self, letter, content, font, width=2.0, height=0.85, size=34, **kw):
        super().__init__(**kw)
        self.box = RoundedRectangle(corner_radius=0.16, width=width, height=height, stroke_color=GREY_B,
                                    stroke_width=3, fill_color=C_CARD, fill_opacity=1)
        self.lab = Text(f"{letter})", font=font, font_size=size, color=C_TITLE)
        if isinstance(content, str):
            content = Text(content, font=font, font_size=size)
        self.cont = content
        self.lab.next_to(self.box.get_left(), RIGHT, buff=0.22)
        room = width - self.lab.width - 0.6
        if self.cont.width > room:
            self.cont.scale_to_fit_width(room)
        if self.cont.height > height - 0.2:
            self.cont.scale_to_fit_height(height - 0.2)
        self.cont.next_to(self.lab, RIGHT, buff=0.25)
        self.add(self.box, self.lab, self.cont)
        self.letter = letter


# ---------------------------------------------------------------- базовая сцена
class NishScene(Scene):
    LANG = "ru"
    CH = "ch1"
    TXT = None            # модуль текстов ролика: NARR, TX, META
    PROJECT = None        # папка проекта (для audio/timings_<lang>.json)
    TAIL = 2.0

    # -------- служебное
    def setup(self):
        self.camera.background_color = BG
        self.font = FONTS[self.LANG]
        narr = self.TXT.NARR[self.LANG][self.CH]
        self.beats, self.end = chapter_timing(narr, self.LANG, self.TAIL, self.PROJECT, self.CH)
        self.keep = []
        self.bub_owner = None
        self.x = self.y = None
        # точные часы: считаем реально записанные кадры (manim округляет каждую анимацию до кадра вверх, паузу — вниз,
        # и renderer.time расходится с видео на ~1 кадр за действие — на длинной главе набегает больше секунды)
        self._fr_n = None
        r = self.renderer
        if hasattr(r, "add_frame"):
            orig = r.add_frame

            def counted(frame, num_frames=1, _o=orig):
                self._fr_n = (self._fr_n or 0) + num_frames
                return _o(frame, num_frames)
            r.add_frame = counted

    def now(self):
        """Время главы по числу записанных кадров (в сухом прогоне — по часам рендерера)."""
        if getattr(self, "_fr_n", None) is None:
            return self.renderer.time
        return self._fr_n / config.frame_rate

    def series(self):
        ser = self.TXT.META.get("series")
        return ser[self.LANG] if ser else COMMON_SERIES[self.LANG]

    def tx(self, key):
        d = self.TXT.TX[self.LANG]
        return d[key] if key in d else COMMON_TX[self.LANG][key]

    def T(self, s, size=34, color=WHITE, **kw):
        return Text(s, font=self.font, font_size=size, color=color, **kw)

    def TM(self, *parts, size=34, color=WHITE, buff=0.25, mscale=None):
        """Строка «текст + формула»: строки с префиксом '$' — MathTex, остальные — Text.
        Все части стоят на одной базовой линии, цифры формул той же высоты, что цифры текста.
        Линия берётся по служебному знаку без хвоста («н» / «0»), который потом убирается."""
        ref_t = self.T("0", size).height
        ref_m = MathTex("0", font_size=size).height
        k = ref_t / ref_m if ref_m else 1.2          # подгонка высоты цифр LaTeX к цифрам шрифта
        mobs, bases = [], []
        for p in parts:
            if isinstance(p, Mobject):
                mobs.append(p); bases.append(p.get_bottom()[1]); continue
            if p.startswith("$"):
                m = MathTex("0" + p[1:], font_size=size * k, color=color)
                g = [q for q in m.family_members_with_points() if q is not m]
                if g:                                # в сухом прогоне знаков нет
                    lead = min(g, key=lambda q: q.get_left()[0])
                    b = lead.get_bottom()[1]
                    for q in m.get_family():
                        if lead in q.submobjects:
                            q.remove(lead)
                else:
                    b = m.get_bottom()[1]
            else:
                m = self.T("н" + p, size, color)
                if len(m.submobjects):
                    lead = m[0]
                    b = lead.get_bottom()[1]
                    m.remove(lead)
                else:
                    b = m.get_bottom()[1]
            mobs.append(m); bases.append(b - m.get_bottom()[1])     # высота линии над низом объекта
        buff = buff * size / 34                      # пробел растёт вместе со шрифтом
        g = VGroup(*mobs).arrange(RIGHT, buff=buff)
        y0 = mobs[0].get_bottom()[1] + bases[0]
        for m, b in zip(mobs[1:], bases[1:]):
            m.shift(UP * (y0 - (m.get_bottom()[1] + b)))
        for i, p in enumerate(parts[:-1]):           # после двоеточия — заметный пробел
            if isinstance(p, str) and not p.startswith("$") and p.rstrip().endswith(":"):
                for m in mobs[i + 1:]:
                    m.shift(RIGHT * buff)
        return g

    def _hold_check(self, beat, t=None):
        """Картинка должна постоять ≥ 1 с, прежде чем её уберут. Нехватку печатаем для вставки паузы в звук."""
        last = getattr(self, "_last_show", None)
        t = self.now() if t is None else t
        if last is not None and t - last < 1.0:
            print(f"[hold] {type(self).__name__} {beat} {1.0 - (t - last):.2f}")
        self._last_show = None

    def at(self, beat):
        lead = 0.0
        if "<" in beat:                              # «c3<0.5» — начать на 0,5 с раньше слова
            beat, lead = beat.split("<")[0], float(beat.split("<")[1])
        self._beat = beat
        t = max(self.beats[beat] - lead, 0)
        now = self.now()
        if t - now > 1 / 30:
            self.wait(t - now)
        elif now - t > 0.3:
            print(f"[!] отставание {type(self).__name__} {beat}: {now - t:.2f} с")

    def finish(self):
        """За 0,7 с до конца главы убрать всё, кроме шапки и персонажей."""
        t = self.end - 0.3                           # гасим позже и быстрее: картинка дольше на экране
        self._hold_check("END", t)
        if t - self.now() > 1 / 30:
            self.wait(t - self.now())
        prot = self._protected(with_bubbles=False)
        rest = [m for m in self.mobjects if not (set(m.get_family()) & prot)]
        for who in (self.x, self.y):
            if who is not None:
                who.bubble = None
        self.bub_owner = None
        if rest:                                     # последнее действие затянулось — гасим доску быстрее, но не обрывом
            self.play(*[FadeOut(m) for m in rest], run_time=min(0.25, max(0.15, self.end - self.now() - 0.03)))
        left = self.end - self.now()
        if left > 0:                                 # пауза округляется до кадра вниз — добавляем почти кадр, лишнее срежет сборка
            self.wait(left + 0.95 / getattr(config, "frame_rate", 30))

    # -------- заставка, шапка, персонажи
    def title_card(self, rt=0.8):
        meta = self.TXT.META
        s = self.series()
        name = self.T(s["videos"][meta["n"] - 1], 72, YELLOW, weight=BOLD)
        if meta.get("minimal"):                      # без названия серии, номера и знака параграфа
            fit(name, 12.0)
            g = VGroup(name).move_to(UP * 0.4)
            line = Line(LEFT * 3, RIGHT * 3, color=C_TITLE, stroke_width=4).next_to(g, DOWN, buff=0.5)
            self.play(Write(name), Create(line), run_time=rt)
            return VGroup(g, line)
        top = self.T(f"{s['name']} · {meta['n']}/{len(s['videos'])}", 40, GREY_A)
        g = VGroup(top, name).arrange(DOWN, buff=0.5).move_to(UP * 0.4)
        fit(g, 13)
        line = Line(LEFT * 4, RIGHT * 4, color=C_TITLE, stroke_width=4).next_to(g, DOWN, buff=0.5)
        self.play(FadeIn(top, shift=DOWN * 0.3), Write(name), Create(line), run_time=rt)
        return VGroup(g, line)

    def intro(self, appear=False, rt=0.8, notitle=False):
        s = self.series()
        meta = self.TXT.META
        if meta.get("minimal"):                      # без постоянной шапки: название главы видно только в её начале
            self.plate = None
            self.x = MisterX(height=CHAR_H).move_to(X_POS)
            self.y = MrsY(height=CHAR_H).move_to(Y_POS)
            self.keep += [self.x, self.y]
            anims = [self.x.appear(), self.y.appear()] if appear else []
            if not appear:
                self.add(self.x, self.y)
            self.title = None
            if not notitle and not meta.get("notitles"):   # notitles: озвучка без названий глав — заголовки не показываем
                title = self.T(self.tx(f"{self.CH}_title"), 44, C_TITLE, weight=BOLD)
                fit(title, 12.5)
                title.move_to(UP * 3.25)
                self.title = title
                anims.append(Write(title))
            if anims:
                self.play(*anims, run_time=rt)
            self.play(self.x.look(LEFT), self.y.look(LEFT), run_time=0.3)
            return
        plate = self.T(f"{s['name']} · {meta['n']}/{len(s['videos'])} · {s['videos'][meta['n'] - 1]}", 22, GREY_B)
        plate.to_corner(UL, buff=0.3)
        title = self.T(self.tx(f"{self.CH}_title"), 38, C_TITLE, weight=BOLD)
        fit(title, 12.5)
        title.next_to(plate, DOWN, buff=0.12, aligned_edge=LEFT)
        self.plate, self.title = plate, title
        self.x = MisterX(height=CHAR_H).move_to(X_POS)
        self.y = MrsY(height=CHAR_H).move_to(Y_POS)
        self.keep += [plate, title, self.x, self.y]
        if appear:
            anims = [FadeIn(plate), Write(title), self.x.appear(), self.y.appear()]
        else:                                        # шапка серии и персонажи — сразу, без мигания между главами
            self.add(plate, self.x, self.y)
            anims = [Write(title)]
        self.play(*anims, run_time=rt)
        self.play(self.x.look(LEFT), self.y.look(LEFT), run_time=0.3)

    # -------- реплики и эмоции
    def say(self, who, text, rt=0.8):
        """Облачко с репликой (3–6 слов). Старое облачко сначала убирается."""
        if self.bub_owner is not None:
            self.unsay()
        side = RIGHT if who is self.x else LEFT
        n = len(text)
        fs = 28 if n <= 16 else 24 if n <= 22 else 20
        anim = who.say(text, font_size=fs, side=side, font=self.font)
        while who.bubble.shape.width > BUBBLE_R - BUBBLE_L - 0.1 and fs > 14:   # длинная реплика — мельче шрифт
            fs -= 2
            anim = who.say(text, font_size=fs, side=side, font=self.font)
        b = who.bubble
        left, right = b.shape.get_left()[0], b.shape.get_right()[0]
        dx = 0.0
        if right > BUBBLE_R:
            dx = BUBBLE_R - right
        if left + dx < BUBBLE_L:
            dx = BUBBLE_L - left
        if dx:
            b.shape.shift(RIGHT * dx)
            b.content.shift(RIGHT * dx)
            # анимацию нужно собрать заново: GrowFromPoint запоминает положение при создании
            anim = LaggedStart(GrowFromPoint(b.shape, b.tip), Write(b.content), lag_ratio=0.5)
        self.play(anim, who.talk(rt), run_time=rt)
        self.bub_owner = who

    def unsay(self, rt=0.3):
        if self.bub_owner is not None:
            self.play(self.bub_owner.debubble(run_time=rt), run_time=rt)
            self.bub_owner = None

    def emo(self, *pairs, rt=0.4):
        """emo(self.x, "happy", self.y, "nod") — эмоции/жесты одновременно."""
        anims = []
        for who, what in zip(pairs[::2], pairs[1::2]):
            if what == "nod":
                anims.append(who.nod())
            elif what == "shake":
                anims.append(who.shake())
            elif what == "hop":
                anims.append(who.hop())
            elif what == "wave":
                anims.append(who.wave())
            elif what == "blink":
                anims.append(who.blink())
            else:
                anims.append(who.change(what))
        self.play(*anims, run_time=rt)

    def stop(self, wrong, rt=0.6):
        """Ловушка: Миссис Игрек «Стоп!», красный крест на неверной записи, Мистер Икс огорчён."""
        self.say(self.y, self.tx("stop"), rt=0.6)
        cross = Cross(wrong, stroke_color=C_ERR, stroke_width=6)
        self.play(Create(cross), wrong.animate.set_color(C_ERR), self.x.change("sad"),
                  self.y.change("surprised"), run_time=rt)
        return cross

    # -------- тест A–D
    def options(self, contents, correct, width=2.0, height=0.85, size=34, cols=4, buff=0.3):
        letters = "ABCDE"
        if len(contents) == 5 and cols == 4 and width == 2.0:   # БИЛ: 5 вариантов — сетка 3 + 2
            width, cols, buff, height = 2.9, 3, 0.2, (min(height, 0.72) if height == 0.85 else height)
        cards = VGroup(*[OptionCard(letters[i], c, self.font, width, height, size)
                         for i, c in enumerate(contents)])
        cards.arrange_in_grid(rows=math.ceil(len(cards) / cols), cols=cols, buff=buff)
        cards.correct = cards[letters.index(correct)]
        return cards

    def eliminate(self, card, rt=0.9):
        """Неверный вариант: розовый, затем «улетает»."""
        self.play(card.box.animate.set_stroke(C_OUT, 4).set_fill(C_OUT, 0.35),
                  card.lab.animate.set_color(C_OUT), run_time=0.35)
        self.play(FadeOut(card, shift=DOWN * 0.5 + LEFT * 0.4, scale=0.7), run_time=rt - 0.35)

    def mark_correct(self, card, rt=0.7):
        self.play(card.box.animate.set_stroke(C_OK, 5).set_fill(C_OK, 0.25),
                  Circumscribe(card, color=C_OK, buff=0.08), run_time=rt)

    # -------- сумма цифр «стекает» вниз
    def digit_sum(self, num, total, where, size=56, rt=1.6):
        """num — результат digits_mob; цифры желтеют и стекают в строку «a + b + … = total»."""
        ds = [m for m, c in zip(num, num.chars) if c.isdigit()]
        chars = [c for c in num.chars if c.isdigit()]
        parts = []
        for c in chars:
            parts += [c, "+"]
        parts[-1] = "="
        parts.append(str(total))
        line = MathTex(*parts, font_size=size).move_to(where)
        n = len(chars)
        self.play(*[m.animate.set_color(C_DIGIT) for m in ds], run_time=0.3)
        self.play(LaggedStart(*[TransformFromCopy(ds[i], line[2 * i]) for i in range(n)], lag_ratio=0.2),
                  FadeIn(VGroup(*[line[2 * i + 1] for i in range(n - 1)])), run_time=rt - 0.8)
        self.play(FadeIn(line[-2]), Write(line[-1].set_color(C_DIGIT)), run_time=0.5)
        return line

    # -------- «Нажми паузу и реши»
    def pause_card(self, sec=2.0, y=-3.25):
        bars = VGroup(*[RoundedRectangle(corner_radius=0.04, width=0.14, height=0.5, fill_color=YELLOW,
                                         fill_opacity=1, stroke_width=0) for _ in range(2)]).arrange(RIGHT, buff=0.12)
        txt = self.T(self.tx("pause"), 32, YELLOW)
        row = VGroup(bars, txt).arrange(RIGHT, buff=0.3)
        bg = SurroundingRectangle(row, buff=0.25, corner_radius=0.18, color=YELLOW, stroke_width=3,
                                  fill_color=BG, fill_opacity=0.95)
        g = VGroup(bg, row).move_to([BOARD_CX, y, 0])
        self.play(FadeIn(g, scale=0.9), run_time=0.3)
        self.wait(sec)
        self.play(FadeOut(g), run_time=0.3)

    # -------- мини-итог
    def summary_box(self, lines, size=30, y=-0.2):
        """Рамка мини-итога. Возвращает (head, frame, items, cap); строки показываются по меткам."""
        def mk(l):
            if isinstance(l, Mobject):
                return l
            if isinstance(l, (list, tuple)):
                return self.TM(*l, size=size, mscale=1.55)
            return self.T(l, size)
        items = VGroup(*[VGroup(Dot(radius=0.07, color=YELLOW), mk(l))
                         .arrange(RIGHT, buff=0.25) for l in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        fit(items, BOARD_W - 1.0)
        frame = SurroundingRectangle(items, buff=0.4, corner_radius=0.2, color=YELLOW, stroke_width=4)
        head = self.T(self.tx("summary_head"), 32, YELLOW, weight=BOLD)
        VGroup(frame, items).move_to([BOARD_CX, y, 0])
        head.next_to(frame, UP, buff=0.2)
        cap = self.T(self.tx("screenshot"), 26, YELLOW).next_to(frame, DOWN, buff=0.2)
        return head, frame, items, cap

    def clear_board(self, rt=0.5):
        prot = self._protected()
        rest = [m for m in self.mobjects if not (set(m.get_family()) & prot)]
        if rest:
            self.play(*[FadeOut(m) for m in rest], run_time=rt)

    def _protected(self, with_bubbles=True):
        """Всё, что входит в шапку и персонажей (и открытые облачка). Manim добавляет в сцену
        отдельными группами анимируемые части персонажа (рот, брови); такие группы убирать нельзя —
        иначе Manim разбирает персонажа на куски и он пропадает."""
        prot = set()
        for m in self.keep:
            prot.update(m.get_family())
        if with_bubbles:
            for who in (self.x, self.y):
                b = getattr(who, "bubble", None) if who is not None else None
                if b is not None:
                    prot.update(b.shape.get_family())
                    prot.update(b.content.get_family())
        return prot

    # -------- рамка правила
    def rule_box(self, text, y, size=32):
        t = self.T(text, size, YELLOW, weight=BOLD)
        fit(t, BOARD_W - 0.8)
        box = SurroundingRectangle(t, color=YELLOW, buff=0.22, corner_radius=0.15, stroke_width=4)
        g = VGroup(box, t).move_to([BOARD_CX, y, 0])
        self.play(Create(box), Write(t), run_time=0.9)
        return g

    # -------- типовая глава «Домашнее задание и финал»
    def homework(self, opts1, opts2):
        """opts — четыре строки (числа или текст) вариантов A–D; правильный ответ на экране не выделяется."""
        def card_content(s):
            if s.startswith("@"):
                return self.T(self.tx(s[1:]), 30)
            if s.startswith("$"):
                body = s[1:].replace(r"\tfrac", r"\dfrac").replace(r"\frac", r"\dfrac").replace(r"\ddfrac", r"\dfrac")
                return MathTex(body, font_size=34 if "dfrac" in body else 40)
            return MathTex(s, font_size=46) if all(ch.isdigit() for ch in s) else self.T(s, 34)
        self.intro()
        if opts1 is None:                              # олимпиада: только условия, ответ — число или «да/нет»
            def wrap(t, n=40):
                out, line = [], ""
                for w in t.split():
                    if line and len(line) + 1 + len(w) > n:
                        out.append(line)
                        line = w
                    else:
                        line = (line + " " + w).strip()
                return "\n".join(out + [line])
            def hw(k):
                v = self.tx(k)
                if isinstance(v, (list, tuple)):          # «текст + формула»
                    hs = self.TXT.META.get("hw_size", 36)     # hw_size — крупнее задания (формулы растут вместе с текстом)
                    return fit(self.TM(*v, size=hs, mscale=self.TXT.META.get("hw_mscale", 1.35)))
                return fit(self.T(wrap(v), 36, line_spacing=0.9))
            q1, q2 = hw("hw1"), hw("hw2")
            q3 = hw("hw3") if "hw3" in self.TXT.TX[self.LANG] else None     # третья задача — если есть в текстах
            qs = [q for q in (q1, q2, q3) if q is not None]
            if self.TXT.META.get("hw_same"):             # все задания одного размера — по самому ужатому
                hs = self.TXT.META.get("hw_size", 36)
                ks = []
                for k in ("hw1", "hw2", "hw3")[:len(qs)]:
                    v = self.tx(k)
                    raw = self.TM(*v, size=hs, mscale=self.TXT.META.get("hw_mscale", 1.35)) if isinstance(v, (list, tuple)) else None
                    ks.append(1.0 if raw is None or raw.width == 0 else qs[len(ks)].width / raw.width)
                kmin = min(ks)
                for q, k in zip(qs, ks):
                    q.scale(kmin / k)
            top = self.TXT.META.get("hw_top", 1.9)       # hw_top — верх заданий (без шапки можно выше)
            tot = sum(q.height for q in qs) + 0.5 * (len(qs) - 1)
            if tot > top + 2.15:                         # длинные условия: ужать задачи над «Пиши ответы»
                k = (top + 2.15) / tot
                for q in qs:
                    q.scale(k)
            q1.move_to([BOARD_CX, top - q1.height / 2, 0])
            for a_, b_ in zip(qs, qs[1:]):
                b_.next_to(a_, DOWN, buff=0.45).set_x(BOARD_CX)
            for n_, q in enumerate(qs):
                self.at(f"q{n_ + 1}")
                self.play(FadeIn(q, shift=UP * 0.2), run_time=0.8)
            self.at("com")
            com = on_board(self.T(self.tx("comments"), 38, YELLOW, weight=BOLD), -2.6)
            self.play(Write(com), run_time=0.8)
            self.say(self.y, self.tx("y_hw"))
            self.play(self.x.change("wink"), run_time=0.4)
            self.at("series")
            if not self.TXT.META.get("minimal"):        # в минималистичном виде список серии не показываем
                sc = self.series_card()
                self.play(FadeIn(sc, shift=LEFT * 0.2), run_time=0.7)
            self.at("bye")
            self.unsay()
            self.play(self.x.wave(), self.y.change("happy"), run_time=1.4)
            self.finish()
            return
        c1 = [card_content(s) for s in opts1]
        c2 = [card_content(s) for s in opts2]
        wide = max(m.width for m in c1 + c2) > 1.15   # длинные варианты — сетка 2 × 2
        five = len(c1) == 5 or len(c2) == 5            # БИЛ: A–E — сетка 3 + 2
        def cards(cs):
            if len(cs) == 5 and any(isinstance(m, Text) for m in cs):
                f = min([1.0] + [0.25 / m.height for m in cs if m.height > 0.25])
                for m in cs:
                    m.scale(f)
                return self.options(cs, "A", width=4.2, height=0.46, cols=2, buff=0.12)
            if len(cs) == 5:
                hi = 0.8 if any(m.height > 0.45 for m in cs) else 0.62
                return self.options(cs, "A", width=2.9, height=hi, cols=3, buff=0.16)
            if wide:
                return self.options(cs, "A", width=4.2, height=0.68, cols=2, buff=0.18)
            return self.options(cs, "A")
        y1, y2 = (0.95, -1.5) if (wide or five) else (1.1, -1.15)
        self.at("q1")
        o1 = on_board(cards(c1), y1)
        q1 = fit(self.T(self.tx("hw1"), 30)).next_to(o1, UP, buff=0.25).set_x(BOARD_CX)
        self.play(FadeIn(q1), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in o1], lag_ratio=0.15), run_time=0.9)
        self.at("q2")
        o2 = on_board(cards(c2), y2)
        q2 = fit(self.T(self.tx("hw2"), 30)).next_to(o2, UP, buff=0.25).set_x(BOARD_CX)
        self.play(FadeIn(q2), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in o2], lag_ratio=0.15), run_time=0.9)
        self.at("com")
        com = on_board(self.T(self.tx("comments"), 38, YELLOW, weight=BOLD), -2.6)
        self.play(Write(com), run_time=0.8)
        self.say(self.y, self.tx("y_hw"))
        self.play(self.x.change("wink"), run_time=0.4)
        self.at("series")
        sc = self.series_card()
        self.play(FadeIn(sc, shift=LEFT * 0.2), run_time=0.7)
        self.at("bye")
        self.unsay()
        self.play(self.x.wave(), self.y.change("happy"), run_time=1.4)
        self.finish()

    # -------- список серии (финал)
    def series_card(self):
        s = self.series()
        n = self.TXT.META["n"]
        head = self.T(self.tx("series_head"), 24, GREY_B)
        rows = VGroup(*[self.T(f"{i + 1}  {v}", 24, YELLOW if i + 1 == n else GREY_A)
                        for i, v in enumerate(s["videos"])]).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        g = VGroup(head, rows).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        fit(g, BUBBLE_R - BUBBLE_L)
        g.move_to([(BUBBLE_L + BUBBLE_R) / 2, 1.6, 0])
        return g


COMMON_SERIES = {
    "ru": dict(name="НИШ: Натуральные числа и делимость",
               videos=["Признаки делимости", "Простые и составные числа", "НОД и НОК"]),
    "kz": dict(name="НЗМ: Натурал сандар және бөлінгіштік",
               videos=["Бөлінгіштік белгілері", "Жай және құрама сандар", "ЕҮОБ және ЕКОЕ"]),
}


# ---------------------------------------------------------------- решето Эратосфена
class Sieve(VGroup):
    """Таблица 1–50 (5 строк по 10). cell(n) — клетка, num(n) — число."""

    def __init__(self, n=50, cols=10, side=0.72, size=30, **kw):
        super().__init__(**kw)
        self.cells, self.nums, self.strikes = {}, {}, {}
        for k in range(1, n + 1):
            r, c = divmod(k - 1, cols)
            sq = Square(side_length=side, stroke_color=GREY_D, stroke_width=2,
                        fill_color=C_CARD, fill_opacity=1).move_to([c * side, -r * side, 0])
            t = MathTex(str(k), font_size=size).move_to(sq)
            self.cells[k], self.nums[k] = sq, t
            self.add(sq, t)
        self.side = side

    def strike_anims(self, ks, color=C_COMP):
        anims = []
        for k in ks:
            if k in self.strikes:
                continue
            sq = self.cells[k]
            ln = Line(sq.get_corner(DL) + UR * 0.12, sq.get_corner(UR) + DL * 0.12, stroke_color=color, stroke_width=3)
            self.strikes[k] = ln
            anims.append(AnimationGroup(Create(ln), self.nums[k].animate.set_color(color).set_opacity(0.6),
                                        sq.animate.set_fill(color, 0.12)))
        return anims

    def prime_anim(self, k):
        ring = Circle(radius=self.side * 0.42, stroke_color=C_PRIME, stroke_width=4).move_to(self.cells[k])
        return ring, AnimationGroup(Create(ring), self.nums[k].animate.set_color(C_PRIME),
                                    self.cells[k].animate.set_fill(C_PRIME, 0.18))


def tree_node(tex, pos, color=WHITE, size=44):
    p = list(pos) + [0.0] * (3 - len(pos))
    return MathTex(tex, font_size=size, color=color).move_to(np.array(p, dtype=float))


def tree_edge(a, b, color=GREY_B):
    return Line(a.get_bottom() + DOWN * 0.05, b.get_top() + UP * 0.05, stroke_color=color, stroke_width=3)


# ---------------------------------------------------------------- генерация txt озвучки
def write_texts(txt_module, project_dir, base, langs=("ru", "kz")):
    """texts/<base>_<lang>.txt: чистый текст, ниже служебный блок (тайминги, сценарий, ответы, запуск)."""
    out = Path(project_dir) / "texts"
    out.mkdir(exist_ok=True)
    head = {"ru": "НЕ ОЗВУЧИВАТЬ", "kz": "ОЗВУЧКАҒА ЕНБЕЙДІ"}
    for lang in langs:
        narr = txt_module.NARR[lang]
        lines = []
        for ch, text in narr.items():
            lines.append(clean_narration(text, lang))
            lines.append("")
        lines.append("=" * 60)
        lines.append(head[lang])
        lines.append("=" * 60)
        total = 0.0
        lines.append("Тайминги глав (оценка по тексту; после записи — по звуку):")
        for i, (ch, text) in enumerate(narr.items(), 1):
            _, end = chapter_timing(text, lang)
            m0, s0 = divmod(int(total), 60)
            title = txt_module.TX[lang][f"{ch}_title"]
            lines.append(f"  {m0}:{s0:02d}  Глава {i}. {title}  ({end:.0f} с)")
            total += end
        m, s = divmod(int(total), 60)
        lines.append(f"  Итого ≈ {m}:{s:02d}")
        lines.append("")
        lines.append("Сценарий по главам (что на экране):")
        for i, (ch, desc) in enumerate(txt_module.META["scenario"].items(), 1):
            lines.append(f"  Глава {i}. {desc}")
        lines.append("")
        lines.append("Текст с метками синхронизации {метка} и паузами {~сек}:")
        for i, (ch, text) in enumerate(narr.items(), 1):
            lines.append(f"  [{ch}] " + re.sub(r"\s+", " ", text).strip())
        lines.append("")
        lines.append("Ответы на домашнее задание (в ролике НЕ показывать):")
        for a in txt_module.META["answers"]:
            lines.append(f"  {a}")
        lines.append("")
        lines.append("Запуск (из папки проекта):")
        lines.append(f"  черновик:  python ..\\nish_build.py . {base} {lang} -ql")
        lines.append(f"  финал:     python ..\\nish_build.py . {base} {lang} -qh")
        lines.append(f"  одна глава: manim -ql {base}_{lang}.py {txt_module.META['prefix']}Ch1{lang.upper()}")
        (out / f"{base}_{lang}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def make_scenes(chapters, txt, lang, modname):
    """Классы <prefix>Ch<i><LANG> для обёрток _ru.py / _kz.py (Manim находит их по __module__)."""
    out = {}
    for i, base in enumerate(chapters, 1):
        name = f"{txt.META['prefix']}Ch{i}{lang.upper()}"
        out[name] = type(name, (base,), {"LANG": lang, "__module__": modname})
    return out
