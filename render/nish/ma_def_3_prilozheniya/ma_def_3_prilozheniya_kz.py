"""Ролик ma_def_3_prilozheniya, язык kz. Весь ролик: python ..\\nish_build.py . ma_def_3_prilozheniya kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_def_3_prilozheniya import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
