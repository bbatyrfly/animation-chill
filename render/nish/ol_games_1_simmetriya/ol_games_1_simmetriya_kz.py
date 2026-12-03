"""Ролик ol_games_1_simmetriya, язык kz. Весь ролик: python ..\\nish_build.py . ol_games_1_simmetriya kz -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ol_games_1_simmetriya import make_scenes  # noqa: E402

globals().update(make_scenes("kz", __name__))
