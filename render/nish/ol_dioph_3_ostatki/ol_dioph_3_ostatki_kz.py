"""Ролик ol_dioph_3_ostatki, язык kz. Весь ролик: python ..\\nish_build.py . ol_dioph_3_ostatki kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_dioph_3_ostatki import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
