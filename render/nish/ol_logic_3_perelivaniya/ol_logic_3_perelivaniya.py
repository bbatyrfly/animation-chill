"""Ролик ol_logic_3_perelivaniya — сцены на движке nish_engine (тексты, сценарий и озвучка — sources/ologic3_texts.py)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE / "sources"))
from nish_engine import make_scenes_engine  # noqa: E402
import ologic3_texts as TXT  # noqa: E402


def make_scenes(lang, modname):
    return make_scenes_engine(TXT, lang, modname, HERE)
