"""
Мистер Икс - талисман канала: курсивная буква 𝑥 с лицом (стиль «Дино»).
Библиотека: Manim Community (pip install manim). Миссис Игрек - в файле mrs_y.py (тот же стиль).

Посмотреть персонажа (h = 1080p, l = быстрый черновик, p = открыть после рендера):
    manim -pql mister_x.py MisterXLogo
    manim -pql mister_x.py MisterXIntro
    manim -pql mister_x.py MisterXWalk
    manim -pql mister_x.py MisterXAsks
    manim -pql mister_x.py MisterXEmotions

В своём ролике (mister_x.py лежит в папке проекта):
    from mister_x import MisterX, speech_bubble
    x = MisterX(height=1.9).move_to([-2.45, -4.85, 0])

Команды (каждая возвращает анимацию для self.play):
    лицо:    blink(), wink(), look(LEFT) / look_at(mob), change("happy"), talk(1.5)
    эмоции:  neutral, happy, laugh, sad, angry, surprised, thinking, confused, wink
    тело:    walk(RIGHT * 5), jump(), bounce(), hop(), wave(), nod(), tilt(10 * DEGREES),
             shake(), hand_to_face(), turn(), appear(), vanish()
    речь:    say("текст" или формула), think(...), debubble(), exclaim(), confused_marks()
             speech_bubble("текст", x, font="Arial") - прямоугольный пузырь (как в старых роликах)

Важно: движения тела (walk, jump, bounce, hop, wave, nod, tilt, shake, hand_to_face) не запускайте
одновременно друг с другом в одном self.play - по очереди. С эмоциями, облачками и текстом совмещать можно.
Размер - параметром height при создании.
"""
import numpy as np
from manim import *

X_GREEN = "#6BCB77"         # цвет Мистера Икс
LINE_DARK = "#1F3B24"       # рот и брови
MOUTH_IN = "#5a1f24"        # открытый рот внутри
BUBBLE_FILL = "#1C1C1C"
FONT = ""                   # шрифт облачков; для казахского передавайте font="Arial" в say/think/speech_bubble

EMOTIONS = ["neutral", "happy", "laugh", "sad", "angry", "surprised", "thinking", "confused", "wink"]


def _anchor(x, y):
    """Невидимая точка-якорь: двигается вместе с персонажем."""
    return VectorizedPoint(np.array([x, y, 0.0]))


def _as_mob(content, font_size, color=WHITE, font=""):
    if isinstance(content, str):
        kw = {"font": font or FONT} if (font or FONT) else {}
        return Text(content, font_size=font_size, color=color, **kw)
    return content


# ----------------------------------------------------------------------------
#  Облачки
# ----------------------------------------------------------------------------
class SpeechBubble(VGroup):
    def __init__(self, content, tip, direction=RIGHT, font_size=34, padding=0.35,
                 stroke_color=WHITE, fill_color=BUBBLE_FILL, font="", **kwargs):
        super().__init__(**kwargs)
        self.content = _as_mob(content, font_size, font=font)
        self.tip = np.array(tip)
        dx = 1 if direction[0] >= 0 else -1
        w = max(self.content.width + 2 * padding, 1.2)
        h = self.content.height + 2 * padding
        center = self.tip + UP * (h / 2 + 0.55) + RIGHT * dx * (w / 2 - 0.1)
        box = RoundedRectangle(width=w, height=h, corner_radius=min(0.35, h / 2.2)).move_to(center)
        by = box.get_bottom()[1] + 0.1
        tail = Polygon(self.tip, [self.tip[0] + dx * 0.2, by, 0], [self.tip[0] + dx * 0.65, by, 0])
        self.shape = Union(box, tail, stroke_color=stroke_color, stroke_width=3,
                           fill_color=fill_color, fill_opacity=1)
        self.content.move_to(center)
        self.add(self.shape, self.content)


class ThoughtBubble(VGroup):
    def __init__(self, content, tip, direction=RIGHT, font_size=34, padding=0.4,
                 stroke_color=WHITE, fill_color=BUBBLE_FILL, font="", **kwargs):
        super().__init__(**kwargs)
        self.content = _as_mob(content, font_size, font=font)
        self.tip = np.array(tip)
        dx = 1 if direction[0] >= 0 else -1
        w = self.content.width + 2 * padding + 0.4
        h = self.content.height + 2 * padding + 0.2
        center = self.tip + UP * (h / 2 + 1.1) + RIGHT * dx * (w / 2 - 0.2)
        parts = [Ellipse(width=w, height=h)]
        n = int(np.clip((w + h) * 2.5, 8, 22))
        for i in range(n):
            t = TAU * i / n
            r = 0.24 + 0.09 * (i % 2)
            parts.append(Circle(radius=r).move_to([w / 2 * np.cos(t), h / 2 * np.sin(t), 0]))
        style = dict(stroke_color=stroke_color, stroke_width=3, fill_color=fill_color, fill_opacity=1)
        self.shape = Union(*parts, **style).move_to(center)
        self.content.move_to(center)
        end = center + DOWN * (h / 2 + 0.2) + LEFT * dx * w * 0.2
        self.dots = VGroup(*[Circle(radius=r, **style).move_to(interpolate(self.tip, end, al))
                             for r, al in [(0.06, 0.1), (0.1, 0.42), (0.15, 0.78)]])
        self.add(self.dots, self.shape, self.content)


def speech_bubble(text, who=None, font_size=30, width=4.2, font=""):
    """Прямоугольный пузырь-реплика (как в прежних роликах). Ставится справа от персонажа who."""
    content = _as_mob(text, font_size, font=font)
    if content.width > width - 0.6:
        content.scale_to_fit_width(width - 0.6)
    h = max(content.height + 0.45, 0.9)
    frame = RoundedRectangle(corner_radius=0.3, width=width, height=h, color=WHITE, fill_color="#1e2638",
                             fill_opacity=1, stroke_width=3)
    content.move_to(frame)
    left = LEFT * (width / 2)
    tip = Polygon(left + np.array([0.05, -0.05, 0]), left + np.array([0.05, -0.35, 0]),
                  left + np.array([-0.45, -0.45, 0]), color=WHITE, fill_color="#1e2638", fill_opacity=1, stroke_width=3)
    bubble = VGroup(tip, frame, content)
    if who is not None:
        bubble.next_to(who, RIGHT, buff=0.55).shift(UP * 0.35)
    return bubble


# ----------------------------------------------------------------------------
#  Геометрия букв: дуги толще в середине, тоньше к кончикам
# ----------------------------------------------------------------------------
class CharacterMotion(Animation):
    """Процедурная анимация: каждый кадр персонаж возвращается в исходное
    состояние и к нему применяется func(персонаж, alpha)."""

    def __init__(self, mob, func, run_time=1.0, **kwargs):
        self.func = func
        kwargs.setdefault("rate_func", linear)
        super().__init__(mob, run_time=run_time, **kwargs)

    def interpolate_mobject(self, alpha):
        self.mobject.become(self.starting_mobject)
        self.func(self.mobject, self.rate_func(alpha))


DinoMotion = CharacterMotion          # старое имя из dino.py

# Контрольные точки левой дуги «)» буквы x (правая - зеркало). Меняйте, чтобы подправить форму.
X_KEYS = np.array([(-0.86, 0.78), (-0.66, 0.97), (-0.44, 0.88), (-0.24, 0.48), (-0.16, 0.0),
                   (-0.24, -0.48), (-0.44, -0.88), (-0.66, -0.97), (-0.86, -0.78)])
T_HAND = 0.17               # верхний хвостик до этой точки - «рука»
T_BROW = (0.19, 0.25)       # бровь: (внешний конец, внутренний конец)
T_EYE = 0.32                # глаз
T_HIP = 0.5                 # место касания дуг; ниже - «нога»


def _catmull(pts, n):
    """Гладкая кривая Катмулла–Рома через точки pts, n отсчётов."""
    pts = np.asarray(pts, dtype=float)
    p = np.vstack([pts[0] * 2 - pts[1], pts, pts[-1] * 2 - pts[-2]])
    segs = len(pts) - 1
    out = []
    for k in range(n):
        s = k / (n - 1) * segs
        i = min(int(s), segs - 1)
        u = s - i
        p0, p1, p2, p3 = p[i], p[i + 1], p[i + 2], p[i + 3]
        out.append(0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    return np.array(out)


def _stroke(keys, width, slant, env=(0.0, 1.0), n=200):
    """Средняя линия, полутолщина и нормали дуги. env - какой кусок «огибающей толщины» взять
    (0..1 - целая дуга: тонко-толсто-тонко; 0..0.5 - от тонкого кончика к толстой середине)."""
    c = _catmull(keys, n)
    c[:, 0] += slant * c[:, 1]                      # наклон, как у курсива
    t = np.linspace(env[0], env[1], n)
    w = width * (0.5 + 0.5 * np.sin(PI * t))
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    nrm = np.stack([-d[:, 1], d[:, 0]], axis=1)
    return c, w, nrm


def _idx(c, t):
    return int(round(t * (len(c) - 1)))


def _pt(c, t):
    x, y = c[_idx(c, t)]
    return np.array([x, y, 0.0])


def _stroke_outline(c, w, nrm, t0, t1):
    i0, i1 = _idx(c, t0), _idx(c, t1)
    L = c[i0:i1 + 1] + nrm[i0:i1 + 1] * w[i0:i1 + 1, None]
    R = c[i0:i1 + 1] - nrm[i0:i1 + 1] * w[i0:i1 + 1, None]
    return np.vstack([L, R[::-1], L[:1]]), (c[i0], w[i0]), (c[i1], w[i1])


def _stroke_piece(c, w, nrm, t0, t1, style):
    """Кусок дуги от t0 до t1 как залитая фигура со скруглёнными концами."""
    outline, (p0, r0), (p1, r1) = _stroke_outline(c, w, nrm, t0, t1)
    outline = np.column_stack([outline, np.zeros(len(outline))])
    shape = VMobject(**style)
    shape.set_points_as_corners(outline)
    caps = [Circle(radius=r, **style).move_to([p[0], p[1], 0]) for p, r in ((p0, r0), (p1, r1))]
    return VGroup(shape, *caps)


# ----------------------------------------------------------------------------
#  Общий класс персонажа-буквы
# ----------------------------------------------------------------------------
class LetterCharacter(VGroup):
    """Буква с лицом. Наследники задают дуги (STROKES), место рта (MOUTH) и украшения (_decorate)."""

    MOODS = EMOTIONS
    # смещения концов бровей «вверх» (внешний, внутренний) для левой и правой брови
    BROWS = {
        "neutral":   ((0.0, 0.0),    (0.0, 0.0)),
        "happy":     ((0.04, 0.04),  (0.04, 0.04)),
        "laugh":     ((0.06, 0.06),  (0.06, 0.06)),
        "sad":       ((-0.04, 0.07), (-0.04, 0.07)),
        "angry":     ((0.05, -0.07), (0.05, -0.07)),
        "surprised": ((0.09, 0.09),  (0.09, 0.09)),
        "thinking":  ((0.08, 0.08),  (-0.02, -0.03)),
        "confused":  ((0.09, 0.05),  (-0.03, -0.06)),
        "wink":      ((0.04, 0.04),  (-0.02, -0.05)),
    }
    MOUTH_DEPTH = {"neutral": 0.04, "happy": 0.1, "sad": -0.07, "angry": -0.03, "thinking": -0.01, "wink": 0.1}
    STROKES = []          # [dict(keys, side, env, hand, hip, eye, brow)]
    MOUTH = ((-0.11, -0.03), (0.11, -0.03))

    def __init__(self, height=3.0, emotion="neutral", color=X_GREEN, line_color=LINE_DARK,
                 width=0.17, slant=0.10, **kwargs):
        super().__init__(**kwargs)
        self.line_color = line_color
        self.mood = "neutral"
        self.bubble = None
        style = dict(fill_color=color, fill_opacity=1, stroke_width=0)

        hands, legs, uppers, joints, eye_pts, brow_anchors = [], [], [], [], [], []
        self.hand_list, self.leg_list = [], []          # (кусок, якорь-шарнир, сторона)
        self._curves = []                               # геометрия дуг (для украшений наследников)
        for s in self.STROKES:
            c, w, nrm = _stroke(np.array(s["keys"]), width, slant, env=s.get("env", (0.0, 1.0)))
            self._curves.append((c, w, nrm, s))
            hip = s.get("hip")
            hand = _stroke_piece(c, w, nrm, 0, s["hand"], style)
            upper = _stroke_piece(c, w, nrm, s["hand"], hip if hip else 1, style)
            wrist = _anchor(*_pt(c, s["hand"])[:2])
            hands.append(hand)
            uppers.append(upper)
            joints.append(wrist)
            self.hand_list.append((hand, wrist, s["side"]))
            if hip:
                leg = _stroke_piece(c, w, nrm, hip, 1, style)
                hip_a = _anchor(*_pt(c, hip)[:2])
                legs.append(leg)
                joints.append(hip_a)
                leg_side = 1 if c[-1][0] > c[_idx(c, hip)][0] else -1
                self.leg_list.append((leg, hip_a, leg_side))
            eye_pts.append(_pt(c, s["eye"]))
            brow_anchors += [_anchor(*_pt(c, s["brow"][0])[:2]), _anchor(*_pt(c, s["brow"][1])[:2])]

        self.torso = VGroup(*uppers)
        self.hands = VGroup(*hands)
        self.legs = VGroup(*legs)
        self.limbs = VGroup(self.legs, self.torso, self.hands)
        joints = VGroup(*joints)
        # имена из dino.py (у буквы x: левая/правая рука и нога)
        self.left_hand, self.right_hand = self.hand_list[0][0], self.hand_list[-1][0]
        self.left_wrist, self.right_wrist = self.hand_list[0][1], self.hand_list[-1][1]

        def make_eye(p, look=RIGHT * 0.02):
            white = Circle(radius=0.15, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to(p)
            pupil = Circle(radius=0.075, fill_color=BLACK, fill_opacity=1, stroke_width=0).move_to(p + look + DOWN * 0.01)
            hl = Circle(radius=0.022, fill_color=WHITE, fill_opacity=1, stroke_width=0).move_to(
                p + look + np.array([0.02, 0.025, 0]))
            return white, VGroup(pupil, hl)

        lw, lp = make_eye(eye_pts[0])
        rw, rp = make_eye(eye_pts[-1])
        self.eye_whites = VGroup(lw, rw)
        self.pupils = VGroup(lp, rp)
        self.left_eye = VGroup(lw, lp)
        self.right_eye = VGroup(rw, rp)
        self.eyes = VGroup(self.left_eye, self.right_eye)

        self.mouth_l = _anchor(*self.MOUTH[0])
        self.mouth_r = _anchor(*self.MOUTH[1])
        self.brow_anchors = VGroup(*brow_anchors)
        self.add(self.limbs, joints, self.eyes, self.mouth_l, self.mouth_r, self.brow_anchors)
        self._decorate(color)
        self.mouth = self._mouth("neutral")
        self.brows = self._brows("neutral")
        self.add(self.mouth, self.brows)
        self.face = VGroup(self.eyes, self.mouth, self.brows, self.mouth_l, self.mouth_r, self.brow_anchors)

        self.scale(height / self.height)
        self.move_to(ORIGIN)
        self.set_z_index(8)
        if emotion != "neutral":
            self._set_mood_now(emotion)

    def _decorate(self, color):
        """Украшения наследников (ресницы, бантик)."""

    # ---------------- геометрия лица ----------------
    @property
    def u(self):
        """Масштаб относительно исходных размеров."""
        return self.eye_whites[0].width / 0.3

    def _eyes_center(self):
        return self.eye_whites.get_center()

    def _up(self):
        l, r = self.mouth_l.get_center(), self.mouth_r.get_center()
        return normalize(self._eyes_center() - (l + r) / 2)

    def _mouth(self, mood, shape=None):
        l, r = self.mouth_l.get_center(), self.mouth_r.get_center()
        up, u = self._up(), self.u
        mid = (l + r) / 2
        kind = shape or mood
        if kind == "surprised":
            return Circle(radius=0.055 * u, stroke_color=self.line_color, stroke_width=5).move_to(mid + up * 0.01 * u)
        if kind in ("laugh", "open"):          # открытый смеющийся рот
            depth = 0.13 if kind == "laugh" else 0.08
            pts = [l + (r - l) * k / 12 - up * depth * u * (1 - (2 * k / 12 - 1) ** 2) for k in range(13)]
            m = VMobject(stroke_color=self.line_color, stroke_width=4, fill_color=MOUTH_IN, fill_opacity=1)
            m.set_points_as_corners(pts + [l])
            return m
        if kind == "confused":                 # волнистый рот
            q = [l, l + (r - l) * 0.25 + up * 0.03 * u, mid, l + (r - l) * 0.75 - up * 0.03 * u, r]
            return VMobject(stroke_color=self.line_color, stroke_width=5).set_points_smoothly(q)
        d = self.MOUTH_DEPTH.get(kind, 0.04)
        return VMobject(stroke_color=self.line_color, stroke_width=5).set_points_smoothly([l, mid - up * d * u, r])

    def _brows(self, mood):
        u = self.u
        st = dict(stroke_color=self.line_color, stroke_width=6)
        lines = VGroup()
        for k, (o, i) in enumerate(self.BROWS[mood]):
            a = self.brow_anchors[2 * k].get_center()
            b = self.brow_anchors[2 * k + 1].get_center()
            eye = self.eye_whites[k].get_center()
            up = normalize((a + b) / 2 - eye)
            lines.add(Line(a + up * o * u, b + up * i * u, **st))
        return lines

    def _set_mood_now(self, mood):
        self.mood = mood
        self.mouth.become(self._mouth(mood))
        self.brows.become(self._brows(mood))
        if mood == "wink":
            self.right_eye.stretch(0.08, 1)

    # ---------------- лицо ----------------
    def blink(self, run_time=0.25):
        return self.eyes.animate(rate_func=there_and_back, run_time=run_time).stretch(0.08, 1)

    def wink(self, run_time=0.35):
        return self.right_eye.animate(rate_func=there_and_back, run_time=run_time).stretch(0.08, 1)

    def look(self, direction=ORIGIN, run_time=0.4):
        direction = np.array(direction, dtype=float)
        white, pupil = self.eye_whites[0], self.pupils[0][0]
        r = (white.width - pupil.width) / 2 * 0.85
        if np.linalg.norm(direction) < 1e-6:
            target = white.get_center() + RIGHT * 0.02 * self.u
        else:
            target = white.get_center() + normalize(direction) * r
        return self.pupils.animate(run_time=run_time).shift(target - pupil.get_center())

    def look_at(self, target, **kwargs):
        p = target.get_center() if isinstance(target, Mobject) else np.array(target)
        return self.look(p - self._eyes_center(), **kwargs)

    def change_mood(self, mood, run_time=0.5):
        self.mood = mood
        return AnimationGroup(Transform(self.mouth, self._mouth(mood)),
                              Transform(self.brows, self._brows(mood)), run_time=run_time)

    def change(self, emotion, run_time=0.4):
        """Сменить эмоцию: neutral, happy, laugh, sad, angry, surprised, thinking, confused, wink."""
        if emotion not in self.BROWS:
            raise ValueError(f"нет эмоции {emotion}; есть: {', '.join(self.BROWS)}")
        if emotion == "wink":
            return AnimationGroup(self.change_mood("wink", run_time=run_time), self.wink(run_time=max(run_time, 0.35)))
        return self.change_mood(emotion, run_time=run_time)

    def talk(self, duration=1.5, flap=0.15):
        """Рот открывается и закрывается, в конце - рот текущей эмоции."""
        shapes = ["open", "neutral", "surprised", "happy"]
        n = max(2, int(duration / flap))
        anims = [Transform(self.mouth, self._mouth(self.mood, shape=shapes[i % len(shapes)]), run_time=flap)
                 for i in range(n - 1)]
        anims.append(Transform(self.mouth, self._mouth(self.mood), run_time=flap))
        return Succession(*anims)

    # ---------------- тело ----------------
    def turn(self, run_time=0.4):
        return self.animate(run_time=run_time).stretch(-1, 0)

    def walk(self, shift, steps=None, run_time=None, swing=18 * DEGREES):
        shift = np.array(shift, dtype=float)
        u = self.u
        if steps is None:
            steps = max(2, int(round(np.linalg.norm(shift) / (0.6 * u))))
        if run_time is None:
            run_time = 0.4 * steps

        def f(d, a):
            env = smooth(min(1, a * 6, (1 - a) * 6))
            s = np.sin(steps * PI * a)
            ang = swing * env * s
            for leg, hip, _ in d.leg_list:
                leg.rotate(ang, about_point=hip.get_center())
            for hand, wrist, _ in d.hand_list:
                hand.rotate(-0.8 * ang, about_point=wrist.get_center())
            d.rotate(-0.15 * ang, about_point=d.get_bottom())
            d.shift(UP * 0.07 * u * env * abs(s))
            d.shift(shift * smooth(a))
        return CharacterMotion(self, f, run_time=run_time)

    def jump(self, height=1.5, run_time=1.1):
        def f(d, a):
            bottom = d.get_bottom()
            if a < 0.2:
                t = a / 0.2; sq = 0.22 * np.sin(PI * t); h = 0
            elif a < 0.8:
                t = (a - 0.2) / 0.6; sq = -0.1 * np.sin(PI * t); h = height * 4 * t * (1 - t)
                k = 20 * DEGREES * np.sin(PI * t)
                for leg, hip, side in d.leg_list:
                    leg.rotate(-side * k, about_point=hip.get_center())
                for hand, wrist, side in d.hand_list:
                    hand.rotate(side * 1.5 * k, about_point=wrist.get_center())
            else:
                t = (a - 0.8) / 0.2; sq = 0.18 * np.sin(PI * t); h = 0
            d.stretch(1 - sq, 1, about_point=bottom)
            d.stretch(1 + 0.5 * sq, 0, about_point=bottom)
            d.shift(UP * h)
        return CharacterMotion(self, f, run_time=run_time)

    def bounce(self, n=3, height=0.35, run_time=1.2):
        def f(d, a):
            d.shift(UP * height * d.u * abs(np.sin(n * PI * a)))
        return CharacterMotion(self, f, run_time=run_time)

    def hop(self, height=0.35, run_time=0.45):
        """Один маленький подскок."""
        return self.bounce(n=1, height=height, run_time=run_time)

    def wave(self, n=3, run_time=1.6, use_left=False):
        def f(d, a):
            hand, wrist, _ = d.hand_list[0] if use_left else d.hand_list[-1]
            wrist = wrist.get_center()
            side = 1 if hand.get_center()[0] >= d._eyes_center()[0] else -1
            env = smooth(min(1, a * 4, (1 - a) * 4))
            ang = (60 * DEGREES + 30 * DEGREES * np.sin(n * TAU * a)) * env * side
            hand.rotate(ang, about_point=wrist)
        return CharacterMotion(self, f, run_time=run_time)

    def hand_to_face(self, angle=100 * DEGREES, run_time=0.6, use_left=False):
        """Поднести верхний хвостик к лицу (жест «тсс!»). Вернуть: hand_to_face(-100 * DEGREES)."""
        def f(d, a):
            hand, wrist, _ = d.hand_list[0] if use_left else d.hand_list[-1]
            wrist = wrist.get_center()
            side = 1 if wrist[0] >= d._eyes_center()[0] else -1
            hand.rotate(-angle * smooth(a) * side, about_point=wrist)
        return CharacterMotion(self, f, run_time=run_time)

    def nod(self, n=2, run_time=0.9):
        def f(d, a):
            d.face.shift(DOWN * 0.06 * d.u * abs(np.sin(n * PI * a)))
        return CharacterMotion(self, f, run_time=run_time)

    def tilt(self, angle=10 * DEGREES, run_time=0.5):
        def f(d, a):
            d.rotate(angle * smooth(a), about_point=d.get_bottom())
        return CharacterMotion(self, f, run_time=run_time)

    def shake(self, n=5, amplitude=0.06, run_time=0.7):
        """Дрожь (испуг, «нет»): быстрые покачивания влево-вправо, в конце - на прежнем месте."""
        def f(d, a):
            env = np.sin(PI * a)
            d.shift(RIGHT * amplitude * d.u * env * np.sin(n * TAU * a))
        return CharacterMotion(self, f, run_time=run_time)

    def appear(self, run_time=0.6):
        return GrowFromCenter(self, run_time=run_time)

    def vanish(self, run_time=0.5):
        return ShrinkToCenter(self, run_time=run_time)

    # ---------------- облачки и эффекты ----------------
    def _bubble_tip(self, side):
        return self._eyes_center() + (side * 0.45 + self._up() * 0.5) * self.u

    def say(self, content, font_size=34, side=RIGHT, font="", **kwargs):
        b = SpeechBubble(content, self._bubble_tip(side), direction=side, font_size=font_size, font=font, **kwargs)
        self.bubble = b
        return LaggedStart(GrowFromPoint(b.shape, b.tip), Write(b.content), lag_ratio=0.5)

    def think(self, content, font_size=34, side=RIGHT, font="", **kwargs):
        b = ThoughtBubble(content, self._bubble_tip(side), direction=side, font_size=font_size, font=font, **kwargs)
        self.bubble = b
        return LaggedStart(*[GrowFromCenter(d) for d in b.dots], GrowFromCenter(b.shape), Write(b.content),
                           lag_ratio=0.35)

    def debubble(self, run_time=0.5):
        b = self.bubble
        self.bubble = None
        parts = [b.shape, b.content] + list(getattr(b, "dots", []))
        return AnimationGroup(*[FadeOut(p, scale=0.2, target_position=b.tip) for p in parts], run_time=run_time)

    def _above(self, extra):
        c = self._eyes_center()
        return np.array([c[0], self.get_top()[1] + extra * self.u, 0])

    def exclaim(self, color=YELLOW):
        c = self._above(0.6)
        mark = Text("!", font_size=80, weight=BOLD, color=color).move_to(c)
        rays = VGroup(*[Line(c + rotate_vector(UP, t) * 0.5, c + rotate_vector(UP, t) * 0.9,
                             stroke_color=color, stroke_width=5) for t in np.linspace(-PI * 0.75, PI * 0.75, 7)])
        return Succession(
            AnimationGroup(GrowFromCenter(mark, rate_func=rush_from),
                           LaggedStart(*[ShowPassingFlash(r, time_width=0.9) for r in rays], lag_ratio=0.05)),
            Wait(0.5), FadeOut(mark, shift=UP * 0.3))

    def confused_marks(self, n=3, color=YELLOW):
        """Всплывающие «?» над головой."""
        c = self._above(0.25)
        qs = [Text("?", font_size=52, color=color).move_to(c + RIGHT * (i - (n - 1) / 2) * 0.45 + UP * 0.12 * (i % 2))
              for i in range(n)]
        return LaggedStart(*[Succession(FadeIn(q, shift=UP * 0.3, scale=0.5), FadeOut(q, shift=UP * 0.4)) for q in qs],
                           lag_ratio=0.3)


# ----------------------------------------------------------------------------
#  Мистер Икс
# ----------------------------------------------------------------------------
class MisterX(LetterCharacter):
    STROKES = [
        dict(keys=X_KEYS * [1, 1], side=-1, hand=T_HAND, hip=T_HIP, eye=T_EYE, brow=T_BROW),
        dict(keys=X_KEYS * [-1, 1], side=1, hand=T_HAND, hip=T_HIP, eye=T_EYE, brow=T_BROW),
    ]
    MOUTH = ((-0.11, -0.03), (0.11, -0.03))

    def __init__(self, height=3.0, emotion="neutral", color=X_GREEN, **kwargs):
        super().__init__(height=height, emotion=emotion, color=color, **kwargs)


Dino = MisterX            # старое имя из dino.py


# ----------------------------------------------------------------------------
#  Сцены-витрины
# ----------------------------------------------------------------------------
class MisterXLogo(Scene):
    """Короткая заставка: буква x рисуется и «оживает»."""
    def construct(self):
        self.camera.background_color = "#1C1C1C"
        x = MisterX(height=3.4)
        lines = VGroup(x.mouth, x.brows)
        self.play(DrawBorderThenFill(x.limbs, run_time=1.5))
        self.remove(x.limbs)
        x.eyes.stretch(0.05, 1)
        lines.set_stroke(opacity=0)
        self.add(x)
        self.play(x.eyes.animate(run_time=0.35).stretch(20, 1), lines.animate(run_time=0.35).set_stroke(opacity=1))
        self.play(x.look(LEFT), run_time=0.3)
        self.play(x.look(RIGHT), run_time=0.3)
        self.play(x.look(ORIGIN), run_time=0.3)
        self.play(x.change_mood("happy"), run_time=0.3)
        self.play(x.wink())
        self.wait(0.5)


class MisterXIntro(Scene):
    """Знакомство: моргает, оглядывается, улыбается, машет."""
    def construct(self):
        self.camera.background_color = "#1C1C1C"
        x = MisterX(height=3.2)
        self.play(DrawBorderThenFill(x, run_time=2))
        self.play(x.blink())
        self.play(x.look(LEFT))
        self.wait(0.3)
        self.play(x.look(RIGHT + UP))
        self.wait(0.3)
        self.play(x.look(ORIGIN))
        self.play(x.change("happy"))
        self.play(x.wave())
        self.play(x.blink())
        self.wait()


class MisterXWalk(Scene):
    """Ходьба: заходит слева, отходит назад, прыгает."""
    def construct(self):
        self.camera.background_color = "#1C1C1C"
        ground = Line(LEFT * 8, RIGHT * 8, color=GREY_D).shift(DOWN * 2.3)
        x = MisterX(height=2.6).next_to(ground, UP, buff=0).set_x(-9)
        self.add(ground, x)
        self.play(x.look(RIGHT), run_time=0.1)
        self.play(x.walk(RIGHT * 9))
        self.play(x.look(ORIGIN))
        self.play(x.blink())
        self.play(x.change("happy"))
        self.play(x.look(LEFT))
        self.play(x.walk(LEFT * 3))
        self.play(x.look(ORIGIN))
        self.play(x.jump())
        self.play(x.blink())
        self.wait()


class MisterXAsks(Scene):
    """Вопрос: наклон, облачко-реплика, «?», облачко-мысль с формулой, озарение."""
    def construct(self):
        self.camera.background_color = "#1C1C1C"
        x = MisterX(height=2.6).to_corner(DL, buff=0.8)
        self.add(x)
        self.wait(0.5)
        self.play(x.look(UP + RIGHT))
        self.play(x.tilt(10 * DEGREES))
        self.play(x.change("thinking"))
        self.play(x.say("А что такое производная?"))
        self.play(x.blink())
        self.wait(2)
        self.play(x.debubble())
        self.play(x.confused_marks())
        self.play(x.think(MathTex(r"\frac{dy}{dx} = \, ?", font_size=60)))
        self.play(x.blink())
        self.wait(1.5)
        self.play(x.debubble())
        self.play(x.tilt(-10 * DEGREES))
        self.play(x.change("surprised"), x.exclaim())
        self.play(x.change("laugh"))
        self.play(x.bounce())
        self.play(x.look(ORIGIN))
        self.wait()


class MisterXEmotions(Scene):
    """Витрина эмоций и движений."""
    def construct(self):
        self.camera.background_color = "#1C1C1C"
        x = MisterX(height=3.2).shift(DOWN * 0.5)
        names = {"neutral": "спокойствие", "happy": "радость", "laugh": "смех", "sad": "грусть", "angry": "злость",
                 "surprised": "удивление", "thinking": "задумчивость", "confused": "замешательство",
                 "wink": "подмигивание"}
        label = Text(names["neutral"], font_size=40).to_edge(UP, buff=0.6)
        self.add(x, label)
        for mood in EMOTIONS[1:]:
            self.play(x.change(mood), Transform(label, Text(names[mood], font_size=40).move_to(label)))
            self.play(x.blink())
            self.wait(0.4)
        self.play(x.change("happy"))
        for title, anim in [("кивок", x.nod), ("прыжок", x.jump), ("привет!", x.wave), ("говорит", x.talk),
                            ("ура!", x.bounce)]:
            self.play(Transform(label, Text(title, font_size=40).move_to(label)), run_time=0.4)
            self.play(anim())
        self.wait()
