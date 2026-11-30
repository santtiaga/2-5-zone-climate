'use strict';

// Climate page OEM-style segmented temperature scale.
// The left and right halves mirror each other: the outer end keeps a straight
// outside edge, intermediate marks are parallel-sided parallelograms, and
// the centre mark is a top-wide trapezoid with two upper acute corners.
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
    const markWidth = (totalWidth - (count - 1) * (gap - skew)) / count;
    const step = markWidth + gap - skew;
    if (markWidth <= skew || step <= 0) {
        throw new RangeError('Temperature tick width must exceed its bevel');
    }

    const centre = Math.floor(count / 2);
    return Array.from({ length: count }, (_, index) => {
        const x = left + index * step;
        const first = index === 0;
        const last = index === count - 1;
        const middle = index === centre;

        if (first) {
            // Left edge vertical; right edge slopes inward to a sharp lower corner.
            return [[x, top], [x + markWidth, top],
                [x + markWidth - skew, top + height], [x, top + height]];
        }
        if (last) {
            // Mirror of the first mark: right edge vertical, left edge bevelled.
            return [[x + skew, top], [x + markWidth, top],
                [x + markWidth, top + height], [x, top + height]];
        }
        if (middle) {
            // Both upper corners are acute; the top edge is wider than the bottom.
            return [[x, top], [x + markWidth, top],
                [x + markWidth - skew, top + height], [x + skew, top + height]];
        }
        if (index < centre) {
            // Left half: both bevels are parallel to the left outer mark's bevel.
            return [[x + skew, top], [x + markWidth, top],
                [x + markWidth - skew, top + height], [x, top + height]];
        }
        // Same bevel direction across both halves: every intermediate tick
        // stays parallel to the bevels on both outer end ticks.
        return [[x + skew, top], [x + markWidth, top],
            [x + markWidth - skew, top + height], [x, top + height]];
    });
}

module.exports = { temperatureTickPolygons };
