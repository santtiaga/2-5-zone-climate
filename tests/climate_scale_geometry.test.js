'use strict';
const assert = require('assert');
const { temperatureTickPolygons } = require('../climate_scale_geometry');

const near = (actual, expected, epsilon = 1e-9) =>
    assert.ok(Math.abs(actual - expected) <= epsilon, `${actual} != ${expected}`);
const nearPoint = (actual, expected) => {
    near(actual[0], expected[0]);
    near(actual[1], expected[1]);
};

const left = 112, right = 1010, gap = 1, height = 3, skew = 3;
const marks = temperatureTickPolygons({
    left, right, top: 264, count: 25, gap, height, skew
});
assert.strictEqual(marks.length, 25);
const markWidth = (right - left - 24 * gap) / 25;

// Left end: vertical left edge; right bevel reaches its point at bottom-right.
nearPoint(marks[0][0], [left, 264]);
nearPoint(marks[0][3], [left, 267]);
near(marks[0][2][0] - marks[0][1][0], skew);

// Right end: vertical right edge; left bevel reaches its point at bottom-left.
near(marks[24][1][0], right);
near(marks[24][2][0], right);
near(marks[24][0][0] - marks[24][3][0], skew);

// Center: top edge is wider; both bevels run inward from the upper corners.
const center = marks[12];
near(center[0][0], left + 12 * (markWidth + gap));
near(center[1][0] - center[0][0], markWidth);
near(center[2][0] - center[3][0], markWidth - 2 * skew);
near(center[0][1], 264);
near(center[1][1], 264);
near(center[2][1], 267);
near(center[3][1], 267);

// Left and right interior marks are mirrored parallelograms.
for (let i = 1; i < 12; i++) {
    const p = marks[i];
    near(p[3][0] - p[0][0], skew);
    near(p[2][0] - p[1][0], skew);
}
for (let i = 13; i < 24; i++) {
    const p = marks[i];
    near(p[3][0] - p[0][0], -skew);
    near(p[2][0] - p[1][0], -skew);
}

// Each tick occupies its nominal horizontal cell, preserving exactly 1 px gap.
for (let i = 0; i < marks.length; i++) {
    const xs = marks[i].map(point => point[0]);
    near(Math.min(...xs), left + i * (markWidth + gap));
    near(Math.max(...xs), left + i * (markWidth + gap) + markWidth);
    if (i > 0) {
        const previousRight = Math.max(...marks[i - 1].map(p => p[0]));
        const currentLeft = Math.min(...xs);
        near(currentLeft - previousRight, gap);
    }
}
assert.throws(() => temperatureTickPolygons({left:0,right:10,top:0,count:1}), /Invalid/);
console.log('climate scale geometry tests: OK');
