'use strict';

// Geometry for the rear temperature strip. End ticks have one vertical
// outside edge; the interior ticks mirror toward the center. The center tick
// has two bevels at the top.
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

    // Adjacent boxes overlap by skew-gap so the visible polygon gap remains exact.
    const totalWidth = right - left;
    const markWidth = (totalWidth - (count - 1) * (gap - skew)) / count;
    const step = markWidth + gap - skew;
    if (markWidth <= skew || step <= 0) {
        throw new RangeError('Temperature tick width must exceed its bevel');
    }

    const middle = Math.floor(count / 2);
    return Array.from({ length: count }, (_, index) => {
        const x = left + index * step;
        const first = index === 0;
        const last = index === count - 1;
        const center = count % 2 === 1 && index === middle;
        let topLeft, topRight, bottomRight, bottomLeft;

        if (first) {
            // Left end: vertical outside edge, bevel at lower-right.
            topLeft = x;
            topRight = x + markWidth;
            bottomRight = x + markWidth - skew;
            bottomLeft = x;
        } else if (last) {
            // Right end: bevel at upper-left, vertical outside edge.
            topLeft = x + skew;
            topRight = x + markWidth;
            bottomRight = x + markWidth;
            bottomLeft = x;
        } else if (center) {
            // Center: both bevels meet the top edge; both sharp corners are above.
            topLeft = x + skew;
            topRight = x + markWidth - skew;
            bottomRight = x + markWidth;
            bottomLeft = x;
        } else if (index < middle) {
            // Left half: parallelograms share the left-end bevel orientation.
            topLeft = x + skew;
            topRight = x + markWidth;
            bottomRight = x + markWidth - skew;
            bottomLeft = x;
        } else {
            // Right half: mirrored parallelograms.
            topLeft = x;
            topRight = x + markWidth - skew;
            bottomRight = x + markWidth;
            bottomLeft = x + skew;
        }

        return [
            [topLeft, top],
            [topRight, top],
            [bottomRight, top + height],
            [bottomLeft, top + height]
        ];
    });
}

module.exports = { temperatureTickPolygons };
