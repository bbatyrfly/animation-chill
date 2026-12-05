"""Распознавание записи урока с таймингами слов: rec/audio.m4a -> out/asr.json."""
import json, sys
from pathlib import Path
from faster_whisper import WhisperModel
lang = sys.argv[1] if len(sys.argv) > 1 else None
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
segs, info = m.transcribe("rec/audio.m4a", language=lang, word_timestamps=True, beam_size=5,
                          vad_filter=True, condition_on_previous_text=False)
out = {"language": info.language, "prob": info.language_probability, "segments": []}
for s in segs:
    out["segments"].append({"start": s.start, "end": s.end, "text": s.text,
                            "words": [[w.start, w.end, w.word] for w in (s.words or [])]})
    print(f"{s.start:7.1f}", flush=True)
Path("out").mkdir(exist_ok=True)
json.dump(out, open("out/asr.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
