"""Ролик ma_seq_1_predel, язык kz. Весь ролик: python ..\\nish_build.py . ma_seq_1_predel kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_seq_1_predel import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
