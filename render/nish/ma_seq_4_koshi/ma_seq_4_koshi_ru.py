"""Ролик ma_seq_4_koshi, язык ru. Весь ролик: python ..\\nish_build.py . ma_seq_4_koshi ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_seq_4_koshi import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
