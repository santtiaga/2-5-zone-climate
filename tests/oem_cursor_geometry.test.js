'use strict';
const assert = require('assert');
const g = require('../assets/oem_id8/cursor_geometry.json');

const xs = g.mesh.position_vertices.map(v => v[0]);
const zs = g.mesh.position_vertices.map(v => v[2]);
assert.strictEqual(Math.max(...xs) - Math.min(...xs), 260);
assert.strictEqual(Math.max(...zs) - Math.min(...zs), 104);
assert.deepStrictEqual(g.mesh.indices, [0,1,3,1,2,3]);

const bottom = Math.min(...zs) + g.transform.state_group_translation[2];
assert.strictEqual(bottom, -2);
const scaledBottom = bottom * g.transform.parent_scale[2];
assert(Math.abs(scaledBottom - (-1.7538460493)) < 1e-8);
assert.strictEqual(g.layers.length, 4);
console.log('OEM cursor geometry tests passed');
