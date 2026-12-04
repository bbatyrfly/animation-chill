"""Ролик ma_seq_5_shtolts, язык ru. Весь ролик: python ..\\nish_build.py . ma_seq_5_shtolts ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_seq_5_shtolts import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
