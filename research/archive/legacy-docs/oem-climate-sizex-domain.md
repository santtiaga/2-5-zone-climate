# MGU22 climate-round SizeX input: source binding and unit boundary

## Parent-widget binding — verified

The original LT_Slider_ClimateRound.pbw contains an asset instance named ClimateRoundSlider referencing:

```text
deliveries/climatesliderround/id8_climate_slider_round
```

Its parameter SizeX is wired to the parent parameter/theme token:

```text
ClimateRoundSlider.SizeX <- ClimatePlayer_Slider_Size
```

The binding is present in the serialized PBW structure, not inferred from the node name. The asset instance has a named SizeX input and the input connection points to ClimatePlayer_Slider_Size.

This establishes that the round asset's curves respond to the parent's ClimatePlayer_Slider_Size value. They are not driven by an elapsed time variable.

## Curve domains — verified

In id8_climate_slider_round/widget.pbw:
- 15 curve records use SizeX as their input source.
- glow_rotateX uses the output of revolvedSurface1_rotateX1.
- The source key domain for the direct SizeX curves is 0–320 (the divisions curve starts at 10).
- The chained glow_rotateX curve has input domain 0–1.

Therefore the correct evaluation chain is:

```text
parent SizeX = ClimatePlayer_Slider_Size
revolvedSurface1_rotateX1 = f(SizeX)
glow_rotateX = g(revolvedSurface1_rotateX1)
```

## Relationship to the scene coordinate system — strong clue, not unit proof

The scene.pbx root transform Climate_Round_trs has a static translation X coordinate of 160. This is consistent with a 320-unit-wide local layout whose horizontal centre is at X=160, and with the curves' 0–320 SizeX input domain.

This is strong supporting evidence that 320 is the canonical design width in this asset's local coordinate system. It does not by itself prove that:
- ClimatePlayer_Slider_Size always evaluates to 320;
- one SizeX unit equals one display pixel;
- the widget is always rendered at native scale;
- the parent never supplies a responsive scaled value.

The actual resolved value of the external ClimatePlayer_Slider_Size theme token is not present in the climate-only payload archive examined here. The widget_parameters.json in the earlier research ZIP is a default-parameter snapshot of the child asset (SizeX=0); it is not the resolved parent theme-token value and must not be used as evidence that the actual parent passes zero.

## What this changes in the reconstruction

1. Keep the curve evaluator input named SizeX / inputValue, not time.
2. Treat 0–320 as the source response domain, not milliseconds, frames or a playback duration.
3. The web preview's 0–320 control is a manual source-domain inspector only. It is not yet a live binding to the parent theme token.
4. To establish physical/display dimensions, the next missing source is the theme-token definition or a runtime capture showing the resolved ClimatePlayer_Slider_Size value and the parent widget's rendered scale.

## Evidence references

- Parent source: LT_Slider_ClimateRound.pbw, ClimateRoundSlider asset instance, input connection for SizeX.
- Child source: id8_climate_slider_round/widget.pbw, field-19 curve definitions and field-7 scene bindings.
- Scene: id8_climate_slider_round/scene.pbx, root transform Climate_Round_trs, translation X=160.
