const assert = require("node:assert/strict");
const ui = require("../web-preview/mgu22-ui-components.js");

assert.equal(ui.escapeHTML('<&"\'>'), "&lt;&amp;&quot;&#39;&gt;");
assert.equal(ui.formatSigned(2), "+2");
assert.equal(ui.formatSigned(0), "0");
assert.equal(ui.formatSigned(-1), "−1");

const row = ui.renderListRow({
  icon: "A",
  title: "Driver <seat>",
  subtitle: "Comfort & memory",
  value: "On",
  selected: true
});
assert.match(row, /class="item selected"/);
assert.match(row, /aria-selected="true"/);
assert.match(row, /Driver &lt;seat&gt;/);
assert.match(row, /Comfort &amp; memory/);
assert.match(row, /<div class="value">On<\/div>/);

const disabled = ui.renderListRow({ title: "Unavailable", disabled: true });
assert.match(disabled, /aria-disabled="true"/);
assert.match(disabled, /tabindex="-1"/);

assert.equal(
  ui.renderDetailRow("Component", "LT_State_ListTable"),
  '<div class="detail-row"><label>Component</label><output>LT_State_ListTable</output></div>'
);

console.log("MGU22 UI component tests passed");
