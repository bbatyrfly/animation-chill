"""Ролик ol_comb_2_vklyucheniya, язык kz. Весь ролик: python ..\\nish_build.py . ol_comb_2_vklyucheniya kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_comb_2_vklyucheniya import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
