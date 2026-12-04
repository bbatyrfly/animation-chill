"""Озвучка ролика голосом автора.

    python synth.py ru|kz

ru: XTTS-v2 (клонирование по образцу).
kz: MMS-TTS kaz (казахский синтез) -> перекраска тембра в голос автора (OpenVoice v2, запасной — FreeVC24).
Выход: out/<lang>/<ch>.wav, out/<lang>/timings_<lang>.json ({ch: {beats, end}}), out/<lang>/samples.txt.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import librosa

LANG = sys.argv[1]
SR = 24000
GAP = 0.18          # пауза после сегмента
TAIL = 1.0          # хвост главы
OUT = Path("out") / LANG
OUT.mkdir(parents=True, exist_ok=True)
log = open(OUT / "log.txt", "w", encoding="utf-8")


def say(*a):
    print(*a, flush=True)
    print(*a, file=log, flush=True)


# ---------------------------------------------------------------- образец: какой файл на каком языке
def pick_sample():
    from faster_whisper import WhisperModel
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    best = None
    for f in sorted(Path("samples").glob("*.m4a")):
        wav = f.with_suffix(".16k.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-ac", "1", "-ar", "16000", str(wav)], check=True)
        _, info = wm.transcribe(str(wav), beam_size=1)
        probs = dict(info.all_language_probs or [])
        p = probs.get("kk" if LANG == "kz" else "ru", 0.0)
        say(f"{f.name}: язык {info.language} ({info.language_probability:.2f}), p({LANG}) = {p:.2f}")
        if best is None or p > best[0]:
            best = (p, f)
    return best[1]


def make_ref(src):
    """Чистый эталон: моно, фильтр шума, громкость, длинные паузы убраны, до 60 с."""
    ref = OUT / "ref.wav"
    af = ("highpass=f=70,afftdn=nf=-25,"
          "silenceremove=stop_periods=-1:stop_duration=0.6:stop_threshold=-40dB,loudnorm=I=-20:TP=-2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", af, "-ac", "1", "-ar", "22050",
                    "-t", "60", str(ref)], check=True)
    return ref


def trim(y):
    yt, _ = librosa.effects.trim(y, top_db=38)
    return yt


def sentences(text):
    parts = re.split(r"(?<=[.!?…])\s+", text.strip())
    out = []
    for p in parts:                                   # длинные куски — по запятым/тире
        while len(p) > 170:
            cut = max(p.rfind(", ", 0, 170), p.rfind(" — ", 0, 170), p.rfind(": ", 0, 170))
            if cut < 40:
                cut = p.rfind(" ", 0, 170)
            out.append(p[:cut + 1].strip())
            p = p[cut + 1:].strip()
        if p:
            out.append(p)
    return out


# ---------------------------------------------------------------- синтез
src = pick_sample()
ref = make_ref(src)
say("эталон:", src.name)

if LANG == "ru":
    os.environ["COQUI_TOS_AGREED"] = "1"
    from TTS.api import TTS
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")

    def synth(text):
        chunks = []
        for s in sentences(text):
            y = np.array(tts.tts(text=s, speaker_wav=str(ref), language="ru", split_sentences=False), dtype=np.float32)
            y = trim(y)
            lim = 0.13 * len(s) + 1.5                # защита от «хвостов»-галлюцинаций
            if len(y) / SR > lim:
                say(f"  обрезка {len(y)/SR:.1f}->{lim:.1f} с: {s[:40]}")
                y = y[: int(lim * SR)]
            chunks += [y, np.zeros(int(0.12 * SR), np.float32)]
        return np.concatenate(chunks[:-1]) if chunks else np.zeros(1, np.float32)
else:
    import torch
    from transformers import VitsModel, AutoTokenizer
    tok = AutoTokenizer.from_pretrained("facebook/mms-tts-kaz")
    vits = VitsModel.from_pretrained("facebook/mms-tts-kaz")
    torch.manual_seed(0)

    def synth(text):
        chunks = []
        for s in sentences(text):
            with torch.no_grad():
                y = vits(**tok(s, return_tensors="pt")).waveform[0].numpy()
            y = trim(librosa.resample(y, orig_sr=vits.config.sampling_rate, target_sr=SR))
            chunks += [y, np.zeros(int(0.15 * SR), np.float32)]
        return np.concatenate(chunks[:-1]) if chunks else np.zeros(1, np.float32)

segs = json.load(open(f"segments_{LANG}.json", encoding="utf-8"))
timings = {}
for ch, items in segs.items():
    t, beats, parts = 0.0, {}, []
    for it in items:
        if "pause" in it:
            n = it["pause"]
            parts.append(np.zeros(int(n * SR), np.float32))
            t += n
            continue
        if it.get("beat"):
            beats[it["beat"]] = round(t, 2)
        if it["text"]:
            y = synth(it["text"])
            parts += [y, np.zeros(int(GAP * SR), np.float32)]
            t += len(y) / SR + GAP
    end = round(t + TAIL, 2)
    audio = np.concatenate(parts + [np.zeros(int(TAIL * SR), np.float32)])
    sf.write(OUT / f"{ch}.wav", audio, SR)
    timings[ch] = {"beats": beats, "end": end}
    say(f"{ch}: {end:.1f} с, меток {len(beats)}")

# ---------------------------------------------------------------- kz: перекраска тембра
if LANG == "kz":
    os.environ["COQUI_TOS_AGREED"] = "1"
    from TTS.api import TTS
    vc, used = None, None
    for name in ("voice_conversion_models/multilingual/multi-dataset/openvoice_v2",
                 "voice_conversion_models/multilingual/vctk/freevc24"):
        try:
            vc = TTS(name)
            used = name
            break
        except Exception as e:                       # noqa: BLE001
            say("нет модели", name, e)
    say("перекраска:", used)
    for ch in segs:
        raw = OUT / f"{ch}.wav"
        conv = OUT / f"{ch}.vc.wav"
        vc.voice_conversion_to_file(source_wav=str(raw), target_wav=str(ref), file_path=str(conv))
        y, sr = librosa.load(conv, sr=SR)
        need = int(timings[ch]["end"] * SR)
        y = y[:need] if len(y) >= need else np.pad(y, (0, need - len(y)))   # длина главы не меняется
        raw.rename(OUT / f"{ch}.mms.wav")
        sf.write(raw, y, SR)
        conv.unlink()

json.dump(timings, open(OUT / f"timings_{LANG}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
say("итого:", round(sum(v["end"] for v in timings.values()), 1), "с")
