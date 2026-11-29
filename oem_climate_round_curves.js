'use strict';

// BMW MGU22 ID8 climate round: SizeX animation curves decoded from widget.pbw.
// Points are [value, graph-time]. Handles are relative [value, graph-time] vectors.
// Segment controls: C1=P0+P0.out_handle, C2=P1-P1.in_handle.
const CURVES = Object.freeze({
  progress_u_Scale: [
    { point:[0,0], in_handle:[0,0], out_handle:[0.2150000334,50] },
    { point:[0.2199999988,50], in_handle:[0.2150000334,50], out_handle:[0.200000003,50] },
    { point:[0.4250000119,100], in_handle:[0.200000003,50], out_handle:[0.1800000221,50] },
    { point:[0.59799999,150], in_handle:[0.1800000221,50], out_handle:[0.1499999911,50] },
    { point:[0.7490000129,200], in_handle:[0.1499999911,50], out_handle:[0.0649999901,25] },
    { point:[0.8130000234,225], in_handle:[0.0649999901,25], out_handle:[0.0599999800,25] },
    { point:[0.8730000257,250], in_handle:[0.0599999800,25], out_handle:[0.1019298658,50] },
    { point:[0.9739999771,300], in_handle:[0.1019298658,50], out_handle:[0.028070163,20] },
    { point:[1,320], in_handle:[0.028070163,20], out_handle:[0,0] }
  ],
  outline_round_u_Scale: [
    { point:[0,0], in_handle:[0,0], out_handle:[0.4175438583,100] },
    { point:[0.4175438583,100], in_handle:[0.3953216672,100], out_handle:[0.1976608038,50] },
    { point:[0.59298247099,150], in_handle:[0.1637280732,50], out_handle:[0.1637280881,50] },
    { point:[0.7450000048,200], in_handle:[0.1520175487,50], out_handle:[0.0649999753,25] },
    { point:[0.8100000024,225], in_handle:[0.0625876859,25], out_handle:[0.0625876859,25] },
    { point:[0.8701754212,250], in_handle:[0.0539999977,25], out_handle:[0.1079999954,50] },
    { point:[0.9720000029,300], in_handle:[0.1018245965,50], out_handle:[0.0280000083,20] },
    { point:[1,320], in_handle:[0.0280000083,20], out_handle:[0,0] }
  ],
  divisions_Lieber_einzel_elemente_bauen_u_Scale: [
    { point:[0.0500000007,10], in_handle:[0,0], out_handle:[0.17,40] },
    { point:[0.2199999988,50], in_handle:[0.17,40], out_handle:[0.1150000096,30] },
    { point:[0.3350000083,80], in_handle:[0.1150000096,30], out_handle:[0.0499999821,10] },
    { point:[0.3849999905,90], in_handle:[0.0499999821,10], out_handle:[0.0400000101,10] },
    { point:[0.4250000119,100], in_handle:[0.0400000101,10], out_handle:[0.1750000119,50] },
    { point:[0.6000000238,150], in_handle:[0.1750000119,50], out_handle:[0.1499999762,50] },
    { point:[0.75,200], in_handle:[0.1499999762,50], out_handle:[0.121999979,50] },
    { point:[0.871999979,250], in_handle:[0.121999979,50], out_handle:[0.0210000271,10] },
    { point:[0.8930000067,260], in_handle:[0.0210000271,10], out_handle:[0.0824385881,40] },
    { point:[0.9754385948,300], in_handle:[0.0824385881,40], out_handle:[0.0245614052,20] },
    { point:[1,320], in_handle:[0.0245614052,20], out_handle:[0,0] }
  ]
});

function bezier(a, b, c, d, t) {
  const mt = 1 - t;
  return mt*mt*mt*a + 3*mt*mt*t*b + 3*mt*t*t*c + t*t*t*d;
}

function evaluateCurve(points, graphTime) {
  if (!Array.isArray(points) || points.length < 2) throw new TypeError('Curve needs at least two points');
  if (graphTime <= points[0].point[1]) return points[0].point[0];
  const last = points[points.length - 1].point;
  if (graphTime >= last[1]) return last[0];

  for (let i = 0; i < points.length - 1; i++) {
    const p0 = points[i], p1 = points[i + 1];
    if (graphTime < p0.point[1] || graphTime > p1.point[1]) continue;
    const c1 = [p0.point[0] + p0.out_handle[0], p0.point[1] + p0.out_handle[1]];
    const c2 = [p1.point[0] - p1.in_handle[0], p1.point[1] - p1.in_handle[1]];
    let lo = 0, hi = 1, t = 0.5;
    // Monotonic time axis; bisection is stable even for flat tangents.
    for (let n = 0; n < 36; n++) {
      t = (lo + hi) / 2;
      const x = bezier(p0.point[1], c1[1], c2[1], p1.point[1], t);
      if (x < graphTime) lo = t; else hi = t;
    }
    return bezier(p0.point[0], c1[0], c2[0], p1.point[0], t);
  }
  return last[0];
}

function evaluateSizeXCurve(name, graphTime) {
  const points = CURVES[name];
  if (!points) throw new RangeError('Unknown BMW climate curve: ' + name);
  return evaluateCurve(points, graphTime);
}

module.exports = { CURVES, evaluateCurve, evaluateSizeXCurve };
