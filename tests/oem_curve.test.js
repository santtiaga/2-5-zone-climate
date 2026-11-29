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
for (const [name, time, expected] of cases) {
  const actual = evaluateSizeXCurve(name, time);
  assert(Math.abs(actual - expected) < 1e-6, name + '@' + time + ': ' + actual);
}
console.log('OEM climate curve tests passed');
