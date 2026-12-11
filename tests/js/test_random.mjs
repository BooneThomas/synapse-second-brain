import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { mulberry32, createRng } from '../../site/js/random.js';

describe('mulberry32', () => {
    it('produces deterministic output for the same seed', () => {
        const a = mulberry32(42);
        const b = mulberry32(42);
        for (let i = 0; i < 100; i++) {
            assert.equal(a(), b());
        }
    });

    it('returns values in [0, 1)', () => {
        const rng = mulberry32(123);
        for (let i = 0; i < 1000; i++) {
            const v = rng();
            assert.ok(v >= 0 && v < 1, `value ${v} out of range`);
        }
    });

    it('different seeds produce different sequences', () => {
        const a = mulberry32(1);
        const b = mulberry32(2);
        let same = 0;
        for (let i = 0; i < 100; i++) {
            if (a() === b()) same++;
        }
        assert.ok(same < 5, 'too many collisions between different seeds');
    });

    it('mean is approximately 0.5', () => {
        const rng = mulberry32(99);
        let sum = 0;
        const n = 10000;
        for (let i = 0; i < n; i++) sum += rng();
        const mean = sum / n;
        assert.ok(Math.abs(mean - 0.5) < 0.02, `mean ${mean} too far from 0.5`);
    });
});

describe('createRng', () => {
    it('defaults to seed 42', () => {
        const a = createRng();
        const b = mulberry32(42);
        assert.equal(a(), b());
        assert.equal(a(), b());
    });

    it('accepts custom seed', () => {
        const a = createRng(999);
        const b = mulberry32(999);
        assert.equal(a(), b());
        assert.equal(a(), b());
    });
});

describe('mulberry32 distribution', () => {
    it('covers all quartiles uniformly', () => {
        const rng = mulberry32(7);
        const bins = [0, 0, 0, 0];
        const n = 10000;
        for (let i = 0; i < n; i++) {
            const v = rng();
            bins[Math.min(3, Math.floor(v * 4))]++;
        }
        for (const b of bins) {
            assert.ok(b > n * 0.2, `bin ${b} too low for uniform distribution`);
            assert.ok(b < n * 0.3, `bin ${b} too high for uniform distribution`);
        }
    });

    it('handles seed 0', () => {
        const rng = mulberry32(0);
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('handles negative seed', () => {
        const rng = mulberry32(-1);
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('handles large seed', () => {
        const rng = mulberry32(2147483647);
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('consecutive values differ', () => {
        const rng = mulberry32(42);
        const a = rng();
        const b = rng();
        assert.notEqual(a, b);
    });

    it('no value repeats in first 100 calls', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 100; i++) {
            const v = rng();
            assert.ok(!seen.has(v), `duplicate value at index ${i}`);
            seen.add(v);
        }
    });

    it('min of 10000 calls is near 0', () => {
        const rng = mulberry32(123);
        let mn = 1;
        for (let i = 0; i < 10000; i++) mn = Math.min(mn, rng());
        assert.ok(mn < 0.001, `min ${mn} not near 0`);
    });

    it('max of 10000 calls is near 1', () => {
        const rng = mulberry32(456);
        let mx = 0;
        for (let i = 0; i < 10000; i++) mx = Math.max(mx, rng());
        assert.ok(mx > 0.999, `max ${mx} not near 1`);
    });

    it('two seeds 1000 apart produce different sequences', () => {
        const a = mulberry32(1000);
        const b = mulberry32(2000);
        assert.notEqual(a(), b());
    });

    it('variance is roughly uniform', () => {
        const rng = mulberry32(55);
        let sumSq = 0;
        const n = 10000;
        for (let i = 0; i < n; i++) {
            const v = rng() - 0.5;
            sumSq += v * v;
        }
        const variance = sumSq / n;
        // Uniform [0,1) has variance 1/12 ≈ 0.0833
        assert.ok(Math.abs(variance - 1/12) < 0.01, `variance ${variance} too far from 1/12`);
    });

    it('sum of 10 calls is between 0 and 10', () => {
        const rng = mulberry32(42);
        let sum = 0;
        for (let i = 0; i < 10; i++) sum += rng();
        assert.ok(sum > 0 && sum < 10);
    });

    it('createRng returns a function', () => {
        const rng = createRng(42);
        assert.equal(typeof rng, 'function');
    });

    it('1000 values all unique', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 1000; i++) seen.add(rng());
        assert.equal(seen.size, 1000);
    });

    it('two createRng with same seed match', () => {
        const a = createRng(777);
        const b = createRng(777);
        for (let i = 0; i < 10; i++) {
            assert.equal(a(), b());
        }
    });

    it('output type is always number', () => {
        const rng = mulberry32(42);
        for (let i = 0; i < 10; i++) {
            assert.equal(typeof rng(), 'number');
        }
    });

    it('no NaN values', () => {
        const rng = mulberry32(42);
        for (let i = 0; i < 100; i++) {
            assert.ok(!isNaN(rng()));
        }
    });

    it('all values finite', () => {
        const rng = mulberry32(42);
        for (let i = 0; i < 100; i++) assert.ok(isFinite(rng()));
    });

    it('different seeds at index 100 still differ', () => {
        const a = mulberry32(1);
        const b = mulberry32(2);
        for (let i = 0; i < 99; i++) { a(); b(); }
        assert.notEqual(a(), b());
    });

    it('seed MAX_SAFE_INTEGER works', () => {
        const rng = mulberry32(Number.MAX_SAFE_INTEGER);
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('createRng different seeds differ', () => {
        const a = createRng(1);
        const b = createRng(2);
        assert.notEqual(a(), b());
    });

    it('chi-squared test for uniform distribution', () => {
        const rng = mulberry32(42);
        const bins = new Array(10).fill(0);
        const n = 10000;
        for (let i = 0; i < n; i++) bins[Math.floor(rng() * 10)]++;
        const expected = n / 10;
        let chiSq = 0;
        for (const b of bins) chiSq += (b - expected) ** 2 / expected;
        assert.ok(chiSq < 25, `chi-squared ${chiSq} too high`);
    });

    it('sequential values have low correlation', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 1000 }, () => rng());
        let sumXY = 0, sumX = 0, sumY = 0, sumX2 = 0, sumY2 = 0;
        for (let i = 0; i < vals.length - 1; i++) {
            sumX += vals[i]; sumY += vals[i + 1];
            sumXY += vals[i] * vals[i + 1];
            sumX2 += vals[i] ** 2; sumY2 += vals[i + 1] ** 2;
        }
        const n = vals.length - 1;
        const corr = (n * sumXY - sumX * sumY) /
            Math.sqrt((n * sumX2 - sumX ** 2) * (n * sumY2 - sumY ** 2));
        assert.ok(Math.abs(corr) < 0.1, `correlation ${corr} too high`);
    });

    it('period is at least 10000', () => {
        const rng = mulberry32(42);
        const first = rng();
        let found = false;
        for (let i = 1; i < 10000; i++) {
            if (rng() === first) { found = true; break; }
        }
        assert.ok(!found, 'period too short');
    });

    it('bit 0 is not constant', () => {
        const rng = mulberry32(42);
        let ones = 0;
        for (let i = 0; i < 100; i++) {
            if (rng() >= 0.5) ones++;
        }
        assert.ok(ones > 20 && ones < 80, `bit 0 biased: ${ones}/100`);
    });

    it('seed 0 produces valid output', () => {
        const rng = mulberry32(0);
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('large seed produces valid output', () => {
        const rng = mulberry32(2 ** 31 - 1);
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('variance is roughly 1/12 for uniform [0,1)', () => {
        const rng = mulberry32(42);
        const n = 10000;
        let sum = 0, sumSq = 0;
        for (let i = 0; i < n; i++) {
            const v = rng();
            sum += v;
            sumSq += v * v;
        }
        const mean = sum / n;
        const variance = sumSq / n - mean * mean;
        assert.ok(Math.abs(variance - 1 / 12) < 0.01, `variance ${variance}`);
    });

    it('mean is roughly 0.5', () => {
        const rng = mulberry32(123);
        const n = 10000;
        let sum = 0;
        for (let i = 0; i < n; i++) sum += rng();
        const mean = sum / n;
        assert.ok(Math.abs(mean - 0.5) < 0.02, `mean ${mean}`);
    });

    it('min and max span most of [0,1)', () => {
        const rng = mulberry32(42);
        let min = 1, max = 0;
        for (let i = 0; i < 10000; i++) {
            const v = rng();
            if (v < min) min = v;
            if (v > max) max = v;
        }
        assert.ok(min < 0.001);
        assert.ok(max > 0.999);
    });

    it('seed produces reproducible sequence of 5', () => {
        const a = mulberry32(99);
        const seq = [a(), a(), a(), a(), a()];
        const b = mulberry32(99);
        for (let i = 0; i < 5; i++) assert.equal(b(), seq[i]);
    });

    it('every 10th value is still in [0,1)', () => {
        const rng = mulberry32(42);
        for (let i = 0; i < 100; i++) {
            const v = rng();
            if (i % 10 === 0) {
                assert.ok(v >= 0 && v < 1);
            }
        }
    });

    it('skipping values does not break determinism', () => {
        const a = mulberry32(42);
        const b = mulberry32(42);
        for (let i = 0; i < 50; i++) a();
        for (let i = 0; i < 50; i++) b();
        assert.equal(a(), b());
    });

    it('createRng with seed 0 works', () => {
        const rng = createRng(0);
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('1000 values have at least 500 unique', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 1000; i++) seen.add(rng());
        assert.ok(seen.size >= 500);
    });

    it('adjacent values differ', () => {
        const rng = mulberry32(42);
        let prev = rng();
        for (let i = 0; i < 100; i++) {
            const v = rng();
            assert.notEqual(v, prev);
            prev = v;
        }
    });

    it('interleaving two generators preserves determinism', () => {
        const a1 = mulberry32(42);
        const b1 = mulberry32(99);
        const a2 = mulberry32(42);
        const b2 = mulberry32(99);
        for (let i = 0; i < 50; i++) {
            assert.equal(a1(), a2());
            assert.equal(b1(), b2());
        }
    });

    it('sum of squares is roughly 1/3', () => {
        const rng = mulberry32(42);
        const n = 10000;
        let sumSq = 0;
        for (let i = 0; i < n; i++) sumSq += rng() ** 2;
        const avg = sumSq / n;
        assert.ok(Math.abs(avg - 1 / 3) < 0.02, `avg sq ${avg}`);
    });

    it('no value equals exactly 0 or 1 in 10000 samples', () => {
        const rng = mulberry32(42);
        for (let i = 0; i < 10000; i++) {
            const v = rng();
            assert.notEqual(v, 0);
            assert.notEqual(v, 1);
        }
    });

    it('createRng returns same type as mulberry32', () => {
        const a = typeof mulberry32(1);
        const b = typeof createRng(1);
        assert.equal(a, b);
    });

    it('outputs are strictly less than 1', () => {
        const rng = mulberry32(42);
        for (let i = 0; i < 10000; i++) {
            assert.ok(rng() < 1);
        }
    });

    it('outputs are non-negative', () => {
        const rng = mulberry32(42);
        for (let i = 0; i < 10000; i++) {
            assert.ok(rng() >= 0);
        }
    });

    it('standard deviation is roughly sqrt(1/12)', () => {
        const rng = mulberry32(42);
        const n = 10000;
        const vals = Array.from({ length: n }, () => rng());
        const mean = vals.reduce((s, v) => s + v, 0) / n;
        const variance = vals.reduce((s, v) => s + (v - mean) ** 2, 0) / n;
        const stddev = Math.sqrt(variance);
        const expected = Math.sqrt(1 / 12);
        assert.ok(Math.abs(stddev - expected) < 0.02);
    });

    it('two generators with same seed produce identical 100th value', () => {
        const a = mulberry32(42);
        const b = mulberry32(42);
        for (let i = 0; i < 99; i++) { a(); b(); }
        assert.equal(a(), b());
    });

    it('sum of 100 values is roughly 50', () => {
        const rng = mulberry32(42);
        let sum = 0;
        for (let i = 0; i < 100; i++) sum += rng();
        assert.ok(sum > 35 && sum < 65, `sum ${sum}`);
    });

    it('no value is exactly 0 or 1 in 10000 samples', () => {
        const rng = mulberry32(42);
        for (let i = 0; i < 10000; i++) {
            const v = rng();
            assert.notEqual(v, 0);
            assert.notEqual(v, 1);
        }
    });

    it('interleaving two generators is deterministic', () => {
        const a1 = mulberry32(10);
        const b1 = mulberry32(20);
        const a2 = mulberry32(10);
        const b2 = mulberry32(20);
        for (let i = 0; i < 50; i++) {
            assert.equal(a1(), a2());
            assert.equal(b1(), b2());
        }
    });

    it('createRng returns a function', () => {
        const rng = createRng(42);
        assert.equal(typeof rng, 'function');
    });

    it('createRng output matches mulberry32', () => {
        const a = mulberry32(99);
        const b = createRng(99);
        for (let i = 0; i < 20; i++) {
            assert.equal(a(), b());
        }
    });

    it('values distribute across all quartiles', () => {
        const rng = mulberry32(42);
        const counts = [0, 0, 0, 0];
        for (let i = 0; i < 10000; i++) {
            const v = rng();
            counts[Math.min(3, Math.floor(v * 4))]++;
        }
        for (const c of counts) {
            assert.ok(c > 2000, `Quartile count too low: ${c}`);
        }
    });

    it('max of 1000 values is close to 1', () => {
        const rng = mulberry32(42);
        let max = 0;
        for (let i = 0; i < 1000; i++) max = Math.max(max, rng());
        assert.ok(max > 0.99, `max ${max}`);
    });

    it('min of 1000 values is close to 0', () => {
        const rng = mulberry32(42);
        let min = 1;
        for (let i = 0; i < 1000; i++) min = Math.min(min, rng());
        assert.ok(min < 0.01, `min ${min}`);
    });
});
