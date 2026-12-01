# First decoded global ID8 artifact — OAP and shared-shell checkpoint — 2026-12-02

## Artifact retrieval

The temporary workflow completed successfully:
- Workflow run: 46753505753
- Artifact: mgu22-global-id8
- Artifact ID: 15543207064
- Downloaded outer ZIP: 11,646,779 bytes; it contains a nested mgu22-global-id8.zip payload.
- The nested archive was extracted and inspected locally.

This is the first successful recovery of the selected global ID8 LFS payloads through GitHub Actions.

## OAP entry-point findings

Recovered application.xml (4,940 bytes) and uiDescription.json (9,142 bytes); JSON schemaVersion is 1.3.0.

Important correction: these files are not a catalogue of every ID8 app or a complete global navigation graph. Their content identifies a generic OAP main-app/update-notification/release-notes UI description.

Verified container IDs:
- 1000: logical container; component 1110 bookmark.
- 2000: overlay loadingContainer, widget LT_State_Overlay_Info; component 3001 label loadingContainerText.
- 3000: state rhmiPopUpAutoupdateConsent; title, explanatory label and consent/action button.
- 4000: confirmed/starting update message and close action.
- 5000: state rhmiGeneralUpdateReleaseNotes; component 5320 is a cached button with rowCount 100, Enabled=1 and Visible=0; component 5340 is a loading/error label.
- 6000: state rhmiGeneralReleaseNotesDetailsWithPreview; preview component 6420 is linked by the state's Preview property.
- 7000: state rhmiGeneralReleaseNotesDetailsNoPreview.
- 8000 and 9000: additional wide-list states; details are present in the recovered JSON.

The UI description uses localized StringId keys, including SID_RHMI8_MAINAPP_UPDATERELEASENOTES_HDR, SID_RHMI8_MAINAPP_UPDATECONFIRMCURRENT_BT, SID_RHMI8_MAINAPP_UPDATESTARTING_LB and SID_RHMI8_MAINAPP_GENERAL_UPDATE_RELEASE_NOTES_HDR. Visible text is therefore resource-key driven rather than hardcoded in the description.

XML and JSON cross-check each other: XML gives structural layout groups and widget assignments; JSON provides semantic names, row data and typed properties. Container and component IDs are direct join keys between the two representations.

## Shared-shell PBW findings

Recovered representative shared PBWs: BasicFullscreen, BasicOverlay, BasicPopup, PanelBackground, StageBackground, TitlebarSharedProxy, StatusbarAreaSharedProxy, BasicButtonRound, OnOffSwitch, TouchFeedback, GraphicFrame and ShadowGraphic, plus system constants/variant/colour registry files.

BasicFullscreen.pbw is binary serialized rather than plain XML/JSON. Readable embedded identifiers include eWidgetType_FullScreenBasic, Entrypoint_BackgroundStatic, Entrypoint_BackgroundDynamic, Entrypoint_Cursor, Entrypoint_TabletShadow, Entrypoint_ContentArea and Entrypoint_ForegroundDynamic. Import names include ImportTabletBasic, ImportTabletRenderPasses, ImportShadow, ImportArrow and ImportTabletAnimationStandard.

This is concrete evidence of named shell layers and render-pass/animation imports. It does not yet establish exact z-order, geometry or shader behavior; those require decoding the PBW serialization and resolving imported widgets.

## Asset corpus

The artifact includes the full assetDB/icons/class_default subtree, selected shared widgetasset background/cursor packages and complete path inventories for shared PBWs, assetDB and widgetasset.

The per-icon package pattern includes widget.pbw, wbitmaps.res and wbitmaps.res.ids. Recovered examples include icon_CompassPerspective17, icon_WindSock, icon_GearshiftLever, icon_RadioFM, icon_MediaCockpit, icon_SeatCooling_RightSeat, icon_Direction_North and icon_FavoritesHistory. Names suggest semantic groupings, but exact rendered appearance and dimensions still need extraction from resource payloads.

## Research interpretation

1. OAP main-app descriptions define state/container/component structure and localized text keys.
2. XML and JSON are complementary representations joined by IDs.
3. Shared PBWs expose reusable shell entrypoints and explicit import dependencies.
4. Fullscreen shell identifiers name static/dynamic background, cursor, shadow, content and foreground layers, suggesting an intentional render-pass architecture.
5. The common icon database stores each icon as a widget package plus bitmap resource and ID sidecar.

## Next steps

1. Build or locate a deterministic PBW/PBVAR/PBC parser/schema and decode shared-shell files.
2. Decode system_constants.pbconst, variantregistry_ext.pbvar and VEHICLE_CARPAINT_colorregistry.pbc to recover OEM constants and colour definitions.
3. Parse wbitmaps.res and .ids pairs to extract formats, dimensions, resource IDs and previews; produce a searchable icon atlas.
4. Expand beyond the OAP main-app update UI to app-specific OAP descriptions and Media, Communication, Navigation, LiveCar and Apps resource domains.
5. Join shared PBW import references to imported widget files and widgetasset resource identifiers.
6. Publish exact geometry, typography, colour, opacity, radii and animation tokens only after decoding the actual payloads.

## Confidence

- High: artifact success, artifact ID, recovered file sizes, JSON schema version, exact container/component IDs, localized StringId examples, and readable PBW identifiers/import names.
- Medium: interpretation of fullscreen entrypoints as layered shell/render passes; supported by identifiers/imports but not yet by decoded runtime structure.
- Not established: complete global app inventory/navigation graph, exact z-order, pixel geometry, shader/effect implementation, actual bitmap appearance, and full design-token values.