"""Ролик ent_mn_3_mid, язык ru. Весь ролик: python ..\\nish_build.py . ent_mn_3_mid ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ent_mn_3_mid import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
