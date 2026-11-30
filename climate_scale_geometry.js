'use strict';

// Rear temperature ticks. All bevels are 45 degrees.
// End ticks keep their outer edge vertical. Interior ticks are mirrored
// parallelograms. The center trapezoid is wider at the top than at the bottom.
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
    const markWidth = (totalWidth - (count - 1) * gap) / count;
    if (markWidth <= skew) {
        throw new RangeError('Temperature tick width must exceed its bevel');
    }
    const step = markWidth + gap;
    const middle = Math.floor(count / 2);

    return Array.from({ length: count }, (_, index) => {
        const x = left + index * step;
        const first = index === 0;
        const last = index === count - 1;
        const center = count % 2 === 1 && index === middle;
        let tl, tr, br, bl;

        if (first) {
            // Left end: vertical left side; right bevel reaches its point below.
            tl = x;              tr = x + markWidth - skew;
            br = x + markWidth;  bl = x;
        } else if (last) {
            // Right end: vertical right side; left bevel reaches its point below.
            tl = x + skew;       tr = x + markWidth;
            br = x + markWidth;  bl = x;
        } else if (center) {
            // Center: both bevels start at the top; top edge is wider.
            tl = x;              tr = x + markWidth;
            br = x + markWidth - skew; bl = x + skew;
        } else if (index < middle) {
            // Left interior: parallelogram bevels lean right toward the bottom.
            tl = x;              tr = x + markWidth - skew;
            br = x + markWidth;  bl = x + skew;
        } else {
            // Right interior: exact mirror of the left interior marks.
            tl = x + skew;       tr = x + markWidth;
            br = x + markWidth - skew; bl = x;
        }

        return [[tl, top], [tr, top], [br, top + height], [bl, top + height]];
    });
}

module.exports = { temperatureTickPolygons };
