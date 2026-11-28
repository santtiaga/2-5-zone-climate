'use strict';

const assert = require('assert');
const { ClimateState, formatRaw } = require('../climate/state');

const state = new ClimateState();
assert.deepStrictEqual(state.entries(), []);

state.update('climateSystem', true);
state.update('compressorPower', { power: 125 });
const entries = state.entries();

assert.strictEqual(entries.length, 2);
assert.strictEqual(entries[0].label, 'Climate system');
assert.strictEqual(entries[0].value, 'true');
assert.strictEqual(entries[1].value, '{"power":125}');

assert.strictEqual(formatRaw(null), '—');
assert.strictEqual(formatRaw(0), '0');
assert.strictEqual(formatRaw(false), 'false');

console.log('climate state tests: OK');
