"""Ролик ma_tay_1_teylor — сцены на движке nish_engine (тексты, сценарий и озвучка — sources/mataylor1_texts.py)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE / "sources"))
from nish_engine import make_scenes_engine  # noqa: E402
import mataylor1_texts as TXT  # noqa: E402


def make_scenes(lang, modname):
    return make_scenes_engine(TXT, lang, modname, HERE)
