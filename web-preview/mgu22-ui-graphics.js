/* MGU22 application graphics primitives.
 * The SVG pictograms below are project-authored placeholders, not BMW OEM artwork.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.MGU22Graphics = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const paths = Object.freeze({
    list: '<path d="M4 6h16M4 12h16M4 18h16"/>',
    settings: '<path d="M4 5h16M4 12h16M4 19h16"/><circle cx="9" cy="5" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="8" cy="19" r="2"/>',
    assist: '<path d="M12 3 20 7v5c0 4.5-3.2 7.8-8 9-4.8-1.2-8-4.5-8-9V7z"/><path d="m8.5 12 2.2 2.2 4.8-5"/>',
    light: '<path d="M8 5a6 6 0 0 0 0 12h2l2 3h2l-1-4a6 6 0 0 0-5-11z"/><path d="M15 7h5M16 11h4M15 15h5"/>',
    seat: '<path d="M7 4v7c0 2 1.5 3 3.5 3H16v5"/><path d="M7 11H5v5h13M10 14v5"/>',
    passenger: '<path d="M9 4v7c0 2 1.5 3 3.5 3H18v5"/><path d="M9 11H7v5h13M12 14v5"/>',
    media: '<path d="M5 4h14v16H5z"/><path d="m10 8 6 4-6 4z"/>',
    equalizer: '<path d="M5 4v16M12 4v16M19 4v16"/><path d="M3 9h4M10 15h4M17 7h4"/>',
    efficiency: '<path d="M4 17a8 8 0 1 1 16 0"/><path d="m12 13 4-4M7 17h10"/>',
    modes: '<circle cx="12" cy="12" r="8"/><path d="M12 4v8l5 3"/>',
    doors: '<path d="M6 20V5l10-2 2 17z"/><circle cx="14" cy="12" r=".8"/>',
    display: '<rect x="3" y="4" width="18" height="13" rx="1"/><path d="M8 21h8M12 17v4"/>',
    play: '<path d="m8 5 11 7-11 7z"/>',
    chevron: '<path d="m9 5 7 7-7 7"/>'
  });
  const provenance = Object.freeze({
    source: "project-placeholder",
    confidence: "not-oem",
    note: "Generic line icon authored for layout testing; replace after OEM resource-ID resolution."
  });

  function renderIcon(id, size) {
    const key = Object.prototype.hasOwnProperty.call(paths, id) ? id : "list";
    const dimension = Math.max(12, Math.min(64, Number(size) || 20));
    return '<svg class="mgu-icon" data-asset-id="icon.generic.' + key +
      '" data-provenance="project-placeholder" width="' + dimension +
      '" height="' + dimension +
      '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      paths[key] + "</svg>";
  }

  function mount(root) {
    if (!root || !root.querySelectorAll) return;
    root.querySelectorAll("[data-icon]").forEach(function (node) {
      node.innerHTML = renderIcon(node.getAttribute("data-icon"), node.getAttribute("data-icon-size"));
      node.classList.add("has-icon");
    });
    root.querySelectorAll("[data-graphic-state]").forEach(function (node) {
      const state = node.getAttribute("data-graphic-state");
      if (["selected", "focus", "hover", "disabled"].includes(state)) {
        node.classList.add("mgu-state-" + state);
      }
    });
  }

  return { renderIcon: renderIcon, mount: mount, provenance: provenance, iconIds: Object.keys(paths) };
});
