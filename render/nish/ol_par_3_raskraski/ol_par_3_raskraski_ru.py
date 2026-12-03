"""Ролик ol_par_3_raskraski, язык ru. Весь ролик: python ..\\nish_build.py . ol_par_3_raskraski ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_par_3_raskraski import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
