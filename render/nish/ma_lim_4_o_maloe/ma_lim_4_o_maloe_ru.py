"""Ролик ma_lim_4_o_maloe, язык ru. Весь ролик: python ..\\nish_build.py . ma_lim_4_o_maloe ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_lim_4_o_maloe import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
