# MGU22 observed PBA component audit

**Date:** 2026-12-01  
**Branch:** `research/mgu22-resource-id-joins`  
**Input:** `MGU_climate_upload.zip`, member `MGU_climate_upload/hmicoredummyid8.pba`  
**Scope:** direct structural inspection of the PBA bytes already present in the conversation upload. This is a sample-level observation, not a claim about every MGU22 window.

## Confirmed PBA identity

- File: `hmicoredummyid8.pba`
- Size: 441,199 bytes
- PBA name decoded from the outer PBA record: `LT_State_SelectionBar`
- Top-level component instances: 2
- Root input records: none exposed by the currently observed PBA parser path

## Component hierarchy recovered

```text
LT_State_SelectionBar
├── Titlebar
│   └── widget: LT_Titlebar_Regular
│       ├── child parameter Text <- instance parameter Text
│       └── authored override: Text = "Dummy Selection ID8"
└── List
    └── widget: LT_Button_SelectionBar
        ├── child parameter Text <- instance parameter Text
        └── child parameter Icon <- instance parameter Icon
```

The hierarchy and parameter mappings are directly decoded from the PBA's component and child records. The `Text` override is explicitly present in the authored override record. The `Icon` mapping is a parameter binding; this PBA record does not itself prove which bitmap or icon resource is rendered.

## What this tells us about composition

1. The PBA is a composition layer that instantiates named child widgets rather than describing every visual primitive inline.
2. Component instance names (`Titlebar`, `List`) are distinct from reusable widget names (`LT_Titlebar_Regular`, `LT_Button_SelectionBar`).
3. At least two parameter types are passed through the component boundary: `Text` and `Icon`.
4. The title widget receives an authored text override, while the list/button widget receives text and icon bindings from its parent instance.
5. The evidence supports a useful separation for future reconstruction: **composition instance → reusable widget → parameter mapping/override → referenced visual resources**.

This is a concrete structural pattern in this PBA. It is not yet safe to call it the universal MGU22 window template: a second unrelated PBA/applet family is needed to establish that.

## Applet registration context found in the same upload

The accompanying `car_climate.xml` registers applet plugins with:
- implemented interfaces `hmiplugin::IHmiPluginBundle`, `IApplet`, `IHmiAppVariantClient` and `IAppletPublish`;
- `AppletId = 0x00000205`;
- debug identifiers including `car::climate::ClimatePluginBundle` and `car::climate::ClimateApplet`.

This confirms the XML's plugin registration shape for the Climate applet. It does not show the PBA-to-applet runtime loading path, so no direct ownership link between this XML and `LT_State_SelectionBar` is asserted.

## Confidence and limitations

| Finding | Confidence | Reason |
|---|---|---|
| PBA name is `LT_State_SelectionBar` | Confirmed | Decoded outer PBA string wrapper |
| Two top-level instances are `Titlebar` and `List` | Confirmed | Decoded component records |
| Child widget names are `LT_Titlebar_Regular` and `LT_Button_SelectionBar` | Confirmed | Decoded child records |
| Parameter mappings are Text→Text and Text/Icon→Text/Icon | Confirmed | Decoded parameter map records |
| Title Text override equals `Dummy Selection ID8` | Confirmed | Decoded authored override value |
| The selection bar is a globally shared widget used by all applets | Unknown | Only this PBA sample is available |
| The Icon parameter resolves to a particular bitmap or state set | Unknown | No corresponding visual-resource join is established here |
| This PBA defines the complete window layout or transition behavior | Not supported | PBA structure alone does not establish full rendering or runtime behavior |

## Next useful code-only work

- Add a small machine-readable PBA hierarchy report so the same composition/child/mapping/override fields can be compared across future PBA samples.
- Add a structural diff mode for two PBA files, comparing component names, child widget names, parameter mappings and authored overrides without assuming semantic equivalence.
- Keep the next sample outside Climate (for example a shared menu, settings or chassis-related component) before promoting this pattern to a platform-wide rule.
