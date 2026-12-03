"""Ролик ol_geom_3_ploshchadi, язык kz. Весь ролик: python ..\\nish_build.py . ol_geom_3_ploshchadi kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_geom_3_ploshchadi import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
