"""Ролик ol_cgeo_2_vypuklye, язык ru. Весь ролик: python ..\\nish_build.py . ol_cgeo_2_vypuklye ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_cgeo_2_vypuklye import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
