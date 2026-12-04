"""Ролик ma_lim_2_zamechatelnye, язык kz. Весь ролик: python ..\\nish_build.py . ma_lim_2_zamechatelnye kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_lim_2_zamechatelnye import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
