"""Ролик ol_cut_1_razrezaniya, язык ru. Весь ролик: python ..\\nish_build.py . ol_cut_1_razrezaniya ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_cut_1_razrezaniya import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
