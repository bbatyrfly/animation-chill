"""Ролик ol_comb_1_dva_sposoba, язык ru. Весь ролик: python ..\\nish_build.py . ol_comb_1_dva_sposoba ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_comb_1_dva_sposoba import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
