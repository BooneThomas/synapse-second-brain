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
});
