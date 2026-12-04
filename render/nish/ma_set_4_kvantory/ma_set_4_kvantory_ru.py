"""Ролик ma_set_4_kvantory, язык ru. Весь ролик: python ..\\nish_build.py . ma_set_4_kvantory ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_set_4_kvantory import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
