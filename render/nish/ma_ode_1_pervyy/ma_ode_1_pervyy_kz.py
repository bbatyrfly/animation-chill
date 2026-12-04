"""Ролик ma_ode_1_pervyy, язык kz. Весь ролик: python ..\\nish_build.py . ma_ode_1_pervyy kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_ode_1_pervyy import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
