"""Ролик ma_def_4_nesobstvennye, язык kz. Весь ролик: python ..\\nish_build.py . ma_def_4_nesobstvennye kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_def_4_nesobstvennye import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
