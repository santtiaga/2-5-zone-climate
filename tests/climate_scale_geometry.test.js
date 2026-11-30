'use strict';
const assert = require('assert');
const { temperatureTickPolygons } = require('../climate_scale_geometry');

const marks = temperatureTickPolygons({
    left: 112, right: 1010, top: 264, count: 25, gap: 1, height: 3, skew: 3
});
assert.strictEqual(marks.length, 25, 'one mark per 0.5 °C position');
assert.deepStrictEqual(marks[0][0], [112, 264]);
assert.deepStrictEqual(marks[0][3], [112, 267], 'left outer edge remains vertical');
assert.ok(Math.abs(marks[24][1][0] - 1010) < 1e-9);
assert.strictEqual(marks[24][1][1], 264);
assert.ok(Math.abs(marks[24][2][0] - 1010) < 1e-9, 'right outer edge remains vertical');
assert.strictEqual(marks[24][2][1], 267);

// Every interior mark has matching 3px / 3px edge vectors: a true 45° parallelogram.
for (let i = 1; i < 24; i++) {
    const p = marks[i];
    assert.deepStrictEqual([p[3][0] - p[0][0], p[3][1] - p[0][1]], [-3, 3]);
    assert.deepStrictEqual([p[2][0] - p[1][0], p[2][1] - p[1][1]], [-3, 3]);
}
// Visible gap is exactly one pixel at both top and bottom of adjacent marks.
for (let i = 0; i < 24; i++) {
    assert.ok(Math.abs(marks[i + 1][0][0] - marks[i][1][0] - 1) < 1e-9);
    assert.ok(Math.abs(marks[i + 1][3][0] - marks[i][2][0] - 1) < 1e-9);
}
assert.throws(() => temperatureTickPolygons({left:0,right:10,top:0,count:1}), /Invalid/);
console.log('climate scale geometry tests: OK');
