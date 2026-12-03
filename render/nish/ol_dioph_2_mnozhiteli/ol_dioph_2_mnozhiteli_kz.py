"""Ролик ol_dioph_2_mnozhiteli, язык kz. Весь ролик: python ..\\nish_build.py . ol_dioph_2_mnozhiteli kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_dioph_2_mnozhiteli import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
