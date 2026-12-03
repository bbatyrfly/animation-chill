"""Ролик ol_tour_2_olimpiyskaya, язык ru. Весь ролик: python ..\\nish_build.py . ol_tour_2_olimpiyskaya ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_tour_2_olimpiyskaya import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
