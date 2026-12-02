"use strict";
const assert = require("node:assert/strict");
const theme = require("../web-preview/mgu22-ui-theme.js");

assert.equal(theme.provisionalTheme.evidence, "project-provisional");
assert.equal(theme.provisionalTheme.tokens["color.accent"], "#fb5326");
assert.equal(theme.getAsset("icon.generic.seat-driver").provenance, "project-placeholder");
assert.equal(theme.getAsset("icon.generic.seat-driver").confidence, "not-oem");
assert.equal(theme.getAsset("missing"), null);
assert.equal(theme.validateOEMAsset({ provenance: "oem-resource", resourceId: "123", sourcePackage: "id8" }), true);
assert.equal(theme.validateOEMAsset({ provenance: "oem-resource", resourceId: "123" }), false);
assert.equal(theme.validateOEMAsset(theme.getAsset("icon.generic.list")), false);

const properties = {};
const attributes = {};
const fakeRoot = {
  style: { setProperty: (key, value) => { properties[key] = value; } },
  setAttribute: (key, value) => { attributes[key] = value; }
};
assert.equal(theme.apply(theme.provisionalTheme, fakeRoot), true);
assert.equal(properties["--accent"], "#fb5326");
assert.equal(properties["--font-family"], '"BMW Type Next", Arial, sans-serif');
assert.equal(attributes["data-theme-id"], "project-provisional-dark");
assert.equal(attributes["data-theme-evidence"], "project-provisional");
assert.equal(theme.apply(null, null), false);

console.log("MGU22 theme registry tests passed");
