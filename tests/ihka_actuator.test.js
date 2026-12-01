'use strict';

const assert = require('assert');
const {
    POSITIONS, SYNC_REFERENCE_POSITIONS, isSyncReferencePosition,
    positionByte, buildRoutineData, parseRoutineReply,
    isEligibleIhka, IhkaActuator, temperatureToPositionPercent,
    temperatureToPosition, TEMP_MIN_C, TEMP_MAX_C, TEMP_STEP_C
} = require('../ihka_actuator');

assert.deepStrictEqual(POSITIONS, { 0: 0x00, 35: 0x23, 70: 0x46, SYNC: 0x64 });
assert.deepStrictEqual(SYNC_REFERENCE_POSITIONS, [0, 35, 70]);
[0, 35, 70].forEach((value) => assert.strictEqual(isSyncReferencePosition(value), true));
[1, 3, 34, 36, 64, 71, 'SYNC', null].forEach((value) => assert.strictEqual(isSyncReferencePosition(value), false));
assert.strictEqual(TEMP_MIN_C, 16);
assert.strictEqual(TEMP_MAX_C, 28);
assert.strictEqual(TEMP_STEP_C, 0.5);
const temperatureCases = [
    [16, 0], [16.5, 3], [17, 6], [17.5, 9], [18, 12],
    [18.5, 15], [19, 18], [19.5, 20], [20, 23], [20.5, 26],
    [21, 29], [21.5, 32], [22, 35], [22.5, 38], [23, 41],
    [23.5, 44], [24, 47], [24.5, 50], [25, 53], [25.5, 55],
    [26, 58], [26.5, 61], [27, 64], [27.5, 67], [28, 70]
];
temperatureCases.forEach(([temperature, percent]) => {
    assert.strictEqual(temperatureToPositionPercent(temperature), percent);
    assert.deepStrictEqual(temperatureToPosition(temperature), {
        temperatureC: temperature, percent, byte: percent
    });
});
[-1, 15.5, 28.5, 29, NaN, Infinity, 16.25].forEach((temperature) => {
    assert.throws(() => temperatureToPositionPercent(temperature), RangeError);
});
assert.strictEqual(positionByte(0), 0x00);
assert.strictEqual(positionByte(35), 0x23);
assert.strictEqual(positionByte(70), 0x46);
assert.strictEqual(positionByte(3), 0x03);
assert.strictEqual(positionByte(64), 0x40);
assert.throws(() => positionByte(70.5), RangeError);
assert.throws(() => positionByte(71), RangeError);
assert.strictEqual(positionByte('SYNC'), 0x64);
assert.deepStrictEqual(buildRoutineData(35), [0x01, 0xA1, 0x22, 0x17, 0x23]);
assert.deepStrictEqual(buildRoutineData(3), [0x01, 0xA1, 0x22, 0x17, 0x03]);
assert.strictEqual(positionByte(1), 0x01);
assert.throws(() => positionByte(100), RangeError);
assert.deepStrictEqual(parseRoutineReply([0x71, 0x01, 0xA1, 0x22, 0x17]), {
    status: 'accepted', bytes: [0x71, 0x01, 0xA1, 0x22, 0x17]
});
assert.deepStrictEqual(parseRoutineReply([0x7F, 0x31, 0x22]), {
    status: 'rejected', nrc: 0x22, bytes: [0x7F, 0x31, 0x22]
});
assert.strictEqual(parseRoutineReply(null).status, 'timeout');
assert.strictEqual(parseRoutineReply([0x71, 0x01, 0xA1, 0x22]).status, 'unexpected');
assert.strictEqual(parseRoutineReply([0x71, 0x01, 0xA1, 0x22, 0x18]).status, 'unexpected');
assert.strictEqual(isEligibleIhka({ status: 'identified', units: [{ address: 0x78, sgbd: 'IHKA_G05' }] }), true);
assert.strictEqual(isEligibleIhka({ status: 'identified', units: [{ address: 0x78, sgbd: 'IHKA_G11' }] }), false);
assert.strictEqual(isEligibleIhka({ status: 'waiting', units: [{ address: 0x78, sgbd: 'IHKA_G05' }] }), false);
assert.strictEqual(isEligibleIhka({ status: 'identified', units: [{ address: 0x12, sgbd: 'DME00' }] }), false);

(async () => {
    const calls = [];
    class MockDiag {
        constructor() { this.p = null; this.available = true; }
        async init() { this.p = {}; }
        async physical(...args) {
            calls.push(args);
            return [0x71, 0x01, 0xA1, 0x22, 0x17];
        }
    }
    const actuator = new IhkaActuator({}, { info() {}, warn() {} }, MockDiag);
    await actuator.init();
    const result = await actuator.setPosition({
        status: 'identified', units: [{ address: 0x78, sgbd: 'IHKA_G05' }]
    }, 35);
    assert.strictEqual(result.status, 'accepted');
    assert.strictEqual(calls.length, 1);
    assert.strictEqual(calls[0][0], 0x78);
    assert.strictEqual(calls[0][1], 0x31);
    assert.deepStrictEqual(calls[0][2], [0x01, 0xA1, 0x22, 0x17, 0x23]);
    assert.strictEqual(calls[0][5].maxRetries, 0);
    console.log('IHKA actuator tests: OK');
})().catch((error) => { console.error(error); process.exitCode = 1; });
