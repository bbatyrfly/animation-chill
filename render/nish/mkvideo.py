"""Создать папку ролика курса НИШ на движке: python mkvideo.py <base> <key>  (тексты — sources/<key>_texts.py)."""
import sys
from pathlib import Path
base, key = sys.argv[1], sys.argv[2]
d = Path(__file__).resolve().parent / base
(d / "sources").mkdir(parents=True, exist_ok=True)
(d / f"{base}.py").write_text(f'''"""Ролик {base} — сцены на движке nish_engine (тексты, сценарий и озвучка — sources/{key}_texts.py)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE / "sources"))
from nish_engine import make_scenes_engine  # noqa: E402
import {key}_texts as TXT  # noqa: E402


def make_scenes(lang, modname):
    return make_scenes_engine(TXT, lang, modname, HERE)
''', encoding="utf-8")
for lang in ("ru", "kz"):
    (d / f"{base}_{lang}.py").write_text(f'''"""Ролик {base}, язык {lang}. Весь ролик: python ..\\\\nish_build.py . {base} {lang} -ql"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from {base} import make_scenes  # noqa: E402

globals().update(make_scenes("{lang}", __name__))
''', encoding="utf-8")
print("ok", d)
