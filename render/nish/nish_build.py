"""
Сборка ролика серии НИШ: рендер всех глав и склейка ffmpeg.

    python nish_build.py <папка проекта> <base> <ru|kz> [-ql|-qm|-qh]

Пример (из папки new_project):
    python nish_build.py nish_div_1_priznaki nish_div_1_priznaki ru -ql

Результат:
    <проект>/final/<base>_<lang>.mp4          (для -ql: <base>_<lang>_draft.mp4)
    <проект>/texts/<base>_<lang>_chapters.txt — таймкоды глав для описания YouTube (по реальным длинам)
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

QUALITY_DIR = {"-ql": "480p15", "-qm": "720p30", "-qh": "1080p60", "-qk": "2160p60"}


def load_texts(project):
    src = next((project / "sources").glob("*_texts.py"))
    spec = importlib.util.spec_from_file_location(src.stem, src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def main():
    project = Path(sys.argv[1]).resolve()
    base, lang = sys.argv[2], sys.argv[3]
    q = sys.argv[4] if len(sys.argv) > 4 else "-ql"
    txt = load_texts(project)
    prefix = txt.META["prefix"]
    chapters = list(txt.NARR[lang].keys())
    scene_file = f"{base}_{lang}.py"
    parts = []
    for i, ch in enumerate(chapters, 1):
        cls = f"{prefix}Ch{i}{lang.upper()}"
        print(f"=== {cls}")
        subprocess.run(["manim", q, scene_file, cls], cwd=project, check=True)
        parts.append(project / "media" / "videos" / f"{base}_{lang}" / QUALITY_DIR[q] / f"{cls}.mp4")
    # озвучка автора: каждая глава обрезается ровно до своего окна из audio/timings_<lang>.json,
    # иначе лишние кадры в конце глав копятся и картинка отстаёт от голоса
    tf = project / "audio" / f"timings_{lang}.json"
    if tf.exists():
        import json
        tm = json.loads(tf.read_text(encoding="utf-8"))
        fps = {"-ql": 15, "-qm": 30, "-qh": 60, "-qk": 60}[q]
        cum, done, cut = 0.0, 0, []
        for ch, p in zip(chapters, parts):
            if ch not in tm:
                cut.append(p)
                continue
            cum += tm[ch]["end"]
            n = round(cum * fps) - done
            have = round(duration(p) * fps)
            print(f"глава {ch}: кадров {have}, окно {n}")
            if have > n:
                o = p.with_name(p.stem + "_cut.mp4")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-frames:v", str(n), "-c", "copy", str(o)], check=True)
                p = o
                have = n
            elif n - have > 3:                       # глава заметно короче окна — дотянуть последним кадром
                o = p.with_name(p.stem + "_pad.mp4")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p), "-vf",
                                f"tpad=stop_mode=clone:stop_duration={(n - have + 0.5) / fps:.4f}", "-frames:v", str(n),
                                "-r", str(fps), "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                                "-an", str(o)], check=True)
                p = o
                have = n
            else:
                n = have                             # нехватка в 1–3 кадра: оставляем как есть, учтётся в следующей главе
            done += have
            cut.append(p)
        parts = cut
    final = project / "final"
    final.mkdir(exist_ok=True)
    name = f"{base}_{lang}" + ("_draft" if q == "-ql" else "")
    lst = final / f"{name}_list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    out = final / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
    lst.unlink()
    # таймкоды глав
    t, rows = 0.0, []
    for i, (ch, p) in enumerate(zip(chapters, parts), 1):
        m, s = divmod(int(round(t)), 60)
        rows.append(f"{m}:{s:02d} {txt.TX[lang].get(f'{ch}_title', ch)}")
        t += duration(p)
    (project / "texts").mkdir(exist_ok=True)
    (project / "texts" / f"{base}_{lang}_chapters.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")
    m, s = divmod(int(round(t)), 60)
    print(f"Готово: {out}  ({m}:{s:02d})")
    print("\n".join(rows))


if __name__ == "__main__":
    main()
