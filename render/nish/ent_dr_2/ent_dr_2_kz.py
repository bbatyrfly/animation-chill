"""Ролик ent_dr_2, язык kz. Весь ролик: python ..\\nish_build.py . ent_dr_2 kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ent_dr_2 import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
