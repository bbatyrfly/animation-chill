"""Ролик ent_tr_18, язык ru. Весь ролик: python ..\\nish_build.py . ent_tr_18 ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ent_tr_18 import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
