import os, sys, json, base64, time, urllib.request, urllib.error
KEY = os.environ["GEMINI_API_KEY"]
MODEL = os.environ.get("TTS_MODEL", "gemini-3.8-flash-tts")
BASE = "https://generativelanguage.googleapis.com/v1beta"
os.makedirs("out", exist_ok=True)

def call(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"x-goog-api-key": KEY, "Content-Type": "application/json"},
                                 method="POST" if body else "GET")
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:2000]

# список мужских низких голосов
st, v = call(BASE + "/voices?gender=male&type=prebuilt&pageSize=100")
open("out/voices.json", "w").write(json.dumps(v, ensure_ascii=False, indent=1) if st == 200 else str(v))
print("voices:", st)

def tts38(voice, style, text):
    body = {"model": "gemini-3.8-flash-tts",
            "input": [{"type": "user_input", "content": [{"type": "text", "text": text,
                       "annotations": [{"type": "speech_metadata", "style": style}]}]}],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": voice}]}}
    st, r = call(BASE + "/interactions", body)
    if st != 200: return st, r, None
    aud = [c for s in r.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "audio"]
    return st, r, (base64.b64decode(aud[-1]["data"]) if aud else None)

def tts31(voice, style, text):
    body = {"contents": [{"parts": [{"text": style + "\n\n" + text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    st, r = call(BASE + "/models/gemini-3.1-flash-tts-preview:generateContent", body)
    if st != 200: return st, r, None
    pcm = b"".join(base64.b64decode(p["inlineData"]["data"]) for c in r.get("candidates", [])
                   for p in c.get("content", {}).get("parts", []) if "inlineData" in p)
    if not pcm: return st, r, None
    import io, wave
    b = io.BytesIO(); w = wave.open(b, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm); w.close()
    return st, r, b.getvalue()

MODELS = [("3.8", tts38), ("3.1", tts31)]

def tts(name, voice, style, text):
    global MODELS
    for a in range(4):
        for tag, fn in list(MODELS):
            t0 = time.time(); st, r, wav = fn(voice, style, text)
            print(f"{name} [{tag}]: HTTP {st} in {time.time()-t0:.0f}s")
            if wav:
                open(f"out/{name}.wav", "wb").write(wav)
                if isinstance(r, dict): json.dump(r.get("usage", r.get("usageMetadata", {})), open(f"out/{name}.usage.json", "w"))
                MODELS = [(tag, fn)] + [m for m in MODELS if m[0] != tag]
                return True
            print(str(r)[:800])
            if st in (402, 403, 404) and len(MODELS) > 1:
                MODELS = [m for m in MODELS if m[0] != tag]   # модель недоступна на этом ключе
                continue
            if st in (429, 500, 503):
                time.sleep(40 * (a + 1)); break
            return False
    return False

ok = True
for line in open("jobs.txt"):
    line = line.strip()
    if not line or line.startswith("#"): continue
    name, voice, sf, tf = line.split("|")
    ok &= tts(name, voice, open(sf).read().strip(), open(tf).read().strip())
sys.exit(0 if ok else 1)
