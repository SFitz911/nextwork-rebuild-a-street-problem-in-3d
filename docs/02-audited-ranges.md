# Step 4: audited ranges (stand-in for the guide's Claude Code audit)

The guide's local vision model (qwen2.5vl:3b) was OOM-killed on this shared box, so the audit was done by measurement in `tools/measure.py`. The overlay showing what was measured is `measure-scale-reference-overlay.jpg`.

- **Scale:** the 30 cm ruler spans 296.7 px, which is 1.011 mm/px at the ruler.
- **Observer's rough positions (what a person on the footpath can say):** eye height 1.5–1.6 m, ruler 0.5–1.0 m away, pothole 1.5–2.2 m away. The low bound uses the distances that make the pothole smallest, and the high bound the ones that make it largest. Width is also divided by the sine of the viewing angle.

| Dimension | Low | High | Supports low | Supports high |
|---|---|---|---|---|
| Length | 470 mm | 720 mm | scale-reference (near-distance assumption) | scale-reference (far-distance assumption); close-up, left and right show an oval longer along the street |
| Width | 340 mm | 670 mm | scale-reference | scale-reference; context views show it stays inside one wheel track |
| Depth | 20 mm | 100 mm | close-up: the rim wall is visible | close-up: the floor is partly hidden, so not measured |

- **Contradictions:** the context views make it look smaller than the close-up suggests, because they're far away and at grazing angles. Only `scale-reference.jpg` has a scale.
- **Missing scale:** there's no reference on the carriageway (the ruler stays on the footpath, as the guide requires) and no straight-down view. Depth isn't inferred beyond what the rim shows.
- **Confidence: Low.**
