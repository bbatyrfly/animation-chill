"""Ролик ol_cut_2_kletki, язык kz. Весь ролик: python ..\\nish_build.py . ol_cut_2_kletki kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_cut_2_kletki import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
