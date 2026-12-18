import json, sys, urllib.request
name, prompt = sys.argv[1], sys.argv[2]
body = {"prompt": prompt, "music_length_ms": 180000, "model_id": "music_v1", "force_instrumental": True}
req = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128", data=json.dumps(body).encode(),
                             headers={"Content-Type": "application/json"}, method="POST")
try:
    with urllib.request.urlopen(req, timeout=300) as r: open(name + ".mp3", "wb").write(r.read())
    print("ok", name)
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read()[:500])
