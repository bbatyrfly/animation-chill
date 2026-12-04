"""Ролик ma_ode_4_neodnorodnye, язык ru. Весь ролик: python ..\\nish_build.py . ma_ode_4_neodnorodnye ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_ode_4_neodnorodnye import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
