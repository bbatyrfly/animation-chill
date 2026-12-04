"""Ролик ma_ser_3_teylor, язык kz. Весь ролик: python ..\\nish_build.py . ma_ser_3_teylor kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_ser_3_teylor import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
