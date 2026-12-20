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

def tts(name, voice, style, text):
    body = {"model": MODEL,
            "input": [{"type": "user_input", "content": [{"type": "text", "text": text,
                       "annotations": [{"type": "speech_metadata", "style": style}]}]}],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": voice}]}}
    for a in range(3):
        t0 = time.time(); st, r = call(BASE + "/interactions", body)
        print(f"{name}: HTTP {st} in {time.time()-t0:.0f}s")
        if st == 200:
            aud = [c for s in r.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "audio"]
            if not aud:
                print(json.dumps(r, ensure_ascii=False)[:1500]); return False
            open(f"out/{name}.wav", "wb").write(base64.b64decode(aud[-1]["data"]))
            json.dump(r.get("usage", {}), open(f"out/{name}.usage.json", "w"))
            return True
        print(r)
        if st in (429, 500, 503): time.sleep(30 * (a + 1)); continue
        return False
    return False

ok = True
for line in open("jobs.txt"):
    line = line.strip()
    if not line or line.startswith("#"): continue
    name, voice, sf, tf = line.split("|")
    ok &= tts(name, voice, open(sf).read().strip(), open(tf).read().strip())
sys.exit(0 if ok else 1)
