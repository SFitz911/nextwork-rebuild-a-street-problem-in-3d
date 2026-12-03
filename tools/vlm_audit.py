"""Stand-in for the guide's Claude Code photo steps: a local vision model (qwen2.5vl:3b via Ollama) reads the six
synthetic photos, gives a single-value baseline, then audits it into ranges. Usage: vlm_audit.py baseline|audit|secret"""
import base64, io, json, sys, time, urllib.request
from PIL import Image
VIEWS = ["context-front", "context-back", "left", "right", "close-up", "scale-reference"]
def img(name):
    im = Image.open(f"photos/{name}.jpg").resize((448, 336)); b = io.BytesIO(); im.save(b, "JPEG", quality=85); return base64.b64encode(b.getvalue()).decode()
def ask(prompt, views):
    body = {"model": "qwen2.5vl:3b", "stream": False, "format": "json",
            "options": {"num_thread": 4, "temperature": 0.1, "num_predict": 500, "num_ctx": 8192},
            "messages": [{"role": "user", "content": prompt, "images": [img(v) for v in views]}]}
    t = time.time()
    r = json.loads(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11500/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=3000).read())
    return r["message"]["content"], round(time.time() - t)
ORDER = "The images are, in order: " + ", ".join(f"{i+1}={v}.jpg" for i, v in enumerate(VIEWS)) + ". "
mode = sys.argv[1]
if mode == "baseline":
    p = (ORDER + "They show one pothole on a road, photographed from the footpath. The scale-reference photo has a 30 cm yellow ruler lying on the footpath. "
         "Give a single best estimate of the pothole's length (along the street), width (across the street) and depth, in millimetres. "
         'Reply as JSON: {"length_mm": n, "width_mm": n, "depth_mm": n, "reason": "one sentence"}')
    views = VIEWS
elif mode == "audit":
    base = json.load(open("docs/01-baseline.json"))["parsed"]
    p = (ORDER + f"Earlier single-value estimates were length {base['length_mm']} mm, width {base['width_mm']} mm, depth {base['depth_mm']} mm. "
         "Audit each estimate against the photographs. For each dimension give a low and high bound in millimetres, name the photographs that support "
         "the low bound and the high bound, describe contradictions between views, and identify missing scale information. Do not infer any depth "
         "hidden from every camera angle. Give one overall confidence rating: Low, Medium or High. Reply as JSON: "
         '{"length": {"low": n, "high": n, "low_support": [..], "high_support": [..]}, "width": {...}, "depth": {...}, '
         '"contradictions": "...", "missing_scale": "...", "confidence": "Low|Medium|High"}')
    views = VIEWS
else:
    a = json.load(open("docs/02-audit.json"))["parsed"]
    p = ("Image 1 is the original scale reference (a 30 cm ruler on the footpath). Image 2 is a second, independent reference: a 1 m folding rule on the footpath, "
         "seen from a different footpath position. Image 3 is the close-up of the pothole. "
         f"The current ranges are length {a['length']['low']}-{a['length']['high']} mm, width {a['width']['low']}-{a['width']['high']} mm, "
         f"depth {a['depth']['low']}-{a['depth']['high']} mm, confidence {a['confidence']}. Test every bound against the second reference. "
         'Reply as JSON: {"length": {"low": n, "high": n, "verdict": "kept|widened|narrowed"}, "width": {...}, "depth": {...}, "confidence": "Low|Medium|High", "notes": "..."}')
    views = ["scale-reference", "scale-reference-2", "close-up"]
text, secs = ask(p, views)
try: parsed = json.loads(text)
except Exception: parsed = None
out = {"model": "qwen2.5vl:3b (local, Ollama)", "seconds": secs, "images": [f"photos/{v}.jpg" for v in views], "prompt": p, "raw": text, "parsed": parsed}
json.dump(out, open({"baseline": "docs/01-baseline.json", "audit": "docs/02-audit.json", "secret": "docs/05-secret-audit.json"}[mode], "w"), indent=1)
print(secs, "s", text[:600])
