"""Ролик ma_lim_3_nepreryvnost, язык kz. Весь ролик: python ..\\nish_build.py . ma_lim_3_nepreryvnost kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_lim_3_nepreryvnost import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
