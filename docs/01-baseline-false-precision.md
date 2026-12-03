# Step 3: single-value baseline (the false precision the guide wants you to see)

The guide asks for one number per dimension from the six photos. The naive approach scales the pothole by the ruler as if both sat at the same distance from the camera:

| Dimension | Single value | How |
|---|---|---|
| Length | **420 mm** | 415 px along the street in `scale-reference.jpg` × 1.011 mm/px (the ruler's scale) |
| Width | **219 mm** | 216 px across × 1.011 mm/px |
| Depth | **40 mm** | a guess from the rim shadow in `close-up.jpg` |

The figures look exact, but they hide three problems. The pothole is about twice as far from the eye as the ruler, so it is under-scaled. The across-street size is squashed by the shallow viewing angle. And the depth is never actually visible. Step 4 replaces these numbers with ranges.
