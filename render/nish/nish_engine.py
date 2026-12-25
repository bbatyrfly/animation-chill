"""
Движок роликов курса НИШ (серии 02–10): глава = список действий по меткам озвучки.

Модуль текстов ролика (sources/<key>_texts.py) задаёт:
  NARR   {lang: {ch: текст с метками {b}}}
  TX     {lang: {ключ: строка | список частей}}   части: "$tex" — формула, иначе текст
  META   n, prefix, series {lang: {name, videos}}, scenario, answers
  SCRIPT {ch: [(метка, [действие, ...]), ...]}      ch1…ch5 (ch1 — с заставкой)
  HW     ([4 варианта ДЗ 1], [4 варианта ДЗ 2])     ch6 — типовая глава ДЗ

Действия (кортежи), id — имя объекта на доске:
  ("t", id, key[, opt])        текст из TX           ("raw", id, "строка"[, opt])   текст как есть
  ("m", id, tex|[части][, opt])  формула             ("tm", id, key[, opt])          строка «текст+формула»
  ("row", id, [элементы][, opt]) ряд: ("m",tex,c) ("t",key,c) ("raw",s,c) ("ok",) ("no",) ("gap",)
  ("digits", id, "2 346"[, opt])  число по цифрам    ("dsum", id_src, total)         сумма цифр «стекает»
  ("opts", id, [4 варианта], верная_буква[, opt])  варианты: "@key" — текст из TX, иначе формула/текст
  ("lab", opts, i, tex[, c])  подпись под карточкой  ("elim", opts, i)  ("good", opts, i)
  ("x", id)  ловушка: «Стоп!» + крест              ("cross", id)  крест без реплики
  ("col", id, c[, части])  перекрасить              ("to", id, действие-без-id)  заменить объект
  ("fade", id, ...)   ("clear",)   ("gap", h)   ("at", y)  курсор доски
  ("say", "x"|"y", key)   ("unsay",)   ("emo", "x"|"y", эмоция|nod|shake|hop|wave)
  ("pause",)   ("rule", key[, y])   ("sum", [ключи])  ("sumline", i)  ("shot",)   ("wait", сек)
  Картинки: ("nl", id, a, b, шаг, [(x, tex, c)], opt)  числовая прямая
            ("bars", id, [(числитель, знаменатель, c)], opt)  полоски долей
            ("pies", id, [(числитель, знаменатель, c)], opt)  «пиццы»
            ("plane", id, (x0,x1), (y0,y1), [(x, y, tex, c)], opt)  координатная плоскость
            ("poly", id, [[x,y]...], {вершина: подпись}, [(i, j, tex)], opt)  фигура с подписями сторон
            ("table", id, [шапка], [[ячейки]], opt)  ячейка "@key" — текст из TX
            ("chart", id, [подписи], [значения], opt)  столбчатая диаграмма
            ("grid", id, строки, столбцы, закрашено, c)  сетка клеток (проценты)
  opt — словарь: size, c (цвет), y, x, w (ширина), gap, lead (подпись слева, ключ TX)
Цвета: y жёлтый, g зелёный (верно), r красный (ошибка), o оранжевый, b голубой, p розовый, w белый, s серый.
"""
import json
import math
from fractions import Fraction

import numpy as np
from nish_div_common import *  # noqa: F401,F403
from nish_div_common import make_scenes as _make_scenes
from nish_fly import Fly

PAL = {"y": YELLOW, "g": C_OK, "r": C_ERR, "o": C_COMP, "b": C_COMMON, "p": C_OUT, "w": WHITE,
       "s": GREY_B, "t": C_TITLE, "pr": C_PRIME, "cs": "#6F8CFF", "sn": "#FF6B6B"}
TOP = 2.3          # верх доски
BOTTOM = -3.75
LOW = -2.75        # ниже — место рамки правила и «Нажми паузу» (y = -3.25)
RULE_Y = -3.25


def col(c):
    if c is None:
        return WHITE
    return PAL.get(c, c)


def _has_cyr(s):
    return any("а" <= ch.lower() <= "я" or ch in "ёәғқңөұүһі" for ch in s)


class EScene(Fly, NishScene):
    SCRIPT = None
    HW = None

    # ---------------------------------------------------------------- паузы «Запиши»
    HOLD_TX = {"ru": "Запиши", "kz": "Жазып алыңыз"}

    def _holds(self, until):
        """Тишина перед очисткой доски: картинка стоит, внизу подпись и убывающая полоска."""
        if not hasattr(self, "_hl"):
            f = self.PROJECT / "audio" / f"timings_{self.LANG}.json" if self.PROJECT else None
            self._hl = list(json.loads(f.read_text(encoding="utf-8")).get(self.CH, {}).get("holds", [])) if f and f.exists() else []
        while self._hl and self._hl[0][0] < until - 0.5:
            a, b = self._hl.pop(0)
            b = min(b, until) - 0.15
            if a + 0.2 > self.now():
                self.wait(a + 0.2 - self.now())
            T = b - self.now()
            if T < 1.2:
                continue
            tx = self.T(self.HOLD_TX[self.LANG], 34, GREY_A)
            tx.move_to([BOARD_L + 0.3, -3.35, 0], aligned_edge=LEFT)
            x0 = tx.get_right()[0] + 0.35
            bg = Line([x0, -3.4, 0], [x0 + 3.2, -3.4, 0], color=GREY_D, stroke_width=8)
            fg = Line([x0, -3.4, 0], [x0 + 3.2, -3.4, 0], color=C_OK, stroke_width=8)
            self.play(FadeIn(tx), FadeIn(bg), FadeIn(fg), run_time=0.3)
            self.play(fg.animate.put_start_and_end_on([x0, -3.4, 0], [x0 + 0.02, -3.4, 0]), run_time=T - 0.55, rate_func=linear)
            self.play(FadeOut(tx), FadeOut(bg), FadeOut(fg), run_time=0.25)
            self._last_show = None

    def at(self, beat):
        self._holds(self.beats[beat.split("<")[0]])
        super().at(beat)

    def finish(self):
        self._holds(self.end - 0.3)
        super().finish()

    # ---------------------------------------------------------------- запуск
    def construct(self):
        self.items, self.cur, self.stack = {}, TOP, []
        self._sum = None
        if self.CH == "ch6":
            self.homework(*self.TXT.HW)
            return
        steps = self.TXT.SCRIPT[self.CH]
        if self.CH == "ch1":
            card = self.title_card()
        else:
            self.intro()
        for k, (beat, actions) in enumerate(steps):
            self.at(beat)
            if k == 0 and self.CH == "ch1":
                self.play(FadeOut(card), run_time=0.5)
                self.intro(appear=True, notitle=self.TXT.META.get("minimal", False))
            elif k == 0 and self.TXT.META.get("minimal") and self.title is not None:
                self.play(FadeOut(self.title), run_time=0.4)
                self.title = None
            if self.TXT.META.get("fit"):                # мало времени до следующего слова — действия быстрее, но не меньше 0,35
                nb = steps[k + 1][0] if k + 1 < len(steps) else None
                tn = (self.beats[nb.split("<")[0]] - (float(nb.split("<")[1]) if "<" in nb else 0)) if nb else self.end - 1.4
                if nb and any(x[0] in ("clear", "keep", "fade") for x in steps[k + 1][1]):
                    tn -= 0.95                          # перед очисткой доски результат должен постоять секунду
                est = sum(self._est(a) for a in actions)
                self._k = max(0.35, min(1.0, (tn - self.now() - 0.05) / est)) if est > 0 else 1.0
            for a in actions:
                self.do(a)
            self._k = 1.0
        self.finish()

    _k = 1.0

    def _est(self, a):
        """Примерная длительность действия, с."""
        o = a[-1] if isinstance(a[-1], dict) else {}
        k = a[0]
        if k == "ray":
            return o.get("rt", 0.8) + (0.3 if o.get("lab") else 0) + (0 if o.get("keep") else 0.25)
        if k in ("wait",):
            return a[1]
        if self.TXT.META.get("fly") and k in self.FLY_T:
            return self.FLY_T[k]
        return o.get("rt") or {"m": 0.6, "t": 0.6, "tm": 0.6, "uc": 0.6, "pt": 0.35, "arcR": 0.6, "proj": 0.7, "chord": 0.5, "dia": 0.5,
                               "to": 0.7, "emo": 0.4, "clear": 0.5, "keep": 0.4, "fade": 0.4, "quad": 0.45, "poly": 0.9, "fn": 1.0,
                               "cross": 0.5, "plab": 0.4, "hl": 0.45, "tanl": 1.3, "col": 0.4, "box": 0.4}.get(k, 0.6)

    def play(self, *an, **kw):
        if self._k < 1.0 and "run_time" in kw:
            kw["run_time"] = max(0.12, kw["run_time"] * self._k)
        return super().play(*an, **kw)

    def wait(self, *a, **kw):
        if self._k < 1.0 and a and a[0] <= 0.31:
            a = (max(0.05, a[0] * self._k),) + tuple(a[1:])
        return super().wait(*a, **kw)

    # ---------------------------------------------------------------- построение объектов
    def text_of(self, key):
        v = self.tx(key)
        return v

    def mk(self, kind, arg, opt=None):
        opt = opt or {}
        c = col(opt.get("c"))
        if kind == "t":
            m = self.T(self.text_of(arg), opt.get("size", 34), c, **({"weight": BOLD} if opt.get("bold") else {}))
        elif kind == "raw":
            m = self.T(arg, opt.get("size", 34), c)
        elif kind == "tm":
            parts = self.text_of(arg)
            m = self.TM(*parts, size=opt.get("size", 34), color=c, **({"mscale": opt["mscale"]} if "mscale" in opt else {}))
        elif kind == "m":
            parts = arg if isinstance(arg, (list, tuple)) else [arg]
            parts = [p.replace(r"\tfrac", r"\frac") for p in parts]          # полноразмерные дроби
            fs = max(opt.get("size", 52), 44)              # мельче 44 на 1080p не читается
            m = MathTex(*parts, font_size=fs * 0.85 if any(r"\frac" in p for p in parts) else fs, color=c)
            for i, cc in (opt.get("cols") or {}).items():
                m[i].set_color(col(cc))
        elif kind == "fp":                          # произведение дробей с адресуемыми числами: m.slots["n0"], ["d1"]…
            fs = opt.get("size", 96) * 0.85
            parts, slots = [], {}
            if opt.get("pre"):
                parts.append(MathTex(opt["pre"], font_size=fs, color=c))
            for i, (n, d) in enumerate(arg):
                num, den = MathTex(n, font_size=fs, color=c), MathTex(d, font_size=fs, color=c)
                w = max(num.width, den.width) + 0.22
                bar = Line(LEFT * w / 2, RIGHT * w / 2, stroke_width=fs / 22, color=c)
                num.next_to(bar, UP, buff=0.13)
                den.next_to(bar, DOWN, buff=0.13)
                slots[f"n{i}"], slots[f"d{i}"] = num, den
                parts.append(VGroup(num, bar, den))
                if i < len(arg) - 1:
                    parts.append(MathTex(opt.get("op", r"\cdot"), font_size=fs, color=c))
            body = VGroup(*parts).arrange(RIGHT, buff=0.3)
            for p_ in parts:                         # знаки и «=» — по черте дроби
                if isinstance(p_, MathTex):
                    p_.set_y(parts[-1][1].get_y() if isinstance(parts[-1], VGroup) else p_.get_y())
            pad = 0.62 * fs / 81                     # место сверху и снизу под новые числа после сокращения
            m = VGroup(body, Dot(body.get_top() + UP * pad, radius=0.001).set_opacity(0),
                       Dot(body.get_bottom() + DOWN * pad, radius=0.001).set_opacity(0))
            m.slots, m.fs = slots, fs
        elif kind == "colm":                        # столбик: {"rows": ["12,5 ", " 3,48"], "op": "+", "res": "15,98"} — строки одной длины
            fs = opt.get("size", 96)
            cw = MathTex("0", font_size=fs).width * 1.25
            rows = arg["rows"] + [arg["res"]]
            n = max(len(r) for r in rows)
            xs, x = [], 0.0
            for j in range(n):                       # запятая — узкая колонка
                w = cw * (0.45 if any(r.rjust(n)[j] == "," for r in rows) else 1.0)
                xs.append(x + w / 2)
                x += w
            m = VGroup()
            m.cells, m.res = [], []
            hstep = MathTex("0", font_size=fs).height * 1.6
            for i, r in enumerate(rows):
                r = r.rjust(n)
                cells = []
                for j, ch in enumerate(r):
                    if ch == " ":
                        d = MathTex("0", font_size=fs).set_opacity(0)
                    else:
                        d = MathTex("{,}" if ch == "," else ch, font_size=fs, color=c)
                    y = -i * hstep - (0.25 * hstep if i == len(rows) - 1 else 0)
                    d.move_to([xs[j], y, 0])
                    if ch == ",":
                        d.align_to(MathTex("0", font_size=fs).move_to([0, y, 0]), DOWN).shift(DOWN * 0.08)
                    if i == len(rows) - 1:
                        d.set_opacity(0)
                    cells.append(d)
                    m.add(d)
                m.cells.append(cells)
            op = MathTex(arg.get("op", "+"), font_size=fs, color=c).move_to([xs[0] - cw * 0.9, -hstep * (len(rows) - 2) * 0.5 - (hstep * 0.5 if len(rows) > 2 else 0), 0])
            m.add(op)
            ly = -(len(rows) - 2) * hstep - hstep * 0.62
            m.add(Line([xs[0] - cw * 1.2, ly, 0], [x, ly, 0], stroke_width=4, color=c))
            m.res = m.cells[-1]
        elif kind == "digits":
            m = digits_mob(arg, opt.get("size", 96), c)
        elif kind == "row":
            subs = []
            for e in arg:
                if e[0] == "ok":
                    subs.append(check_mark())
                elif e[0] == "no":
                    subs.append(x_mark())
                elif e[0] == "gap":
                    subs.append(Rectangle(width=e[1] if len(e) > 1 else 0.6, height=0.1, stroke_width=0,
                                          fill_opacity=0))
                else:
                    o = {"c": e[2]} if len(e) > 2 else {}
                    if "size" in opt:
                        o["size"] = opt["size"] if e[0] != "m" else opt["size"] * 1.5
                    subs.append(self.mk(e[0], e[1], o))
            m = VGroup(*subs).arrange(RIGHT, buff=opt.get("buff", 0.3))
        elif kind == "opts":
            contents, correct = arg
            cards = []
            for s in contents:
                if s.startswith("@"):
                    cards.append(self.T(self.text_of(s[1:]), opt.get("size", 34)))
                elif _has_cyr(s):
                    cards.append(self.T(s, opt.get("size", 34)))
                elif "frac" in s:
                    cards.append(MathTex(s.replace(r"\tfrac", r"\dfrac").replace(r"\frac", r"\dfrac")
                                         .replace(r"\ddfrac", r"\dfrac"), font_size=opt.get("msize", 40)))
                else:
                    cards.append(MathTex(s, font_size=opt.get("msize", 50)))
            hfr = 0.95 if len(contents) == 5 and any("frac" in s for s in contents) else 0.85
            txt5 = len(contents) == 5 and any(s.startswith("@") or _has_cyr(s) for s in contents)
            m = self.options(cards, correct, width=opt.get("w", 4.2 if txt5 else 2.0), height=opt.get("h", 0.55 if txt5 else hfr),
                             size=opt.get("size", 34), cols=opt.get("cols", 2 if txt5 else 4),
                             buff=opt.get("buff", 0.15 if txt5 else 0.3))
        elif kind == "nl":
            m = self.numline(*arg, **opt)
        elif kind == "bars":
            m = self.bars(arg, **opt)
        elif kind == "pies":
            m = self.pies(arg, **opt)
        elif kind == "clock":
            m = self.clock(*arg, **opt)
        elif kind == "circ":
            m = self.circ(*arg, **opt)
        elif kind == "cube":
            m = self.cube(*arg, **opt)
        elif kind == "net":
            m = self.net(*arg, **opt)
        elif kind == "lines":
            m = self.lines(*arg, **opt)
        elif kind == "venn":
            m = self.venn(*arg, **opt)
        elif kind == "nest":
            m = self.nest(*arg, **opt)
        elif kind == "plane":
            m = self.plane(*arg, **opt)
        elif kind == "poly":
            m = self.poly(*arg, **opt)
        elif kind == "table":
            m = self.table(*arg, **opt)
        elif kind == "ttab":
            m = self.ttab(*arg, **opt)
        elif kind == "chart":
            m = self.chart(*arg, **opt)
        elif kind == "fn":
            m = self.fn(*arg, **opt)
        elif kind == "lad":
            m = self.lad(arg, **opt)
        elif kind == "uc":
            m = self.ucirc(**opt)
        elif kind == "grid":
            m = self.grid(*arg, **({"side": opt["side"]} if "side" in opt else {}))
        else:
            raise ValueError(kind)
        if opt.get("lead"):
            lead = self.T(self.text_of(opt["lead"]), opt.get("lsize", 28), GREY_B)
            m = VGroup(lead, m).arrange(RIGHT, buff=0.35)
        return m

    def place(self, m, opt=None):
        opt = opt or {}
        fit(m, opt.get("maxw", BOARD_W - 0.2))
        m._maxw = opt.get("maxw", BOARD_W - 0.2)
        x = opt.get("x", BOARD_CX)
        if "y" in opt:
            m.move_to([x, opt["y"], 0])
            if opt.get("keep"):                     # картинка сбоку: курсор доски не трогаем
                return m
            if opt.get("left"):
                m.move_to([BOARD_L + 0.2, m.get_y(), 0], aligned_edge=LEFT)
            self.cur = min(self.cur, m.get_bottom()[1] - opt.get("gap", 0.28))
            return m
        m.move_to([x, self.cur - m.height / 2, 0])
        if opt.get("left"):
            m.move_to([BOARD_L + 0.2, m.get_y(), 0], aligned_edge=LEFT)
        if m.get_bottom()[1] < LOW and self.stack:
            self._compress(m, opt.get("gap", 0.28))
        else:
            self.cur = m.get_bottom()[1] - opt.get("gap", 0.28)
        self.stack.append(m)
        if m.get_bottom()[1] < LOW - 0.05:
            print(f"[!] доска переполнена {type(self).__name__}: низ {m.get_bottom()[1]:.2f}")
        return m

    def _compress(self, new, gap):
        """Доска не помещает новую строку: уменьшить всё и подтянуть вверх (анимация 0,4 с)."""
        items = self.stack
        hs = [it.height for it in items] + [new.height]
        total = sum(hs) + gap * (len(hs) - 1)
        f = max(0.55, min(1.0, (TOP - LOW) / total))
        y = TOP
        anims = []
        for it, h in zip(items, hs[:-1]):
            hh = h * f
            anims.append(it.animate.scale(f).move_to([it.get_x(), y - hh / 2, 0]))
            y -= hh + gap * f
        new.scale(f).move_to([new.get_x(), y - new.height / 2, 0])
        self.cur = new.get_bottom()[1] - gap * f
        if anims:
            self.play(*anims, run_time=0.4)

    def _attach(self, _id, extra):
        """Прикрепить крест/подпись к объекту доски, чтобы ужатие двигало их вместе."""
        m = self.items[_id]
        g = VGroup(m, extra)
        for i, it in enumerate(self.stack):
            if it is m:
                self.stack[i] = g
        return g

    # ---------------------------------------------------------------- действия
    def do(self, a):
        k = a[0]
        if k in ("fade", "clear", "sum"):
            self._hold_check(getattr(self, "_beat", "?"))
        self._do(a)
        if k not in ("fade", "clear", "sum", "gap", "at", "wait", "emo", "say", "unsay", "pause"):
            self._last_show = self.now()

    def _do(self, a):
        k = a[0]
        if self.TXT.META.get("fly") and self.fly_do(a):          # движения формул по смыслу (nish_fly.py)
            return
        if k in ("t", "raw", "tm", "m", "fp", "digits", "row", "nl", "bars", "pies", "plane", "poly", "table",
                 "chart", "grid", "clock", "circ", "cube", "net", "lines", "venn", "fn", "nest", "lad", "colm", "uc", "ttab"):
            _id = a[1]
            opt = a[3] if len(a) > 3 and isinstance(a[3], dict) else (a[-1] if isinstance(a[-1], dict) else {})
            if k == "plane":
                arg, opt = (a[2], a[3], a[4]), (a[5] if len(a) > 5 else {})
            elif k == "nl":
                arg, opt = (a[2], a[3], a[4], a[5]), (a[6] if len(a) > 6 else {})
            elif k in ("poly", "fn"):
                arg, opt = (a[2], a[3], a[4]), (a[5] if len(a) > 5 else {})
            elif k in ("table", "ttab"):
                arg, opt = (a[2], a[3]), (a[4] if len(a) > 4 else {})
            elif k == "chart":
                arg, opt = (a[2], a[3]), (a[4] if len(a) > 4 else {})
            elif k == "grid":
                arg, opt = (a[2], a[3], a[4], a[5]), (a[6] if len(a) > 6 else {})
            elif k in ("clock", "circ", "cube", "net", "lines", "venn", "nest"):
                arg = tuple(x for x in a[2:] if not isinstance(x, dict))
                opt = a[-1] if isinstance(a[-1], dict) else {}
            else:
                arg = a[2]
            m = self.mk(k, arg, opt)
            if opt.get("grp"):                      # строки одного списка — общий размер (по самой широкой)
                mw = opt.get("maxw", BOARD_W - 0.2)
                ws = [self.mk(k, g, opt).width for g in opt["grp"]] + [m.width]
                kk = min([1.0] + [mw / w for w in ws if w > 0])
                if kk < 1.0:
                    m.scale(kk)
            m = self.place(m, opt)
            self.items[_id] = m
            if "show" in opt:                       # пишем только часть объекта, остальное — действием «rv» на нужном слове
                anim = Write(VGroup(*[self._part(m, i) for i in opt["show"]]))
            elif k in ("m", "digits"):
                anim = Write(m)
            elif k == "fn":
                anim = Create(m)
            elif k == "uc":
                anim = Create(m)
            elif k in ("nl", "bars", "pies", "plane", "poly", "table", "ttab", "chart", "grid", "clock", "circ", "cube", "net", "lines", "venn", "nest"):
                anim = Create(m) if k in ("nl", "plane", "poly") else FadeIn(m, shift=UP * 0.15)
            else:
                anim = FadeIn(m, shift=UP * 0.2)
            self.play(anim, run_time=opt.get("rt", 1.4 if k == "fn" else 0.9 if k in ("nl", "plane", "poly", "table", "chart",
                                                                  "bars", "pies", "grid") else 0.6))
        elif k == "opts":
            _id, contents, correct = a[1], a[2], a[3]
            opt = a[4] if len(a) > 4 else {}
            m = self.place(self.mk("opts", (contents, correct), opt), opt)
            self.items[_id] = m
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in m], lag_ratio=0.15), run_time=1.0)
        elif k == "lab":
            cards, i, tex = self.items[a[1]], a[2], a[3]
            m = MathTex(tex, font_size=38, color=col(a[4] if len(a) > 4 else "s")).next_to(cards[i], DOWN, buff=0.12)
            self.items[f"{a[1]}_lab{i}"] = m
            self.play(FadeIn(m, shift=DOWN * 0.1), run_time=0.3)
            self._attach(a[1], m)
        elif k == "elim":
            card = self.items[a[1]][a[2]]
            lab = self.items.pop(f"{a[1]}_lab{a[2]}", None)
            if lab is not None:
                self.play(lab.animate.set_color(C_OUT), run_time=0.2)
            self.eliminate(card, rt=0.8)
            if lab is not None:
                self.play(FadeOut(lab), run_time=0.2)
        elif k == "good":
            card = self.items[a[1]][a[2]]
            lab = self.items.get(f"{a[1]}_lab{a[2]}")
            if lab is not None:
                self.play(lab.animate.set_color(C_OK), run_time=0.2)
            self.mark_correct(card)
            self.play(self.x.change("happy"), run_time=0.3)
        elif k == "x":
            m = self.items[a[1]]
            cr = self.stop(m)
            self.items[a[1] + "_cross"] = cr
            self._attach(a[1], cr)
        elif k == "hl":                             # ("hl", id, [(i, j)…], [цвет…]) — подсветить стороны фигуры; прежняя подсветка гаснет
            m = self.items[a[1]]
            V = m._shape.get_vertices()
            sides = a[2] if a[2] and isinstance(a[2][0], (list, tuple)) else ([a[2]] if a[2] else [])
            cs = a[3] if len(a) > 3 and isinstance(a[3], (list, tuple)) else [a[3] if len(a) > 3 else "y"] * len(sides)
            new = [Line(V[i], V[j], color=col(cc), stroke_width=11) for (i, j), cc in zip(sides, cs)]
            anims = [FadeOut(x) for x in m._hl] + [Create(x) for x in new]
            for x in m._hl:
                m.remove(x)
            if anims:
                self.play(*anims, run_time=0.45)
            for x in new:
                m.add(x)
            m._hl = new
        elif k == "cross":
            m = self.items[a[1]]
            cr = Cross(m, stroke_color=C_ERR, stroke_width=6)
            self.items[a[1] + "_cross"] = cr
            self.play(Create(cr), m.animate.set_color(C_ERR), run_time=0.5)
            self._attach(a[1], cr)
        elif k == "pair":                           # ("pair", id, [слот, слот], цвет) — показать, что с чем сокращается
            m = self.items[a[1]]
            xs = [m.slots[x] for x in a[2]]
            cc = col(a[3])
            boxes = [SurroundingRectangle(x, color=cc, buff=0.1, corner_radius=0.1, stroke_width=5) for x in xs]
            c0, c1 = boxes[0].get_center(), boxes[1].get_center()
            u = (c1 - c0) / max(np.linalg.norm(c1 - c0), 1e-6)
            r0 = 0.5 * min(boxes[0].width / max(abs(u[0]), 1e-6), boxes[0].height / max(abs(u[1]), 1e-6))
            r1 = 0.5 * min(boxes[1].width / max(abs(u[0]), 1e-6), boxes[1].height / max(abs(u[1]), 1e-6))
            ln = DashedLine(c0 + u * r0, c1 - u * r1, color=cc, stroke_width=4, dash_length=0.12)
            g = VGroup(*boxes, ln)
            self.items[f"{a[1]}_pr_{a[2][0]}"] = g
            self.play(*[Create(b) for b in boxes], Create(ln), *[x.animate.set_color(cc) for x in xs], run_time=0.5)
            m.add(g)                                 # рамки — часть формулы: при ужатии доски едут вместе с ней
        elif k == "cut":                            # ("cut", id, [слот, слот], [новое, новое]) — зачеркнуть пару, рядом новые числа
            m = self.items[a[1]]
            xs = [m.slots[x] for x in a[2]]
            cc = xs[0].get_color()
            pr = self.items.pop(f"{a[1]}_pr_{a[2][0]}", None)
            if pr is not None:
                m.remove(pr)                         # вынуть рамки из формулы, иначе FadeOut их не уберёт
            anims = [FadeOut(pr)] if pr is not None else []
            add = VGroup()
            for key, x, v in zip(a[2], xs, a[3]):
                sl = Line(x.get_corner(DL) + LEFT * 0.04 + DOWN * 0.04, x.get_corner(UR) + RIGHT * 0.04 + UP * 0.04,
                          color=cc, stroke_width=5)
                nv = MathTex(v, font_size=m.fs * 0.62, color=cc)
                nv.next_to(x, UP if key[0] == "n" else DOWN, buff=0.08)
                add.add(sl, nv)
                anims += [Create(sl), x.animate.set_color(GREY_B), FadeIn(nv, shift=(DOWN if key[0] == "n" else UP) * 0.15)]
            self.items[f"{a[1]}_ct_{a[2][0]}"] = add
            self.play(*anims, run_time=0.6)
            m.add(add)                               # зачёркивания и новые числа — часть формулы
        elif k == "cshow":                          # ("cshow", id, [номера знаков ответа слева]) — дописать ответ столбика
            m = self.items[a[1]]
            self.play(*[m.res[j].animate.set_opacity(1) for j in a[2]], run_time=0.35)
        elif k == "ccol":                           # ("ccol", id, колонка, цвет) — подсветить колонку столбика (запятые)
            m = self.items[a[1]]
            self.play(*[r[a[2]].animate.set_color(col(a[3])) for r in m.cells[:-1]], run_time=0.35)
        elif k == "cset":                           # ("cset", id, строка, колонка, знак, цвет) — дописать знак (ноль)
            m = self.items[a[1]]
            old_ = m.cells[a[2]][a[3]]
            nw = MathTex(a[4], font_size=old_.font_size if hasattr(old_, "font_size") else 96, color=col(a[5])).move_to(old_)
            m.cells[a[2]][a[3]] = nw
            m.remove(old_)
            m.add(nw)
            self.play(FadeIn(nw, scale=1.4), run_time=0.35)
        elif k == "box":                            # ("box", id, часть, цвет) — рамка вокруг части; убрать: ("fade", "<id>_bx<часть>")
            m = self.items[a[1]]
            bx = SurroundingRectangle(self._part(m, a[2]), color=col(a[3]), buff=0.08, stroke_width=5)
            self.items[f"{a[1]}_bx{a[2]}"] = bx
            self.play(Create(bx), self._part(m, a[2]).animate.set_color(col(a[3])), run_time=0.4)
            bx._child = True
            m.add(bx)
        elif k == "strike":                         # ("strike", id, часть) — зачеркнуть часть красным
            m = self.items[a[1]]
            x = self._part(m, a[2])
            sl = Line(x.get_corner(DL) + LEFT * 0.05, x.get_corner(UR) + RIGHT * 0.05, color=C_ERR, stroke_width=6)
            self.items[f"{a[1]}_st{a[2]}"] = sl
            self.play(Create(sl), x.animate.set_color(C_ERR), run_time=0.4)
            sl._child = True
            m.add(sl)
        elif k == "under":                          # ("under", id, часть, ключ TX, цвет, ряд) — подпись под частью со стрелкой-линией
            m = self.items[a[1]]
            x = self._part(m, a[2])
            lb = self.T(self.text_of(a[3]), 30, col(a[4]))
            lb.move_to([x.get_x(), m.get_bottom()[1] - 0.45 - 0.55 * a[5], 0])
            ln = Line(x.get_bottom() + DOWN * 0.08, lb.get_top() + UP * 0.06, color=col(a[4]), stroke_width=3)
            g = VGroup(ln, lb)
            self.items[f"{a[1]}_un{a[2]}"] = g
            self.play(Create(ln), FadeIn(lb), x.animate.set_color(col(a[4])), run_time=0.45)
            g._child = True
            m.add(g)
        elif k == "rv":                             # ("rv", id, часть[, часть…]) — дописать части объекта (номер или (строка, ячейка))
            m = self.items[a[1]]
            self.play(Write(VGroup(*[self._part(m, i) for i in a[2:]])), run_time=0.3)
        elif k == "cols":                           # ("cols", [(id, цвет, часть), …]) — перекрасить сразу несколько частей
            self.play(*[self._part(self.items[i], j).animate.set_color(col(c)) for i, c, j in a[1]], run_time=0.3)
        elif k == "col":
            m = self.items[a[1]]
            tgt = m[a[3]] if len(a) > 3 else m
            self.play(tgt.animate.set_color(col(a[2])), run_time=0.4)
        elif k == "to":
            old = self.items[a[1]]
            spec = a[2]
            opt = spec[2] if len(spec) > 2 else {}
            new = self.mk(spec[0], spec[1], opt)
            fit(new, opt.get("maxw", getattr(old, "_maxw", BOARD_W - 0.2)))
            sc = min(1.0, old.height / new.height) if any(it is old for it in self.stack) and old.height < new.height \
                and old.width < BOARD_W - 0.3 and new.height > 0 else 1.0
            extra = []
            if opt.get("flow"):                     # строка в колонке: верх на месте, ширина по колонке, нижние строки сдвигаются
                new._maxw = opt.get("maxw", getattr(old, "_maxw", BOARD_W - 0.2))
                fit(new, new._maxw)
                new.move_to(old).align_to(old, UP)
                dh = new.height - old.height
                idx = [i for i, it in enumerate(self.stack) if it is old]
                if idx and dh > 0.02:
                    below = self.stack[idx[0] + 1:]
                    extra = [it.animate.shift(DOWN * dh) for it in below]
                    self.cur -= dh
                    low = min([new.get_bottom()[1]] + [it.get_bottom()[1] - dh for it in below])
                    if low < LOW - 0.05:
                        print(f"[!] доска переполнена {type(self).__name__}: низ {low:.2f}")
            elif opt.get("top"):                    # растущий объект (столбик деления): верх на месте, ниже сдвигается курсор
                new.move_to(old).align_to(old, UP)
                self.cur = min(self.cur, new.get_bottom()[1] - 0.28)
            else:
                new.scale(max(sc, 0.8)).move_to(old)
            for i, it in enumerate(self.stack):
                if it is old:
                    self.stack[i] = new
            self.items[a[1]] = new
            self.play(ReplacementTransform(old, new), *extra, run_time=0.7)
        elif k == "fill":                            # ("fill", id, [(номер части, заливка[, обводка]), …]) — изменить заливку колец «nest»
            g = self.items[a[1]]
            self.play(*[g[p[0]].animate.set_fill(opacity=p[1]).set_stroke(opacity=p[2] if len(p) > 2 else 1)
                        for p in a[2]], run_time=0.6)
        elif k == "ring":                            # ("ring", id, внешнее, внутреннее, цвет, заливка) — подсветка кольца между овалами;
            g = self.items[a[1]]                     # кольцо встаёт в группу после овалов (номер = число овалов), подписи остаются поверх
            n = sum(isinstance(m, Ellipse) for m in g)
            r = Difference(g[a[2]], g[a[3]], color=col(a[4]), fill_color=col(a[4]), fill_opacity=a[5], stroke_width=8)
            g.submobjects.insert(n, r)
            labs = [m for m in g if m.__dict__.get("_ring") == a[2]]
            self.play(FadeIn(r), *[Indicate(m, color=YELLOW, scale_factor=1.4) for m in labs], run_time=0.8)
        elif k == "ray":                            # ("ray", uc, от°, до°[, opt]) — луч поворачивается, дуга-спираль, подпись угла
            self.uc_ray(*a[1:])
        elif k == "quad":                           # ("quad", uc, номер, цвет) — закрасить четверть с римской цифрой
            self.uc_quad(*a[1:])
        elif k == "proj":                           # ("proj", uc, угол°, что[, opt]) — cos/sin на осях, треугольник, подпись P
            self.uc_proj(*a[1:])
        elif k == "tanl":                           # ("tanl", uc, угол°[, до°][, opt]) — линия тангенсов x = 1 и отрезок tg α
            self.uc_tan(*a[1:])
        elif k == "tfill":                          # ("tfill", таблица, строка, [ячейки], цвет[, opt]) — заполнить строку
            self.tfill(*a[1:])
        elif k == "pt":                             # ("pt", uc, угол°, tex, цвет[, opt]) — точка на окружности с подписью
            self.uc_pt(*a[1:])
        elif k == "chord":                          # ("chord", uc, "y"|"x", значение, подпись, цвет[, opt]) — прямая y = a или x = a через окружность
            self.uc_chord(*a[1:])
        elif k == "dia":                            # ("dia", uc, угол°, цвет[, подпись[, opt]]) — прямая через центр (корни тангенса)
            self.uc_dia(*a[1:])
        elif k == "arcR":                           # ("arcR", uc, от°, до°, цвет, подпись[, opt]) — выделить дугу окружности
            self.uc_arc(*a[1:])
        elif k == "fade":
            ms = [self.items.pop(i) for i in a[1:] if i in self.items]
            sub = [m for m in ms if getattr(m, "_child", False)]   # рамки, подписи — часть формулы: вынуть, не трогая стек
            for m in sub:
                for it in self.items.values():
                    if m in it.submobjects:
                        it.remove(m)
            self.stack = [it for it in self.stack if not any((it is m or m in it.submobjects) and m not in sub for m in ms)]
            for i in list(self.items):
                if any(i.startswith(x + "_") for x in a[1:]):
                    ms.append(self.items.pop(i))
            if ms:
                self.play(*[FadeOut(m) for m in ms], run_time=0.4)
        elif k == "keep":                           # ("keep", id…) — убрать с доски всё, кроме названных объектов; курсор — наверх
            keep = set(a[1:])
            ms = [self.items.pop(i) for i in list(self.items) if i not in keep]
            for m in ms:
                for it in self.items.values():
                    if m in it.submobjects:
                        it.remove(m)
                    if getattr(it, "rg", None) is m:
                        it.rg = None
            self.stack = [it for it in self.stack if any(it is v for v in self.items.values())]
            self.cur = min([TOP] + [it.get_bottom()[1] - 0.28 for it in self.stack])
            if ms:
                self.play(*[FadeOut(m) for m in ms], run_time=0.4)
        elif k == "plab":                           # ("plab", фигура, i, j, tex[, цвет]) — дописать подпись стороны
            m = self.items[a[1]]
            V = np.array(m._shape.get_vertices())
            if V.ndim < 2:                              # заглушка manim в прогоне без рендера
                V = np.zeros((8, 3))
            cen = sum(V) / len(V)
            mid = (V[a[2]] + V[a[3]]) / 2
            e = V[a[3]] - V[a[2]]
            d = np.array([-e[1], e[0], 0.0])
            if np.dot(d, mid - cen) < 0:
                d = -d
            d = d / (np.linalg.norm(d) + 1e-9)
            lb = MathTex(a[4], font_size=getattr(m, "_size", 46) - 2, color=col(a[5]) if len(a) > 5 else YELLOW)
            ext = abs(d[0]) * lb.width / 2 + abs(d[1]) * lb.height / 2
            lb.move_to(mid + d * (0.14 + ext))
            m.add(lb)
            self.play(FadeIn(lb, scale=0.7), run_time=0.4)
        elif k == "wait":                           # ("wait", с) — подержать картинку перед следующим действием
            self.wait(a[1])
        elif k == "clear":
            self.clear_board()
            self.items, self.cur, self.stack = {}, TOP, []
        elif k == "gap":
            self.cur -= a[1]
        elif k == "at":
            self.cur = a[1]
        elif k == "say":
            self.say(self.x if a[1] == "x" else self.y, self.tx(a[2]))
        elif k == "unsay":
            self.unsay()
        elif k == "emo":
            self.emo(self.x if a[1] == "x" else self.y, a[2])
        elif k == "pause":
            self.unsay()
            self.pause_card()
        elif k == "rule":
            y = a[2] if len(a) > 2 else RULE_Y
            if len(a) <= 2 and self.cur + 0.28 < LOW - 0.05:
                print(f"[!] рамка правила наезжает на доску {type(self).__name__}: низ доски {self.cur:.2f}")
            self.items["rule"] = self.rule_box(self.tx(a[1]), y, size=30)
        elif k == "sum":
            self.unsay()
            self.clear_board()
            self.items, self.cur, self.stack = {}, TOP, []
            head, frame, items, cap = self.summary_box([self.tx(x) for x in a[1]], y=-0.35)
            self._sum = (items, cap)
            self.play(FadeIn(head), Create(frame), run_time=0.6)
        elif k == "sumline":
            self.play(FadeIn(self._sum[0][a[1]], shift=RIGHT * 0.2), run_time=0.5)
        elif k == "shot":
            self.play(FadeIn(self._sum[1]), self.x.change("wink"), run_time=0.5)
        elif k == "dsum":
            src = self.items[a[1]]
            y = self.cur - 0.35
            line = self.digit_sum(src, a[2], [BOARD_CX, y, 0])
            self.items[a[1] + "_sum"] = line
            self.cur = line.get_bottom()[1] - 0.28
        elif k == "wait":
            self.wait(a[1])
        else:
            raise ValueError(f"неизвестное действие {k}")

    # ---------------------------------------------------------------- картинки
    def numline(self, a, b, step, marks, w=8.0, size=30, labels=True, arcs=(), **_):
        L = w
        x0 = -L / 2
        f = lambda v: x0 + (v - a) / (b - a) * L  # noqa: E731
        g = VGroup(Arrow([x0 - 0.2, 0, 0], [x0 + L + 0.4, 0, 0], buff=0, stroke_width=3, color=GREY_B,
                         max_tip_length_to_length_ratio=0.03))
        if step:
            v = a
            k = 0
            while v <= b + 1e-9 and k < 60:
                g.add(Line([f(v), -0.1, 0], [f(v), 0.1, 0], color=GREY_B, stroke_width=2))
                if labels:
                    s = str(Fraction(v).limit_denominator(100))
                    s = s if "/" not in s else r"\tfrac{%s}{%s}" % tuple(s.split("/"))
                    g.add(MathTex(s.replace("-", "-"), font_size=size, color=GREY_B).move_to([f(v), -0.4, 0]))
                v += step
                k += 1
        for i, (v, tex, c) in enumerate(marks):
            d = Dot([f(float(v)), 0, 0], radius=0.09, color=col(c))
            t = MathTex(tex, font_size=size + 4, color=col(c)).move_to([f(float(v)), 0.45 + 0.4 * (i % 2), 0])
            g.add(d, t)
        for (u, v, tex, c) in arcs:  # дуги-расстояния под прямой (рулетка)
            p, q = [f(float(u)), -0.15, 0], [f(float(v)), -0.15, 0]
            arc = ArcBetweenPoints(p, q, angle=PI / 2.2, color=col(c), stroke_width=4)
            lab = MathTex(tex, font_size=size + 2, color=col(c)).next_to(arc, DOWN, buff=0.08)
            g.add(arc, lab)
        return g

    def fn(self, xr, yr, curves, w=7.0, h=4.2, size=26, xt=(), yt=(), band=None, vband=None, area=None,
           rects=None, field=None, pts=(), vl=(), hl=(), segs=(), names=("x", "y"), **_):
        """График: оси xr×yr, кривые [{f: "выражение от x" | t/fx/fy: параметрическая, c, x: (a, b), lab, at}],
        band/vband — полоса (a, b, цвет), area {f, a, b, c[, g]} — заливка между f и g (или осью),
        rects {f, a, b, n, c, side} — прямоугольники Римана, field {f: "y' от x, y", n} — поле направлений,
        pts [(x, y, tex, c)], vl/hl [(v, c)] — пунктир, xt/yt [(v, tex)] — подписи делений."""
        ux, uy = w / (xr[1] - xr[0]), h / (yr[1] - yr[0])
        ax = Axes(x_range=[xr[0], xr[1], 1], y_range=[yr[0], yr[1], 1], x_length=w, y_length=h,
                  axis_config={"color": GREY_B, "stroke_width": 2, "include_ticks": False}, tips=True)
        g = VGroup()
        ev = lambda e, **v: np.asarray(eval(e, {"np": np, "pi": np.pi, "e": np.e, **v}), dtype=float)  # noqa: E731
        P = lambda x, y: ax.c2p(x, y)  # noqa: E731
        if band:
            g.add(Polygon(P(xr[0], band[0]), P(xr[1], band[0]), P(xr[1], band[1]), P(xr[0], band[1]),
                          stroke_width=0, fill_color=col(band[2] if len(band) > 2 else "y"), fill_opacity=0.22))
        if vband:
            g.add(Polygon(P(vband[0], yr[0]), P(vband[1], yr[0]), P(vband[1], yr[1]), P(vband[0], yr[1]),
                          stroke_width=0, fill_color=col(vband[2] if len(vband) > 2 else "y"), fill_opacity=0.22))
        if area:
            xs = np.linspace(area["a"], area["b"], 160)
            ys = np.clip(ev(area["f"], x=xs) * np.ones_like(xs), yr[0], yr[1])
            ys0 = np.clip(ev(area["g"], x=xs) * np.ones_like(xs), yr[0], yr[1]) if area.get("g") else 0 * xs
            pp = [P(x, y) for x, y in zip(xs, ys)] + [P(x, y) for x, y in zip(xs[::-1], ys0[::-1])]
            g.add(Polygon(*pp, stroke_width=0, fill_color=col(area.get("c", "g")), fill_opacity=0.35))
        if rects:
            a, b, n = rects["a"], rects["b"], rects["n"]
            dx = (b - a) / n
            for i in range(n):
                xi = a + (i + {"l": 0, "r": 1, "m": 0.5}[rects.get("side", "l")]) * dx
                yi = float(np.clip(ev(rects["f"], x=np.array(xi)), yr[0], yr[1]))
                g.add(Polygon(P(a + i * dx, 0), P(a + (i + 1) * dx, 0), P(a + (i + 1) * dx, yi), P(a + i * dx, yi),
                              stroke_color=col(rects.get("c", "o")), stroke_width=2,
                              fill_color=col(rects.get("c", "o")), fill_opacity=0.3))
        if field:
            n = field.get("n", 13)
            L = 0.32 * min(w / n, h / n) / max(ux, uy) * max(ux, uy)
            for xi in np.linspace(xr[0] + 0.3, xr[1] - 0.3, n):
                for yi in np.linspace(yr[0] + 0.3, yr[1] - 0.3, max(5, int(n * h / w))):
                    k = float(ev(field["f"], x=np.array(xi), y=np.array(yi)))
                    d = np.array([ux, k * uy, 0.0])
                    d = d / (np.linalg.norm(d) + 1e-9) * L
                    c0 = P(xi, yi)
                    g.add(Line(c0 - d, c0 + d, color=GREY_C, stroke_width=2))
        g.add(ax)
        for v, c in vl:
            g.add(DashedLine(P(v, yr[0]), P(v, yr[1]), color=col(c), stroke_width=2.5))
        for v, c in hl:
            g.add(DashedLine(P(xr[0], v), P(xr[1], v), color=col(c), stroke_width=2.5))
        for cv in curves:
            if "t" in cv:
                ts = np.linspace(cv["t"][0], cv["t"][1], 400)
                xs, ys = ev(cv["fx"], t=ts) * np.ones_like(ts), ev(cv["fy"], t=ts) * np.ones_like(ts)
            else:
                a, b = cv.get("x", xr)
                xs = np.linspace(a, b, 500)
                with np.errstate(all="ignore"):
                    ys = ev(cv["f"], x=xs) * np.ones_like(xs)
            ok = np.isfinite(ys) & (ys >= yr[0] - 1e-9) & (ys <= yr[1] + 1e-9) & (xs >= xr[0] - 1e-9) & (xs <= xr[1] + 1e-9)
            seg = []
            for x, y, o in list(zip(xs, ys, ok)) + [(0, 0, False)]:
                if o:
                    seg.append(P(x, y))
                elif len(seg) > 1:
                    g.add(VMobject(color=col(cv.get("c", "b")), stroke_width=cv.get("sw", 4)).set_points_as_corners(seg))
                    seg = []
                else:
                    seg = []
            if cv.get("lab"):
                at = cv.get("at", (xs[ok][-1], ys[ok][-1]) if ok.any() else (xr[1], yr[1]))
                g.add(MathTex(cv["lab"], font_size=size + 4, color=col(cv.get("c", "b"))).next_to(P(*at), UR, buff=0.08))
        for sg in segs:
            g.add(Line(P(sg[0], sg[1]), P(sg[2], sg[3]), color=col(sg[4] if len(sg) > 4 else "y"), stroke_width=3))
        for x, y, tex, c in pts:
            p = P(x, y)
            g.add(Dot(p, radius=0.08, color=col(c)))
            if tex:
                g.add(MathTex(tex, font_size=size, color=col(c)).next_to(p, UR, buff=0.06))
        for v, tex in xt:
            g.add(Line(P(v, 0) + DOWN * 0.07, P(v, 0) + UP * 0.07, color=GREY_B, stroke_width=2))
            g.add(MathTex(tex, font_size=size, color=GREY_B).next_to(P(v, 0), DOWN, buff=0.12))
        for v, tex in yt:
            g.add(Line(P(0, v) + LEFT * 0.07, P(0, v) + RIGHT * 0.07, color=GREY_B, stroke_width=2))
            g.add(MathTex(tex, font_size=size, color=GREY_B).next_to(P(0, v), LEFT, buff=0.12))
        g.add(MathTex(names[0], font_size=size, color=GREY_B).next_to(ax.x_axis.get_end(), DOWN, buff=0.1))
        g.add(MathTex(names[1], font_size=size, color=GREY_B).next_to(ax.y_axis.get_end(), LEFT, buff=0.1))
        return g

    def bars(self, fr, w=6.0, h=0.5, size=40, lab=True, **_):
        rows = VGroup()
        for item in fr:
            n, d, c = item[:3]
            n2, c2 = (item[3], item[4]) if len(item) > 3 else (0, c)   # (n, d, c, n2, c2): ещё n2 клеток цветом c2
            cells = VGroup(*[Rectangle(width=w / d, height=h, stroke_color=WHITE, stroke_width=2,
                                       fill_color=col(c if i < n else c2), fill_opacity=0.85 if i < n + n2 else 0.0)
                             for i in range(d)]).arrange(RIGHT, buff=0)
            if lab:
                lb = MathTex(r"\frac{%d}{%d}" % (n, d), font_size=size * 0.8, color=col(c))
                rows.add(VGroup(lb, cells).arrange(RIGHT, buff=0.35))
            else:                                    # lab=False — полоска без подписи
                rows.add(VGroup(cells))
        rows.arrange(DOWN, buff=0.2, aligned_edge=RIGHT)
        return rows

    def pies(self, fr, r=0.75, size=40, lab=True, **_):
        g = VGroup()
        for item in fr:
            n, d, c = item[:3]
            n2, c2 = (item[3], item[4]) if len(item) > 3 else (0, c)   # (n, d, c, n2, c2): ещё n2 частей цветом c2
            sect = VGroup()
            for i in range(d):
                s = Sector(radius=r, start_angle=PI / 2 - i * TAU / d, angle=-TAU / d,
                           fill_color=col(c if i < n else c2), fill_opacity=0.85 if i < n + n2 else 0.08,
                           stroke_color=WHITE, stroke_width=2)
                sect.add(s)
            if lab:
                lb = MathTex(r"\frac{%d}{%d}" % (n, d), font_size=size * 0.8, color=col(c)).next_to(sect, DOWN, buff=0.15)
                g.add(VGroup(sect, lb))
            else:                                    # lab=False — круги без подписи-дроби
                g.add(VGroup(sect))
        return g.arrange(RIGHT, buff=0.8)

    def clock(self, h, mi, r=1.35, arc=True, **_):
        """Циферблат h:mi; дуга-угол между стрелками (жёлтая) с подписью в градусах."""
        g = VGroup(Circle(radius=r, color=GREY_B, stroke_width=4))
        for k in range(12):
            a = PI / 2 - k * TAU / 12
            p = np.array([np.cos(a), np.sin(a), 0])
            g.add(Line(p * r * 0.88, p * r, color=GREY_B, stroke_width=3))
            g.add(MathTex(str(12 if k == 0 else k), font_size=24, color=GREY_A).move_to(p * r * 0.72))
        am = PI / 2 - mi * TAU / 60                      # минутная
        ah = PI / 2 - (h % 12 + mi / 60) * TAU / 12      # часовая
        g.add(Line(ORIGIN, r * 0.85 * np.array([np.cos(am), np.sin(am), 0]), color=BLUE_C, stroke_width=6))
        g.add(Line(ORIGIN, r * 0.55 * np.array([np.cos(ah), np.sin(ah), 0]), color=ORANGE, stroke_width=8))
        g.add(Dot(ORIGIN, radius=0.06, color=WHITE))
        if arc:
            d = (ah - am) % TAU
            a0, ang = (am, d) if d <= PI else (ah, TAU - d)
            g.add(Arc(radius=r * 0.32, start_angle=a0, angle=ang, color=YELLOW, stroke_width=5))
        return g

    def ucirc(self, r=1.6, axes=True, ticks=False, xy=True, **_):
        """Окружность с осями (или циферблат) для углов поворота."""
        g = VGroup()
        if axes:
            for d in (RIGHT, UP):
                g.add(Arrow(-d * (r + 0.4), d * (r + 0.55), buff=0, stroke_width=3, color=GREY_B,
                            max_tip_length_to_length_ratio=0.06))
            if xy:
                g.add(MathTex("x", font_size=30, color=GREY_B).move_to(RIGHT * (r + 0.55) + DOWN * 0.25),
                      MathTex("y", font_size=30, color=GREY_B).move_to(UP * (r + 0.55) + LEFT * 0.25))
        circ = Circle(radius=r, color=C_COMMON, stroke_width=4)
        g.add(circ)
        if ticks:
            for k in range(12):
                an = PI / 2 - k * TAU / 12
                p = np.array([np.cos(an), np.sin(an), 0])
                g.add(Line(p * r * 0.88, p * r, color=GREY_B, stroke_width=3))
                g.add(MathTex(str(12 if k == 0 else k), font_size=26, color=GREY_A).move_to(p * r * 0.72))
        g.add(Dot(ORIGIN, radius=0.06, color=WHITE))
        g.circ = circ
        g.rg = None
        return g

    @staticmethod
    def _u(d):
        return np.array([np.cos(d * DEGREES), np.sin(d * DEGREES), 0])

    def _lab(self, lab, size, c):
        if lab.startswith("@"):
            return self.TM(*self.text_of(lab[1:]), size=size, color=c) if isinstance(self.text_of(lab[1:]), (list, tuple)) \
                else self.T(self.text_of(lab[1:]), size, c)
        return self.T(lab, size, c) if _has_cyr(lab) else MathTex(lab, font_size=size * 1.2, color=c)

    def _uc(self, _id):
        m = self.items[_id]
        c0 = m.circ.get_center()
        R = m.circ.width / 2
        return m, c0, R

    def uc_ray(self, _id, d0, d1, opt=None):
        opt = opt or {}
        m, c0, R = self._uc(_id)
        cc = col(opt.get("c", "y"))
        old = m.rg
        if old is not None and not opt.get("keep"):
            m.remove(old)
            self.items.pop(f"{_id}_ray", None)
            self.play(FadeOut(old), run_time=0.25)
        r0 = 0.3 * R / 1.6
        u = self._u

        def spiral(d):
            if not opt.get("arc", True) or abs(d - d0) < 0.5:
                return VMobject()
            n = max(3, int(abs(d - d0) / 3))
            pts = [c0 + (r0 + 0.1 * R / 1.6 * abs(s - d0) / 360) * u(s) for s in np.linspace(d0, d, n)]
            return VMobject(stroke_color=cc, stroke_width=5).set_points_smoothly(pts)

        grp = VGroup(Line(c0, c0 + R * u(d0), color=cc, stroke_width=6), Dot(c0 + R * u(d0), radius=0.08, color=cc),
                     spiral(d0))

        def upd(mob, al):
            d = d0 + (d1 - d0) * al
            mob[0].become(Line(c0, c0 + R * u(d), color=cc, stroke_width=6))
            mob[1].move_to(c0 + R * u(d))
            mob[2].become(spiral(d))

        self.add(grp)
        self.play(UpdateFromAlphaFunc(grp, upd), run_time=opt.get("rt", 0.8 + abs(d1 - d0) / 360 * 0.9))
        if opt.get("lab"):
            la, lr = opt.get("lp", ((d0 + d1) / 2 if abs(d1 - d0) <= 200 else d1, None))
            lr = (r0 + 0.55) if lr is None and abs(d1 - d0) <= 200 else (R + 0.5 if lr is None else lr * R)
            lb = self._lab(opt["lab"], opt.get("size", 30), cc).move_to(c0 + lr * u(la))
            grp.add(lb)
            self.play(FadeIn(lb, scale=0.8), run_time=0.3)
        if old is not None and opt.get("keep"):
            grp = VGroup(old, grp)
            m.remove(old)
        m.rg = grp
        grp._child = True
        m.add(grp)
        self.items[f"{_id}_ray"] = grp

    def uc_quad(self, _id, n, c="b", opt=None):
        m, c0, R = self._uc(_id)
        sec = AnnularSector(inner_radius=0, outer_radius=R, angle=PI / 2, start_angle=(n - 1) * PI / 2, arc_center=c0,
                            fill_color=col(c), fill_opacity=0.32, stroke_width=0)
        opt = opt or {}
        if opt.get("t") == "-":                       # без подписи
            lb = VGroup()
        elif opt.get("t"):                            # своя подпись четверти: знак, функция, слово
            lb = self._lab(opt["t"], opt.get("size", 40), col(opt.get("tc", c)))
        else:
            lb = MathTex(["I", "II", "III", "IV"][n - 1], font_size=44, color=col(c))
        if len(lb) or opt.get("t") != "-":
            lb.move_to(c0 + opt.get("lr", 0.6) * R * self._u(opt.get("la", 45 + 90 * (n - 1))))   # la, lr — куда поставить подпись
        g = VGroup(sec, lb)
        g._child = True
        m.add(g)
        self.items[f"{_id}_q{n}"] = g
        self.play(FadeIn(g), run_time=0.45)

    def uc_pt(self, _id, d, lab, c="y", opt=None):
        opt = opt or {}
        m, c0, R = self._uc(_id)
        dot = Dot(c0 + R * self._u(d), radius=0.08, color=col(c))
        if opt.get("hollow"):
            dot = Circle(radius=0.09, color=col(c), stroke_width=4, fill_color=BG, fill_opacity=1).move_to(c0 + R * self._u(d))
        if not lab:
            g = VGroup(dot)
            g._child = True
            m.add(g)
            self.items[f"{_id}_p{d}"] = g
            self.play(FadeIn(dot, scale=1.6), run_time=0.35)
            return
        lb = self._lab(lab, opt.get("size", 38), col(c))
        u = self._u(opt.get("la", d))               # подпись снаружи: ближний к точке край — на зазоре gap (la — направление)
        ext = abs(u[0]) * lb.width / 2 + abs(u[1]) * lb.height / 2
        lb.move_to(c0 + R * self._u(d) + (opt.get("gap", 0.15) + ext) * u)
        g = VGroup(dot, lb)
        g._child = True
        m.add(g)
        self.items[f"{_id}_p{d}"] = g
        self.play(FadeIn(dot, scale=1.6), FadeIn(lb), run_time=0.35)

    def uc_proj(self, _id, d, what, opt=None):
        """cos — отрезок на оси x (синий) и пунктир от точки; sin — на оси y (красный); tri — катеты и гипотенуза 1;
        P — подпись точки P(cos α; sin α)."""
        opt = opt or {}
        m, c0, R = self._uc(_id)
        u = self._u(d)
        P = c0 + R * u
        fx, fy = c0 + R * u[0] * RIGHT, c0 + R * u[1] * UP
        g = VGroup()
        cos_c, sin_c = col("cs"), col("sn")
        lab = opt.get("lab", True)
        if what == "cos":
            g.add(DashedLine(P, fx, color=GREY_B, stroke_width=3, dash_length=0.08),
                  Line(c0, fx, color=cos_c, stroke_width=9))
            if lab:
                t = MathTex(opt.get("t", r"\cos\alpha"), font_size=opt.get("size", 40), color=cos_c)
                t.next_to(Line(c0, fx), DOWN if u[1] >= 0 else UP, buff=0.12)
                g.add(t)
        elif what == "sin":
            g.add(DashedLine(P, fy, color=GREY_B, stroke_width=3, dash_length=0.08),
                  Line(c0, fy, color=sin_c, stroke_width=9))
            if lab:
                t = MathTex(opt.get("t", r"\sin\alpha"), font_size=opt.get("size", 40), color=sin_c)
                t.next_to(Line(c0, fy), LEFT if u[0] >= 0 else RIGHT, buff=0.12)
                g.add(t)
        elif what == "tri":
            g.add(Line(c0, fx, color=cos_c, stroke_width=9), Line(fx, P, color=sin_c, stroke_width=9),
                  Line(c0, P, color=WHITE, stroke_width=6))
            one = MathTex("1", font_size=opt.get("size", 40), color=WHITE)
            nrm = np.array([-u[1], u[0], 0])
            one.move_to(c0 + 0.5 * (P - c0) + 0.28 * nrm)
            g.add(one)
            if lab:
                tc = MathTex(r"\cos\alpha", font_size=opt.get("size", 40), color=cos_c).next_to(Line(c0, fx), DOWN, buff=0.12)
                ts = MathTex(r"\sin\alpha", font_size=opt.get("size", 40), color=sin_c)
                ym = R * u[1] / 2                        # подпись синуса — снаружи окружности, на середине катета
                xo = np.sqrt(max(R * R - ym * ym, 0)) * (1 if u[0] >= 0 else -1)
                ts.move_to(c0 + np.array([xo + (0.15 + ts.width / 2) * (1 if u[0] >= 0 else -1), ym, 0]))
                g.add(tc, ts)
        elif what == "P":
            t = MathTex(opt.get("t", r"P(\cos\alpha;\,\sin\alpha)"), font_size=opt.get("size", 40), color=col(opt.get("c", "y")))
            la = self._u(opt.get("la", d))
            ext = abs(la[0]) * t.width / 2 + abs(la[1]) * t.height / 2
            t.move_to(P + (opt.get("gap", 0.15) + ext) * la)
            g.add(t)
        g._child = True
        m.add(g)
        self.items[f"{_id}_{what}{opt.get('id', '')}"] = g
        self.play(Create(g) if what != "P" else Write(g), run_time=opt.get("rt", 0.7))

    def uc_tan(self, _id, d0, d1=None, opt=None):
        """Касательная x = 1, луч до неё и отрезок tg α (зелёный). d1 — плавно повернуть угол до d1 (точка уходит вверх)."""
        if isinstance(d1, dict):
            d1, opt = None, d1
        opt = opt or {}
        m, c0, R = self._uc(_id)
        top = 3.85 - c0[1]                            # выше кадра не рисуем
        bot = -3.6 - c0[1]
        cc = col(opt.get("c", "g"))
        line = Line(c0 + np.array([R, max(bot, -R - 0.6), 0]), c0 + np.array([R, top, 0]), color=GREY_A, stroke_width=3)
        cap = MathTex("x=1", font_size=opt.get("size", 36), color=GREY_A).next_to(line.get_start(), DOWN, buff=0.08)
        u = self._u

        def parts(d):
            t = np.tan(d * DEGREES)
            y = float(np.clip(R * t, bot, top))
            if abs(y) < 1e-3:
                y = 1e-3
            T = c0 + np.array([R, y, 0])
            ray = Line(c0, T, color=GREY_B, stroke_width=3)
            seg = Line(c0 + R * RIGHT, T, color=cc, stroke_width=9)
            dot = Dot(T, radius=0.08, color=cc)
            lab = MathTex(r"\tg\alpha", font_size=opt.get("size", 40), color=cc)
            lab.next_to(c0 + np.array([R, min(max(y / 2, bot + 0.3), top - 0.3), 0]), RIGHT, buff=0.15)
            if abs(y) < 0.35:
                lab.set_opacity(0)
            return VGroup(ray, seg, dot, lab)
        if f"{_id}_tline" not in self.items:
            base = VGroup(line, cap)
            base._child = True
            m.add(base)
            self.items[f"{_id}_tline"] = base
            self.play(Create(line), FadeIn(cap), run_time=0.6)
        if opt.get("line"):                         # только касательная x = 1
            return
        old = self.items.pop(f"{_id}_tan", None)
        if old is not None:
            m.remove(old)
            self.remove(old)
        g = parts(d0)
        g._child = True
        m.add(g)
        self.items[f"{_id}_tan"] = g
        if old is None or d1 is None:
            self.play(Create(g), run_time=opt.get("rt0", 0.7))
        else:
            self.add(g)
        if d1 is not None:
            self.play(UpdateFromAlphaFunc(g, lambda mob, al: mob.become(parts(d0 + (d1 - d0) * al))),
                      run_time=opt.get("rt", 2.0))

    def uc_chord(self, _id, ax, v, lab, c="s", opt=None):
        opt = opt or {}
        m, c0, R = self._uc(_id)
        e = R + 0.3
        p, q = ((c0 + np.array([-e, v * R, 0]), c0 + np.array([e, v * R, 0])) if ax == "y"
                else (c0 + np.array([v * R, -e, 0]), c0 + np.array([v * R, e, 0])))
        g = VGroup(Line(p, q, color=col(c), stroke_width=4))
        if lab:
            lb = self._lab(lab, opt.get("size", 30), col(c))
            side = opt.get("side", RIGHT if ax == "y" else UP)
            lb.next_to(q if ax == "x" or side is RIGHT else p, side, buff=0.1)
            g.add(lb)
        g._child = True
        m.add(g)
        self.items[f"{_id}_ch{ax}{v:.2f}"] = g
        self.play(Create(g[0]), *[FadeIn(x) for x in g[1:]], run_time=opt.get("rt", 0.5))

    def uc_dia(self, _id, d, c="g", lab=None, opt=None):
        opt = opt or {}
        m, c0, R = self._uc(_id)
        u = self._u(d)
        g = VGroup(Line(c0 - (R + 0.15) * u, c0 + (R + 0.15) * u, color=col(c), stroke_width=4))
        g._child = True
        m.add(g)
        self.items[f"{_id}_di{d}"] = g
        self.play(Create(g), run_time=opt.get("rt", 0.5))

    def uc_arc(self, _id, d0, d1, c="y", lab=None, opt=None):
        opt = opt or {}
        m, c0, R = self._uc(_id)
        g = VGroup(Arc(radius=R, start_angle=d0 * DEGREES, angle=(d1 - d0) * DEGREES, arc_center=c0, color=col(c),
                       stroke_width=10))
        if opt.get("radii"):
            g.add(Line(c0, c0 + R * self._u(d0), color=col(c), stroke_width=4),
                  Line(c0, c0 + R * self._u(d1), color=col(c), stroke_width=4))
        if lab:
            g.add(self._lab(lab, opt.get("size", 30), col(c)).move_to(c0 + (R + opt.get("lr", 0.38)) * self._u((d0 + d1) / 2)))
        g._child = True
        m.add(g)
        k = sum(1 for i in self.items if i.startswith(f"{_id}_a"))
        self.items[f"{_id}_a{k}"] = g
        self.play(Create(g[0]), *[FadeIn(x) for x in g[1:]], run_time=opt.get("rt", 0.6))

    def circ(self, R, r=0, lab=None, c="b", **_):
        """Круг радиуса R (опц. внутренний r — кольцо) с радиусом-отрезком и подписью."""
        k = 1.25 / R
        g = VGroup(Circle(radius=R * k, color=col(c), fill_color=col(c), fill_opacity=0.25, stroke_width=4))
        if r:
            g.add(Circle(radius=r * k, color=col(c), fill_color="#0f1420", fill_opacity=1, stroke_width=4))
        g.add(Line(ORIGIN, RIGHT * R * k, color=YELLOW, stroke_width=4), Dot(ORIGIN, radius=0.05))
        if lab:
            g.add(MathTex(lab, font_size=30, color=YELLOW).next_to(g[-2], UP, buff=0.08))
        return g

    def cube(self, n=3, a=0.42, paint=None, **_):
        """Куб n×n×n из кубиков в изометрии; paint=True — раскраска по числу окрашенных граней."""
        cols = {3: RED_C, 2: ORANGE, 1: YELLOW, 0: GREY_D}
        g = VGroup()
        dx, dy = np.array([a * 0.5, a * 0.3, 0]), np.array([0, a, 0])
        for z in range(n):
            for y in range(n - 1, -1, -1):
                for x in range(n):
                    base = np.array([x * a, 0, 0]) + y * dx + z * dy
                    nf = sum(v in (0, n - 1) for v in (x, y, z))
                    c = cols[nf] if paint else BLUE_D
                    front = Polygon(base, base + [a, 0, 0], base + [a, a, 0], base + [0, a, 0],
                                    fill_color=c, fill_opacity=0.9, stroke_color=WHITE, stroke_width=1.5)
                    top = Polygon(base + dy, base + dy + [a, 0, 0], base + dy + [a, 0, 0] + dx, base + dy + dx,
                                  fill_color=c, fill_opacity=0.7, stroke_color=WHITE, stroke_width=1.5)
                    side = Polygon(base + [a, 0, 0], base + [a, 0, 0] + dx, base + [a, 0, 0] + dx + dy, base + [a, a, 0],
                                   fill_color=c, fill_opacity=0.55, stroke_color=WHITE, stroke_width=1.5)
                    g.add(VGroup(front, top, side))
        return g

    @staticmethod
    def _part(m, i):
        if isinstance(i, (list, tuple)):
            for j in i:
                m = m[j]
            return m
        return m[i]

    def lad(self, rows, size=60, c=None, **_):
        """Столбик деления: VGroup(черта, строка 1, строка 2, …); строка = VGroup(число, делитель)."""
        col_ = col(c) if c else WHITE
        h = 0.62 * size / 60
        nums = [MathTex(str(a), font_size=size, color=col_) for a, b in rows]
        divs = [MathTex(str(b) if b != "" else "0", font_size=size, color=col_).set_opacity(1 if b != "" else 0)
                for a, b in rows]                                       # пустой делитель — невидимый ноль
        w = max(n.width for n in nums)
        rws = VGroup()
        for k, (n, d) in enumerate(zip(nums, divs)):
            y = -k * h
            n.move_to([0, y, 0], aligned_edge=RIGHT).shift(LEFT * 0.18)
            d.move_to([0, y, 0], aligned_edge=LEFT).shift(RIGHT * 0.18)
            rws.add(VGroup(n, d))
        line = Line([0, h * 0.5, 0], [0, -(len(rows) - 0.5) * h, 0], stroke_width=3, color=col_)
        return VGroup(line, *rws)

    def lines(self, segs, scale=1.0, c="b", pts=None, labs=None, size=30, **_):
        """Отрезки [(x1, y1, x2, y2, цвет?)] в общей системе координат; pts — точки, labs — {(x, y): tex}."""
        g = VGroup()
        P = lambda x, y: np.array([x * scale, y * scale, 0.0])
        for sg in segs:
            g.add(Line(P(sg[0], sg[1]), P(sg[2], sg[3]), color=col(sg[4] if len(sg) > 4 else c), stroke_width=4))
        for x, y in (pts or []):
            g.add(Dot(P(x, y), radius=0.07, color=YELLOW))
        for (x, y), tex in (labs or {}).items():
            g.add(MathTex(tex, font_size=size, color=YELLOW).move_to(P(x, y)))
        return g

    def venn(self, vals=("", "", ""), names=("", ""), out=None, mode="cross", r=1.1, **_):
        """Круги Эйлера. mode: cross — пересекаются, nest — вложенные, apart — раздельные.
        vals — (только A, общее, только B) в разметке; names — подписи кругов (ключ TX через @ или формула)."""
        d = {"cross": 1.25, "apart": 2.6, "nest": 0.0}[mode]
        cA = Circle(radius=r, color=col("b"), fill_color=col("b"), fill_opacity=0.2, stroke_width=4).move_to(LEFT * d / 2)
        cB = Circle(radius=r * (0.55 if mode == "nest" else 1), color=col("o"), fill_color=col("o"), fill_opacity=0.2,
                    stroke_width=4).move_to(RIGHT * d / 2 + (DOWN * 0.35 if mode == "nest" else ORIGIN))
        g = VGroup(Rectangle(width=d + 2 * r + 0.8, height=2 * r + 0.9, stroke_color=GREY_B, stroke_width=2), cA, cB)
        pos = [cA.get_center() + LEFT * 0.45, (cA.get_center() + cB.get_center()) / 2, cB.get_center() + RIGHT * 0.45]
        if mode == "nest":
            pos = [cA.get_center() + UP * 0.6, None, cB.get_center()]
        for v, pnt in zip(vals, pos):
            if v and pnt is not None:
                g.add(MathTex(v, font_size=40, color=YELLOW).move_to(pnt))
        for nm, c, sgn in zip(names, (cA, cB), (-1, 1)):
            if nm:
                lab = self.T(self.text_of(nm[1:]), 24) if nm.startswith("@") else MathTex(nm, font_size=32)
                if mode == "nest" and sgn == 1:
                    lab.next_to(c, DOWN, buff=0.05).scale(0.9)
                else:
                    lab.next_to(c, UP, buff=0.08).shift(RIGHT * sgn * 0.4)
                g.add(lab)
        if out:
            g.add(MathTex(out, font_size=34, color=GREY_B).move_to(g[0].get_corner(DR) + UL * 0.3 + LEFT * 0.1))
        return g

    def nest(self, levels, w0=2.2, dw=2.1, h0=1.4, dh=1.15, size=46, **_):
        """Вложенные множества (эллипсы): levels = [(имя-формула, цвет, [числа-формулы]), …] — изнутри наружу.
        Имя — у верхнего края своего кольца, числа — в кольце слева и справа (во внутреннем — в центре)."""
        g = VGroup()
        prev = None
        for i, lev in enumerate(levels):
            name, c, nums = lev[:3]
            o = lev[3] if len(lev) > 3 else {}               # {"op": 0.4} — заливка кольца плотнее (полупрозрачное множество)
            w, h = w0 + dw * i, h0 + dh * i
            e = Ellipse(width=w, height=h, color=col(c), stroke_width=4, fill_color=col(c), fill_opacity=o.get("op", 0.10))
            g.add(e)
            if prev is None:
                g.add(MathTex(name, font_size=size + 4, color=col(c)).move_to([0, h / 2 - 0.3, 0]))
                spots = [[0, -0.12, 0], [0, -0.12, 0]]
                if len(nums) > 1:
                    spots = [[-w / 5, -0.12, 0], [w / 5, -0.12, 0]]
            else:
                pw, ph = prev
                g.add(MathTex(name, font_size=size + 4, color=col(c)).move_to([0, (h + ph) / 4, 0]))
                xb = (w + pw) / 4
                spots = [[-xb, -0.05, 0], [xb, -0.05, 0]]
            for t, pnt in zip(nums, spots):
                lab = MathTex(t, font_size=size, color=YELLOW).move_to(pnt)
                lab.__dict__["_ring"] = i                 # подпись в кольце i (для подсветки кольца)
                g.add(lab)
            prev = (w, h)
        rings = [m for m in g if isinstance(m, Ellipse)]          # подписи поверх всех заливок
        return VGroup(*rings, *[m for m in g if not isinstance(m, Ellipse)])

    def net(self, cells, side=0.6, c="b", **_):
        """Клетки (строка, столбец, подпись, цвет?) — развёртка куба, виды из кубиков."""
        g = VGroup()
        for cell in cells:
            r, q = cell[0], cell[1]
            lab = cell[2] if len(cell) > 2 else ""
            cc = cell[3] if len(cell) > 3 else c
            sq = Square(side_length=side, stroke_color=WHITE, stroke_width=2.5, fill_color=col(cc),
                        fill_opacity=0.55).move_to([q * side, -r * side, 0])
            g.add(sq)
            if lab:
                g.add(MathTex(lab, font_size=side * 60).move_to(sq))
        return g

    def plane(self, xr, yr, pts, unit=0.45, size=28, poly=None, grid=False, **_):
        ax = Axes(x_range=[xr[0], xr[1], 1], y_range=[yr[0], yr[1], 1],
                  x_length=(xr[1] - xr[0]) * unit, y_length=(yr[1] - yr[0]) * unit,
                  axis_config={"color": GREY_B, "stroke_width": 2, "include_ticks": True, "tick_size": 0.05},
                  tips=True)
        g = VGroup(ax)
        g.add(MathTex("x", font_size=size, color=GREY_B).next_to(ax.x_axis.get_end(), DOWN, buff=0.1))
        g.add(MathTex("y", font_size=size, color=GREY_B).next_to(ax.y_axis.get_end(), LEFT, buff=0.1))
        g.add(MathTex("0", font_size=size - 4, color=GREY_B).next_to(ax.c2p(0, 0), DL, buff=0.06))
        if grid:                                     # клетки
            for gx in range(xr[0], xr[1] + 1):
                g.add(Line(ax.c2p(gx, yr[0]), ax.c2p(gx, yr[1]), color=GREY_D, stroke_width=1))
            for gy in range(yr[0], yr[1] + 1):
                g.add(Line(ax.c2p(xr[0], gy), ax.c2p(xr[1], gy), color=GREY_D, stroke_width=1))
        if poly:
            g.add(Polygon(*[ax.c2p(x, y) for x, y, *_ in pts], stroke_color=col(poly), stroke_width=4,
                          fill_color=col(poly), fill_opacity=0.18))
        for x, y, tex, c in pts:
            p = ax.c2p(x, y)
            g.add(Dot(p, radius=0.08, color=col(c)))
            if tex:
                g.add(MathTex(tex, font_size=size, color=col(c)).next_to(p, UR, buff=0.06))
        return g

    def poly(self, pts, names, sides, size=32, scale=1.0, c="b", fill=0.15, angs=None, rt=None, asz=None, **_):
        P = [np.array([x * scale, y * scale, 0.0]) for x, y in pts]
        shape = Polygon(*P, stroke_color=col(c), stroke_width=4, fill_color=col(c), fill_opacity=fill)
        g = VGroup(shape)
        g._shape, g._hl, g._size = shape, [], size
        for gp in (_.get("ghost") or []):               # пунктирный контур рядом (вторая половина фигуры)
            G = [np.array([x * scale, y * scale, 0.0]) for x, y in gp]
            for q0, q1 in zip(G, G[1:]):
                g.add(DashedLine(q0, q1, color=GREY_B, stroke_width=3, dash_length=0.1))
        if len(P) == 3 and rt is not False:         # прямой угол треугольника — квадратик
            for i in range(3):
                a1, a2 = P[i - 1] - P[i], P[(i + 1) % 3] - P[i]
                a1, a2 = a1 / np.linalg.norm(a1), a2 / np.linalg.norm(a2)
                if abs(np.dot(a1, a2)) < 0.02:
                    q = 0.26
                    sq = VMobject(stroke_color=col(c), stroke_width=3)
                    sq.set_points_as_corners([P[i] + a1 * q, P[i] + (a1 + a2) * q, P[i] + a2 * q])
                    g.add(sq)
        cen = sum(P) / len(P)
        for i, nm in (names or {}).items():
            d = P[i] - cen
            d = d / (np.linalg.norm(d) + 1e-9)
            g.add(MathTex(nm, font_size=size).move_to(P[i] + d * 0.32))
        for i, j, tex in (sides or []):
            mid = (P[i] + P[j]) / 2
            e = P[j] - P[i]
            d = np.array([-e[1], e[0], 0.0])           # нормаль к стороне, наружу от центра
            if np.dot(d, mid - cen) < 0:
                d = -d
            d = d / (np.linalg.norm(d) + 1e-9)
            lb = MathTex(tex, font_size=size - 2, color=YELLOW)
            ext = abs(d[0]) * lb.width / 2 + abs(d[1]) * lb.height / 2   # зазор от стороны до ближнего края подписи
            g.add(lb.move_to(mid + d * (0.14 + ext)))
        for i, (tex, cc) in (angs or {}).items():  # подписи углов внутри фигуры — по биссектрисе, чтобы влезли в угол
            n = len(P)
            a1 = P[i - 1] - P[i]
            a2 = P[(i + 1) % n] - P[i]
            a1, a2 = a1 / np.linalg.norm(a1), a2 / np.linalg.norm(a2)
            u = a1 + a2
            u = u / (np.linalg.norm(u) + 1e-9)
            half = np.arccos(np.clip(np.dot(a1, a2), -1, 1)) / 2
            lb = MathTex(tex, font_size=asz or round(size * 0.8), color=col(cc))
            rad = max(lb.width, lb.height) / 2 + 0.04
            ra = 0.55                                 # дуга угла
            t1, t2 = np.arctan2(a1[1], a1[0]), np.arctan2(a2[1], a2[0])
            sw = (t2 - t1) % (2 * np.pi)
            st = t1 if sw <= np.pi else t2
            sw = sw if sw <= np.pi else 2 * np.pi - sw
            g.add(Arc(radius=ra, start_angle=st, angle=sw, arc_center=P[i], color=col(cc), stroke_width=5))
            r = max(ra + rad + 0.06, rad / max(np.sin(half), 0.05) + 0.03)
            g.add(lb.move_to(P[i] + u * r))
        return g

    def cell(self, s, size):
        if isinstance(s, str) and s.startswith("@"):
            return self.T(self.text_of(s[1:]), size)
        if isinstance(s, str) and _has_cyr(s):
            return self.T(s, size)
        return MathTex(str(s), font_size=size * 1.3)

    def table(self, head, rows, size=26, **_):
        data = [list(head)] + [list(r) for r in rows]
        mobs = [[self.cell(s, size) for s in r] for r in data]
        ncol = len(head)
        cw = [max(mobs[i][j].width for i in range(len(mobs))) + 0.5 for j in range(ncol)]
        rh = max(m.height for r in mobs for m in r) + 0.35
        g = VGroup()
        x0 = -sum(cw) / 2
        for i, r in enumerate(mobs):
            x = x0
            for j, m in enumerate(r):
                box = Rectangle(width=cw[j], height=rh, stroke_color=GREY_B, stroke_width=2,
                                fill_color=C_CARD if i else "#22304a", fill_opacity=1)
                box.move_to([x + cw[j] / 2, -i * rh, 0])
                m.move_to(box)
                if i == 0:
                    m.set_color(C_TITLE)
                g.add(box, m)
                x += cw[j]
        return g

    def ttab(self, head, rows, cw=1.7, rh=0.95, size=44, hide=(), pre=None, **_):
        """Таблица значений: шапка (углы) и подписи строк слева; ячейки пустые, их пишет «tfill».
        hide — строки, скрытые до «tfill ... {"lab": True}»; pre — {строка: [ячейки]} уже заполнено."""
        g = VGroup()
        g._rh, g._size, g._box, g._lab, g._cell = rh, size, {}, {}, {}
        g._hidden = set(hide)
        nr, nc = len(rows) + 1, len(head)
        w0 = cw * 0.95
        for i in range(nr):
            for j in range(nc):
                w = w0 if j == 0 else cw
                x = (0 if j == 0 else w0 + (j - 1) * cw) + w / 2
                head_cell = i == 0 or j == 0
                box = Rectangle(width=w, height=rh, stroke_color=GREY_B, stroke_width=2,
                                fill_color="#22304a" if head_cell else C_CARD, fill_opacity=1).move_to([x, -i * rh, 0])
                g.add(box)
                g._box[(i, j)] = box
                tex = head[j] if i == 0 else (rows[i - 1] if j == 0 else None)
                if tex is not None:
                    lb = self.T(self.text_of(tex[1:]), size * 0.8) if tex.startswith("@") else MathTex(tex, font_size=size)
                    lb.set_color(C_TITLE).move_to(box)
                    g.add(lb)
                    g._lab[(i, j)] = lb
        for i in g._hidden:
            for j in range(nc):
                g._box[(i, j)].set_opacity(0)
            g._lab[(i, 0)].set_opacity(0)
        for r, cells in (pre or {}).items():
            for j, tex in enumerate(cells):
                t = self._tcell(g, r, j + 1, tex, WHITE, scale=1.0)
                g.add(t)
                g._cell[(r, j + 1)] = t
        return g

    def _tcell(self, g, i, j, tex, color, scale=None):
        box = g._box[(i, j)]
        k = box.height / g._rh if scale is None else scale
        if tex in ("-", "—"):
            t = Line(LEFT * 0.22, RIGHT * 0.22, color=color, stroke_width=4)
        else:
            t = MathTex(tex, font_size=g._size, color=color)
        t.scale(k)
        if t.width > box.width * 0.88:
            t.scale_to_fit_width(box.width * 0.88)
        if t.height > box.height * 0.88:
            t.scale_to_fit_height(box.height * 0.88)
        return t.move_to(box)

    def tfill(self, _id, row, cells, c="w", opt=None):
        """Пишет ячейки строки по очереди; opt: lab — сначала показать скрытую строку, rt — время, from — с какого столбца."""
        opt = opt or {}
        g = self.items[_id]
        anims = []
        if opt.get("lab") and row in g._hidden:
            g._hidden.discard(row)
            parts = [g._box[(row, j)] for j in range(len([1 for (i, _) in g._box if i == row]))] + [g._lab[(row, 0)]]
            self.play(*[p.animate.set_opacity(1) for p in parts], run_time=0.5)
        j0 = opt.get("from", 1)
        new, old = [], []
        for n, tex in enumerate(cells):
            j = j0 + n
            t = self._tcell(g, row, j, tex, col(c))
            if (row, j) in g._cell:
                old.append(g._cell[(row, j)])
                anims.append(ReplacementTransform(g._cell[(row, j)], t))
            else:
                anims.append(FadeIn(t, scale=0.6))
            g.add(t)
            g._cell[(row, j)] = t
        if anims:
            self.play(LaggedStart(*anims, lag_ratio=opt.get("lag", 0.35)), run_time=opt.get("rt", 1.6))
        for o in old:
            g.remove(o)

    def chart(self, labels, values, c="b", h=2.4, bw=0.7, size=26, base=0, **_):
        b0 = base
        vmax = max(values)
        g = VGroup()
        base = Line([0, 0, 0], [len(values) * (bw + 0.35) + 0.2, 0, 0], color=GREY_B, stroke_width=2)
        g.add(base)
        for i, (lb, v) in enumerate(zip(labels, values)):
            x = 0.35 + i * (bw + 0.35) + bw / 2
            hh = h * (v - b0) / (vmax - b0)
            r = Rectangle(width=bw, height=hh, stroke_width=0, fill_color=col(c), fill_opacity=0.85)
            r.move_to([x, hh / 2, 0])
            g.add(r, MathTex(str(v), font_size=size + 4).next_to(r, UP, buff=0.08), self.cell(lb, size).move_to([x, -0.3, 0]))
        if b0:
            g.add(MathTex(str(b0), font_size=size, color=GREY_B).next_to(g[0], LEFT, buff=0.12))
        return g

    def grid(self, rows, cols, filled, c, side=0.26):
        g = VGroup()
        for i in range(rows):
            for j in range(cols):
                k = i * cols + j
                g.add(Square(side_length=side, stroke_color=GREY_D, stroke_width=1.5, fill_color=col(c),
                             fill_opacity=0.85 if k < filled else 0.05).move_to([j * side, -i * side, 0]))
        return g


def make_scenes_engine(txt, lang, modname, project):
    global TOP
    TOP = txt.META.get("top", 2.3)                     # верх доски: без шапки можно выше
    chapters = []
    for ch in txt.NARR["ru"]:
        chapters.append(type(f"E{ch}", (EScene,), {"CH": ch, "TXT": txt, "PROJECT": project}))
    return _make_scenes(chapters, txt, lang, modname)
