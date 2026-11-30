'use strict';
const assert = require('assert');
const { temperatureTickPolygons } = require('../climate_scale_geometry');

const near = (actual, expected, epsilon = 1e-9) =>
    assert.ok(Math.abs(actual - expected) <= epsilon, `${actual} != ${expected}`);
const nearPoint = (actual, expected) => {
    near(actual[0], expected[0]);
    near(actual[1], expected[1]);
};

const marks = temperatureTickPolygons({
    left: 112, right: 1010, top: 264, count: 25, gap: 1, height: 3, skew: 3
});
assert.strictEqual(marks.length, 25);

// Left end: vertical left edge; sloping right edge ends at the lower right.
assert.deepStrictEqual(marks[0][0], [112, 264]);
assert.deepStrictEqual(marks[0][3], [112, 267]);
assert.deepStrictEqual(marks[0][1], [marks[0][2][0] - 3, 264]);
assert.deepStrictEqual(marks[0][2], [marks[0][1][0] + 3, 267]);

// Right end: vertical right edge; sloping left edge ends at the lower left.
near(marks[24][1][0], 1010);
near(marks[24][2][0], 1010);
near(marks[24][0][0], marks[24][3][0] + 3);
near(marks[24][3][0], marks[24][0][0] - 3);

// Center tick: narrower top and wider bottom; both upper corners are acute.
const center = marks[12];
near(center[0][0], center[3][0] + 3);
near(center[1][0], center[2][0] - 3);
assert.strictEqual(center[0][1], 264);
assert.strictEqual(center[1][1], 264);
assert.strictEqual(center[2][1], 267);
assert.strictEqual(center[3][1], 267);

// Left interior bevels lean right downward, parallel to the left end bevel.
for (let i = 1; i < 12; i++) {
    const p = marks[i];
    nearPoint([p[3][0] - p[0][0], p[3][1] - p[0][1]], [3, 3]);
    nearPoint([p[2][0] - p[1][0], p[2][1] - p[1][1]], [3, 3]);
}
// Right interior bevels lean left downward, parallel to the right end bevel.
for (let i = 13; i < 24; i++) {
    const p = marks[i];
    nearPoint([p[3][0] - p[0][0], p[3][1] - p[0][1]], [-3, 3]);
    nearPoint([p[2][0] - p[1][0], p[2][1] - p[1][1]], [-3, 3]);
}

// Every tick remains ordered from left to right with a positive width.
for (let i = 0; i < marks.length; i++) {
    const xs = marks[i].map(point => point[0]);
    assert.ok(Math.max(...xs) > Math.min(...xs), 'tick has positive width');
    if (i > 0) {
        const previousCenter = (Math.min(...marks[i - 1].map(p => p[0])) +
            Math.max(...marks[i - 1].map(p => p[0]))) / 2;
        const currentCenter = (Math.min(...xs) + Math.max(...xs)) / 2;
        assert.ok(currentCenter > previousCenter, 'ticks remain ordered');
    }
}
assert.throws(() => temperatureTickPolygons({left:0,right:10,top:0,count:1}), /Invalid/);
console.log('climate scale geometry tests: OK');
