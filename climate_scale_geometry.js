'use strict';

// Geometry for the rear temperature strip. Each selectable temperature owns
// one mark. Interior marks are true 45-degree parallelograms; the two end
// marks keep their outward-facing edge vertical and bevel only inward.
function temperatureTickPolygons(options) {
    const o = options || {};
    const left = Number(o.left), right = Number(o.right), top = Number(o.top);
    const count = Number(o.count), gap = o.gap == null ? 1 : Number(o.gap);
    const height = o.height == null ? 3 : Number(o.height);
    const skew = o.skew == null ? height : Number(o.skew);
    if (![left, right, top, count, gap, height, skew].every(Number.isFinite) ||
        right <= left || count < 2 || Math.floor(count) !== count ||
        gap < 0 || height <= 0 || skew < 0) {
        throw new RangeError('Invalid temperature tick geometry');
    }

    const totalWidth = right - left;
    const markWidth = (totalWidth - gap * (count - 1)) / count;
    if (markWidth <= skew) throw new RangeError('Temperature tick width must exceed its bevel');

    return Array.from({ length: count }, (_, index) => {
        const x = left + index * (markWidth + gap);
        const x0 = index === 0 ? x : x + skew;
        const x1 = x + markWidth;
        const bottomX0 = index === 0 ? x : x;
        const bottomX1 = index === count - 1 ? x1 : x1 - skew;
        return [
            [x0, top],
            [x1, top],
            [bottomX1, top + height],
            [bottomX0, top + height]
        ];
    });
}

module.exports = { temperatureTickPolygons };
