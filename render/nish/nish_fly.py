"""Движения формул по смыслу (вместо превращения одной формулы в другую целиком).
Формула разбирается на знаки; одинаковые знаки едут на своё место, новые собираются по очереди, числа и дроби прилетают
оттуда, откуда они взялись. Включается META["fly"].

  ("m", id, tex, {"st": [части], "src": [(что, откуда)]})   части показываются действием nx
  ("nx", id)                 следующая часть формулы
  ("to", id, ("m", tex, …))  общее остаётся и сдвигается, лишнее гаснет, новое прилетает; одинаковые дроби меняются местами по дуге
  ("dup", new, src, tex, opt) копия строки опускается ниже и меняет отличающиеся знаки
  ("cancel", "a,b", tex)     зачеркнуть одинаковые множители      ("blink", id, tex, n)  подчеркнуть вниманием n-е вхождение
  ("frame", id[, tex])       рамка ответа                         ("pal", {знак: цвет})  цвета знаков
"""
import re
from difflib import SequenceMatcher

import manim
import numpy as np
from manim import *

STUB = "stub" in str(getattr(manim, "__file__", ""))
FR_S, FR_D = [r"[", r"\alpha", "+", r"\beta", "/", "2", "]"], [r"[", r"\alpha", "-", r"\beta", "/", "2", "]"]
C_S, C_D, C_A, C_B = "#51CF66", "#66D9E8", YELLOW, "#FFA94D"
FUN = ("sin", "cos", "tg", "ctg")
ONE = {r"\alpha", r"\beta", r"\cdot", r"\to", r"\pi"}


def parse(tex):
    """-> [(знак, число глифов)]; дробь: "[" числитель "/" знаменатель "]" (скобки без глифов, "/" — черта)"""
    out, i = [], 0

    def brace(j):
        while tex[j] == " ": j += 1
        if tex[j] != "{": 
            m = re.match(r"\\[a-zA-Z]+|.", tex[j:]); return m[0], j + len(m[0])
        d, k = 0, j
        while True:
            d += {"{": 1, "}": -1}.get(tex[k], 0); k += 1
            if d == 0: return tex[j + 1:k - 1], k
    while i < len(tex):
        c = tex[i:]
        if m := re.match(r"\s+|\\[ ,;!]|\\quad|\\qquad|~|\\left|\\right", c): i += len(m[0]); continue
        if c.startswith(r"\frac"):
            a, i = brace(i + 5); b, i = brace(i); out += [("[", 0)] + parse(a) + [("/", 1)] + parse(b) + [("]", 0)]; continue
        if c.startswith(r"\sqrt"):
            a, i = brace(i + 5); out.append(("√" + a, 2 + sum(n for _, n in parse(a)))); continue
        if m := re.match(r"\\(sin|cos|tg|ctg)(?![a-z])", c): out.append((m[1], len(m[1]))); i += len(m[0]); continue
        if m := re.match(r"(\d+)(\^\\circ|[xy])?", c):
            out.append((m[1] + ({"^\\circ": "°"}.get(m[2], m[2]) if m[2] else ""), len(m[1]) + bool(m[2]))); i += len(m[0]); continue
        if m := re.match(r"\\[a-zA-Z]+", c):
            assert m[0] in ONE, m[0]; out.append((m[0], 1)); i += len(m[0]); continue
        out.append((c[0], 1)); i += 1
    return out


def find(names, frag, a=0, b=None):
    n = len(frag); b = len(names) if b is None else b
    return [(i, i + n) for i in range(a, b - n + 1) if names[i:i + n] == frag]


def sq(a, b): return squish_rate_func(smooth, a, b)


class Fly:
    pal = None

    # ------------------------------------------------ разметка
    def fl_mark(self, m, tex, st=None, base=WHITE):
        """Связать глифы со знаками, раскрасить."""
        if STUB: return m
        tk = parse(tex); g = list(m[0]); n = sum(k for _, k in tk)
        if n != len(g): print(f"[!] fly: глифов {len(g)}, ожидалось {n}: {tex}")
        m.nm, m.gl, p = [t for t, _ in tk], [], 0
        for _, k in tk: m.gl.append(g[p:p + k]); p += k
        m.vis = len(tk) if not st else len(parse(st[0])); m.stages = []
        if st:
            s = 0
            for q in st: s += len(parse(q)); m.stages.append(s)
            assert s == len(tk), (tex, st)
        pal = {r"\alpha": C_A, r"\beta": C_B, **(self.pal or {})}
        for t, gg in zip(m.nm, m.gl):
            for x in gg: x.set_color(pal.get(t, base))
        for fr, c in ((FR_S, C_S), (FR_D, C_D)):
            for a, b in find(m.nm, fr):
                for x in self.gs(m, a, b): x.set_color(c)
        for x in self.gs(m, m.vis, len(m.nm)): x.set_opacity(0)
        return m

    @staticmethod
    def gs(m, a, b): return [x for q in m.gl[a:b] for x in q]

    # ------------------------------------------------ откуда прилетает
    def fl_src(self, frag, me, lim, used, once=False):
        """Глифы такого же фрагмента на доске: сначала другие строки (снизу вверх), потом левая часть самой формулы."""
        pool = [o for o in reversed(list(self.items.values())) if o is not me and hasattr(o, "nm")]
        res = []
        for o in pool: res += [(o, p) for p in find(o.nm, frag, 0, o.vis)]
        own = [(me, p) for p in find(me.nm, frag, 0, lim)] if me is not None else []
        res = res + own
        if not res: return None
        k = used.get(tuple(frag), 0); used[tuple(frag)] = k + 1
        same = [r for r in res if r[0] is res[0][0]]
        if once and k >= len(same): return None
        o, (a, b) = same[min(k, len(same) - 1)]
        return [x.copy().set_opacity(1) for x in self.gs(o, a, b)]

    def fl_units(self, nm, a, b, maps):
        """Делим участок на единицы: заданные фрагменты, дроби полусуммы/полуразности, знаки."""
        i = a; out = []
        while i < b:
            for d, s in maps:
                if nm[i:i + len(d)] == d and i + len(d) <= b: out.append((i, i + len(d), s)); i += len(d); break
            else:
                for fr in (FR_S, FR_D):
                    if nm[i:i + 7] == fr and i + 7 <= b: out.append((i, i + 7, None)); i += 7; break
                else: out.append((i, i + 1, None)); i += 1
        return out

    def fl_has(self, frag, me, lim):
        return any(find(o.nm, frag, 0, o.vis) for o in self.items.values() if o is not me and hasattr(o, "nm")) or bool(find(me.nm, frag, 0, lim))

    def fl_in(self, m, a, b, maps, t0=0.0, lim=None, gone=None):
        """Анимации появления знаков [a, b): прилетают или собираются; t0 — доля времени, с которой начинаем."""
        lim = a if lim is None else lim; U = []
        for u in self.fl_units(m.nm, a, b, maps):
            fr = m.nm[u[0]:u[1]]
            if u[2] is None and len(fr) == 7 and not self.fl_has(fr, m, lim) and not (gone and gone.get(tuple(fr))) and self.fl_has([r"\alpha"], m, lim):
                U += [(q, q + 1, None) for q in range(u[0], u[1])]
            else: U.append(u)
        U = [u for u in U if self.gs(m, u[0], u[1])]
        if not hasattr(m, "used"): m.used = {}
        an, used, n = [], {}, max(1, len(U))
        w = min(1.0, .62 + .5 / n) * (1 - t0) if n > 1 else 1 - t0
        ghosts = []
        for k, (i, j, s) in enumerate(U):
            s0 = t0 + (1 - t0 - w) * (k / max(1, n - 1)); rf = sq(s0, min(1.0, s0 + w))
            gg = self.gs(m, i, j); fin = [x.copy().set_opacity(1) for x in gg]; nm = m.nm[i:j]; src = None; arc = -1.1
            if gone and tuple(nm) in gone and gone[tuple(nm)]:
                src = gone[tuple(nm)].pop(0); arc = -2.0
            elif s is not None:                      # источник тратится один раз: второе такое же число просто появляется
                q = (tuple(nm), tuple(s)); c0 = m.used.get(q, 0); m.used[q] = c0 + 1
                src = self.fl_src(s, m, lim, {tuple(s): c0}, True)
            elif len(nm) > 1 or re.fullmatch(r"\d+(°|[xy])|\\alpha|\\beta|[xy]", nm[0]):
                src = self.fl_src(nm, m, lim, used)
            if src and (s is None or s == nm) and len(src) == len(gg) and all(len(p.points) == len(q.points) for p, q in zip(src, fin)):          # тот же знак: летит по дуге
                dx = fin[0].get_x() - src[0].get_x(); ar = arc if dx > 0 or arc < -1.5 else -arc      # обмен местами: одна дробь сверху, другая снизу
                if abs(dx) < .3: ar = 0
                for x, y, z in zip(gg, src, fin):
                    x.become(y); an.append(Transform(x, z, path_arc=ar, rate_func=rf))
            elif src:                                                            # значение: исходное слово съезжается в число
                c = VGroup(*fin).get_center(); gh = VGroup(*src); ghosts.append(gh)
                an.append(gh.animate(rate_func=sq(s0, s0 + w * .6)).move_to(c).scale(.55).set_opacity(0))
                self.fl_pop(gg, fin, c, sq(s0 + w * .4, min(1.0, s0 + w)), an)
            else:
                self.fl_pop(gg, fin, VGroup(*fin).get_center() + LEFT * .12, rf, an)
        return an, ghosts

    @staticmethod
    def fl_pop(gg, fin, c, rf, an):
        G = VGroup(*[x.copy() for x in fin]).scale(.45, about_point=c).set_opacity(0)
        for x, s, z in zip(gg, G, fin): x.become(s); an.append(Transform(x, z, rate_func=rf))

    def fl_run(self, an, gh, rt, extra=()):
        for g in gh: self.add(g)
        an = [a for a in an] + list(extra)
        if an: self.play(*an, run_time=rt)
        else: self.wait(rt)
        if gh: self.remove(*gh)

    def fl_maps(self, opt): return [([t for t, _ in parse(d)], [t for t, _ in parse(s)]) for d, s in opt.get("src", [])]

    def fl_look(self, m):
        return [self.x.look(LEFT + UP * .5), self.y.look(LEFT + UP * .5)] if self.x is not None and not STUB else []

    # ------------------------------------------------ действия
    FLY_T = {"m": .9, "nx": .75, "to": 1.0, "dup": 1.0, "cancel": .55, "blink": .7, "frame": .45, "pal": 0.0}

    def fly_do(self, a):
        """True, если действие выполнено здесь."""
        k = a[0]
        if k not in self.FLY_T or k == "m" and not isinstance(a[2], str): return False
        rt = self.FLY_T[k]
        if k == "pal": self.pal = a[1]; return True
        if STUB and k not in ("m", "to", "dup"):
            self.play(Animation(), run_time=rt); return True
        if k == "m":
            opt = a[3]; m = self.place(self.mk("m", a[2], opt), opt)
            self.items[a[1]] = m
            if STUB: self.play(Write(m), run_time=rt); return True
            self.fl_mark(m, a[2], opt.get("st"), self.fl_base(opt)); m.maps = self.fl_maps(opt)
            an, gh = self.fl_in(m, 0, m.vis, m.maps); self.add(m); self.fl_run(an, gh, rt)
        elif k == "nx":
            m = self.items[a[1]]; v = m.vis; e = next(s for s in m.stages if s > v)
            an, gh = self.fl_in(m, v, e, m.maps); m.vis = e; self.fl_run(an, gh, rt)
        elif k == "to":
            old = self.items[a[1]]; tex, opt = a[2][1], a[2][2]
            new = self.mk("m", tex, opt); mw = opt.get("maxw", getattr(old, "_maxw", 9.0)); new._maxw = mw
            if new.width > mw: new.scale(mw / new.width)
            sh = []
            if not STUB:
                f = getattr(old, "_f", 1.0); new.scale(f); new._f = f
                new.move_to(old).align_to(old, UP); dh = new.height - old.height
                ix = [i for i, it in enumerate(self.stack) if it is old]
                if ix and abs(dh) > .02:
                    if dh < 0: new.move_to(old)
                    else:
                        sh = [it.animate(rate_func=sq(0, .5)).shift(DOWN * dh) for it in self.stack[ix[0] + 1:]]; self.cur -= dh
                        low = min([new.get_bottom()[1]] + [it.get_bottom()[1] - dh for it in self.stack[ix[0] + 1:]])
                        if low < -2.8: print(f"[!] доска переполнена {type(self).__name__}: низ {low:.2f}")
            self.stack = [new if it is old else it for it in self.stack]; 
            if STUB: self.items[a[1]] = new; self.play(Write(new), run_time=rt); return True
            self.fl_mark(new, tex, None, self.fl_base(opt)); self.fl_morph(old, new, opt, rt, sh, a[1])
        elif k == "dup":
            src = self.items[a[2]]; opt = a[4]; new = self.place(self.mk("m", a[3], opt), opt)
            if STUB: self.items[a[1]] = new; self.play(Write(new), run_time=rt); return True
            self.fl_mark(new, a[3], None, self.fl_base(opt)); self.fl_morph(src, new, opt, rt, [], a[1], keep=True)
        elif k == "cancel":
            an = []
            fr = [t for t, _ in parse(a[2])]
            for q in a[1].split(","):
                m = self.items[q]
                for i, j in find(m.nm, fr, 0, m.vis):
                    G = VGroup(*self.gs(m, i, j)); d = np.array([.1, .07, 0])
                    ln = Line(G.get_corner(DL) - d, G.get_corner(UR) + d, color="#FF6B6B", stroke_width=6)
                    m.add(ln); an += [Create(ln, rate_func=sq(0, .6))] + [x.animate(rate_func=sq(.4, 1)).set_opacity(.38) for x in G]
            self.play(*an, run_time=rt)
        elif k == "blink":
            m = self.items[a[1]]; i, j = find(m.nm, [t for t, _ in parse(a[2])], 0, m.vis)[a[3] - 1]
            G = VGroup(*self.gs(m, i, j)); c = G.get_center()
            one = j - i == 1 and len(G) == 1; k_ = 1.0 if one else 1.07
            if one: e = Ellipse(G.width + .2, .46, color="#FF6B6B", stroke_width=5).move_to(c)
            elif j - i == 1: e = Line(G.get_corner(DL), G.get_corner(DR), color="#FF6B6B", stroke_width=6).shift(DOWN * .1)
            else: e = None
            ul = [ShowPassingFlash(Line(G.get_corner(DL), G.get_corner(DR), color=C_S, stroke_width=8).shift(DOWN * .12), time_width=1.2)] if not e else []
            self.play(*[x.animate(rate_func=there_and_back).scale(k_, about_point=c) for x in G],
                      *([Create(e, rate_func=sq(0, .8))] if e else ul), run_time=rt)
            if e: m.add(e)
        elif k == "frame":
            m = self.items[a[1]]; G = VGroup(*self.gs(m, 1 if m.nm[0] == "=" else 0, m.vis))
            if len(a) > 2:
                i, j = find(m.nm, [t for t, _ in parse(a[2])], 0, m.vis)[-1]; G = VGroup(*self.gs(m, i, j))
            r = RoundedRectangle(.14, width=G.width + .34, height=G.height + .3, color=C_S, stroke_width=5).move_to(G)
            m.add(r); self.play(Create(r), run_time=rt)
        return True

    def fl_base(self, opt): return GREY_A if opt.get("c") == "s" else WHITE

    def fl_morph(self, old, new, opt, rt, extra, _id, keep=False):
        """Общие знаки едут, лишние гаснут, новые прилетают."""
        A, B = old.nm[:old.vis], new.nm; an, maps = [], self.fl_maps(opt); hit = set(); left = set(range(len(A)))
        for a, b, n in SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
            for q in range(n): hit.add(b + q); left.discard(a + q)
        # дробь двигаем только целиком: иначе плюс и минус внутри неё перепутаются
        for fr in (FR_S, FR_D):
            for i, j in find(B, fr):
                if not all(q in hit for q in range(i, j)): hit -= set(range(i, j))
        used = {}; bl = [(a, b, n) for a, b, n in SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks()]
        pair = {b + q: a + q for a, b, n in bl for q in range(n) if b + q in hit}
        left = [q for q in range(len(A)) if q not in pair.values()]
        gone = {}
        for fr in (FR_S, FR_D):
            for i, j in find(A, fr):
                if all(q in left for q in range(i, j)): gone.setdefault(tuple(fr), []).append([x.copy() for x in self.gs(old, i, j)]); left = [q for q in left if not i <= q < j]
        mv = any(np.linalg.norm(x.get_center() - y.get_center()) > .03 for b, a in pair.items() for x, y in zip(new.gl[b], old.gl[a]))
        for b, a in pair.items():
            for x, y in zip(new.gl[b], old.gl[a]):
                z = x.copy(); x.become(y.copy().set_opacity(1)); an.append(Transform(x, z, rate_func=sq(0, .5)))
        t0 = .35 if mv else 0.0
        # новые участки подряд
        miss = [q for q in range(len(B)) if q not in hit]; run = []
        for q in miss:
            if run and q == run[-1][1]: run[-1][1] = q + 1
            else: run.append([q, q + 1])
        ghosts = []; olds = VGroup(*[x.copy() for q in left for x in old.gl[q]])
        self.items[_id] = old if not keep else self.items.get(_id, old)
        for p, q in run:
            x, g = self.fl_in(new, p, q, maps, t0, lim=0, gone=gone); an += x; ghosts += g
        self.items[_id] = new
        if not keep:
            self.remove(old); 
            if len(olds): an.append(olds.animate(rate_func=sq(0, .45)).scale(.7).set_opacity(0)); ghosts.append(olds)
        self.add(new); self.fl_run(an, ghosts, rt, extra)
