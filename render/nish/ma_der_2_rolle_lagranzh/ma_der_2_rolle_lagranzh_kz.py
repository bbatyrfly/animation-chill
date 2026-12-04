"""Ролик ma_der_2_rolle_lagranzh, язык kz. Весь ролик: python ..\\nish_build.py . ma_der_2_rolle_lagranzh kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ma_der_2_rolle_lagranzh import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
