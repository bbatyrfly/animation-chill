"""Ролик ol_tour_1_krugovye, язык ru. Весь ролик: python ..\\nish_build.py . ol_tour_1_krugovye ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_tour_1_krugovye import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
