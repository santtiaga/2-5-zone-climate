# ID8 asset and component candidate inventory — 2026-12-02

## Purpose

During all further MGU22 / ID8 interface research, maintain a discoverable inventory of every icon, graphic, widget, visual element, and interaction pattern that could be useful for reconstructing the target application UI. Do not limit the inventory to assets already selected for the climate interface: record potentially reusable assets across applets, then classify their relevance.

## What to record

### Icons and graphics

Record all potentially useful icon/graphic assets, including:
- navigation and section icons;
- outline, filled, active, inactive, disabled, focused, pressed, selected, warning, and error variants;
- climate, seat, steering wheel, audio, vehicle, settings, connectivity, phone, media, navigation, and generic system symbols;
- small status glyphs, badges, counters, arrows, chevrons, separators, and affordances;
- preview graphics, illustrations, thumbnails, backgrounds, masks, and decorative layers;
- day/night or theme variants, left/right variants, market variants, and color variants.

For each asset, capture as many fields as are available:
- canonical asset name and any aliases;
- source archive and exact filesystem/repository path;
- source package/applet and owning directory;
- resource ID/hash and matching IDS/PBX/RES references;
- file type, dimensions, color depth, alpha/transparency, and file size;
- visual preview or contact-sheet location;
- observed state/variant and its paired variants;
- likely semantic meaning and possible UI role;
- applet/widget references that consume it;
- whether the asset is directly extracted OEM content, transformed derivative, or inferred match;
- relevance: `candidate`, `high-value`, `used`, `rejected`;
- confidence and evidence.

### UI elements and reusable components

Record potentially reusable:
- buttons, icon buttons, segmented controls, toggles, switches, sliders, rotary/round controls;
- labels, text classes, title bars, subtitles, value displays, badges, counters;
- lists, list rows, tables, preview tables, cards, drawers, tabs, selectors;
- overlays, dialogs, popups, tooltips, notifications, progress/loading elements;
- separators, dividers, backgrounds, surfaces, gradients, shadows, borders, corner treatments;
- touch feedback, focus indicators, selection states, disabled states, transitions, and animation assets.

For each component, capture:
- widget/component name and family;
- exact PBW/PBA source path and source applet;
- parent/child composition and named slots;
- referenced classes, parameters, bindings, asset IDs, and delivery paths;
- geometry/layout parameters, spacing, dimensions, alignment, and visibility rules;
- all observed visual/interaction states;
- screenshot/preview reference where available;
- whether behavior is directly encoded, inferred from references, or only hypothesized;
- relevance and confidence.

## Relevance labels

- `high-value`: strongly reusable for the native-style application shell or target app.
- `candidate`: potentially useful; semantics or usage still need validation.
- `used`: selected and incorporated into a prototype.
- `rejected`: inspected but unsuitable, with reason recorded.

Never silently discard a plausible asset. If it is not useful, mark it `rejected` and record why. If a family has many variants, inventory the family and record each variant/path rather than keeping only the preferred one.

## Evidence and provenance rules

1. Preserve exact OEM source paths and source archive names.
2. Keep extracted OEM assets separate from generated placeholders, recolors, crops, and reconstructed graphics.
3. Do not label an asset OEM based only on a suggestive filename.
4. Distinguish observed facts from semantic guesses; include a confidence field.
5. Link icon variants by visual comparison and resource references, not filename alone.
6. Where possible, join widget references to RES/IDS/PBX and delivery assets.
7. Generate contact sheets grouped by semantic family and state; retain an index mapping each thumbnail to its original path and resource ID.
8. Record assets that may help the broader ID8 application style even if they are not climate-specific.

## Suggested machine-readable schema

Use CSV or JSONL inventories with stable columns/keys:

```text
id,kind,family,name,variant,semantic_role,relevance,confidence,
source_archive,source_path,applet,widget,resource_id,resource_hash,
file_type,width,height,alpha,theme,paired_variant,preview_path,
references,notes,evidence_type
```

For components, add:
```text
pbw_path,parent_widget,child_widgets,classes,parameters,bindings,
asset_ids,layout_parameters,states,interaction,preview_path
```

## Operating rule for every subsequent research pass

Every pass must:
1. extract and register newly found candidate icons and UI elements;
2. enrich existing entries with resource joins, dimensions, variants, and applet usage;
3. create or update contact sheets when visual comparison helps;
4. mark assets/components as high-value, candidate, used, or rejected;
5. update the research summary and README index;
6. keep the production `main` branch and `work/mgu22-native-climate-shell` untouched unless explicitly requested.

This inventory is intended to be cumulative. Avoid one-off findings that remain only in chat.
