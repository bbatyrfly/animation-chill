"""Ролик ma_mul_5_grin, язык kz. Весь ролик: python ..\\nish_build.py . ma_mul_5_grin kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_mul_5_grin import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
