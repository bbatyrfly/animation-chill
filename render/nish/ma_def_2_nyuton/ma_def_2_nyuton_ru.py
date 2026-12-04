"""Ролик ma_def_2_nyuton, язык ru. Весь ролик: python ..\\nish_build.py . ma_def_2_nyuton ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_def_2_nyuton import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
