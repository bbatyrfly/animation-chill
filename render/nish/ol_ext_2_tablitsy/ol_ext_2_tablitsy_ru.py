"""Ролик ol_ext_2_tablitsy, язык ru. Весь ролик: python ..\\nish_build.py . ol_ext_2_tablitsy ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_ext_2_tablitsy import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
