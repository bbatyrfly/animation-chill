"""Ролик ma_ode_3_spetsialnye, язык kz. Весь ролик: python ..\\nish_build.py . ma_ode_3_spetsialnye kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_ode_3_spetsialnye import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
