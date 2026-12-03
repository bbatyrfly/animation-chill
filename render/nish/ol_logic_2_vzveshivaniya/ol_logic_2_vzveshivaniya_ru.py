"""Ролик ol_logic_2_vzveshivaniya, язык ru. Весь ролик: python ..\\nish_build.py . ol_logic_2_vzveshivaniya ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_logic_2_vzveshivaniya import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
