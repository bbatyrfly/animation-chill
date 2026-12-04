"""Ролик ma_mul_1_chastnye, язык kz. Весь ролик: python ..\\nish_build.py . ma_mul_1_chastnye kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_mul_1_chastnye import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
