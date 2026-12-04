"""Ролик ma_seq_2_veyershtrass, язык kz. Весь ролик: python ..\\nish_build.py . ma_seq_2_veyershtrass kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_seq_2_veyershtrass import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
