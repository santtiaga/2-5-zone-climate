'use strict';

// Rear temperature ticks. All bevels are 45 degrees.
// End ticks keep their outer edge vertical. Interior ticks follow the
// bevel direction of the nearest end. The center is a trapezoid whose
// top edge is shorter than its bottom edge (acute upper corners).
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
            // Leftmost: vertical left edge; right edge moves right downward.
            tl = x;              tr = x + markWidth - skew;
            br = x + markWidth;  bl = x;
        } else if (last) {
            // Rightmost: vertical right edge; left edge moves left downward.
            tl = x + skew;       tr = x + markWidth;
            br = x + markWidth;  bl = x;
        } else if (center) {
            // Center: narrower top, wider bottom; both upper corners acute.
            tl = x + skew;       tr = x + markWidth - skew;
            br = x + markWidth;  bl = x;
        } else if (index < middle) {
            // Left half: both bevels parallel to the left end's sloping edge.
            tl = x;              tr = x + markWidth - skew;
            br = x + markWidth;  bl = x + skew;
        } else {
            // Right half: mirrored direction, parallel to the right end.
            tl = x + skew;       tr = x + markWidth;
            br = x + markWidth - skew; bl = x;
        }

        return [[tl, top], [tr, top], [br, top + height], [bl, top + height]];
    });
}

module.exports = { temperatureTickPolygons };
