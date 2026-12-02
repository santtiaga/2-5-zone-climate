/* MGU22 app UI theme and asset registry.
 * All values in provisionalTheme are project-side placeholders, not decoded BMW tokens.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.MGU22Theme = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const provisionalTheme = Object.freeze({
    id: "project-provisional-dark",
    evidence: "project-provisional",
    description: "Workbench-only palette pending OEM UITheme/Hmicolor joins.",
    tokens: Object.freeze({
      "color.canvas": "#0b0c0d",
      "color.window": "#17191b",
      "color.surface": "#191b1d",
      "color.surface-raised": "#222528",
      "color.surface-strong": "#2b3034",
      "color.border": "rgba(222,230,234,.13)",
      "color.border-subtle": "rgba(222,230,234,.075)",
      "color.text": "#edf1f3",
      "color.text-secondary": "#a1a9ae",
      "color.text-muted": "#737d83",
      "color.accent": "#fb5326",
      "color.accent-soft": "rgba(251,83,38,.13)",
      "color.info": "#6bb9e8",
      "color.success": "#76c6a4",
      "color.warning": "#e4b66f",
      "color.focus-ring": "#fb5326",
      "color.separator-strong": "rgba(222,230,234,.18)",
      "color.state-hover": "rgba(255,255,255,.045)",
      "color.state-selected": "rgba(251,83,38,.13)",
      "color.state-disabled-opacity": ".38",
      "color.focus-background": "rgba(251,83,38,.08)",
      "shadow.panel": "0 14px 40px rgba(0,0,0,.18)",
      "space.1": "4px",
      "space.2": "8px",
      "space.3": "12px",
      "space.4": "16px",
      "space.5": "24px",
      "radius.none": "0px",
      "radius.subtle": "2px",
      "type.family": '"BMW Type Next", Arial, sans-serif',
      "type.size.body": "13px",
      "type.size.caption": "10px",
      "type.weight.regular": "400",
      "type.weight.medium": "500"
    })
  });

  const cssNames = Object.freeze({
    "color.canvas": "--bg", "color.window": "--window", "color.surface": "--surface",
    "color.surface-raised": "--surface2", "color.surface-strong": "--surface3",
    "color.border": "--line", "color.border-subtle": "--line2", "color.text": "--text",
    "color.text-secondary": "--dim", "color.text-muted": "--muted", "color.accent": "--accent",
    "color.accent-soft": "--accent-soft", "color.info": "--blue", "color.success": "--green",
    "color.warning": "--amber", "color.focus-ring": "--focus-ring", "color.separator-strong": "--line-strong",
    "color.state-hover": "--state-hover", "color.state-selected": "--state-selected",
    "color.state-disabled-opacity": "--state-disabled-opacity", "color.focus-background": "--focus-background",
    "shadow.panel": "--panel-shadow",
    "space.1": "--space-1", "space.2": "--space-2", "space.3": "--space-3",
    "space.4": "--space-4", "space.5": "--space-5", "radius.none": "--radius-none",
    "radius.subtle": "--radius-subtle", "type.family": "--font-family",
    "type.size.body": "--font-body", "type.size.caption": "--font-caption",
    "type.weight.regular": "--font-weight-regular", "type.weight.medium": "--font-weight-medium"
  });

  const assets = Object.freeze({
    "icon.generic.list": Object.freeze({
      kind: "placeholder", label: "List icon placeholder", fallback: "≡",
      provenance: "project-placeholder", confidence: "not-oem"
    }),
    "icon.generic.seat-driver": Object.freeze({
      kind: "placeholder", label: "Driver seat icon placeholder", fallback: "D",
      provenance: "project-placeholder", confidence: "not-oem"
    }),
    "icon.generic.seat-passenger": Object.freeze({
      kind: "placeholder", label: "Passenger seat icon placeholder", fallback: "P",
      provenance: "project-placeholder", confidence: "not-oem"
    }),
    "icon.generic.settings": Object.freeze({ kind: "placeholder", label: "Settings icon", provenance: "project-placeholder", confidence: "not-oem" }),
    "icon.generic.media": Object.freeze({ kind: "placeholder", label: "Media icon", provenance: "project-placeholder", confidence: "not-oem" }),
    "icon.generic.equalizer": Object.freeze({ kind: "placeholder", label: "Equalizer icon", provenance: "project-placeholder", confidence: "not-oem" }),
    "icon.generic.efficiency": Object.freeze({ kind: "placeholder", label: "Efficiency icon", provenance: "project-placeholder", confidence: "not-oem" }),
    "artwork.media-default": Object.freeze({
      kind: "placeholder", label: "Media artwork placeholder",
      provenance: "project-placeholder", confidence: "not-oem"
    })
  });

  function apply(theme, target) {
    const selected = theme || provisionalTheme;
    const element = target || (typeof document !== "undefined" ? document.documentElement : null);
    if (!element || !element.style || !selected.tokens) return false;
    Object.keys(selected.tokens).forEach(function (key) {
      const cssName = cssNames[key];
      if (cssName) element.style.setProperty(cssName, selected.tokens[key]);
    });
    if (element.setAttribute) {
      element.setAttribute("data-theme-id", selected.id || "custom");
      element.setAttribute("data-theme-evidence", selected.evidence || "unverified");
    }
    return true;
  }

  function getAsset(id) {
    return Object.prototype.hasOwnProperty.call(assets, id) ? assets[id] : null;
  }

  function validateOEMAsset(asset) {
    return Boolean(asset && asset.provenance === "oem-resource" &&
      typeof asset.resourceId === "string" && asset.resourceId.trim() &&
      typeof asset.sourcePackage === "string" && asset.sourcePackage.trim());
  }

  return {
    provisionalTheme: provisionalTheme,
    assets: assets,
    apply: apply,
    getAsset: getAsset,
    validateOEMAsset: validateOEMAsset
  };
});
