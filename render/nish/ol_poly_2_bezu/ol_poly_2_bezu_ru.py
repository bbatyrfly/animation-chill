"""Ролик ol_poly_2_bezu, язык ru. Весь ролик: python ..\\nish_build.py . ol_poly_2_bezu ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_poly_2_bezu import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
