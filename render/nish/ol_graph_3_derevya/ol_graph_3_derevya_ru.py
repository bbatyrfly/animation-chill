"""Ролик ol_graph_3_derevya, язык ru. Весь ролик: python ..\\nish_build.py . ol_graph_3_derevya ru -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_graph_3_derevya import make_scenes  # noqa: E402

globals().update(make_scenes("ru", __name__))
