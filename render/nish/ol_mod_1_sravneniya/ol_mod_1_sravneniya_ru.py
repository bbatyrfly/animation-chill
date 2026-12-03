"""Ролик ol_mod_1_sravneniya, язык ru. Весь ролик: python ..\\nish_build.py . ol_mod_1_sravneniya ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_mod_1_sravneniya import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
