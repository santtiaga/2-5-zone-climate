'use strict';

// Research-only evaluator for source-derived BMW MGU22 ID8 climate-round curves.
// The second coordinate is SizeX input-domain data, not elapsed time.
// Raw point-only type-1 curves are preserved separately and are not evaluated.

const fs = require('fs');
const path = require('path');
const zlib = require('zlib');

const ASSET_DIR = path.join(__dirname, '..', 'assets', 'oem_id8');
function readGzipJson(file) {
  const packed = fs.readFileSync(path.join(ASSET_DIR, file));
  return JSON.parse(zlib.gunzipSync(packed).toString('utf8'));
}

const CURVE_DATA = readGzipJson('climate_round_animation_curves.json.gz');
const NON_BEZIER_DATA = readGzipJson('climate_round_nonbezier_curves.json.gz');
const CURVES = Object.freeze(CURVE_DATA.curves);
const INPUT_SOURCES = Object.freeze(CURVE_DATA.input_sources);
const NON_BEZIER_CURVES = Object.freeze(NON_BEZIER_DATA.curves);
const RAD_TO_DEG = 57.295780181884766;

function bezier(a, b, c, d, t) {
  const mt = 1 - t;
  return mt*mt*mt*a + 3*mt*mt*t*b + 3*mt*t*t*c + t*t*t*d;
}

function bezierDerivative(a, b, c, d, t) {
  const mt = 1 - t;
  return 3*mt*mt*(b-a) + 6*mt*t*(c-b) + 3*t*t*(d-c);
}

function evaluateCurve(points, inputValue) {
  if (!Array.isArray(points) || points.length < 2) {
    throw new TypeError('Curve needs at least two keys');
  }
  if (!Number.isFinite(inputValue)) {
    throw new TypeError('Curve input value must be finite');
  }

  for (let i = 0; i < points.length; i++) {
    const p = points[i];
    if (!p || !Array.isArray(p.point) || p.point.length !== 2 ||
        !Array.isArray(p.in_handle) || p.in_handle.length !== 2 ||
        !Array.isArray(p.out_handle) || p.out_handle.length !== 2 ||
        ![...p.point, ...p.in_handle, ...p.out_handle].every(Number.isFinite)) {
      throw new TypeError('Malformed type-2 curve key at index ' + i);
    }
    if (i && p.point[1] <= points[i-1].point[1]) {
      throw new RangeError('Curve input coordinates must be strictly increasing');
    }
  }

  if (inputValue <= points[0].point[1]) return points[0].point[0];
  const last = points[points.length - 1].point;
  if (inputValue >= last[1]) return last[0];

  for (let i = 0; i < points.length - 1; i++) {
    const p0 = points[i], p1 = points[i+1];
    if (inputValue < p0.point[1] || inputValue > p1.point[1]) continue;

    // PBW stores relative handle vectors: C1=P0+out, C2=P1-in.
    const c1 = [
      p0.point[0] + p0.out_handle[0],
      p0.point[1] + p0.out_handle[1]
    ];
    const c2 = [
      p1.point[0] - p1.in_handle[0],
      p1.point[1] - p1.in_handle[1]
    ];

    // The input-axis cubic is non-decreasing for all 74 source segments.
    let lo = 0, hi = 1, t = 0.5;
    for (let n = 0; n < 48; n++) {
      t = (lo + hi) / 2;
      const x = bezier(p0.point[1], c1[1], c2[1], p1.point[1], t);
      if (x < inputValue) lo = t; else hi = t;
    }
    return bezier(p0.point[0], c1[0], c2[0], p1.point[0], t);
  }

  return last[0];
}

function evaluateRoundWidgetCurve(name, inputValue) {
  const points = CURVES[name];
  if (!points) {
    if (NON_BEZIER_CURVES[name]) {
      throw new RangeError('Curve ' + name + ' is type-1 point-only; interpolation is not confirmed');
    }
    throw new RangeError('Unknown BMW climate curve: ' + name);
  }
  return evaluateCurve(points, inputValue);
}

function evaluateSizeXCurve(name, sizeX) {
  if (INPUT_SOURCES[name] !== 'SizeX') {
    throw new RangeError('Curve ' + name + ' does not take SizeX directly');
  }
  return evaluateRoundWidgetCurve(name, sizeX);
}

function evaluateGlowRotation(sizeX) {
  const sourceAngle = evaluateSizeXCurve('revolvedSurface1_rotateX1', sizeX);
  const radians = evaluateRoundWidgetCurve('glow_rotateX', sourceAngle);
  return { radians, degrees: radians * RAD_TO_DEG };
}

function evaluateRoundWidgetSizeState(sizeX) {
  if (!Number.isFinite(sizeX)) throw new TypeError('SizeX must be finite');
  const direct = {};
  for (const [name, source] of Object.entries(INPUT_SOURCES)) {
    if (source === 'SizeX') direct[name] = evaluateSizeXCurve(name, sizeX);
  }
  return {
    sizeX,
    direct,
    glowRotation: evaluateGlowRotation(sizeX),
    backgroundRotationDegrees: evaluateSizeXCurve('glow_rotateX2', sizeX) * RAD_TO_DEG,
    rootMoveXDegrees: evaluateSizeXCurve('move_X', sizeX) * RAD_TO_DEG,
    rootMoveZDegrees: null
  };
}

module.exports = {
  CURVE_DATA,
  CURVES,
  INPUT_SOURCES,
  NON_BEZIER_CURVES,
  RAD_TO_DEG,
  bezier,
  bezierDerivative,
  evaluateCurve,
  evaluateRoundWidgetCurve,
  evaluateSizeXCurve,
  evaluateGlowRotation,
  evaluateRoundWidgetSizeState
};
