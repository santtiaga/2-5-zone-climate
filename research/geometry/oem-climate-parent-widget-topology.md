# LT_Slider_ClimateRound parent topology

Decoded from the original `LT_Slider_ClimateRound.pbw`:

- `ClimateRoundSlider` is an asset instance referencing `deliveries/climatesliderround/id8_climate_slider_round`. Its inputs include `SizeX`, `Opacity`, `Composition`, `NumSegments`, `CurrentStateComputed`, `AutomaticMode`, `IsEditMode`, `Darken`, `Heating`, `Cooling`, `Active`, and `ReflectionOpacity`.
- `ClimateRoundTouchArea` is a separate `eWidgetType_ClimateRoundSliderInput` input widget, with `MaxValue`, `AutomaticMode`, and `NumSegments`.
- `ButtonTop` is an `eWidgetType_ClimateRoundSliderButtonIncrease`; `ButtonBottom` is an `eWidgetType_ClimateRoundSliderButtonDecrease`. Both inherit the `ClimateRoundSliderButton` structure that references `deliveries/climatesliderbuttoncursor`.
- The central icon and text labels are separate children.

Therefore the `climatesliderbuttoncursor` geometry documented in `assets/oem_id8/cursor_geometry.json` belongs to the plus/minus button controls, not the circular progress ring itself.
