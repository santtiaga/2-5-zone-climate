'use strict';

const assert = require('assert');
const { ClimateState, formatRaw } = require('../climate_state');

const state = new ClimateState();
assert.deepStrictEqual(state.entries(), []);

state.update('climateSystem', true);
state.update('compressorPower', { power: 125 });
state.update('zoneTemperatureSetpoints', [{ operationZone: 'DRIVER', targetTemperature: 21.5 }]);
const entries = state.entries();

assert.strictEqual(entries.length, 3);
assert.strictEqual(entries[0].label, 'Climate system');
assert.strictEqual(entries[0].value, 'true');
assert.strictEqual(entries[1].value, '{"power":125}');
assert.strictEqual(entries[2].label, 'Zone temperature setpoints (raw)');
assert.strictEqual(entries[2].value, '[{"operationZone":"DRIVER","targetTemperature":21.5}]');

assert.strictEqual(formatRaw(null), '—');
assert.strictEqual(formatRaw(0), '0');
assert.strictEqual(formatRaw(false), 'false');

console.log('climate state tests: OK');
