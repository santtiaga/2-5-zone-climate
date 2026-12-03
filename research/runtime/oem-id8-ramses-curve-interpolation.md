# RAMSES animation interpolation — evidence and limits

## What the public RAMSES implementation confirms

The public BMW Car IT RAMSES Logic API defines animation channels with an interpolation mode. Its cubic mode accepts separate incoming and outgoing tangent arrays. The official static-animation example constructs a cubic channel with:

- timestamps,
- keyframe values,
- cubic tangents-in,
- cubic tangents-out,
- `EInterpolationType::Cubic`.

RAMSES Composer's own enum translation maps its `MeshAnimationInterpolation::CubicSpline` to `ramses::EInterpolationType::Cubic`.

References:
- https://ramses-sdk.readthedocs.io/en/stable/examples/logic/08a_static_animation.html
- https://ramses-sdk.readthedocs.io/en/stable/classes/logic.html
- https://github.com/bmwcarit/ramses-composer/blob/7861761de439d0f7a02769a17cdfe2d3aa676668/components/libRamsesBase/src/ramses_base/EnumerationTranslations.cpp

## What this does and does not prove for the BMW MGU PBW

The ID8 climate asset stores each curve's key values and separate incoming/outgoing tangent records (the extracted PBW records use tangent type code 2). That structure is consistent with a cubic animation channel.

However, the public RAMSES API documentation describes the engine's animation channel API, not the private BMW MGU `.pbw` serialization. It does not establish that PBW tangent type code 2 maps one-to-one to `EInterpolationType::Cubic`, nor does it reveal whether the PBW tangent vectors are already time-scaled or normalized.

Therefore the safe implementation plan is:

1. Preserve each key's input time and output value.
2. Preserve incoming and outgoing tangent vectors separately and without normalization.
3. Do not treat tangent vectors as Bezier control points unless the PBW serializer confirms that representation.
4. Implement a candidate cubic evaluator only after confirming the vector coordinate convention and time scaling from the PBW schema or a known-good runtime sample.
5. Compare several evaluated values against OEM output before calling the result pixel-exact.

## Practical implication

We can now narrow the likely interpolation family to cubic/Hermite-style animation because the resource carries distinct in/out tangent records and RAMSES supports exactly that model. The exact PBW-to-RAMSES mapping remains unproven, so the web documentation is corroborating engine context, not a substitute for decoding the proprietary asset format.
