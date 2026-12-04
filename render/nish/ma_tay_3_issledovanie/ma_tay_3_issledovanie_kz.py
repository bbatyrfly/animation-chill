"""Ролик ma_tay_3_issledovanie, язык kz. Весь ролик: python ..\\nish_build.py . ma_tay_3_issledovanie kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_tay_3_issledovanie import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
