const assert = require("node:assert/strict");
require("../web-preview/mgu22-ui-oem-icons.js");

const icons = globalThis.MGU22OEMIcons;
assert.ok(icons, "OEM bitmap module should register globally");

for (const key of ["fan", "fanFilled"]) {
  const asset = icons.assets[key];
  assert.ok(asset.src.startsWith("data:image/png;base64,"));
  const bytes = Buffer.from(asset.src.split(",")[1], "base64");
  assert.equal(bytes.subarray(0, 8).toString("hex"), "89504e470d0a1a0a");
  assert.equal(bytes.readUInt32BE(16), 84);
  assert.equal(bytes.readUInt32BE(20), 84);
  assert.equal(asset.width, 84);
  assert.equal(asset.height, 84);
}
assert.equal(icons.assets.fan.pixelFormat, "ARGB1555");
assert.equal(icons.assets.fanFilled.pixelFormat, "RGBA8888");
assert.equal(icons.assets.fan.sidecarId, "f08c872a9b341c7db2d134e3881aa81c");
assert.equal(icons.assets.fanFilled.sidecarId, "c45ceebfd0bafbec826366307f2886bf");

const html = icons.renderFanStateSamples();
const defaultButton = icons.renderFanButton("Fan", "Default", false, false);
const selectedButton = icons.renderFanButton("Fan", "Selected", true, true);
assert.match(defaultButton, /icon_Fan/);
assert.match(defaultButton, /aria-pressed="false"/);
assert.match(selectedButton, /icon_Fan_filled/);
assert.match(selectedButton, /aria-pressed="true"/);
assert.equal((html.match(/<img /g) || []).length, 2);
assert.match(html, /Fan · default/);
assert.match(html, /Fan · filled/);
console.log("OEM Fan bitmap assets passed");
