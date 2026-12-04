"""Ролик ma_ode_2_lineynye, язык ru. Весь ролик: python ..\\nish_build.py . ma_ode_2_lineynye ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_ode_2_lineynye import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
