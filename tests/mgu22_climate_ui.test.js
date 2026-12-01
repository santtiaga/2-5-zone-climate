'use strict';

const assert = require('assert');
const { MENU_STEPS, MANUAL_BUTTONS } = require('../mgu22_climate_ui');

assert.deepStrictEqual(MENU_STEPS, [0, 1, 2, 3, 4]);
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
