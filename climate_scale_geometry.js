'use strict';

// Rear temperature ticks. All bevels are 45 degrees. The end ticks have
// one vertical outer edge and one bevel with its sharp corner at the bottom.
// Interior ticks are mirrored parallelograms; the center has two top corners
// that are acute (its lower edge is shorter than its upper edge).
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
            // Leftmost: left edge vertical; right edge slopes outward down.
            tl = x;              tr = x + markWidth - skew;
            br = x + markWidth;  bl = x;
        } else if (last) {
            // Rightmost: right edge vertical; left edge slopes outward down.
            tl = x + skew;       tr = x + markWidth;
            br = x + markWidth;  bl = x;
        } else if (center) {
            // Center: top is wider; both upper corners are acute.
            tl = x;              tr = x + markWidth;
            br = x + markWidth - skew; bl = x + skew;
        } else if (index < middle) {
            // Left-side parallelograms: same bevel direction as left end.
            tl = x + skew;       tr = x + markWidth;
            br = x + markWidth - skew; bl = x;
        } else {
            // Right-side parallelograms: exact mirror of the left side.
            tl = x;              tr = x + markWidth - skew;
            br = x + markWidth;  bl = x + skew;
        }

        return [[tl, top], [tr, top], [br, top + height], [bl, top + height]];
    });
}

module.exports = { temperatureTickPolygons };
