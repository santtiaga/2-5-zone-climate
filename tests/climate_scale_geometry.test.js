'use strict';
const assert = require('assert');
const { temperatureTickPolygons } = require('../climate_scale_geometry');

const marks = temperatureTickPolygons({
    left: 112, right: 1010, top: 264, count: 25, gap: 1, height: 3, skew: 3
});
assert.strictEqual(marks.length, 25, 'one mark per 0.5 °C position');

// Left end: vertical left edge, bevel on the right, sharp lower-right corner.
assert.deepStrictEqual(marks[0][0], [112, 264]);
assert.deepStrictEqual(marks[0][3], [112, 267]);
assert.deepStrictEqual(marks[0][1], [marks[0][1][0], 264]);
assert.deepStrictEqual(marks[0][2], [marks[0][1][0] - 3, 267]);

// Right end: vertical right edge, bevel on the left, sharp lower-left corner.
assert.ok(Math.abs(marks[24][1][0] - 1010) < 1e-9);
assert.ok(Math.abs(marks[24][2][0] - 1010) < 1e-9);
assert.deepStrictEqual(marks[24][0], [marks[24][3][0] + 3, 264]);
assert.strictEqual(marks[24][3][1], 267);

// The central tick has two top bevels and sharp upper corners.
const center = marks[12];
assert.deepStrictEqual(center[0], [center[3][0] + 3, 264]);
assert.deepStrictEqual(center[1], [center[2][0] - 3, 264]);
assert.strictEqual(center[2][1], 267);
assert.strictEqual(center[3][1], 267);

// Left and right intermediate ticks are mirrored parallelograms.
for (let i = 1; i < 12; i++) {
    const p = marks[i];
    assert.deepStrictEqual([p[3][0] - p[0][0], p[3][1] - p[0][1]], [-3, 3]);
    assert.deepStrictEqual([p[2][0] - p[1][0], p[2][1] - p[1][1]], [-3, 3]);
}
for (let i = 13; i < 24; i++) {
    const p = marks[i];
    assert.deepStrictEqual([p[3][0] - p[0][0], p[3][1] - p[0][1]], [3, 3]);
    assert.deepStrictEqual([p[2][0] - p[1][0], p[2][1] - p[1][1]], [3, 3]);
}

// Visible gap is exactly one pixel at both top and bottom of adjacent marks.
for (let i = 0; i < 24; i++) {
    assert.ok(Math.abs(marks[i + 1][0][0] - marks[i][1][0] - 1) < 1e-9);
    assert.ok(Math.abs(marks[i + 1][3][0] - marks[i][2][0] - 1) < 1e-9);
}
assert.throws(() => temperatureTickPolygons({left:0,right:10,top:0,count:1}), /Invalid/);
console.log('climate scale geometry tests: OK');
