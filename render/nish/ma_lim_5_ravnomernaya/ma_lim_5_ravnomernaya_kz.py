"""Ролик ma_lim_5_ravnomernaya, язык kz. Весь ролик: python ..\\nish_build.py . ma_lim_5_ravnomernaya kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_lim_5_ravnomernaya import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
