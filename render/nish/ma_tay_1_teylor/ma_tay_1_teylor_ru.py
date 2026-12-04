"""Ролик ma_tay_1_teylor, язык ru. Весь ролик: python ..\\nish_build.py . ma_tay_1_teylor ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_tay_1_teylor import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
