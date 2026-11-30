'use strict';
const assert = require('assert');
const { temperatureTickPolygons } = require('../climate_scale_geometry');

const near = (a, b, e = 1e-8) => assert.ok(Math.abs(a - b) <= e, `${a} != ${b}`);
const left = 112, right = 1010, top = 264, count = 25, gap = 1, height = 3, skew = 3;
const marks = temperatureTickPolygons({left, right, top, count, gap, height, skew});
assert.strictEqual(marks.length, count);

const markWidth = (right - left - (count - 1) * (gap - skew)) / count;
const step = markWidth + gap - skew;
const centre = Math.floor(count / 2);

// Left end: vertical outer edge, bevel on the right, acute lower-right corner.
near(marks[0][0][0], left);
near(marks[0][3][0], left);
near(marks[0][1][0] - marks[0][2][0], skew);

// Right end is the mirror: vertical outer edge, bevel on the left.
near(marks[count - 1][1][0], right);
near(marks[count - 1][2][0], right);
near(marks[count - 1][0][0] - marks[count - 1][3][0], skew);

// Left intermediate marks have bevels parallel to the left end.
for (let i = 1; i < centre; i++) {
    const p = marks[i];
    near(p[0][0] - p[3][0], skew);
    near(p[1][0] - p[2][0], skew);
}

// Right intermediate marks keep the same bevel direction as the left half
// and remain parallel to the bevels on both outer end ticks.
for (let i = centre + 1; i < count - 1; i++) {
    const p = marks[i];
    near(p[0][0] - p[3][0], skew);
    near(p[1][0] - p[2][0], skew);
}

// Centre mark: both upper corners are acute and top is wider than bottom.
const c = marks[centre];
near(c[0][0], left + centre * step);
near(c[1][0] - c[0][0], markWidth);
near(c[2][0] - c[3][0], markWidth - 2 * skew);
near(c[0][1], top);
near(c[1][1], top);
near(c[2][1], top + height);
near(c[3][1], top + height);

for (const polygon of marks) {
    assert.strictEqual(polygon.length, 4);
    near(polygon[0][1], top);
    near(polygon[2][1], top + height);
}
assert.throws(() => temperatureTickPolygons({left:0,right:10,top:0,count:1}), /Invalid/);
console.log('climate scale geometry tests: OK');
