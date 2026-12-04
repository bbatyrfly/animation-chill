"""Ролик ma_ser_5_furye, язык ru. Весь ролик: python ..\\nish_build.py . ma_ser_5_furye ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_ser_5_furye import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
