'use strict';

const assert = require('assert');
const { MENU_STEPS, MENU_VALUE_PROGRESS, MENU_SEGMENTS, MANUAL_BUTTONS } = require('../mgu22_climate_ui');

assert.deepStrictEqual(MENU_STEPS, [1, 2, 3, 4, 5]);
assert.deepStrictEqual(MENU_VALUE_PROGRESS, [0, 0.19, 0.3915, 0.5955, 0.7958, 1]);
assert.deepStrictEqual(MENU_SEGMENTS, [[0, 55], [61, 116], [122, 176], [182, 236], [243, 301]]);
assert.strictEqual(MENU_SEGMENTS.length, 5);
for (let i = 1; i < MENU_SEGMENTS.length; i++) assert(MENU_SEGMENTS[i][0] > MENU_SEGMENTS[i - 1][1], 'OEM slider segments must retain visible gaps');
assert.strictEqual(MANUAL_BUTTONS.length, 7);
assert.deepStrictEqual(MANUAL_BUTTONS.map((item) => item.id), [
    'upper-left', 'upper-right', 'lower-left', 'lower-right',
    'left-seat', 'right-seat', 'windscreen'
]);
assert.deepStrictEqual(MANUAL_BUTTONS.map((item) => item.label), [
    'Upper left', 'Upper right', 'Lower left', 'Lower right',
    'Left seat', 'Right seat', 'Windscreen'
]);
console.log('MGU22 climate shell topology tests passed');
