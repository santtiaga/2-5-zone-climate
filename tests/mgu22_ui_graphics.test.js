"use strict";
const assert = require("node:assert/strict");
const graphics = require("../web-preview/mgu22-ui-graphics.js");

assert.ok(graphics.iconIds.includes("seat"));
assert.match(graphics.renderIcon("seat", 24), /data-asset-id="icon\.generic\.seat"/);
assert.match(graphics.renderIcon("seat", 24), /data-provenance="project-placeholder"/);
assert.match(graphics.renderIcon("unknown", 18), /icon\.generic\.list/);
assert.match(graphics.renderIcon("media", 100), /width="64"/);
assert.equal(graphics.provenance.source, "project-placeholder");
assert.equal(graphics.provenance.confidence, "not-oem");
console.log("MGU22 graphics registry tests passed");
