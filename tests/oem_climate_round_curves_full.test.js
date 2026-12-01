'use strict';

const assert = require('assert');
const {
  CURVES, INPUT_SOURCES, NON_BEZIER_CURVES, bezierDerivative,
  evaluateCurve, evaluateRoundWidgetCurve, evaluateSizeXCurve,
  evaluateGlowRotation, evaluateRoundWidgetSizeState
} = require('../tools/oem_climate_round_curves');

assert.strictEqual(Object.keys(CURVES).length, 14);
assert.strictEqual(Object.keys(NON_BEZIER_CURVES).length, 2);
assert.strictEqual(Object.values(INPUT_SOURCES).filter(x => x === 'SizeX').length, 13); // 13 of 14 type-2 curves; both type-1 curves are stored separately.
assert.strictEqual(INPUT_SOURCES.glow_rotateX, 'revolvedSurface1_rotateX1');

const sampleKeys = [
  ['progress_u_Scale', 0, 0],
  ['progress_u_Scale', 50, 0.2199999988],
  ['progress_u_Scale', 100, 0.4250000119],
  ['progress_u_Scale', 200, 0.7490000129],
  ['progress_u_Scale', 320, 1],
  ['outline_round_u_Scale', 100, 0.4175438583]
];
for (const [name, inputValue, expected] of sampleKeys) {
  const actual = evaluateSizeXCurve(name, inputValue);
  assert(Math.abs(actual - expected) < 1e-6,
    name + '@SizeX=' + inputValue + ': ' + actual);
}

let segmentCount = 0;
for (const [name, points] of Object.entries(CURVES)) {
  assert(points.length >= 2, name + ' needs at least two keys');
  for (let i = 0; i < points.length - 1; i++) {
    const p0 = points[i], p1 = points[i+1];
    const c1 = p0.point[1] + p0.out_handle[1];
    const c2 = p1.point[1] - p1.in_handle[1];
    // Analytic minimum of the quadratic dx/dt on [0, 1].
    const d0 = c1 - p0.point[1];
    const d1 = c2 - c1;
    const d2 = p1.point[1] - c2;
    const qa = 3 * (d0 - 2*d1 + d2);
    const qb = 6 * (d1 - d0);
    const qc = 3 * d0;
    const derivative = t => qa*t*t + qb*t + qc;
    let minimum = Math.min(derivative(0), derivative(1));
    if (qa > 0) {
      const vertex = -qb / (2 * qa);
      if (vertex > 0 && vertex < 1) minimum = Math.min(minimum, derivative(vertex));
    }
    assert(minimum >= -1e-8,
      name + ' input axis reverses in segment ' + i + ': min dx/dt=' + minimum);
    segmentCount++;
  }
  const lo = points[0].point[1], hi = points.at(-1).point[1];
  const step = Math.max(0.01, (hi - lo) / 400);
  for (let x = lo; x <= hi + step/2; x += step) {
    const value = evaluateRoundWidgetCurve(name, x);
    assert(Number.isFinite(value), name + ' returned non-finite value');
  }
}
assert.strictEqual(segmentCount, 74);

for (const [name, curve] of Object.entries(NON_BEZIER_CURVES)) {
  assert.throws(() => evaluateRoundWidgetCurve(name, 100), RangeError);
}

const glow = evaluateGlowRotation(320);
assert(Number.isFinite(glow.radians));
assert(Number.isFinite(glow.degrees));
const state = evaluateRoundWidgetSizeState(200);
assert.strictEqual(state.sizeX, 200);
assert(Number.isFinite(state.backgroundRotationDegrees));
assert(Number.isFinite(state.rootMoveXDegrees));

assert.throws(() => evaluateSizeXCurve('glow_rotateX', 0.5), RangeError);
assert.throws(() => evaluateSizeXCurve('missing', 0), RangeError);
assert.throws(() => evaluateRoundWidgetCurve('progress_u_Scale', NaN), TypeError);
assert.throws(() => evaluateCurve([{point:[0,0]}], 0), TypeError);
console.log('MGU22 round SizeX curve tests passed: 14 curves, 74 segments');
