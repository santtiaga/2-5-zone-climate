# OEM ID8 navigation icons

Extracted unchanged from the user's MGU22 ID8 icon export archive, `mgu22-id8-icons-export.zip`. Transparent alpha is used as a CSS mask so existing navigation foreground colour controls tint; artwork is not redrawn or recoloured.

| Navigation item | OEM source icon | Rationale |
|---|---|---|
| Climate | `icon_Fan_V01.png` | Standard outline fan glyph for the navigation icon slot. `icon_Fan_filled_V01.png` is a separate image asset; it is not assumed to be the selected-state variant. |
| IHKA status | `icon_EngineTemperature_V01.png` | Temperature / thermal status |
| System | `icon_Settings_V01.png` | System settings |
| Catalog | `icon_ListOfDevices_V01.png` | Catalog / structured list |
| SOME/IP | `icon_MobileData_V01.png` | Network / data communication |
| Engineering lab (secondary) | `icon_SelfTimer_V01.png` | Instrument-like circular dial; retained for the experimental lab entry, not part of the primary SelectionBar navigation |

All extracted PNGs retain their original 84 × 84 dimensions. The SelectionBar audit found no `SelectedIcon`, alternate-icon parameter, or selected-to-checked mapping on regular `LT_Button_SelectionBar` instances. The shell therefore keeps the Standard outline icon in both states and expresses selection through the parent navigation item's active surface and foreground tint. The separately packaged `icon_Fan_filled` image is not substituted without a consumer trace proving that pairing.
