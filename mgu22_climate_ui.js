'use strict';

let withAlpha = (colour, alpha) => {
    const hex = String(colour).replace('#', '');
    if (!/^[0-9a-f]{6}$/i.test(hex)) return colour;
    const r = parseInt(hex.slice(0, 2), 16);
    const g = parseInt(hex.slice(2, 4), 16);
    const b = parseInt(hex.slice(4, 6), 16);
    return 'rgba(' + r + ',' + g + ',' + b + ',' + alpha + ')';
};
try { withAlpha = require('./kit/canvas').withAlpha; } catch (_) { /* Host-side tests do not package the MGU kit. */ }

// Source-derived from the production id8_button_bar_slider mesh/shader.
// Five progress regions are separated by four gaps; Value=0 suppresses fill/glow.
const MENU_STEPS = Object.freeze([1, 2, 3, 4, 5]);
const MENU_VALUE_PROGRESS = Object.freeze([0, 0.19, 0.3915, 0.5955, 0.7958, 1]);
const MENU_SEGMENTS = Object.freeze([
    [0, 55], [61, 116], [122, 176], [182, 236], [243, 301]
]);
const MANUAL_BUTTONS = Object.freeze([
    { id: 'upper-left', label: 'Upper left', glyph: 'UL' },
    { id: 'upper-right', label: 'Upper right', glyph: 'UR' },
    { id: 'lower-left', label: 'Lower left', glyph: 'LL' },
    { id: 'lower-right', label: 'Lower right', glyph: 'LR' },
    { id: 'left-seat', label: 'Left seat', glyph: 'L' },
    { id: 'right-seat', label: 'Right seat', glyph: 'R' },
    { id: 'windscreen', label: 'Windscreen', glyph: 'WS' }
]);

function drawLabel(cv, x, y, value, colour, size) {
    cv.text(String(value), x, y, size || 13, colour, { font: 'bold', spacing: 0.8 });
}

function drawPanel(cv, t) {
    const x = 24, y = 44, w = 1552, h = 468;
    cv.gradientRect(x, y, w, h, [
        [0, withAlpha('#c8c8c8', 0.065)],
        [0.48, withAlpha('#777777', 0.025)],
        [1, withAlpha('#a0a0a0', 0.045)]
    ]);
    cv.fillRect(x, y, w, 1, withAlpha('#d0d0d0', 0.20));
    cv.fillRect(x, y + h - 1, w, 1, withAlpha('#d0d0d0', 0.12));
    cv.fillRect(x, y, 1, h, withAlpha('#d0d0d0', 0.12));
    cv.fillRect(x + w - 1, y, 1, h, withAlpha('#d0d0d0', 0.12));
    cv.quad([[x, y], [x + 176, y], [x + 166, y + 3], [x, y + 3]], t.accent);
    cv.quad([[x + w - 190, y + h], [x + w, y + h - 64], [x + w, y + h], [x + w - 136, y + h]], withAlpha('#b0b0b0', 0.035));
    cv.text('Climate', x + 20, y + 42, 26, t.text, { font: 'bold' });
}

function drawTab(cv, t, x, y, width, label, active) {
    cv.gradientRect(x, y, width, 34, active ? [
        [0, withAlpha(t.accent, 0.24)],
        [1, withAlpha(t.accent, 0.09)]
    ] : [
        [0, withAlpha('#ffffff', 0.055)],
        [1, withAlpha('#ffffff', 0.018)]
    ]);
    cv.fillRect(x, y, width, 1, active ? withAlpha(t.accent, 0.9) : withAlpha('#ffffff', 0.10));
    cv.fillRect(x, y + 33, width, 1, withAlpha('#ffffff', 0.09));
    if (active) cv.fillRect(x, y + 3, 2, 28, t.accent);
    cv.text(label, x + 17, y + 22, 15, active ? t.text : t.dim, { font: 'bold' });
}

function drawSeat(cv, x, y, w, h, active, heat) {
    const body = active ? '#34383c' : '#25292c';
    const edge = active ? withAlpha('#d8e0e5', 0.58) : withAlpha('#aeb7bd', 0.30);
    cv.roundRect(x, y, w, h, 13, body);
    cv.fillRect(x + 3, y + 3, w - 6, 1, edge);
    cv.roundRect(x + 8, y + 7, w - 16, h * 0.42, 8, active ? '#454b50' : '#303539');
    cv.roundRect(x + 8, y + h * 0.52, w - 16, h * 0.37, 7, '#1b1f22');
    cv.fillRect(x + 13, y + h * 0.49, w - 26, 1, withAlpha('#ffffff', 0.14));
    cv.fillRect(x + w * 0.5 - 1, y + h * 0.60, 2, h * 0.17, withAlpha('#ffffff', 0.12));
    if (heat) {
        cv.fillRect(x + 13, y + h - 8, w - 26, 2, tHot());
    }
    function tHot() { return '#e45a61'; }
}

function drawAirStream(cv, x, y, width, height, colour, intensity) {
    const alpha = 0.10 + Math.max(0, Math.min(1, intensity)) * 0.20;
    for (let i = 0; i < 3; i++) {
        const yy = y + i * (height / 3);
        const inset = i * 5;
        cv.quad([
            [x + inset, yy],
            [x + width - inset, yy + 2],
            [x + width - inset - 7, yy + 5],
            [x + inset + 7, yy + 3]
        ], withAlpha(colour, alpha));
    }
}

function drawCabin(cv, t) {
    // Abstract cabin/seat composition follows the recovered Seats/Grid/Airstreams scene groups.
    cv.roundRect(72, 154, 872, 224, 18, withAlpha('#050607', 0.30));
    cv.fillRect(92, 155, 832, 1, withAlpha('#ffffff', 0.12));
    cv.fillRect(92, 377, 832, 1, withAlpha('#ffffff', 0.08));

    drawLabel(cv, 112, 184, 'DRIVER', t.dim, 12);
    drawLabel(cv, 770, 184, 'PASSENGER', t.dim, 12);
    cv.text('21.0°', 112, 225, 33, t.text);
    cv.text('21.0°', 770, 225, 33, t.text);
    cv.text('DEMO', 112, 245, 10, t.accent, { font: 'bold', spacing: 1.1 });
    cv.text('DEMO', 770, 245, 10, t.accent, { font: 'bold', spacing: 1.1 });

    // Airflow ribbons are intentionally restrained; actual intensity remains a future live binding.
    drawAirStream(cv, 260, 183, 118, 46, t.cold, 0.72);
    drawAirStream(cv, 642, 183, 118, 46, t.cold, 0.72);
    drawAirStream(cv, 410, 192, 188, 34, t.cold, 0.48);
    drawAirStream(cv, 330, 308, 110, 30, t.cold, 0.36);
    drawAirStream(cv, 578, 308, 110, 30, t.cold, 0.36);

    drawSeat(cv, 354, 224, 102, 132, true, false);
    drawSeat(cv, 564, 224, 102, 132, false, false);
    cv.roundRect(470, 240, 80, 98, 10, '#202528');
    cv.fillRect(479, 249, 62, 1, withAlpha('#ffffff', 0.13));
    cv.text('AIR', 491, 293, 13, t.dim, { font: 'bold', spacing: 1.0 });

    // Fine airflow direction marks, kept separate from seat-heating semantics.
    for (let i = 0; i < 4; i++) {
        const yy = 266 + i * 13;
        cv.quad([[300, yy], [326, yy - 3], [326, yy], [300, yy + 3]], withAlpha(t.cold, 0.50));
        cv.quad([[694, yy], [720, yy + 3], [720, yy + 6], [694, yy + 2]], withAlpha(t.cold, 0.50));
    }
    cv.fillRect(500, 356, 20, 2, withAlpha('#dce4e8', 0.28));
}

function drawMenuSlider(cv, t, x, y, width, label, value) {
    cv.gradientRect(x, y, width, 76, [
        [0, withAlpha('#ffffff', 0.055)],
        [1, withAlpha('#ffffff', 0.018)]
    ]);
    cv.fillRect(x, y, width, 1, withAlpha('#ffffff', 0.11));
    cv.fillRect(x, y + 75, width, 1, withAlpha('#ffffff', 0.08));
    drawLabel(cv, x + 13, y + 21, label, t.dim, 11);

    // The production widget is a five-segment progress bar, not five tick marks.
    // These segment/gap proportions come from the OEM 88-vertex glow mesh.
    const normalizedValue = Math.max(0, Math.min(5, Math.round(Number(value) || 0)));
    const progress = MENU_VALUE_PROGRESS[normalizedValue];
    const trackX = x + 14;
    const trackY = y + 43;
    const trackWidth = width - 28;
    const scale = trackWidth / 301;
    const fillWidth = progress * trackWidth;
    MENU_SEGMENTS.forEach(([from, to]) => {
        const sx = trackX + from * scale;
        const sw = (to - from) * scale;
        cv.fillRect(sx, trackY, sw, 8, withAlpha('#c5ccd0', 0.25));
        const activeWidth = Math.max(0, Math.min(sw, fillWidth - from * scale));
        if (activeWidth > 0) {
            cv.fillRect(sx, trackY, activeWidth, 8, withAlpha('#e1e6e9', 0.88));
        }
    });
}
function drawStroke(cv, x1, y1, x2, y2, thickness, colour) {
    const dx = x2 - x1, dy = y2 - y1;
    const length = Math.sqrt(dx * dx + dy * dy) || 1;
    const nx = -dy / length * thickness / 2;
    const ny = dx / length * thickness / 2;
    cv.quad([
        [x1 + nx, y1 + ny], [x2 + nx, y2 + ny],
        [x2 - nx, y2 - ny], [x1 - nx, y1 - ny]
    ], colour);
}

function drawManualGlyph(cv, cx, top, id, colour) {
    const line = (x1, y1, x2, y2, w) => drawStroke(cv, cx + x1, top + y1, cx + x2, top + y2, w || 1.5, colour);
    if (id === 'upper-left' || id === 'upper-right' || id === 'lower-left' || id === 'lower-right') {
        const direction = id.indexOf('upper') === 0 ? -1 : 1;
        const mirror = id.indexOf('right') >= 0 ? -1 : 1;
        for (let i = 0; i < 3; i++) {
            const yy = 5 + i * 4;
            line(-7 * mirror, yy, 7 * mirror, yy + direction * 2, 1.4);
        }
        line(5 * mirror, 3 + direction * 2, 8 * mirror, 5 + direction * 2, 1.4);
    } else if (id === 'left-seat' || id === 'right-seat') {
        line(-5, 1, -5, 9, 1.7);
        line(-5, 9, 6, 9, 1.7);
        line(-5, 5, 4, 5, 1.7);
        line(4, 5, 6, 9, 1.7);
        line(8, 2, 10, 4, 1.1);
        line(10, 4, 8, 6, 1.1);
    } else {
        line(-9, 8, -6, 1, 1.5);
        line(-6, 1, 6, 1, 1.5);
        line(6, 1, 9, 8, 1.5);
        line(-6, 8, 6, 8, 1.5);
        line(-3, 5, 0, 3, 1.2);
        line(1, 5, 4, 3, 1.2);
    }
}

function drawManualButton(cv, t, x, y, width, button, active) {
    cv.gradientRect(x, y, width, 46, active ? [
        [0, withAlpha(t.accent, 0.18)],
        [1, withAlpha(t.accent, 0.055)]
    ] : [
        [0, withAlpha('#ffffff', 0.055)],
        [1, withAlpha('#ffffff', 0.015)]
    ]);
    cv.fillRect(x, y, width, 1, active ? withAlpha(t.accent, 0.72) : withAlpha('#ffffff', 0.10));
    cv.fillRect(x, y + 45, width, 1, withAlpha('#ffffff', 0.08));
    if (active) cv.fillRect(x, y + 3, 2, 40, t.accent);
    drawManualGlyph(cv, x + width / 2, y + 8, button.id, active ? t.accent2 : '#b4bdc2');
    cv.text(button.label, x + 6, y + 36, 10, active ? t.text : t.dim);
}

function drawClimateHome(cv, t, options) {
    const opts = options || {};
    drawPanel(cv, t);

    drawLabel(cv, 66, 116, 'CLIMATE MODE', t.dim, 11);
    drawTab(cv, t, 190, 94, 112, 'Automatic', true);
    drawTab(cv, t, 308, 94, 112, 'Manual', false);

    const provider = opts.providerStatus || 'waiting';
    const providerColour = provider === 'live' ? t.ok : provider === 'error' ? t.crit : t.dim;
    cv.roundRect(1290, 91, 254, 28, 4, withAlpha(providerColour, 0.10));
    cv.fillRect(1290, 91, 2, 28, providerColour);
    cv.text(provider === 'live' ? 'CLIMATE DATA · LIVE' :
        provider === 'error' ? 'CLIMATE DATA · ERROR' : 'CLIMATE DATA · WAITING',
        1301, 109, 11, providerColour, { font: 'bold', spacing: 0.5 });

    drawCabin(cv, t);

    drawLabel(cv, 1000, 143, 'CLIMATE MENU', t.dim, 12);
    drawMenuSlider(cv, t, 1000, 154, 250, 'LEFT MENU', 0);
    drawMenuSlider(cv, t, 1270, 154, 250, 'RIGHT MENU', 0);
    drawMenuSlider(cv, t, 1000, 240, 520, 'CENTER TOUCH MENU', 0);

    drawLabel(cv, 66, 401, 'MANUAL FUNCTIONS', t.dim, 11);
    const startX = 64, gap = 8, buttonW = 202;
    MANUAL_BUTTONS.forEach((button, index) => {
        drawManualButton(cv, t, startX + index * (buttonW + gap), 410, buttonW, button, false);
    });

    drawLabel(cv, 1000, 326, 'MANUAL LEVELS', t.dim, 11);
    const levels = [
        { label: 'LEFT', value: '0 / 5' },
        { label: 'CENTER', value: '0 / 5' },
        { label: 'RIGHT', value: '0 / 5' }
    ];
    levels.forEach((item, index) => {
        const x = 1000 + index * 176;
        cv.text(item.label, x, 350, 10, t.dim, { font: 'bold', spacing: 0.7 });
        cv.text(item.value, x, 378, 20, t.text);
        const trackX = x, trackY = 390, trackW = 126;
        cv.fillRect(trackX, trackY, trackW, 2, withAlpha('#c7cdd1', 0.22));
        for (let tick = 0; tick <= 5; tick++) {
            const px = trackX + trackW * tick / 5;
            cv.fillRect(px - 1, trackY - 4, 2, 10, tick === 0 ? t.accent : '#737b80');
        }
    });

    cv.fillRect(64, 472, 1472, 1, withAlpha('#ffffff', 0.10));
    cv.text('VISUAL SHELL · DEMO VALUES · VEHICLE COMMANDS NOT CONNECTED',
        66, 493, 11, t.warn, { font: 'bold', spacing: 0.55 });
    cv.text('MGU22 / ID8', 1404, 493, 11, t.dim, { font: 'bold', spacing: 0.8 });
}

module.exports = {
    MENU_STEPS,
    MENU_VALUE_PROGRESS,
    MENU_SEGMENTS,
    MANUAL_BUTTONS,
    drawClimateHome
};
