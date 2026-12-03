"""
Миссис Игрек - персонаж канала в том же стиле, что Мистер Икс: курсивная буква 𝑦 с лицом,
ресницами, веснушками и бантиком. Нужен файл mister_x.py в той же папке.

Посмотреть:
    manim -pql mrs_y.py MrsYIntro
    manim -pql mrs_y.py MrsYEmotions
    manim -pql mrs_y.py XandY

В ролике:
    from mister_x import MisterX, speech_bubble
    from mrs_y import MrsY
    y = MrsY(height=1.9).move_to([2.45, -4.85, 0])
    self.play(y.appear()); self.play(y.change("happy")); self.play(y.say("Сәлем!", side=LEFT, font="Arial"))

Команды и эмоции - те же, что у Мистера Икс (см. mister_x.py). Веснушки, ресницы и бантик
можно отключить: MrsY(freckles=False, lashes=False, bow=False). Ходит на одной ножке-хвостике.
Если Миссис Игрек стоит справа, облачко ставьте слева: say(..., side=LEFT).
"""
import numpy as np
from manim import *

from mister_x import EMOTIONS, LetterCharacter, MisterX, speech_bubble  # noqa: F401  (speech_bubble - для удобства импорта)

Y_PINK = "#F78FB3"          # цвет Миссис Игрек
Y_BOW = "#E64980"           # бантик
Y_BOW_KNOT = "#FFD6E5"
Y_LASH = "#1F3B24"
Y_FRECKLE = "#C4566F"       # веснушки

# Короткая левая дуга (рука и верх до места касания) - верхняя половина левой дуги буквы x.
Y_SHORT = [(-0.86, 0.78), (-0.66, 0.97), (-0.44, 0.88), (-0.22, 0.46), (0.03, -0.02)]
# Длинная дуга: верх как у правой дуги x, через место касания вниз-влево в хвостик-ножку.
Y_LONG = [(0.86, 0.78), (0.66, 0.97), (0.44, 0.88), (0.24, 0.48), (0.11, 0.0),
          (-0.04, -0.48), (-0.30, -0.88), (-0.56, -0.98), (-0.80, -0.80)]


def freckle_points(c, w, nrm, eye_t):
    """Точки веснушек на дуге чуть ниже глаза: (x, y, радиус). Считается по средней линии дуги,
    чтобы веснушки всегда лежали на теле, а не на фоне."""
    i_eye = int(round(eye_t * (len(c) - 1)))
    seg = np.linalg.norm(np.diff(c[i_eye:], axis=0), axis=1)
    dist = np.concatenate([[0.0], np.cumsum(seg)])
    out = []
    for along, across, r in ((0.22, -0.07, 0.020), (0.25, 0.04, 0.017), (0.29, -0.02, 0.019), (0.33, 0.07, 0.015)):
        k = i_eye + int(np.searchsorted(dist, along))
        k = min(k, len(c) - 1)
        p = c[k] + nrm[k] * across * (w[k] / 0.17)
        out.append((p[0], p[1], r))
    return out


class MrsY(LetterCharacter):
    STROKES = [
        # короткая: точек вдвое меньше, поэтому доли в два раза больше; толщина - от тонкого кончика к толстому
        dict(keys=Y_SHORT, side=-1, env=(0.0, 0.5), hand=0.34, hip=None, eye=0.64, brow=(0.38, 0.5)),
        dict(keys=Y_LONG, side=1, hand=0.17, hip=0.5, eye=0.32, brow=(0.19, 0.25)),
    ]
    MOUTH = ((-0.07, -0.05), (0.15, -0.05))

    def __init__(self, height=3.0, emotion="neutral", color=Y_PINK, bow=True, lashes=True, freckles=True, **kwargs):
        self._want_bow, self._want_lashes, self._want_freckles = bow, lashes, freckles
        super().__init__(height=height, emotion=emotion, color=color, **kwargs)

    def _decorate(self, color):
        # ресницы: две у внешнего верхнего края каждого глаза; входят в группу глаза - моргают вместе с ним
        if self._want_lashes:
            for eye, side in ((self.left_eye, -1), (self.right_eye, 1)):
                c = eye[0].get_center()
                lashes = VGroup()
                for ang in (115, 140):
                    a = np.radians(ang if side < 0 else 180 - ang)
                    d = np.array([np.cos(a), np.sin(a), 0.0])
                    lashes.add(Line(c + d * 0.15, c + d * 0.23, stroke_color=Y_LASH, stroke_width=5))
                eye.add(lashes)
        # веснушки под глазами - на теле (двигаются вместе с ним)
        if self._want_freckles:
            dots = VGroup()
            for c, w, nrm, st in self._curves:
                for x, y, r in freckle_points(c, w, nrm, st["eye"]):
                    dots.add(Circle(radius=r, stroke_width=0, fill_color=Y_FRECKLE, fill_opacity=0.9).move_to([x, y, 0]))
            self.torso.add(dots)
        # бантик на кончике левой «руки» - двигается вместе с ней
        if self._want_bow:
            hand = self.hand_list[0][0]
            tip = hand[1].get_center()             # скруглённый кончик
            c = tip + np.array([-0.02, 0.16, 0.0])
            wing = lambda s: Polygon(c, c + np.array([s * 0.2, 0.11, 0]), c + np.array([s * 0.2, -0.11, 0]),
                                     stroke_width=0, fill_color=Y_BOW, fill_opacity=1)
            knot = Circle(radius=0.045, stroke_width=0, fill_color=Y_BOW_KNOT, fill_opacity=1).move_to(c)
            hand.add(VGroup(wing(-1), wing(1), knot).rotate(-0.35, about_point=c))


# ----------------------------------------------------------------------------
#  Сцены-витрины
# ----------------------------------------------------------------------------
class MrsYIntro(Scene):
    def construct(self):
        self.camera.background_color = "#1C1C1C"
        y = MrsY(height=3.2)
        self.play(DrawBorderThenFill(y, run_time=2))
        self.play(y.blink())
        self.play(y.look(LEFT))
        self.play(y.look(ORIGIN))
        self.play(y.change("happy"))
        self.play(y.wave())
        self.play(y.say("Привет! Я Миссис Игрек"))
        self.play(y.talk(1.5))
        self.play(y.debubble())
        self.play(y.change("wink"))
        self.wait()


class MrsYEmotions(Scene):
    def construct(self):
        self.camera.background_color = "#1C1C1C"
        y = MrsY(height=3.2).shift(DOWN * 0.5)
        label = Text("neutral", font_size=40).to_edge(UP, buff=0.6)
        self.add(y, label)
        for mood in EMOTIONS[1:]:
            self.play(y.change(mood), Transform(label, Text(mood, font_size=40).move_to(label)))
            self.wait(0.4)
        self.play(y.change("happy"))
        self.play(y.walk(RIGHT * 2))
        self.play(y.jump())
        self.play(y.bounce())
        self.wait()


class XandY(Scene):
    """Мистер Икс и Миссис Игрек вместе."""
    def construct(self):
        self.camera.background_color = "#1C1C1C"
        x = MisterX(height=2.8).shift(LEFT * 2.6 + DOWN * 0.6)
        y = MrsY(height=2.8).shift(RIGHT * 2.6 + DOWN * 0.6)
        self.play(x.appear(), y.appear())
        self.play(x.look(RIGHT), y.look(LEFT))
        self.play(x.change("happy"), y.change("happy"))
        self.play(x.say("Привет, Игрек!"))
        self.play(x.talk(1.2))
        self.play(x.debubble())
        self.play(y.say("Привет, Икс!", side=LEFT))
        self.play(y.talk(1.2))
        self.play(y.debubble(), y.change("wink"))
        self.play(x.bounce(), y.bounce())
        self.wait()
