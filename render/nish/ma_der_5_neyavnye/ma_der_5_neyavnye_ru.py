"""Ролик ma_der_5_neyavnye, язык ru. Весь ролик: python ..\\nish_build.py . ma_der_5_neyavnye ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_der_5_neyavnye import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
