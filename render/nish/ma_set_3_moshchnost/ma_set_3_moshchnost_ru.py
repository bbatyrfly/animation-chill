"""Ролик ma_set_3_moshchnost, язык ru. Весь ролик: python ..\\nish_build.py . ma_set_3_moshchnost ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_set_3_moshchnost import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
