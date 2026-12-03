"""Ролик ol_ext_1_chislo, язык ru. Весь ролик: python ..\\nish_build.py . ol_ext_1_chislo ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_ext_1_chislo import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
