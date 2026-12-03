"""Ролик ol_ineq_3_klassicheskie, язык ru. Весь ролик: python ..\\nish_build.py . ol_ineq_3_klassicheskie ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_ineq_3_klassicheskie import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
