"""Ролик ma_ser_4_absolyutnaya, язык ru. Весь ролик: python ..\\nish_build.py . ma_ser_4_absolyutnaya ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_ser_4_absolyutnaya import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
