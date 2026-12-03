"""Ролик ol_word_1_dvizhenie, язык kz. Весь ролик: python ..\\nish_build.py . ol_word_1_dvizhenie kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_word_1_dvizhenie import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
