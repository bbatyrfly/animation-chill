"""Ролик ol_word_2_rabota, язык ru. Весь ролик: python ..\\nish_build.py . ol_word_2_rabota ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_word_2_rabota import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
