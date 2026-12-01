'use strict';
const assert = require('assert');
const { evaluateSizeXCurve } = require('../oem_climate_round_curves');

const cases = [
  ['progress_u_Scale', 0, 0],
  ['progress_u_Scale', 50, 0.22],
  ['progress_u_Scale', 100, 0.425],
  ['progress_u_Scale', 200, 0.749],
  ['progress_u_Scale', 320, 1],
  ['outline_round_u_Scale', 100, 0.4175438583],
  ['outline_round_u_Scale', 320, 1]
];
for (const [name, inputValue, expected] of cases) {
  const actual = evaluateSizeXCurve(name, inputValue);
  assert(Math.abs(actual - expected) < 1e-6, name + '@' + inputValue + ': ' + actual);
}
// Clamp behavior at both ends.
assert.strictEqual(evaluateSizeXCurve('progress_u_Scale', -10), 0);
assert.strictEqual(evaluateSizeXCurve('outline_round_u_Scale', 400), 1);

// The curves must remain finite and non-decreasing throughout their source domain.
for (const name of ['progress_u_Scale', 'outline_round_u_Scale']) {
  let previous = -Infinity;
  for (let inputValue = 0; inputValue <= 320; inputValue += 1) {
    const value = evaluateSizeXCurve(name, inputValue);
    assert(Number.isFinite(value), name + ' produced a non-finite value at ' + inputValue);
    assert(value >= previous - 1e-9, name + ' is not monotonic at ' + inputValue);
    previous = value;
  }
}
assert.throws(() => evaluateSizeXCurve('missing_curve', 10), RangeError);
assert.throws(() => evaluateSizeXCurve('progress_u_Scale', NaN), TypeError);
assert.throws(() => evaluateSizeXCurve('progress_u_Scale', Infinity), TypeError);
assert.throws(() => require('../oem_climate_round_curves').evaluateCurve([{point:[0,0]}], 0), TypeError);
assert.throws(() => require('../oem_climate_round_curves').evaluateCurve([
  {point:[0,10],in_handle:[0,0],out_handle:[0,0]},
  {point:[1,10],in_handle:[0,0],out_handle:[0,0]}
], 10), RangeError);
console.log('OEM climate curve tests passed');
