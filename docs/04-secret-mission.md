# Secret mission: stress-test the ranges with a second reference

`photos/scale-reference-2.jpg` shows an independent reference: a 1 m folding rule on the footpath, seen from a different footpath position (0.6 m further back and to the other side). `tools/measure.py scale-reference-2` applies the same method with that photo's own distance assumptions (rule 1.0–1.6 m away, pothole 1.8–2.6 m away).

| Dimension | Original (30 cm ruler) | Second reference (1 m rule) | Result |
|---|---|---|---|
| Length | 470–720 mm | 570–940 mm | Overlap, so the original range is **kept**. Narrowing to the overlap would claim more than either photo supports. |
| Width | 340–670 mm | 540–1170 mm | Only partial overlap, so the range is **widened to 340–1170 mm** |
| Depth | 20–100 mm | not measurable | **Unchanged** |
| Confidence | Low | | **Stays Low** |

The revised brief is `evidence-brief-revised.pdf`, and the first brief, `evidence-brief.pdf`, is kept for comparison.

## Scoring against the hidden ground truth (possible only because the scene is synthetic)
The rendered pothole is 620 mm long, 410 mm wide and 55 mm deep (`tools/scene.html`, `TRUTH`).

| | Length 620 | Width 410 | Depth 55 |
|---|---|---|---|
| Single-value baseline | 420 (−32%) | 219 (−47%) | 40 (−27%) |
| Original ranges | 470–720 ✔ | 340–670 ✔ | 20–100 ✔ |
| Revised ranges | 470–720 ✔ | 340–1170 ✔ | 20–100 ✔ |
| Second reference alone | 570–940 ✔ | 540–1170 ✘ | n/a |

The single values were all well off. The ranges contained the truth, and the second reference alone would have missed the width. That is exactly why the revision widens the range rather than switching to the newer number.
