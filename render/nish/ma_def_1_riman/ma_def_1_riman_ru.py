"""Ролик ma_def_1_riman, язык ru. Весь ролик: python ..\\nish_build.py . ma_def_1_riman ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_def_1_riman import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
