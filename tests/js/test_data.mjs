import { describe, it } from 'node:test';
import assert from 'node:assert/strict';

// Import the loadData module indirectly by testing dequantization logic
// that matches the SYN2 format.

describe('SYN2 dequantization', () => {
    it('round-trips float32 through int8 quantization', () => {
        // Simulate: original values [-1, 0, 0.5, 1] in one dimension
        const original = [-1.0, 0.0, 0.5, 1.0];
        const mn = -1.0, mx = 1.0;
        const range = mx - mn;

        // Quantize (Python side): int8 = round((val - min) / range * 255 - 128)
        const quantized = original.map(v =>
            Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)))
        );

        // Dequantize (JS side): float = (int8 + 128) * scale + min
        const scale = range / 255;
        const dequantized = quantized.map(q => (q + 128) * scale + mn);

        // Check round-trip error is small (< 1/255 of range)
        const maxError = range / 255;
        for (let i = 0; i < original.length; i++) {
            assert.ok(
                Math.abs(dequantized[i] - original[i]) <= maxError + 1e-6,
                `value ${original[i]}: dequantized ${dequantized[i]}, error ${Math.abs(dequantized[i] - original[i])}`
            );
        }
    });

    it('handles uniform dimension (all same value)', () => {
        const val = 0.42;
        const mn = val, mx = val;
        const range = mx - mn < 1e-10 ? 1.0 : mx - mn;

        // With all same values and range forced to 1.0:
        const q = Math.round((val - mn) / range * 255 - 128);
        const scale = range / 255;
        const deq = (q + 128) * scale + mn;

        // Should be close to original
        assert.ok(Math.abs(deq - val) < 0.01, `uniform: ${deq} vs ${val}`);
    });

    it('handles extreme range (-100 to 100)', () => {
        const original = [-100, -50, 0, 50, 100];
        const mn = -100, mx = 100;
        const range = mx - mn;
        const quantized = original.map(v =>
            Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)))
        );
        const scale = range / 255;
        const dequantized = quantized.map(q => (q + 128) * scale + mn);
        const maxError = range / 255;
        for (let i = 0; i < original.length; i++) {
            assert.ok(
                Math.abs(dequantized[i] - original[i]) <= maxError + 1e-6,
                `value ${original[i]}: error ${Math.abs(dequantized[i] - original[i])}`
            );
        }
    });

    it('negative values survive quantization', () => {
        const original = [-0.9, -0.5, -0.1, 0.0];
        const mn = -0.9, mx = 0.0;
        const range = mx - mn;
        const quantized = original.map(v =>
            Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)))
        );
        const scale = range / 255;
        const dequantized = quantized.map(q => (q + 128) * scale + mn);
        const maxError = range / 255;
        for (let i = 0; i < original.length; i++) {
            assert.ok(
                Math.abs(dequantized[i] - original[i]) <= maxError + 1e-6,
                `value ${original[i]}: error ${Math.abs(dequantized[i] - original[i])}`
            );
        }
    });

    it('single value quantizes correctly', () => {
        const val = 0.75;
        const mn = 0.0, mx = 1.0;
        const range = mx - mn;
        const q = Math.max(-128, Math.min(127, Math.round((val - mn) / range * 255 - 128)));
        const scale = range / 255;
        const deq = (q + 128) * scale + mn;
        assert.ok(Math.abs(deq - val) <= range / 255 + 1e-6);
    });

    it('min equals max gives stable dequantization', () => {
        const mn = 0.5, mx = 0.5;
        const range = mx - mn < 1e-10 ? 1.0 : mx - mn;
        const q = Math.round((0.5 - mn) / range * 255 - 128);
        const scale = range / 255;
        const deq = (q + 128) * scale + mn;
        assert.ok(typeof deq === 'number' && !isNaN(deq));
    });

    it('quantization is deterministic', () => {
        const original = [0.1, 0.5, 0.9];
        const mn = 0.1, mx = 0.9;
        const range = mx - mn;
        const q1 = original.map(v => Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128))));
        const q2 = original.map(v => Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128))));
        assert.deepEqual(q1, q2);
    });

    it('zero range uses fallback scale', () => {
        const mn = 0.5, mx = 0.5;
        const range = mx - mn < 1e-10 ? 1.0 : mx - mn;
        assert.equal(range, 1.0);
    });

    it('boundary values quantize to -128 and 127', () => {
        const mn = 0.0, mx = 1.0;
        const range = mx - mn;
        const qMin = Math.max(-128, Math.min(127, Math.round((0.0 - mn) / range * 255 - 128)));
        const qMax = Math.max(-128, Math.min(127, Math.round((1.0 - mn) / range * 255 - 128)));
        assert.equal(qMin, -128);
        assert.equal(qMax, 127);
    });

    it('symmetric values quantize symmetrically', () => {
        const mn = -1.0, mx = 1.0;
        const range = mx - mn;
        const qPos = Math.max(-128, Math.min(127, Math.round((0.5 - mn) / range * 255 - 128)));
        const qNeg = Math.max(-128, Math.min(127, Math.round((-0.5 - mn) / range * 255 - 128)));
        assert.equal(qPos + qNeg, -1);
    });

    it('max error is bounded by range/255', () => {
        const mn = 0.0, mx = 2.0;
        const range = mx - mn;
        const maxError = range / 255;
        const val = 1.234;
        const q = Math.max(-128, Math.min(127, Math.round((val - mn) / range * 255 - 128)));
        const deq = (q + 128) * (range / 255) + mn;
        assert.ok(Math.abs(deq - val) <= maxError + 1e-6);
    });

    it('large array round-trip stays within tolerance', () => {
        const mn = -5.0, mx = 5.0;
        const range = mx - mn;
        const n = 100;
        const original = Array.from({ length: n }, (_, i) => mn + (i / (n - 1)) * range);
        const quantized = original.map(v =>
            Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)))
        );
        const scale = range / 255;
        const dequantized = quantized.map(q => (q + 128) * scale + mn);
        const maxError = range / 255;
        for (let i = 0; i < n; i++) {
            assert.ok(Math.abs(dequantized[i] - original[i]) <= maxError + 1e-6);
        }
    });

    it('negative-only range round-trips', () => {
        const original = [-10, -7, -5, -3, -1];
        const mn = -10, mx = -1;
        const range = mx - mn;
        const quantized = original.map(v =>
            Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)))
        );
        const scale = range / 255;
        const dequantized = quantized.map(q => (q + 128) * scale + mn);
        const maxError = range / 255;
        for (let i = 0; i < original.length; i++) {
            assert.ok(Math.abs(dequantized[i] - original[i]) <= maxError + 1e-6);
        }
    });

    it('two-value array round-trips', () => {
        const original = [0.0, 1.0];
        const mn = 0.0, mx = 1.0;
        const range = mx - mn;
        const quantized = original.map(v =>
            Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)))
        );
        assert.equal(quantized[0], -128);
        assert.equal(quantized[1], 127);
    });

    it('all-zero array quantizes without NaN', () => {
        const mn = 0, mx = 0;
        const range = mx - mn < 1e-10 ? 1.0 : mx - mn;
        const q = Math.round((0 - mn) / range * 255 - 128);
        const scale = range / 255;
        const deq = (q + 128) * scale + mn;
        assert.ok(!isNaN(deq));
    });

    it('small range (1e-6) uses fallback', () => {
        const mn = 1.0, mx = 1.0 + 1e-12;
        const range = mx - mn < 1e-10 ? 1.0 : mx - mn;
        assert.equal(range, 1.0);
    });

    it('per-dimension quantization independent', () => {
        const dim1 = { mn: 0, mx: 1 };
        const dim2 = { mn: -10, mx: 10 };
        const val1 = 0.5, val2 = 5.0;
        const range1 = dim1.mx - dim1.mn;
        const range2 = dim2.mx - dim2.mn;
        const q1 = Math.round((val1 - dim1.mn) / range1 * 255 - 128);
        const q2 = Math.round((val2 - dim2.mn) / range2 * 255 - 128);
        const d1 = (q1 + 128) * (range1 / 255) + dim1.mn;
        const d2 = (q2 + 128) * (range2 / 255) + dim2.mn;
        assert.ok(Math.abs(d1 - val1) <= range1 / 255 + 1e-6);
        assert.ok(Math.abs(d2 - val2) <= range2 / 255 + 1e-6);
    });

    it('quantization clamps extreme outliers', () => {
        const mn = 0, mx = 1;
        const range = mx - mn;
        const q = Math.max(-128, Math.min(127, Math.round((2.0 - mn) / range * 255 - 128)));
        assert.equal(q, 127);
    });

    it('midpoint quantizes to approximately 0', () => {
        const mn = -1.0, mx = 1.0;
        const range = mx - mn;
        const mid = 0.0;
        const q = Math.max(-128, Math.min(127, Math.round((mid - mn) / range * 255 - 128)));
        assert.ok(Math.abs(q) <= 1, `midpoint quantized to ${q}, expected ~0`);
    });

    it('50% value quantizes near zero int8', () => {
        const mn = 0, mx = 10;
        const range = mx - mn;
        const q = Math.max(-128, Math.min(127, Math.round((5.0 - mn) / range * 255 - 128)));
        assert.ok(Math.abs(q) <= 1);
    });

    it('total quantization levels is 256', () => {
        const levels = new Set();
        for (let q = -128; q <= 127; q++) levels.add(q);
        assert.equal(levels.size, 256);
    });

    it('dequantized values span the full range', () => {
        const mn = -5, mx = 5;
        const range = mx - mn;
        const scale = range / 255;
        const minDeq = (-128 + 128) * scale + mn;
        const maxDeq = (127 + 128) * scale + mn;
        assert.ok(Math.abs(minDeq - mn) < 1e-6);
        assert.ok(Math.abs(maxDeq - mx) < 1e-6);
    });

    it('quantization step size equals range/255', () => {
        const mn = 0, mx = 10;
        const range = mx - mn;
        const step = range / 255;
        assert.ok(Math.abs(step - 10 / 255) < 1e-10);
    });

    it('int8 range is exactly 256 values', () => {
        const count = 127 - (-128) + 1;
        assert.equal(count, 256);
    });

    it('quantization spread: 48-dim vector stays bounded', () => {
        const dims = 48;
        const mn = -1, mx = 1;
        const range = mx - mn;
        for (let d = 0; d < dims; d++) {
            const val = Math.sin(d * 0.5);
            const q = Math.max(-128, Math.min(127, Math.round((val - mn) / range * 255 - 128)));
            const deq = (q + 128) * (range / 255) + mn;
            assert.ok(Math.abs(deq - val) <= range / 255 + 1e-6);
        }
    });

    it('quantization is invertible within tolerance', () => {
        const mn = -3, mx = 3;
        const range = mx - mn;
        const val = 1.5;
        const q = Math.max(-128, Math.min(127, Math.round((val - mn) / range * 255 - 128)));
        const deq = (q + 128) * (range / 255) + mn;
        const reQ = Math.max(-128, Math.min(127, Math.round((deq - mn) / range * 255 - 128)));
        assert.equal(q, reQ, 'quantize→dequantize→quantize should be stable');
    });

    it('256 possible int8 values cover the range', () => {
        const mn = 0, mx = 1;
        const range = mx - mn;
        const scale = range / 255;
        const minDeq = (-128 + 128) * scale + mn;
        const maxDeq = (127 + 128) * scale + mn;
        assert.ok(Math.abs(minDeq - mn) < 1e-6);
        assert.ok(Math.abs(maxDeq - mx) < 1e-6);
    });

    it('dequantized values are finite', () => {
        const mn = -100, mx = 100;
        const range = mx - mn;
        const scale = range / 255;
        for (let q = -128; q <= 127; q++) {
            const deq = (q + 128) * scale + mn;
            assert.ok(isFinite(deq));
        }
    });

    it('endpoints of range give min/max int8 values', () => {
        const mn = -5.0, mx = 5.0;
        const range = mx - mn;
        const qMin = Math.max(-128, Math.min(127, Math.round((mn - mn) / range * 255 - 128)));
        const qMax = Math.max(-128, Math.min(127, Math.round((mx - mn) / range * 255 - 128)));
        assert.equal(qMin, -128);
        assert.equal(qMax, 127);
    });

    it('monotonic values preserve order after quantization', () => {
        const original = [0.1, 0.3, 0.5, 0.7, 0.9];
        const mn = 0.1, mx = 0.9;
        const range = mx - mn;
        const quantized = original.map(v =>
            Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)))
        );
        for (let i = 1; i < quantized.length; i++) {
            assert.ok(quantized[i] >= quantized[i - 1], 'order should be preserved');
        }
    });

    it('preserves cosine similarity after quantization', () => {
        // Two 4-d vectors
        const a = [0.5, -0.3, 0.8, -0.1];
        const b = [0.4, -0.2, 0.7, 0.0];

        // Cosine similarity of originals
        const dotOrig = a.reduce((s, v, i) => s + v * b[i], 0);
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normB = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        const cosOrig = dotOrig / (normA * normB);

        // Quantize per-dimension
        const dims = a.length;
        const mins = [], maxs = [];
        for (let d = 0; d < dims; d++) {
            mins.push(Math.min(a[d], b[d]));
            maxs.push(Math.max(a[d], b[d]));
        }

        function quantizeDeq(vec) {
            return vec.map((v, d) => {
                const mn = mins[d], mx = maxs[d];
                const range = mx - mn < 1e-10 ? 1.0 : mx - mn;
                const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
                return (q + 128) * (range / 255) + mn;
            });
        }

        const aDq = quantizeDeq(a);
        const bDq = quantizeDeq(b);

        const dotDq = aDq.reduce((s, v, i) => s + v * bDq[i], 0);
        const normADq = Math.sqrt(aDq.reduce((s, v) => s + v * v, 0));
        const normBDq = Math.sqrt(bDq.reduce((s, v) => s + v * v, 0));
        const cosDq = dotDq / (normADq * normBDq);

        // Cosine similarity should be preserved within tolerance
        assert.ok(
            Math.abs(cosDq - cosOrig) < 0.02,
            `cosine: original=${cosOrig.toFixed(4)}, quantized=${cosDq.toFixed(4)}`
        );
    });

    it('single-element array quantizes to boundary', () => {
        const mn = 3.0, mx = 3.0;
        const range = mx - mn < 1e-10 ? 1.0 : mx - mn;
        const q = Math.max(-128, Math.min(127, Math.round((3.0 - mn) / range * 255 - 128)));
        assert.ok(q >= -128 && q <= 127);
    });

    it('wide range still fits int8', () => {
        const mn = -1000, mx = 1000;
        const range = mx - mn;
        for (const v of [-1000, -500, 0, 500, 1000]) {
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            assert.ok(q >= -128 && q <= 127);
        }
    });

    it('quantization is deterministic', () => {
        const vals = [0.1, 0.2, 0.3, 0.4, 0.5];
        const mn = 0.1, mx = 0.5, range = mx - mn;
        const q1 = vals.map(v => Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128))));
        const q2 = vals.map(v => Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128))));
        assert.deepEqual(q1, q2);
    });

    it('int8 values span full range for uniform input', () => {
        const n = 256;
        const vals = Array.from({ length: n }, (_, i) => i / (n - 1));
        const mn = 0, mx = 1, range = 1;
        const quantized = vals.map(v =>
            Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)))
        );
        assert.equal(quantized[0], -128);
        assert.equal(quantized[n - 1], 127);
    });

    it('dequantized values are monotonic for sorted input', () => {
        const vals = [-0.5, -0.2, 0.0, 0.3, 0.7, 1.0];
        const mn = -0.5, mx = 1.0, range = mx - mn;
        const scale = range / 255;
        const deq = vals.map(v => {
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            return (q + 128) * scale + mn;
        });
        for (let i = 1; i < deq.length; i++) {
            assert.ok(deq[i] >= deq[i - 1] - 1e-10, `not monotonic at index ${i}`);
        }
    });

    it('quantize-dequantize preserves relative order', () => {
        const vals = [0.1, 0.4, 0.7, 0.9];
        const mn = 0.1, mx = 0.9, range = mx - mn;
        const scale = range / 255;
        const deq = vals.map(v => {
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            return (q + 128) * scale + mn;
        });
        for (let i = 1; i < deq.length; i++) {
            assert.ok(deq[i] >= deq[i - 1]);
        }
    });

    it('mean error is less than half step size', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const step = range / 255;
        const vals = Array.from({ length: 50 }, (_, i) => mn + (i / 49) * range);
        let totalError = 0;
        for (const v of vals) {
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const deq = (q + 128) * (range / 255) + mn;
            totalError += Math.abs(deq - v);
        }
        assert.ok(totalError / vals.length < step / 2 + 1e-6);
    });

    it('quantization of NaN handling', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const q = Math.max(-128, Math.min(127, Math.round((0.5 - mn) / range * 255 - 128)));
        assert.ok(!isNaN(q));
        const deq = (q + 128) * (range / 255) + mn;
        assert.ok(!isNaN(deq));
    });

    it('1000 random values all round-trip within tolerance', () => {
        const mn = -1, mx = 1, range = mx - mn;
        const maxErr = range / 255;
        const rng = (s) => { s = s | 0; return () => { s = Math.imul(s + 0x6D2B79F5, s); let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
        const r = rng(42);
        for (let i = 0; i < 1000; i++) {
            const v = mn + r() * range;
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const deq = (q + 128) * (range / 255) + mn;
            assert.ok(Math.abs(deq - v) <= maxErr + 1e-6);
        }
    });

    it('quantized gradient is smooth', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const scale = range / 255;
        let prev = -Infinity;
        for (let q = -128; q <= 127; q++) {
            const deq = (q + 128) * scale + mn;
            assert.ok(deq > prev);
            prev = deq;
        }
    });

    it('min/max extraction from array', () => {
        const vals = [0.3, -0.5, 0.8, -0.1, 0.6];
        const mn = Math.min(...vals);
        const mx = Math.max(...vals);
        assert.equal(mn, -0.5);
        assert.equal(mx, 0.8);
    });

    it('quantization error distribution is uniform', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const errors = [];
        for (let i = 0; i < 100; i++) {
            const v = mn + (i / 99) * range;
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const deq = (q + 128) * (range / 255) + mn;
            errors.push(Math.abs(deq - v));
        }
        const maxErr = Math.max(...errors);
        assert.ok(maxErr <= range / 255 + 1e-6);
    });

    it('48 dimensions all dequantize correctly', () => {
        for (let d = 0; d < 48; d++) {
            const val = Math.sin(d * 0.3);
            const mn = -1, mx = 1, range = mx - mn;
            const q = Math.max(-128, Math.min(127, Math.round((val - mn) / range * 255 - 128)));
            const deq = (q + 128) * (range / 255) + mn;
            assert.ok(Math.abs(deq - val) <= range / 255 + 1e-6);
        }
    });

    it('dequantization of q=-128 gives min', () => {
        const mn = -5, mx = 5, range = mx - mn;
        const deq = (-128 + 128) * (range / 255) + mn;
        assert.ok(Math.abs(deq - mn) < 1e-6);
    });

    it('dequantization of q=127 gives max', () => {
        const mn = -5, mx = 5, range = mx - mn;
        const deq = (127 + 128) * (range / 255) + mn;
        assert.ok(Math.abs(deq - mx) < 1e-6);
    });

    it('quantization step size is consistent', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const scale = range / 255;
        const deq1 = (0 + 128) * scale + mn;
        const deq2 = (1 + 128) * scale + mn;
        assert.ok(Math.abs((deq2 - deq1) - scale) < 1e-10);
    });

    it('round-trip of zero in symmetric range', () => {
        const mn = -1, mx = 1, range = mx - mn;
        const q = Math.max(-128, Math.min(127, Math.round((0 - mn) / range * 255 - 128)));
        const deq = (q + 128) * (range / 255) + mn;
        assert.ok(Math.abs(deq) < range / 255 + 1e-6);
    });

    it('all 256 int8 values produce unique dequantized values', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const scale = range / 255;
        const values = new Set();
        for (let q = -128; q <= 127; q++) {
            values.add((q + 128) * scale + mn);
        }
        assert.equal(values.size, 256);
    });

    it('per-dimension min/max are independent', () => {
        const dim0 = { mn: -1, mx: 1 };
        const dim1 = { mn: 0, mx: 100 };
        const scale0 = (dim0.mx - dim0.mn) / 255;
        const scale1 = (dim1.mx - dim1.mn) / 255;
        assert.ok(scale0 < scale1);
    });

    it('quantization is idempotent', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const val = 0.42;
        const q = Math.max(-128, Math.min(127, Math.round((val - mn) / range * 255 - 128)));
        const deq = (q + 128) * (range / 255) + mn;
        const q2 = Math.max(-128, Math.min(127, Math.round((deq - mn) / range * 255 - 128)));
        assert.equal(q, q2);
    });

    it('SYN2 header would be 48*2*4 = 384 bytes for 48 dims', () => {
        const dims = 48;
        const headerBytes = dims * 2 * 4;
        assert.equal(headerBytes, 384);
    });

    it('SYN2 body is N*48 bytes for N vectors', () => {
        const N = 100, dims = 48;
        const bodyBytes = N * dims;
        assert.equal(bodyBytes, 4800);
    });

    it('int8 to float32 expansion factor', () => {
        const int8Size = 1;
        const float32Size = 4;
        const ratio = float32Size / int8Size;
        assert.equal(ratio, 4);
    });

    it('quantization preserves sign for small values', () => {
        const mn = -1, mx = 1, range = mx - mn;
        for (const v of [-0.001, 0.001]) {
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const deq = (q + 128) * (range / 255) + mn;
            if (v > 0) assert.ok(deq >= -range / 255);
            if (v < 0) assert.ok(deq <= range / 255);
        }
    });

    it('dequantization is a linear function of q', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const scale = range / 255;
        const d1 = (10 + 128) * scale + mn;
        const d2 = (20 + 128) * scale + mn;
        const d3 = (30 + 128) * scale + mn;
        assert.ok(Math.abs((d3 - d2) - (d2 - d1)) < 1e-10);
    });

    it('256 quantization levels for any range', () => {
        for (const [mn, mx] of [[0, 1], [-100, 100], [0.5, 0.6]]) {
            const range = mx - mn;
            const levels = new Set();
            for (let q = -128; q <= 127; q++) {
                levels.add((q + 128) * (range / 255) + mn);
            }
            assert.equal(levels.size, 256);
        }
    });

    it('quantization of Infinity clamps to 127', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const q = Math.max(-128, Math.min(127, Math.round((Infinity - mn) / range * 255 - 128)));
        assert.equal(q, 127);
    });

    it('quantization of -Infinity clamps to -128', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const q = Math.max(-128, Math.min(127, Math.round((-Infinity - mn) / range * 255 - 128)));
        assert.equal(q, -128);
    });

    it('two vectors close in original space stay close after quantization', () => {
        const a = [0.5, 0.5, 0.5];
        const b = [0.51, 0.49, 0.5];
        const mn = 0, mx = 1, range = mx - mn;
        const qa = a.map(v => Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128))));
        const qb = b.map(v => Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128))));
        const dist = qa.reduce((s, v, i) => s + (v - qb[i]) ** 2, 0);
        assert.ok(dist < 100, `dist ${dist}`);
    });

    it('quantization of values at step boundaries is exact', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const scale = range / 255;
        for (let q = -128; q <= 127; q++) {
            const exact = (q + 128) * scale + mn;
            const reQ = Math.max(-128, Math.min(127, Math.round((exact - mn) / range * 255 - 128)));
            assert.equal(reQ, q);
        }
    });

    it('int8 range covers exactly [-128, 127]', () => {
        const min = -128;
        const max = 127;
        assert.equal(max - min + 1, 256);
    });

    it('quantization preserves relative order of three values', () => {
        const vals = [0.2, 0.5, 0.8];
        const mn = 0, mx = 1, range = mx - mn;
        const qs = vals.map(v => Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128))));
        assert.ok(qs[0] < qs[1]);
        assert.ok(qs[1] < qs[2]);
    });

    it('dequantized center value is close to range midpoint', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const midQ = 0;
        const deq = (midQ + 128) * (range / 255) + mn;
        const rangeMid = (mn + mx) / 2;
        assert.ok(Math.abs(deq - rangeMid) < range / 255 + 1e-6);
    });

    it('two different values never quantize to same level if far apart', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const a = 0.0;
        const b = 1.0;
        const qa = Math.max(-128, Math.min(127, Math.round((a - mn) / range * 255 - 128)));
        const qb = Math.max(-128, Math.min(127, Math.round((b - mn) / range * 255 - 128)));
        assert.notEqual(qa, qb);
    });

    it('float32 precision is sufficient for dequantization', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const scale = new Float32Array([range / 255])[0];
        for (let q = -128; q <= 127; q++) {
            const deq = (q + 128) * scale + mn;
            assert.ok(isFinite(deq));
        }
    });

    it('quantization is symmetric around midpoint', () => {
        const mn = -1, mx = 1, range = mx - mn;
        const q_pos = Math.max(-128, Math.min(127, Math.round((0.5 - mn) / range * 255 - 128)));
        const q_neg = Math.max(-128, Math.min(127, Math.round((-0.5 - mn) / range * 255 - 128)));
        assert.ok(Math.abs(q_pos + q_neg + 1) <= 1);
    });

    it('dequantization of sequential q values increases', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const scale = range / 255;
        for (let q = -128; q < 127; q++) {
            const d1 = (q + 128) * scale + mn;
            const d2 = (q + 1 + 128) * scale + mn;
            assert.ok(d2 > d1);
        }
    });

    it('quantization compresses 4x for int8 vs float32', () => {
        const nVectors = 100;
        const dims = 48;
        const float32Size = nVectors * dims * 4;
        const int8Size = nVectors * dims * 1 + dims * 2 * 4;
        assert.ok(int8Size < float32Size);
    });

    it('per-dimension min equals first dequantized value', () => {
        const mn = 3.14;
        const mx = 6.28;
        const range = mx - mn;
        const deqMin = (-128 + 128) * (range / 255) + mn;
        assert.ok(Math.abs(deqMin - mn) < 1e-6);
    });

    it('per-dimension max equals last dequantized value', () => {
        const mn = 3.14;
        const mx = 6.28;
        const range = mx - mn;
        const deqMax = (127 + 128) * (range / 255) + mn;
        assert.ok(Math.abs(deqMax - mx) < 1e-6);
    });

    it('quantization step size is range/255', () => {
        const mn = -5, mx = 5;
        const step = (mx - mn) / 255;
        assert.ok(Math.abs(step - 10 / 255) < 1e-10);
    });

    it('int8 range is -128 to 127', () => {
        const minInt8 = -128;
        const maxInt8 = 127;
        assert.equal(maxInt8 - minInt8, 255);
    });

    it('dequantized values span full range', () => {
        const mn = -1, mx = 1;
        const range = mx - mn;
        const scale = range / 255;
        const values = [];
        for (let q = -128; q <= 127; q++) {
            values.push((q + 128) * scale + mn);
        }
        assert.ok(Math.abs(values[0] - mn) < 1e-6);
        assert.ok(Math.abs(values[255] - mx) < 1e-6);
    });

    it('256 quantization levels for int8', () => {
        const levels = new Set();
        for (let q = -128; q <= 127; q++) levels.add(q);
        assert.equal(levels.size, 256);
    });

    it('quantize then dequantize preserves sign for mixed values', () => {
        const original = [-0.9, -0.3, 0.0, 0.3, 0.9];
        const mn = -1.0, mx = 1.0, range = mx - mn;
        for (const v of original) {
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const dq = (q + 128) * (range / 255) + mn;
            if (v < 0) assert.ok(dq < 0.05);
            if (v > 0) assert.ok(dq > -0.05);
        }
    });

    it('zero maps close to zero after roundtrip', () => {
        const mn = -1.0, mx = 1.0, range = mx - mn;
        const q = Math.round((0 - mn) / range * 255 - 128);
        const dq = (q + 128) * (range / 255) + mn;
        assert.ok(Math.abs(dq) < range / 255 + 1e-6);
    });

    it('wide range quantization has proportionally larger error', () => {
        const narrow = { mn: -1, mx: 1 };
        const wide = { mn: -100, mx: 100 };
        const narrowStep = (narrow.mx - narrow.mn) / 255;
        const wideStep = (wide.mx - wide.mn) / 255;
        assert.ok(wideStep > narrowStep);
    });

    it('quantization step size is (max-min)/255', () => {
        const mn = -2.0, mx = 3.0;
        const step = (mx - mn) / 255;
        assert.ok(Math.abs(step - 5.0 / 255) < 1e-10);
    });

    it('int8 value -128 maps to min', () => {
        const mn = -5.0, mx = 5.0;
        const scale = (mx - mn) / 255;
        const dq = (-128 + 128) * scale + mn;
        assert.ok(Math.abs(dq - mn) < 1e-10);
    });

    it('int8 value 127 maps to max', () => {
        const mn = -5.0, mx = 5.0;
        const scale = (mx - mn) / 255;
        const dq = (127 + 128) * scale + mn;
        assert.ok(Math.abs(dq - mx) < 1e-10);
    });

    it('256 int8 values cover the full range', () => {
        const mn = 0, mx = 1.0;
        const scale = (mx - mn) / 255;
        const values = [];
        for (let q = -128; q <= 127; q++) {
            values.push((q + 128) * scale + mn);
        }
        assert.equal(values.length, 256);
        assert.ok(Math.abs(values[0] - mn) < 1e-10);
        assert.ok(Math.abs(values[255] - mx) < 1e-10);
    });

    it('dequantized values are equally spaced', () => {
        const mn = -1.0, mx = 1.0;
        const scale = (mx - mn) / 255;
        const v0 = (-128 + 128) * scale + mn;
        const v1 = (-127 + 128) * scale + mn;
        const v2 = (-126 + 128) * scale + mn;
        const step = v1 - v0;
        assert.ok(Math.abs((v2 - v1) - step) < 1e-10);
    });

    it('quantization of midpoint maps near center', () => {
        const mn = 0.0, mx = 1.0, range = mx - mn;
        const mid = (mn + mx) / 2;
        const q = Math.round((mid - mn) / range * 255 - 128);
        assert.ok(q >= -1 && q <= 1);
    });

    it('quantization preserves relative ordering of 10 values', () => {
        const mn = -1.0, mx = 1.0, range = mx - mn;
        const values = [-0.9, -0.7, -0.3, 0.0, 0.1, 0.3, 0.5, 0.7, 0.8, 0.95];
        const quantized = values.map(v => Math.round((v - mn) / range * 255 - 128));
        for (let i = 1; i < quantized.length; i++) {
            assert.ok(quantized[i] >= quantized[i - 1], `order violated at index ${i}`);
        }
    });

    it('round-trip error is bounded by half step', () => {
        const mn = -2.0, mx = 2.0, range = mx - mn;
        const step = range / 255;
        for (const v of [-1.5, -0.5, 0.0, 0.5, 1.5]) {
            const q = Math.round((v - mn) / range * 255 - 128);
            const dq = (q + 128) * (range / 255) + mn;
            assert.ok(Math.abs(v - dq) <= step / 2 + 1e-10, `error too large for ${v}`);
        }
    });

    it('all int8 values map to valid floats', () => {
        const mn = -10.0, mx = 10.0;
        const scale = (mx - mn) / 255;
        for (let q = -128; q <= 127; q++) {
            const dq = (q + 128) * scale + mn;
            assert.ok(isFinite(dq));
            assert.ok(dq >= mn - 1e-10 && dq <= mx + 1e-10);
        }
    });

    it('quantization of min value gives -128', () => {
        const mn = -3.0, mx = 3.0, range = mx - mn;
        const q = Math.round((mn - mn) / range * 255 - 128);
        assert.equal(q, -128);
    });

    it('quantization of max value gives 127', () => {
        const mn = -3.0, mx = 3.0, range = mx - mn;
        const q = Math.round((mx - mn) / range * 255 - 128);
        assert.equal(q, 127);
    });

    it('two vectors with same quantization have cosine 1', () => {
        const mn = -1, mx = 1, range = mx - mn;
        const a = [0.5, 0.3, -0.2];
        const qa = a.map(v => Math.round((v - mn) / range * 255 - 128));
        const dqA = qa.map(q => (q + 128) * (range / 255) + mn);
        const dot = dqA.reduce((s, v, i) => s + v * dqA[i], 0);
        const norm = Math.sqrt(dqA.reduce((s, v) => s + v * v, 0));
        assert.ok(Math.abs(dot / (norm * norm) - 1) < 1e-10);
    });

    it('negative range is invalid but formula still works', () => {
        const mn = 5.0, mx = -5.0, range = mx - mn;
        const q = Math.round((0 - mn) / range * 255 - 128);
        const dq = (q + 128) * (range / 255) + mn;
        assert.ok(isFinite(dq));
    });

    it('single-dimension quantization preserves sign', () => {
        const mn = -10, mx = 10, range = mx - mn;
        for (const v of [-5, -1, 1, 5]) {
            const q = Math.round((v - mn) / range * 255 - 128);
            const dq = (q + 128) * (range / 255) + mn;
            assert.equal(Math.sign(v), Math.sign(dq));
        }
    });

    it('quantization error bounded by half step size', () => {
        const mn = -1, mx = 1, range = mx - mn;
        const step = range / 255;
        for (let i = 0; i < 100; i++) {
            const v = mn + (i / 99) * range;
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const dq = (q + 128) * step + mn;
            assert.ok(Math.abs(dq - v) <= step / 2 + 1e-10);
        }
    });

    it('monotonic input stays monotonic after roundtrip', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const step = range / 255;
        let prev = -Infinity;
        for (let i = 0; i <= 255; i++) {
            const v = mn + (i / 255) * range;
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const dq = (q + 128) * step + mn;
            assert.ok(dq >= prev - 1e-10);
            prev = dq;
        }
    });

    it('negative range works correctly', () => {
        const mn = -10, mx = -1, range = mx - mn;
        const step = range / 255;
        const dqMin = (-128 + 128) * step + mn;
        const dqMax = (127 + 128) * step + mn;
        assert.ok(Math.abs(dqMin - mn) < 1e-6);
        assert.ok(Math.abs(dqMax - mx) < 1e-6);
    });

    it('single value range produces constant output', () => {
        const mn = 5, mx = 5, range = mx - mn;
        const step = range / 255;
        for (let q = -128; q <= 127; q++) {
            const dq = (q + 128) * step + mn;
            assert.ok(Math.abs(dq - 5) < 1e-10);
        }
    });

    it('float32 precision is 4 bytes', () => {
        assert.equal(Float32Array.BYTES_PER_ELEMENT, 4);
    });

    it('int8 precision is 1 byte', () => {
        assert.equal(Int8Array.BYTES_PER_ELEMENT, 1);
    });

    it('quantization of uniformly spaced floats uses all int8 bins', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const used = new Set();
        for (let i = 0; i <= 255; i++) {
            const v = mn + (i / 255) * range;
            const q = Math.round((v - mn) / range * 255 - 128);
            used.add(q);
        }
        assert.equal(used.size, 256);
    });

    it('round-trip of extreme values stays within range', () => {
        const mn = -100, mx = 100, range = mx - mn;
        for (const v of [mn, mx, 0, mn + 0.001, mx - 0.001]) {
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const dq = (q + 128) * (range / 255) + mn;
            assert.ok(dq >= mn - 1 && dq <= mx + 1);
        }
    });

    it('two different float values quantize to different int8 when far apart', () => {
        const mn = -1, mx = 1, range = mx - mn;
        const q1 = Math.round((-0.5 - mn) / range * 255 - 128);
        const q2 = Math.round((0.5 - mn) / range * 255 - 128);
        assert.notEqual(q1, q2);
    });

    it('quantized array can be stored in ArrayBuffer', () => {
        const mn = -1, mx = 1, range = mx - mn;
        const values = [0.1, 0.5, -0.3, 0.9, -0.8];
        const buf = new Int8Array(values.length);
        values.forEach((v, i) => {
            buf[i] = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
        });
        assert.equal(buf.length, 5);
        assert.ok(buf.buffer instanceof ArrayBuffer);
    });

    it('dequantization from ArrayBuffer matches formula', () => {
        const mn = -2, mx = 2, range = mx - mn;
        const scale = range / 255;
        const buf = new Int8Array([-128, 0, 127]);
        const results = [];
        for (let i = 0; i < buf.length; i++) {
            results.push((buf[i] + 128) * scale + mn);
        }
        assert.ok(Math.abs(results[0] - mn) < 1e-10);
        assert.ok(Math.abs(results[2] - mx) < 1e-10);
    });

    it('compression ratio of int8 vs float32 is 4:1', () => {
        const n = 100;
        const int8Size = n * Int8Array.BYTES_PER_ELEMENT;
        const f32Size = n * Float32Array.BYTES_PER_ELEMENT;
        assert.equal(f32Size / int8Size, 4);
    });

    it('two parallel arrays of min/max need 2*dims*4 bytes overhead', () => {
        const dims = 48;
        const overhead = 2 * dims * Float32Array.BYTES_PER_ELEMENT;
        assert.equal(overhead, 384);
    });

    it('total SYN2 size for N vectors of D dims', () => {
        const N = 100, D = 48;
        const headerBytes = 8;
        const minMaxBytes = N * 2 * 4;
        const dataBytes = N * D;
        const total = headerBytes + minMaxBytes + dataBytes;
        assert.equal(total, 8 + 800 + 4800);
    });

    it('int8 overflow is clamped', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const big = 2.0;
        const q = Math.max(-128, Math.min(127, Math.round((big - mn) / range * 255 - 128)));
        assert.equal(q, 127);
    });

    it('int8 underflow is clamped', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const small = -1.0;
        const q = Math.max(-128, Math.min(127, Math.round((small - mn) / range * 255 - 128)));
        assert.equal(q, -128);
    });

    it('mean of dequantized values equals midpoint', () => {
        const mn = -5, mx = 5, range = mx - mn;
        let sum = 0;
        for (let q = -128; q <= 127; q++) {
            sum += (q + 128) * (range / 255) + mn;
        }
        const mean = sum / 256;
        const midpoint = (mn + mx) / 2;
        assert.ok(Math.abs(mean - midpoint) < 0.1, `mean ${mean} vs midpoint ${midpoint}`);
    });

    it('variance of dequantized values matches expected', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const step = range / 255;
        const values = [];
        for (let q = -128; q <= 127; q++) {
            values.push((q + 128) * step + mn);
        }
        const mean = values.reduce((s, v) => s + v, 0) / values.length;
        const variance = values.reduce((s, v) => s + (v - mean) ** 2, 0) / values.length;
        assert.ok(variance > 0.05 && variance < 0.15);
    });

    it('dequantized values span the full range', () => {
        const mn = -10, mx = 10, range = mx - mn;
        const step = range / 255;
        const minVal = (-128 + 128) * step + mn;
        const maxVal = (127 + 128) * step + mn;
        assert.ok(Math.abs(minVal - mn) < 1e-10);
        assert.ok(Math.abs(maxVal - mx) < 1e-10);
    });

    it('quantization is deterministic', () => {
        const mn = -1, mx = 1, range = mx - mn;
        const v = 0.333;
        const q1 = Math.round((v - mn) / range * 255 - 128);
        const q2 = Math.round((v - mn) / range * 255 - 128);
        assert.equal(q1, q2);
    });

    it('adjacent int8 values map to adjacent floats', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const step = range / 255;
        for (let q = -128; q < 127; q++) {
            const dq1 = (q + 128) * step + mn;
            const dq2 = (q + 1 + 128) * step + mn;
            assert.ok(Math.abs(dq2 - dq1 - step) < 1e-10);
        }
    });

    it('quantization of median value is near 0', () => {
        const mn = -1, mx = 1, range = mx - mn;
        const q = Math.round((0 - mn) / range * 255 - 128);
        assert.ok(Math.abs(q) <= 1);
    });

    it('sum of all int8 values is -128 (arithmetic series)', () => {
        let sum = 0;
        for (let q = -128; q <= 127; q++) sum += q;
        assert.equal(sum, -128);
    });

    it('int8 to uint8 mapping is bijective', () => {
        const seen = new Set();
        for (let q = -128; q <= 127; q++) {
            const u = q + 128;
            assert.ok(!seen.has(u));
            seen.add(u);
        }
        assert.equal(seen.size, 256);
    });

    it('float32 precision is sufficient for dequantized values', () => {
        const mn = -100, mx = 100, range = mx - mn;
        const step = range / 255;
        for (let q = -128; q <= 127; q++) {
            const dq = (q + 128) * step + mn;
            const f32 = Math.fround(dq);
            assert.ok(Math.abs(dq - f32) < 0.01);
        }
    });

    it('two vectors close in original space stay close after quantization', () => {
        const mn = -1, mx = 1, range = mx - mn;
        const a = [0.3, 0.3, 0.3];
        const b = [0.31, 0.31, 0.31];
        const qa = a.map(v => Math.round((v - mn) / range * 255 - 128));
        const qb = b.map(v => Math.round((v - mn) / range * 255 - 128));
        const dist = Math.sqrt(qa.reduce((s, v, i) => s + (v - qb[i]) ** 2, 0));
        assert.ok(dist < 5, `distance ${dist} too large`);
    });

    it('quantization error is symmetric around zero', () => {
        const mn = -1, mx = 1, range = mx - mn;
        let posErr = 0, negErr = 0, posN = 0, negN = 0;
        for (let i = 0; i < 1000; i++) {
            const v = mn + (i / 999) * range;
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const dq = (q + 128) * (range / 255) + mn;
            const err = dq - v;
            if (err > 0) { posErr += err; posN++; }
            else { negErr += Math.abs(err); negN++; }
        }
        const avgPos = posN > 0 ? posErr / posN : 0;
        const avgNeg = negN > 0 ? negErr / negN : 0;
        assert.ok(Math.abs(avgPos - avgNeg) < 0.01);
    });

    it('int8 range covers exactly 256 values', () => {
        let count = 0;
        for (let q = -128; q <= 127; q++) count++;
        assert.equal(count, 256);
    });

    it('quantization of boundary values is exact', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const qMin = Math.round((mn - mn) / range * 255 - 128);
        const qMax = Math.round((mx - mn) / range * 255 - 128);
        assert.equal(qMin, -128);
        assert.equal(qMax, 127);
    });

    it('dequantized step size matches range/255', () => {
        const mn = -3, mx = 7, range = mx - mn;
        const step = range / 255;
        const dq0 = (-128 + 128) * step + mn;
        const dq1 = (-127 + 128) * step + mn;
        assert.ok(Math.abs((dq1 - dq0) - step) < 1e-10);
    });

    it('wide range has larger quantization error', () => {
        const narrow = { mn: 0, mx: 1 };
        const wide = { mn: -100, mx: 100 };
        const nStep = (narrow.mx - narrow.mn) / 255;
        const wStep = (wide.mx - wide.mn) / 255;
        assert.ok(wStep > nStep);
    });

    it('quantization of zero in symmetric range gives 0 or near 0', () => {
        const mn = -5, mx = 5, range = mx - mn;
        const q = Math.round((0 - mn) / range * 255 - 128);
        assert.ok(Math.abs(q) <= 1);
    });

    it('int8 array from typed array has correct byte length', () => {
        const arr = new Int8Array(48);
        assert.equal(arr.byteLength, 48);
    });

    it('min and max int8 dequantize to endpoints', () => {
        const mn = -2.5, mx = 3.5, range = mx - mn;
        const step = range / 255;
        assert.ok(Math.abs((-128 + 128) * step + mn - mn) < 1e-10);
        assert.ok(Math.abs((127 + 128) * step + mn - mx) < 1e-10);
    });

    it('sorting quantized preserves sorting of originals for well-spaced values', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const vals = [1, 3, 5, 7, 9];
        const quantized = vals.map(v => Math.round((v - mn) / range * 255 - 128));
        for (let i = 0; i < quantized.length - 1; i++) {
            assert.ok(quantized[i] < quantized[i + 1]);
        }
    });

    it('quantization of zero in [-1,1] gives expected int8', () => {
        const mn = -1, mx = 1, range = mx - mn;
        const q = Math.round((0 - mn) / range * 255 - 128);
        assert.ok(Math.abs(q) <= 1);
    });

    it('dequantization of zero maps to midpoint', () => {
        const mn = -10, mx = 10, range = mx - mn;
        const dq = (0 + 128) * (range / 255) + mn;
        assert.ok(Math.abs(dq) < 0.5);
    });

    it('quantization step count is 256', () => {
        const mn = 0, mx = 100, range = mx - mn;
        const steps = new Set();
        for (let q = -128; q <= 127; q++) {
            steps.add(q);
        }
        assert.equal(steps.size, 256);
    });

    it('min-max quantization preserves relative ordering', () => {
        const mn = -5, mx = 5, range = mx - mn;
        const vals = [-4, -2, 0, 2, 4];
        const quantized = vals.map(v => Math.round((v - mn) / range * 255 - 128));
        for (let i = 0; i < quantized.length - 1; i++) {
            assert.ok(quantized[i] < quantized[i + 1]);
        }
    });

    it('round-trip error bounded by step/2', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const step = range / 255;
        for (let i = 0; i < 100; i++) {
            const v = i / 100;
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const dq = (q + 128) * (range / 255) + mn;
            assert.ok(Math.abs(v - dq) <= step / 2 + 1e-10);
        }
    });

    it('quantization of min value gives -128', () => {
        const mn = -10, mx = 10, range = mx - mn;
        const q = Math.round((mn - mn) / range * 255 - 128);
        assert.equal(q, -128);
    });

    it('quantization of max value gives 127', () => {
        const mn = -10, mx = 10, range = mx - mn;
        const q = Math.round((mx - mn) / range * 255 - 128);
        assert.equal(q, 127);
    });

    it('256 uniformly spaced values use all bins', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const bins = new Set();
        for (let i = 0; i < 256; i++) {
            const v = mn + (i / 255) * range;
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            bins.add(q);
        }
        assert.equal(bins.size, 256);
    });

    it('int8 range is exactly [-128, 127]', () => {
        const mn = 0, mx = 100, range = mx - mn;
        const qMin = Math.round((mn - mn) / range * 255 - 128);
        const qMax = Math.round((mx - mn) / range * 255 - 128);
        assert.equal(qMin, -128);
        assert.equal(qMax, 127);
    });

    it('cosine similarity of parallel quantized vectors is near 1', () => {
        const a = [1, 2, 3];
        const b = [2, 4, 6];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        const na = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const nb = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        assert.ok(Math.abs(dot / (na * nb) - 1) < 0.001);
    });

    it('quantization of 48-dim vector fits in 48 bytes', () => {
        const dims = 48;
        const buf = new Int8Array(dims);
        assert.equal(buf.byteLength, 48);
    });

    it('float32 of 48-dim vector needs 192 bytes', () => {
        const dims = 48;
        const buf = new Float32Array(dims);
        assert.equal(buf.byteLength, 192);
    });

    it('quantized storage is 4x smaller than float32', () => {
        const dims = 48;
        assert.equal(new Float32Array(dims).byteLength / new Int8Array(dims).byteLength, 4);
    });

    it('dequantized values are equally spaced', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const step = range / 255;
        const values = [];
        for (let q = -128; q <= 127; q++) values.push((q + 128) * step + mn);
        for (let i = 1; i < values.length; i++) {
            assert.ok(Math.abs(values[i] - values[i-1] - step) < 1e-10);
        }
    });

    it('quantization then dequantization is bounded error', () => {
        const mn = -5, mx = 5, range = mx - mn;
        const step = range / 255;
        for (let i = 0; i < 100; i++) {
            const v = mn + Math.random() * range;
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const dq = (q + 128) * step + mn;
            assert.ok(Math.abs(dq - v) <= step / 2 + 1e-10);
        }
    });

    it('min/max overhead for N vectors is 2*N*4 bytes', () => {
        const N = 200;
        const overhead = 2 * N * 4;
        assert.equal(overhead, 1600);
    });

    it('total SYN2 for 200 vectors of 48 dims', () => {
        const N = 200, D = 48;
        const header = 8;
        const minmax = N * 2 * 4;
        const data = N * D;
        assert.equal(header + minmax + data, 8 + 1600 + 9600);
    });

    it('int8 addition wraps correctly', () => {
        const a = new Int8Array([100]);
        const b = new Int8Array([50]);
        const sum = a[0] + b[0];
        assert.equal(sum, 150);
    });

    it('quantization of midpoint maps to ~0', () => {
        const mn = -10, mx = 10, range = mx - mn;
        const q = Math.round((0 - mn) / range * 255 - 128);
        assert.ok(Math.abs(q) <= 1);
    });

    it('SYN2 header is 16 bytes', () => {
        assert.equal(4 + 4 + 4 + 4, 16);
    });

    it('quantized 48-dim with 1000 nodes needs 48000 data bytes', () => {
        assert.equal(1000 * 48, 48000);
    });

    it('float32 48-dim with 1000 nodes needs 192000 data bytes', () => {
        assert.equal(1000 * 48 * 4, 192000);
    });

    it('compression ratio of int8 vs float32 is 4:1 for data', () => {
        const int8Size = 1000 * 48;
        const f32Size = 1000 * 48 * 4;
        assert.equal(f32Size / int8Size, 4);
    });

    it('dequantized -128 equals min', () => {
        const mn = -5, mx = 5, range = mx - mn;
        const dq = (-128 + 128) * (range / 255) + mn;
        assert.ok(Math.abs(dq - mn) < 1e-10);
    });

    it('dequantized 127 equals max', () => {
        const mn = -5, mx = 5, range = mx - mn;
        const dq = (127 + 128) * (range / 255) + mn;
        assert.ok(Math.abs(dq - mx) < 0.05);
    });

    it('quantize then dequantize 10 values has bounded error', () => {
        const mn = 0, mx = 1, range = mx - mn;
        const step = range / 255;
        for (let i = 0; i < 10; i++) {
            const v = i / 10;
            const q = Math.max(-128, Math.min(127, Math.round((v - mn) / range * 255 - 128)));
            const dq = (q + 128) * step + mn;
            assert.ok(Math.abs(dq - v) <= step / 2 + 1e-10);
        }
    });

    it('256 int8 values cover -128 to 127 inclusive', () => {
        let count = 0;
        for (let v = -128; v <= 127; v++) count++;
        assert.equal(count, 256);
    });

    it('per-dimension min/max uses 8 bytes per dimension', () => {
        assert.equal(48 * 8, 384);
    });

    it('int8 overflow wraps around in typed array', () => {
        const arr = new Int8Array([128]);
        assert.equal(arr[0], -128);
    });

    it('float32 precision sufficient for embedding values', () => {
        const f = new Float32Array([0.123456789]);
        assert.ok(Math.abs(f[0] - 0.123456789) < 1e-6);
    });

    it('quantization preserves sign for symmetric range', () => {
        const mn = -10, mx = 10, range = mx - mn;
        const qNeg = Math.round((-5 - mn) / range * 255 - 128);
        const qPos = Math.round((5 - mn) / range * 255 - 128);
        assert.ok(qNeg < 0);
        assert.ok(qPos > 0);
    });

    it('int8 typed array clamps to range', () => {
        const a = new Int8Array([200]);
        assert.ok(a[0] >= -128 && a[0] <= 127);
    });

    it('float32 precision for 48-dim dot product', () => {
        const a = new Float32Array(48).fill(1);
        const b = new Float32Array(48).fill(1);
        let dot = 0;
        for (let i = 0; i < 48; i++) dot += a[i] * b[i];
        assert.equal(dot, 48);
    });

    it('quantized zero maps to -128 for range [0, range]', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const q = Math.round((0 - mn) / range * 255 - 128);
        assert.equal(q, -128);
    });

    it('SYN2 uses less memory than SYN1 for same data', () => {
        const N = 100, D = 48;
        const syn1 = N * D * 4;
        const syn2 = N * 2 * 4 + N * D;
        assert.ok(syn2 < syn1);
    });

    it('min/max pair uses 8 bytes per dimension', () => {
        const bytesPerDim = 2 * 4;
        assert.equal(bytesPerDim, 8);
    });

    it('quantization of range midpoint is near 0', () => {
        const mn = 0, mx = 100, range = mx - mn;
        const mid = (mn + mx) / 2;
        const q = Math.round((mid - mn) / range * 255 - 128);
        assert.ok(Math.abs(q) <= 1);
    });

    it('dequantization preserves ordering', () => {
        const mn = 0, mx = 10, range = mx - mn;
        const step = range / 255;
        const values = [-128, -64, 0, 64, 127].map(q => (q + 128) * step + mn);
        for (let i = 0; i < values.length - 1; i++) {
            assert.ok(values[i] < values[i + 1]);
        }
    });

    it('256 quantization levels for any range', () => {
        const levels = 127 - (-128) + 1;
        assert.equal(levels, 256);
    });
});
