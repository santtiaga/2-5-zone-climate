'use strict';

// Experimental IHKA rear flap RoutineControl. Kept separate from ReadOnlyDiag:
// ordinary vehicle identification and signal monitoring remain read-only.
const ECU_IHKA = 0x78;
const ROUTINE_ID = [0xA1, 0x22];
const SELECTOR = 0x17;
const TEMP_MIN_C = 16;
const TEMP_MAX_C = 28;
const TEMP_STEP_C = 0.5;
const POSITIONS = Object.freeze({
    0: 0x00,
    35: 0x23,
    70: 0x46,
    SYNC: 0x64
});
const SYNC_REFERENCE_POSITIONS = Object.freeze([0, 35, 70]);

function isSyncReferencePosition(position) {
    return typeof position === 'number' && Number.isInteger(position) &&
        SYNC_REFERENCE_POSITIONS.includes(position);
}

function temperatureToPositionPercent(temperatureC) {
    const t = Number(temperatureC);
    if (!Number.isFinite(t) || t < TEMP_MIN_C || t > TEMP_MAX_C) {
        throw new RangeError('temperature must be between 16 and 28 °C');
    }
    const halfSteps = (t - TEMP_MIN_C) / TEMP_STEP_C;
    if (Math.abs(halfSteps - Math.round(halfSteps)) > 1e-8) {
        throw new RangeError('temperature must use 0.5 °C increments');
    }
    return Math.round((t - TEMP_MIN_C) * 70 / (TEMP_MAX_C - TEMP_MIN_C));
}

function temperatureToPosition(temperatureC) {
    const percent = temperatureToPositionPercent(temperatureC);
    return { temperatureC: Number(temperatureC), percent, byte: percent };
}

function positionByte(position) {
    if (position === 'SYNC') return POSITIONS.SYNC;
    const value = Number(position);
    if (!Number.isInteger(value) || value < 0 || value > 70) {
        throw new RangeError('position must be an integer from 0 to 70, or SYNC');
    }
    return value;
}

function buildRoutineData(position) {
    return [0x01, ROUTINE_ID[0], ROUTINE_ID[1], SELECTOR, positionByte(position)];
}

function parseRoutineReply(reply) {
    if (!Array.isArray(reply) && !(reply instanceof Uint8Array)) {
        return { status: 'timeout', bytes: [] };
    }
    const bytes = Array.from(reply);
    if (bytes[0] === 0x7F && bytes[1] === 0x31) {
        return { status: 'rejected', nrc: bytes[2], bytes };
    }
    if (bytes[0] === 0x71 && bytes[1] === 0x01 &&
        bytes[2] === ROUTINE_ID[0] && bytes[3] === ROUTINE_ID[1] &&
        bytes[4] === SELECTOR) {
        return { status: 'accepted', bytes };
    }
    return { status: 'unexpected', bytes };
}

function isEligibleIhka(profile) {
    if (!profile || !['identified', 'discovered'].includes(profile.status)) return false;
    return Array.isArray(profile.units) && profile.units.some((unit) =>
        Number(unit.address) === ECU_IHKA &&
        String(unit.sgbd || '').trim().toUpperCase() === 'IHKA_G05');
}

class IhkaActuator {
    constructor(signals, log, DiagClass) {
        if (typeof DiagClass !== 'function') throw new TypeError('Diag transport class required');
        this.diag = new DiagClass(signals, log);
        this.ready = false;
    }

    async init() {
        await this.diag.init();
        if (!this.diag.p) throw new Error(this.diag.error || 'TASU diagnostic transport unavailable');
        this.ready = true;
        return this;
    }

    async setPosition(profile, position) {
        if (!isEligibleIhka(profile)) {
            throw new Error('IHKA at 0x78 was not positively discovered; command blocked');
        }
        if (!this.ready) throw new Error('TASU diagnostic transport is not ready');
        if (!this.diag.available) throw new Error('TASU service is not available');
        const value = positionByte(position);
        const data = [0x01, ROUTINE_ID[0], ROUTINE_ID[1], SELECTOR, value];
        const reply = await this.diag.physical(
            ECU_IHKA, 0x31, data, 5000,
            (uds) => (uds[0] === 0x71 && uds[1] === 0x01 &&
                uds[2] === ROUTINE_ID[0] && uds[3] === ROUTINE_ID[1] &&
                uds[4] === SELECTOR) ||
                (uds[0] === 0x7F && uds[1] === 0x31),
            { maxRetries: 0, callTimeoutMs: 8000, hardTimeoutMs: 12000 }
        );
        return Object.assign({ target: ECU_IHKA, selector: SELECTOR, value }, parseRoutineReply(reply));
    }
}

module.exports = {
    ECU_IHKA, ROUTINE_ID, SELECTOR, POSITIONS,
    TEMP_MIN_C, TEMP_MAX_C, TEMP_STEP_C,
    temperatureToPositionPercent, temperatureToPosition,
    SYNC_REFERENCE_POSITIONS, isSyncReferencePosition,
    positionByte, buildRoutineData, parseRoutineReply, isEligibleIhka, IhkaActuator
};
