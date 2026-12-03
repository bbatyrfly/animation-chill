"""Ролик ol_poly_3_funktsionalnye, язык kz. Весь ролик: python ..\\nish_build.py . ol_poly_3_funktsionalnye kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_poly_3_funktsionalnye import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
