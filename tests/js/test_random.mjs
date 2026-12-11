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
