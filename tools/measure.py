"""Photo audit by measurement (stands in for the guide's Claude Code audit, since the local vision model was OOM-killed on this box).
Measures pixels in a reference photo, converts with the ruler beside the pothole, and turns the
observer's rough standing distances into low/high bounds. Usage: measure.py scale-reference|scale-reference-2"""
import json, math, sys
import numpy as np
from PIL import Image
view = sys.argv[1]
REF = {"scale-reference": ("30 cm ruler", 300.0, lambda p: (p[..., 0] > 180) & (p[..., 1] > 150) & (p[..., 2] < 110)),
       "scale-reference-2": ("1 m folding rule", 1000.0, lambda p: (p[..., 0] > 205) & (p[..., 1] > 200) & (p[..., 2] > 170) & (np.abs(p[..., 0].astype(int) - p[..., 2]) < 40))}[view]
# What the photographer can say about where they stood (rough, from the footpath): eye height and distances.
EYE_M = (1.5, 1.6)
DIST = {"scale-reference": {"ref": (0.5, 1.0), "hole": (1.5, 2.2)},
        "scale-reference-2": {"ref": (1.0, 1.6), "hole": (1.8, 2.6)}}[view]
p = np.asarray(Image.open(f"photos/{view}.jpg").convert("RGB"))
H, W, _ = p.shape
ref = REF[2](p)
ys, xs = np.nonzero(ref)
pts = np.stack([xs, ys], 1).astype(float); c = pts.mean(0); u, s, vt = np.linalg.svd(pts - c, full_matrices=False); axis = vt[0]
proj = (pts - c) @ axis; ref_px = proj.max() - proj.min()
mm_per_px_at_ref = REF[1] / ref_px
# pothole = the largest darker-than-road patch in the upper (road) part of the frame
from scipy import ndimage
lum = ndimage.uniform_filter(p.mean(2), 9)          # smooth out asphalt grain
hole = (lum < 119) & (lum > 40)                      # road surface ~128, hole floor ~100-115, drain grate < 40
hole[int(H * 0.75):] = False
hole = ndimage.binary_closing(hole, iterations=4)
lab, n = ndimage.label(hole); sizes = ndimage.sum(hole, lab, range(1, n + 1)); big = 1 + int(np.argmax(sizes))
hy, hx = np.nonzero(lab == big); hp = np.stack([hx, hy], 1).astype(float)
along = (hp - hp.mean(0)) @ axis; perp_axis = np.array([-axis[1], axis[0]]); across = (hp - hp.mean(0)) @ perp_axis
L_px, W_px = along.max() - along.min(), across.max() - across.min()
def los(h_range, d):        # line-of-sight distance from the eye to a point on the ground d metres away
    return math.hypot(h_range, d)
def bounds(px, foreshorten=False):
    # Scale grows with line-of-sight distance: the pothole is farther from the eye than the reference.
    lo_r = los(min(EYE_M), DIST["hole"][0]) / los(max(EYE_M), DIST["ref"][1])
    hi_r = los(max(EYE_M), DIST["hole"][1]) / los(min(EYE_M), DIST["ref"][0])
    lo, hi = px * mm_per_px_at_ref * lo_r, px * mm_per_px_at_ref * hi_r
    if foreshorten:   # across-street size is squashed by the shallow viewing angle: divide by sin(elevation angle)
        lo /= max(EYE_M) / los(max(EYE_M), DIST["hole"][0]); hi /= min(EYE_M) / los(min(EYE_M), DIST["hole"][1])
    return round(lo / 10) * 10, round(hi / 10) * 10
out = {"photo": f"photos/{view}.jpg", "reference": REF[0], "reference_px": round(ref_px, 1), "mm_per_px_at_reference": round(mm_per_px_at_ref, 3),
       "pothole_px": {"along_street": round(L_px, 1), "across_street": round(W_px, 1)}, "observer_assumptions": {"eye_height_m": EYE_M, "distance_m": DIST},
       "length_mm": bounds(L_px), "width_mm": bounds(W_px, True),
       "depth_mm": None, "depth_note": "Not measurable: the floor of the hole is seen only at a shallow angle and no reference sits inside it."}
ov = p.copy(); ov[lab == big] = (ov[lab == big] * 0.4 + np.array([255, 0, 0]) * 0.6).astype(np.uint8); ov[ref] = (0, 160, 255)
Image.fromarray(ov).resize((W // 2, H // 2)).save(f"docs/measure-{view}-overlay.jpg", quality=85)   # what was measured
print(json.dumps(out, indent=1))
