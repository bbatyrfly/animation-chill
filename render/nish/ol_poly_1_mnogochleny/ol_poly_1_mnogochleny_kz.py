"""Ролик ol_poly_1_mnogochleny, язык kz. Весь ролик: python ..\\nish_build.py . ol_poly_1_mnogochleny kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_poly_1_mnogochleny import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
