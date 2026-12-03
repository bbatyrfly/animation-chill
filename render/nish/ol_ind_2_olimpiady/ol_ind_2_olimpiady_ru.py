"""Ролик ol_ind_2_olimpiady, язык ru. Весь ролик: python ..\\nish_build.py . ol_ind_2_olimpiady ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_ind_2_olimpiady import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
