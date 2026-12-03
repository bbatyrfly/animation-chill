"""Ролик ol_ineq_2_otsenka — сцены на движке nish_engine (тексты, сценарий и озвучка — sources/oineq2_texts.py)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE / "sources"))
from nish_engine import make_scenes_engine  # noqa: E402
import oineq2_texts as TXT  # noqa: E402


def make_scenes(lang, modname):
    return make_scenes_engine(TXT, lang, modname, HERE)
