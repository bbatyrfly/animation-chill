"""Ролик ma_set_1_aksiomy, язык kz. Весь ролик: python ..\\nish_build.py . ma_set_1_aksiomy kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_set_1_aksiomy import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
