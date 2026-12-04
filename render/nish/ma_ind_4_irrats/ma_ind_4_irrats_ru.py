"""Ролик ma_ind_4_irrats, язык ru. Весь ролик: python ..\\nish_build.py . ma_ind_4_irrats ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_ind_4_irrats import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
