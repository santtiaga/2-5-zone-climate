# MGU22 application PBA cross-check for shared stage and panel resources (2026-12-03)

## Source files inspected

A focused LFS export added these real application PBA instances to the native-surface artifact:

- `car_mymodes2/st_car_mymodes2_settings_haxn.pba`
- `car_mymodes2/st_car_mymodes2_superstack_stage_haxn.pba`
- `car_mymodes2/st_car_mymodes2_mymodesplayer_haxn.pba`
- `car_seat/seathaxn.pba`
- `car_seat/seatlistmainhaxn.pba`
- `audioapplet/equalizer.pba`

The export includes each original PBA and a `PBA_STRINGS.txt` inventory generated from the payloads.

## What the real applet instances establish

### Seat settings application

The seat PBA contains the following component contracts:

- `LT_State_SeatSettings` and `LT_Table_SeatSettings`;
- `Titlebar` with `LT_Titlebar_Regular`;
- `LT_State_SelectionBar` with repeated `LT_Button_SelectionBar` items;
- `LT_State_Controlbar` with repeated `LT_Button_Controlbar` items;
- separate seat-specific controls such as `LT_Button_SeatSetting_Seat`, seat cushion, backrest width/tilt, headrest and lumbar controls.

This is useful evidence for a real ID8 application page: titlebar, selection bar and control bar are distinct component contracts. It is not a Start Menu/Tiles composition.

### Equalizer application

The equalizer PBA contains `LT_State_Graphic`, `Titlebar` / `LT_Titlebar_Regular`, `LT_Table_Equalizer`, and nine separately bound slider values/labels. This confirms the shared application frame can host a conventional content table and slider controls without adopting the Start Menu tile layout.

### My Modes applet

- The settings PBA exposes `LT_State_Wide_Bar_Tiles`.
- The dedicated superstack-stage PBA exposes `LT_State_Regular_ContentHidden`, `Stage`, and `LT_SuperStackStage_MyMode`.
- The inspected PBA strings do not contain a direct `StageBackground` instance or the shader uniform values.

The last point is a limit of this PBA string inventory, not evidence that the shared StageBackground widget is unused. The common widget PBW exposes a separate shared proxy named `stageBackgroundControl`, so the stage may be configured by common HMI state rather than duplicated inside each applet PBA.

## Stage and panel parameter status

The shader source establishes which parameters are consumed, but the inspected applet PBA strings do not expose concrete values for:

- StageBackground: `u_ColorA/B/Glow`, `u_Color_Spot_A/B`, `u_intensity`, `u_home`, `u_ListSpot`, `u_dim`, and the active `StageType`.
- PanelBasic: `u_ColorA/B/C`, `u_ContainerActive`, `u_NavigationsTransparency`, and opacity.

The current selected Color Registry token export contains climate and generic button values, but no confirmed StageBackground uniform mapping. Do not assign those climate colors to the stage or panel without an explicit resource-ID or PBA join.

## Next source to inspect

1. Shared HMI widget/proxy state and stage controller definitions around `stageBackgroundControl`.
2. The full Color Registry entry set, not just the climate-token subset, looking for exact stage/panel material tokens.
3. Applet resource references for `LT_Titlebar_Regular`, `LT_State_SelectionBar`, and `LT_State_Controlbar`, to tie the generic app shell to the actual PBW/asset packages.
4. Any PBA/registry structures that bind PanelBackground color parameters at runtime.

The browser Native Shell should continue to model the app page as a titlebar + app content + optional selection/control bar. It must not be reworked into a Start Menu tile grid.
