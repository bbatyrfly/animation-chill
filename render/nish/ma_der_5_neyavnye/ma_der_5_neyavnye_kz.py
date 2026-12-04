"""Ролик ma_der_5_neyavnye, язык kz. Весь ролик: python ..\\nish_build.py . ma_der_5_neyavnye kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_der_5_neyavnye import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
