# ID8 horizontal climate bar — recovered animation curves

The climate asset's curve records are stored in repeated top-level field 19 entries in `id8_climatecontrol/widget.pbw`. All full keyframes and handle coordinates are preserved in the research archive at `climate_bar/runtime_curves.json`.

## Curve inputs and consumers

| Curve | Input | Confirmed consumer |
|---|---|---|
| `CenterGap_inPixel` | `CenterGap` | `u_alphaframe`, multiplied by geometry scalar `G` |
| `animCurveTU1` | `SizeZ` | `addDoubleLinear1.input2` |
| `animCurveTU2` | `SizeZ` | Appears inside the nested `u_HardnessX` expression |
| `animCurveTU3` | `SizeZ` | `u_t_cut2` |
| `heat_static_gradient_translateX` | `Pulse` | Heat gradient `u_uvB` |
| `heat_static_gradient_translateX1` | `Pulse` | Cold gradient `u_uvB` |

## Coordinate order

The serialized key pair is `[output value, input time]`. The research export normalizes points to `[input time, output value]`.

Each key also has separate incoming and outgoing 2D tangent records. Across adjacent keys, the previous key's outgoing coordinate is identical to the next key's incoming coordinate in the extracted records. This is strong evidence that the stored coordinates describe shared segment handles/control points, rather than independent derivative values.

That observation is not, by itself, proof of the runtime interpolation algorithm. In particular, do not feed these coordinates directly into a RAMSES Hermite tangent array without converting and validating their representation.

## Keyframe extents

| Curve | Key count | Input range | Output range |
|---|---:|---:|---:|
| `CenterGap_inPixel` | 11 | 0–2880 | -2–1441 |
| `animCurveTU1` | 12 | 1–960 | -5–919 |
| `animCurveTU2` | 12 | 6–960 | 2.09–2.5 |
| `animCurveTU3` | 21 | 1–960 | -0.007–1.526 |

## Runtime interpolation

Public RAMSES documentation confirms that cubic animation channels use separate incoming/outgoing tangent arrays. This is compatible with the general structure found in the PBW, but does not prove that the private PBW handle records map directly to RAMSES tangents or establish their time scaling.

The next safe step is to implement the PBW curve format as a separate candidate evaluator, preserving all original handle coordinates, then validate intermediate outputs against an OEM runtime capture. Until that comparison exists, the exact interpolation remains unverified.
