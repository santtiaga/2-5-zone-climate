"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const html=fs.readFileSync("web-preview/index.html","utf8");
assert.match(html,/data-page="0" aria-label="Climate" title="Climate"><span class="nav-icon nav-fan"/);
assert.match(html,/icon_Fan_V01\.png/);
assert.match(html,/icon_Fan_filled_V01\.png/);
assert.match(html,/\.nav button\.active \.nav-icon\.nav-fan/);
assert.doesNotMatch(html,/aria-label="Climate" title="Climate"><svg class="nav-icon"/);
for(const p of ["assets/oem_id8/icons/icon_Fan_V01.png","assets/oem_id8/icons/icon_Fan_filled_V01.png"]){\n assert.ok(fs.existsSync(p),p+" should exist");
 const b=fs.readFileSync(p); assert.equal(b.subarray(0,8).toString("hex"),"89504e470d0a1a0a");
}
console.log("OEM climate fan navigation icon tests passed");
