"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const html=fs.readFileSync("web-preview/index.html","utf8");
const icons=[
 ["Climate","nav-fan","icon_Fan_V01.png"],
 ["IHKA status","nav-status","icon_EngineTemperature_V01.png"],
 ["System","nav-system","icon_Settings_V01.png"],
 ["Catalog","nav-catalog","icon_ListOfDevices_V01.png"],
 ["SOME/IP","nav-someip","icon_MobileData_V01.png"],
];
for(const [label,cls,file] of icons){
 assert.match(html,new RegExp('aria-label="'+label+'"[^>]*><span class="nav-icon[^"]*'+cls));
 assert.ok(html.includes(file),file+" should be referenced by CSS");
 const p="assets/oem_id8/icons/"+file;
 assert.ok(fs.existsSync(p),p+" should exist");
 const b=fs.readFileSync(p);
 assert.equal(b.subarray(0,8).toString("hex"),"89504e470d0a1a0a");
 assert.equal(b.readUInt32BE(16),84,p+" width should remain 84");
 assert.equal(b.readUInt32BE(20),84,p+" height should remain 84");
}
// Regular LT_Button_SelectionBar has no SelectedIcon/alternate icon slot.
// The parent navigation item owns the selected appearance (surface + tint).
assert.match(html,/.nav button.active\s*\{/);
assert.match(html,/.nav button.active:after/);
assert.equal((html.match(/data-page="/g)||[]).length,5,"primary navigation follows the five-item SelectionBar layout family");
assert.match(html,/data-open-lab/);
assert.match(html,/data-return-system/);
assert.doesNotMatch(html,/data-page="5"/);
assert.match(html,/<nav class="nav" role="tablist"/);
assert.equal((html.match(/role="tab"/g)||[]).length,5);
assert.match(html,/aria-selected="true"/);
assert.match(html,/setAttribute\('aria-selected',String\(selected\)\)/);
assert.match(html,/aria-current="page"/);
assert.match(html,/setAttribute\('aria-current','page'\)/);
assert.doesNotMatch(html,/.nav button.active .nav-icon.nav-fan/);
assert.doesNotMatch(html,/icon_Fan_filled_V01\.png/);
console.log("OEM ID8 navigation icon and parent selection-state tests passed");
