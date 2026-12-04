"""Ролик ma_mul_5_grin, язык ru. Весь ролик: python ..\\nish_build.py . ma_mul_5_grin ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_mul_5_grin import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
