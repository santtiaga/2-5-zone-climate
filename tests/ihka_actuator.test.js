'use strict';

const assert = require('assert');
const {
    POSITIONS, positionByte, buildRoutineData, parseRoutineReply,
    isEligibleIhka, IhkaActuator
} = require('../ihka_actuator');

assert.deepStrictEqual(POSITIONS, { 0: 0x00, 35: 0x23, 70: 0x46, SYNC: 0x64 });
assert.strictEqual(positionByte(0), 0x00);
assert.strictEqual(positionByte(35), 0x23);
assert.strictEqual(positionByte(70), 0x46);
assert.strictEqual(positionByte('SYNC'), 0x64);
assert.deepStrictEqual(buildRoutineData(35), [0x01, 0xA1, 0x22, 0x17, 0x23]);
assert.throws(() => positionByte(1), RangeError);
assert.throws(() => positionByte(100), RangeError);
assert.deepStrictEqual(parseRoutineReply([0x71, 0x01, 0xA1, 0x22, 0x17]), {
    status: 'accepted', bytes: [0x71, 0x01, 0xA1, 0x22, 0x17]
});
assert.deepStrictEqual(parseRoutineReply([0x7F, 0x31, 0x22]), {
    status: 'rejected', nrc: 0x22, bytes: [0x7F, 0x31, 0x22]
});
assert.strictEqual(parseRoutineReply(null).status, 'timeout');
assert.strictEqual(isEligibleIhka({ status: 'identified', units: [{ address: 0x78, sgbd: 'IHKA00' }] }), true);
assert.strictEqual(isEligibleIhka({ status: 'waiting', units: [{ address: 0x78, sgbd: 'IHKA00' }] }), false);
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
        status: 'identified', units: [{ address: 0x78, sgbd: 'IHKA00' }]
    }, 35);
    assert.strictEqual(result.status, 'accepted');
    assert.strictEqual(calls.length, 1);
    assert.strictEqual(calls[0][0], 0x78);
    assert.strictEqual(calls[0][1], 0x31);
    assert.deepStrictEqual(calls[0][2], [0x01, 0xA1, 0x22, 0x17, 0x23]);
    assert.strictEqual(calls[0][5].maxRetries, 0);
    console.log('IHKA actuator tests: OK');
})().catch((error) => { console.error(error); process.exitCode = 1; });
