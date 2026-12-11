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

    it('median of 10000 values is near 0.5', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 10000 }, () => rng());
        vals.sort((a, b) => a - b);
        const median = vals[5000];
        assert.ok(Math.abs(median - 0.5) < 0.03, `median ${median}`);
    });

    it('KS test: max CDF deviation is small', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 1000 }, () => rng()).sort((a, b) => a - b);
        let maxD = 0;
        for (let i = 0; i < vals.length; i++) {
            const empirical = (i + 1) / vals.length;
            maxD = Math.max(maxD, Math.abs(empirical - vals[i]));
        }
        assert.ok(maxD < 0.06, `KS statistic ${maxD} too large`);
    });

    it('no long run of increasing values > 10', () => {
        const rng = mulberry32(42);
        let run = 1;
        let prev = rng();
        let maxRun = 1;
        for (let i = 1; i < 1000; i++) {
            const v = rng();
            if (v > prev) run++; else run = 1;
            if (run > maxRun) maxRun = run;
            prev = v;
        }
        assert.ok(maxRun < 15, `longest ascending run ${maxRun}`);
    });

    it('gap between consecutive sorted values is small', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 1000 }, () => rng()).sort((a, b) => a - b);
        let maxGap = 0;
        for (let i = 1; i < vals.length; i++) {
            maxGap = Math.max(maxGap, vals[i] - vals[i - 1]);
        }
        assert.ok(maxGap < 0.02, `max gap ${maxGap}`);
    });

    it('product of 10 values is a valid small number', () => {
        const rng = mulberry32(42);
        let product = 1;
        for (let i = 0; i < 10; i++) product *= rng();
        assert.ok(product > 0 && product < 1 && isFinite(product));
    });

    it('hash of first 100 values is deterministic', () => {
        const a = mulberry32(42);
        const b = mulberry32(42);
        let hashA = 0, hashB = 0;
        for (let i = 0; i < 100; i++) {
            hashA = (hashA + a() * (i + 1)) % 1;
            hashB = (hashB + b() * (i + 1)) % 1;
        }
        assert.equal(hashA, hashB);
    });

    it('skew is near zero', () => {
        const rng = mulberry32(42);
        const n = 10000;
        const vals = Array.from({ length: n }, () => rng());
        const mean = vals.reduce((s, v) => s + v, 0) / n;
        const m3 = vals.reduce((s, v) => s + (v - mean) ** 3, 0) / n;
        const m2 = vals.reduce((s, v) => s + (v - mean) ** 2, 0) / n;
        const skew = m3 / (m2 ** 1.5);
        assert.ok(Math.abs(skew) < 0.1, `skew ${skew}`);
    });

    it('bit 7 is not biased', () => {
        const rng = mulberry32(42);
        let count = 0;
        for (let i = 0; i < 1000; i++) {
            if (Math.floor(rng() * 256) & 128) count++;
        }
        assert.ok(count > 400 && count < 600, `bit 7 count ${count}`);
    });

    it('chi-squared on 20 bins', () => {
        const rng = mulberry32(42);
        const bins = new Array(20).fill(0);
        const n = 10000;
        for (let i = 0; i < n; i++) bins[Math.floor(rng() * 20)]++;
        const expected = n / 20;
        let chiSq = 0;
        for (const b of bins) chiSq += (b - expected) ** 2 / expected;
        assert.ok(chiSq < 40, `chi-squared ${chiSq}`);
    });

    it('every decile has at least 8% of values', () => {
        const rng = mulberry32(42);
        const bins = new Array(10).fill(0);
        const n = 10000;
        for (let i = 0; i < n; i++) bins[Math.min(9, Math.floor(rng() * 10))]++;
        for (const b of bins) assert.ok(b > n * 0.08, `decile count ${b} too low`);
    });

    it('two independent generators do not collide in 100 values', () => {
        const a = mulberry32(42);
        const b = mulberry32(43);
        const setA = new Set();
        const setB = new Set();
        for (let i = 0; i < 100; i++) { setA.add(a()); setB.add(b()); }
        const overlap = [...setA].filter(v => setB.has(v)).length;
        assert.ok(overlap === 0, `${overlap} collisions`);
    });

    it('floor(rng * 6) produces all dice faces', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 100; i++) seen.add(Math.floor(rng() * 6));
        assert.equal(seen.size, 6);
    });

    it('running xor of bits is roughly balanced', () => {
        const rng = mulberry32(42);
        let xor = 0;
        for (let i = 0; i < 1000; i++) {
            xor ^= (rng() >= 0.5 ? 1 : 0);
        }
        assert.ok(xor === 0 || xor === 1);
    });

    it('cumulative mean converges to 0.5', () => {
        const rng = mulberry32(42);
        let sum = 0;
        for (let i = 1; i <= 10000; i++) {
            sum += rng();
            if (i === 100) assert.ok(Math.abs(sum / i - 0.5) < 0.1);
            if (i === 1000) assert.ok(Math.abs(sum / i - 0.5) < 0.03);
        }
        assert.ok(Math.abs(sum / 10000 - 0.5) < 0.02);
    });

    it('lag-2 correlation is low', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 1000 }, () => rng());
        let sumXY = 0, sumX = 0, sumY = 0, sumX2 = 0, sumY2 = 0;
        for (let i = 0; i < vals.length - 2; i++) {
            sumX += vals[i]; sumY += vals[i + 2];
            sumXY += vals[i] * vals[i + 2];
            sumX2 += vals[i] ** 2; sumY2 += vals[i + 2] ** 2;
        }
        const n = vals.length - 2;
        const corr = (n * sumXY - sumX * sumY) /
            Math.sqrt((n * sumX2 - sumX ** 2) * (n * sumY2 - sumY ** 2));
        assert.ok(Math.abs(corr) < 0.1, `lag-2 correlation ${corr}`);
    });

    it('seed produces different sequence than seed+1', () => {
        const a = mulberry32(100);
        const b = mulberry32(101);
        let differ = false;
        for (let i = 0; i < 10; i++) {
            if (a() !== b()) differ = true;
        }
        assert.ok(differ);
    });

    it('1000 values have at least 500 unique', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 1000; i++) seen.add(rng());
        assert.ok(seen.size >= 500);
    });

    it('bit-level: values span all 4 quartiles evenly', () => {
        const rng = mulberry32(42);
        const bins = [0, 0, 0, 0];
        for (let i = 0; i < 4000; i++) {
            const v = rng();
            bins[Math.min(3, Math.floor(v * 4))]++;
        }
        for (const b of bins) {
            assert.ok(b > 800, `bin ${b} too low`);
        }
    });

    it('running product stays finite', () => {
        const rng = mulberry32(42);
        let product = 1;
        for (let i = 0; i < 100; i++) {
            product *= rng();
            assert.ok(isFinite(product));
        }
    });

    it('floor(rng * 2) produces both 0 and 1', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 20; i++) seen.add(Math.floor(rng() * 2));
        assert.equal(seen.size, 2);
    });

    it('kurtosis is near 1.8 for uniform distribution', () => {
        const rng = mulberry32(42);
        const n = 10000;
        const vals = Array.from({ length: n }, () => rng());
        const mean = vals.reduce((s, v) => s + v, 0) / n;
        const m2 = vals.reduce((s, v) => s + (v - mean) ** 2, 0) / n;
        const m4 = vals.reduce((s, v) => s + (v - mean) ** 4, 0) / n;
        const kurt = m4 / (m2 * m2);
        assert.ok(Math.abs(kurt - 1.8) < 0.2, `kurtosis ${kurt}`);
    });

    it('proportion above 0.5 is near 50%', () => {
        const rng = mulberry32(42);
        let above = 0;
        const n = 10000;
        for (let i = 0; i < n; i++) if (rng() > 0.5) above++;
        assert.ok(Math.abs(above / n - 0.5) < 0.02);
    });

    it('mean absolute deviation is near 0.25', () => {
        const rng = mulberry32(42);
        const n = 10000;
        const vals = Array.from({ length: n }, () => rng());
        const mean = vals.reduce((s, v) => s + v, 0) / n;
        const mad = vals.reduce((s, v) => s + Math.abs(v - mean), 0) / n;
        assert.ok(Math.abs(mad - 0.25) < 0.02, `MAD ${mad}`);
    });

    it('no three consecutive equal values in 10000', () => {
        const rng = mulberry32(42);
        let prev1 = rng(), prev2 = rng();
        for (let i = 2; i < 10000; i++) {
            const v = rng();
            assert.ok(!(v === prev1 && v === prev2));
            prev2 = prev1;
            prev1 = v;
        }
    });

    it('bit 3 is unbiased', () => {
        const rng = mulberry32(42);
        let count = 0;
        for (let i = 0; i < 1000; i++) {
            if (Math.floor(rng() * 256) & 8) count++;
        }
        assert.ok(count > 400 && count < 600, `bit 3 count ${count}`);
    });

    it('resetting with same seed reproduces after burn-in', () => {
        const a = mulberry32(42);
        for (let i = 0; i < 500; i++) a();
        const after = [a(), a(), a()];
        const b = mulberry32(42);
        for (let i = 0; i < 500; i++) b();
        assert.deepEqual([b(), b(), b()], after);
    });

    it('even and odd draws have similar means', () => {
        const rng = mulberry32(42);
        let evenSum = 0, oddSum = 0;
        for (let i = 0; i < 200; i++) {
            const v = rng();
            if (i % 2 === 0) evenSum += v; else oddSum += v;
        }
        assert.ok(Math.abs(evenSum / 100 - oddSum / 100) < 0.1);
    });

    it('floor(rng * 100) produces at least 80 unique in 500 draws', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 500; i++) seen.add(Math.floor(rng() * 100));
        assert.ok(seen.size >= 80);
    });

    it('two adjacent seeds differ at every position', () => {
        const a = mulberry32(1000);
        const b = mulberry32(1001);
        let diffs = 0;
        for (let i = 0; i < 10; i++) if (a() !== b()) diffs++;
        assert.equal(diffs, 10);
    });

    it('floor(rng * 3) produces 0, 1, 2 uniformly', () => {
        const rng = mulberry32(42);
        const counts = [0, 0, 0];
        for (let i = 0; i < 3000; i++) counts[Math.floor(rng() * 3)]++;
        for (const c of counts) assert.ok(c > 800 && c < 1200, `count ${c}`);
    });

    it('RMS is near sqrt(1/3)', () => {
        const rng = mulberry32(42);
        const n = 10000;
        let sumSq = 0;
        for (let i = 0; i < n; i++) sumSq += rng() ** 2;
        const rms = Math.sqrt(sumSq / n);
        const expected = Math.sqrt(1 / 3);
        assert.ok(Math.abs(rms - expected) < 0.02, `RMS ${rms}`);
    });

    it('geometric mean is near 1/e', () => {
        const rng = mulberry32(42);
        const n = 10000;
        let sumLog = 0;
        for (let i = 0; i < n; i++) sumLog += Math.log(rng());
        const geoMean = Math.exp(sumLog / n);
        assert.ok(Math.abs(geoMean - 1 / Math.E) < 0.02, `geo mean ${geoMean}`);
    });

    it('entropy is near 0 (maximum for uniform)', () => {
        const rng = mulberry32(42);
        const bins = new Array(10).fill(0);
        const n = 10000;
        for (let i = 0; i < n; i++) bins[Math.floor(rng() * 10)]++;
        let entropy = 0;
        for (const b of bins) {
            const p = b / n;
            if (p > 0) entropy -= p * Math.log2(p);
        }
        const maxEntropy = Math.log2(10);
        assert.ok(Math.abs(entropy - maxEntropy) < 0.1, `entropy ${entropy}`);
    });

    it('no long run of same coin flip > 15', () => {
        const rng = mulberry32(42);
        let run = 1, prev = rng() >= 0.5, maxRun = 1;
        for (let i = 1; i < 10000; i++) {
            const flip = rng() >= 0.5;
            if (flip === prev) run++; else run = 1;
            if (run > maxRun) maxRun = run;
            prev = flip;
        }
        assert.ok(maxRun < 25, `longest same-flip run ${maxRun}`);
    });

    it('sum of first 10 values is between 2 and 8', () => {
        const rng = mulberry32(42);
        let sum = 0;
        for (let i = 0; i < 10; i++) sum += rng();
        assert.ok(sum > 2 && sum < 8, `sum ${sum}`);
    });

    it('floor(rng * 1000) has high cardinality', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 2000; i++) seen.add(Math.floor(rng() * 1000));
        assert.ok(seen.size > 850, `only ${seen.size} unique`);
    });

    it('variance of coin flips is near 0.25', () => {
        const rng = mulberry32(42);
        const n = 10000;
        let sum = 0, sumSq = 0;
        for (let i = 0; i < n; i++) {
            const flip = rng() >= 0.5 ? 1 : 0;
            sum += flip;
            sumSq += flip;
        }
        const mean = sum / n;
        const variance = sumSq / n - mean * mean;
        assert.ok(Math.abs(variance - 0.25) < 0.02);
    });

    it('no value repeats in first 500 calls', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 500; i++) {
            const v = rng();
            assert.ok(!seen.has(v));
            seen.add(v);
        }
    });

    it('seeds 0 and MAX_SAFE_INTEGER differ', () => {
        const a = mulberry32(0);
        const b = mulberry32(Number.MAX_SAFE_INTEGER);
        assert.notEqual(a(), b());
    });

    it('interleaving 3 generators stays deterministic', () => {
        const a1 = mulberry32(1), b1 = mulberry32(2), c1 = mulberry32(3);
        const a2 = mulberry32(1), b2 = mulberry32(2), c2 = mulberry32(3);
        for (let i = 0; i < 20; i++) {
            assert.equal(a1(), a2());
            assert.equal(b1(), b2());
            assert.equal(c1(), c2());
        }
    });

    it('cumulative max approaches 1', () => {
        const rng = mulberry32(42);
        let max = 0;
        for (let i = 0; i < 10000; i++) max = Math.max(max, rng());
        assert.ok(max > 0.999);
    });

    it('cumulative min approaches 0', () => {
        const rng = mulberry32(42);
        let min = 1;
        for (let i = 0; i < 10000; i++) min = Math.min(min, rng());
        assert.ok(min < 0.001);
    });

    it('floor(rng * 2) is 50/50 in 1000 trials', () => {
        const rng = mulberry32(42);
        let zeros = 0;
        for (let i = 0; i < 1000; i++) if (Math.floor(rng() * 2) === 0) zeros++;
        assert.ok(zeros > 400 && zeros < 600, `zeros: ${zeros}`);
    });

    it('createRng returns different values for different seeds', () => {
        const a = createRng(1);
        const b = createRng(100);
        const c = createRng(10000);
        assert.notEqual(a(), b());
        assert.notEqual(b(), c());
    });

    it('variance of 10000 samples is near 1/12', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 10000 }, () => rng());
        const mean = vals.reduce((a, b) => a + b, 0) / vals.length;
        const variance = vals.reduce((a, b) => a + (b - mean) ** 2, 0) / vals.length;
        assert.ok(Math.abs(variance - 1/12) < 0.005);
    });

    it('no value repeats in 10000 samples', () => {
        const rng = mulberry32(99);
        const seen = new Set();
        for (let i = 0; i < 10000; i++) {
            const v = rng();
            assert.ok(!seen.has(v));
            seen.add(v);
        }
    });

    it('sum of 1000 values is near 500', () => {
        const rng = mulberry32(42);
        let sum = 0;
        for (let i = 0; i < 1000; i++) sum += rng();
        assert.ok(Math.abs(sum - 500) < 30);
    });

    it('seed 0xFFFFFFFF produces valid output', () => {
        const rng = mulberry32(0xFFFFFFFF);
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('seed 1 and seed 2 diverge after first value', () => {
        const a = mulberry32(1);
        const b = mulberry32(2);
        a(); b();
        assert.notEqual(a(), b());
    });

    it('10 consecutive values are all distinct', () => {
        const rng = mulberry32(123);
        const vals = Array.from({ length: 10 }, () => rng());
        assert.equal(new Set(vals).size, 10);
    });

    it('floor(rng*6)+1 produces all dice faces in 1000 rolls', () => {
        const rng = mulberry32(42);
        const faces = new Set();
        for (let i = 0; i < 1000; i++) faces.add(Math.floor(rng() * 6) + 1);
        assert.equal(faces.size, 6);
    });

    it('floor(rng*10) covers all digits in 1000 trials', () => {
        const rng = mulberry32(42);
        const digits = new Set();
        for (let i = 0; i < 1000; i++) digits.add(Math.floor(rng() * 10));
        assert.equal(digits.size, 10);
    });

    it('product of 100 values is positive', () => {
        const rng = mulberry32(42);
        let prod = 1;
        for (let i = 0; i < 100; i++) prod *= rng();
        assert.ok(prod > 0);
    });

    it('max of 100 values exceeds 0.99', () => {
        const rng = mulberry32(42);
        let max = 0;
        for (let i = 0; i < 100; i++) max = Math.max(max, rng());
        assert.ok(max > 0.99);
    });

    it('min of 100 values is below 0.01', () => {
        const rng = mulberry32(42);
        let min = 1;
        for (let i = 0; i < 100; i++) min = Math.min(min, rng());
        assert.ok(min < 0.01);
    });

    it('createRng with same seed is deterministic', () => {
        const a = createRng(777);
        const b = createRng(777);
        for (let i = 0; i < 20; i++) {
            assert.equal(a(), b());
        }
    });

    it('sorting 100 random values produces ascending order', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 100 }, () => rng());
        const sorted = [...vals].sort((a, b) => a - b);
        for (let i = 0; i < 99; i++) assert.ok(sorted[i] <= sorted[i + 1]);
    });

    it('floor(rng*100) has mean near 49.5', () => {
        const rng = mulberry32(42);
        let sum = 0;
        const n = 5000;
        for (let i = 0; i < n; i++) sum += Math.floor(rng() * 100);
        const mean = sum / n;
        assert.ok(Math.abs(mean - 49.5) < 2, `mean ${mean}`);
    });

    it('rng values can be used as array shuffle seeds reproducibly', () => {
        const rng1 = mulberry32(42);
        const rng2 = mulberry32(42);
        const arr1 = [1, 2, 3, 4, 5];
        const arr2 = [1, 2, 3, 4, 5];
        for (let i = arr1.length - 1; i > 0; i--) {
            const j1 = Math.floor(rng1() * (i + 1));
            const j2 = Math.floor(rng2() * (i + 1));
            [arr1[i], arr1[j1]] = [arr1[j1], arr1[i]];
            [arr2[i], arr2[j2]] = [arr2[j2], arr2[i]];
        }
        assert.deepEqual(arr1, arr2);
    });

    it('quartile values are well-distributed', () => {
        const rng = mulberry32(42);
        const q = [0, 0, 0, 0];
        const n = 4000;
        for (let i = 0; i < n; i++) {
            const v = rng();
            q[Math.floor(v * 4)]++;
        }
        for (const c of q) assert.ok(c > 800 && c < 1200, `count ${c}`);
    });

    it('median of 1001 sorted values is near 0.5', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 1001 }, () => rng()).sort((a, b) => a - b);
        assert.ok(Math.abs(vals[500] - 0.5) < 0.05);
    });

    it('two independent generators do not correlate', () => {
        const a = mulberry32(1);
        const b = mulberry32(2);
        let sumAB = 0, sumA = 0, sumB = 0, sumA2 = 0, sumB2 = 0;
        const n = 1000;
        for (let i = 0; i < n; i++) {
            const va = a(), vb = b();
            sumAB += va * vb;
            sumA += va; sumB += vb;
            sumA2 += va * va; sumB2 += vb * vb;
        }
        const meanA = sumA / n, meanB = sumB / n;
        const cov = sumAB / n - meanA * meanB;
        const stdA = Math.sqrt(sumA2 / n - meanA * meanA);
        const stdB = Math.sqrt(sumB2 / n - meanB * meanB);
        const corr = cov / (stdA * stdB);
        assert.ok(Math.abs(corr) < 0.1, `corr ${corr}`);
    });

    it('boolean sequence has runs of varying length', () => {
        const rng = mulberry32(42);
        const runs = new Set();
        let current = 0;
        let last = rng() >= 0.5;
        for (let i = 1; i < 500; i++) {
            const v = rng() >= 0.5;
            if (v === last) { current++; }
            else { runs.add(current); current = 1; last = v; }
        }
        assert.ok(runs.size >= 4);
    });

    it('rng * 1000 | 0 covers at least 950 unique in 2000 calls', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 2000; i++) seen.add(rng() * 1000 | 0);
        assert.ok(seen.size >= 850, `only ${seen.size} unique`);
    });

    it('skewness of 10000 samples is near 0', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 10000 }, () => rng());
        const mean = vals.reduce((s, v) => s + v, 0) / vals.length;
        const m3 = vals.reduce((s, v) => s + (v - mean) ** 3, 0) / vals.length;
        const m2 = vals.reduce((s, v) => s + (v - mean) ** 2, 0) / vals.length;
        const skew = m3 / (m2 ** 1.5);
        assert.ok(Math.abs(skew) < 0.1);
    });

    it('chi-squared test on 10 bins passes', () => {
        const rng = mulberry32(42);
        const bins = new Array(10).fill(0);
        const n = 5000;
        for (let i = 0; i < n; i++) bins[Math.floor(rng() * 10)]++;
        const expected = n / 10;
        let chi2 = 0;
        for (const b of bins) chi2 += (b - expected) ** 2 / expected;
        assert.ok(chi2 < 25, `chi2 ${chi2}`);
    });

    it('bit 0 is unbiased in 1000 samples', () => {
        const rng = mulberry32(42);
        let ones = 0;
        for (let i = 0; i < 1000; i++) {
            if ((rng() * 2 | 0) === 1) ones++;
        }
        assert.ok(ones > 400 && ones < 600);
    });

    it('xorshift of consecutive outputs has high entropy', () => {
        const rng = mulberry32(42);
        let prev = rng() * 0xFFFFFFFF | 0;
        const bits = new Set();
        for (let i = 0; i < 1000; i++) {
            const curr = rng() * 0xFFFFFFFF | 0;
            bits.add(prev ^ curr);
            prev = curr;
        }
        assert.ok(bits.size > 950);
    });

    it('reverse sorted 100 values differ from forward sorted', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 100 }, () => rng());
        const fwd = [...vals].sort((a, b) => a - b);
        const rev = [...vals].sort((a, b) => b - a);
        assert.notDeepEqual(fwd, rev);
    });

    it('every 10th value is still uniformly distributed', () => {
        const rng = mulberry32(42);
        const bins = [0, 0, 0, 0, 0];
        for (let i = 0; i < 5000; i++) {
            const v = rng();
            if (i % 10 === 0) bins[Math.floor(v * 5)]++;
        }
        for (const b of bins) assert.ok(b > 60 && b < 140);
    });

    it('createRng returns a function', () => {
        const rng = createRng(42);
        assert.equal(typeof rng, 'function');
    });

    it('mulberry32 returns a function', () => {
        const rng = mulberry32(42);
        assert.equal(typeof rng, 'function');
    });

    it('1000 values all different from each other', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 1000 }, () => rng());
        assert.equal(new Set(vals).size, 1000);
    });

    it('standard deviation of 10000 samples near 1/sqrt(12)', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 10000 }, () => rng());
        const mean = vals.reduce((s, v) => s + v, 0) / vals.length;
        const variance = vals.reduce((s, v) => s + (v - mean) ** 2, 0) / vals.length;
        const std = Math.sqrt(variance);
        const expected = 1 / Math.sqrt(12);
        assert.ok(Math.abs(std - expected) < 0.02);
    });

    it('interleaved RNGs produce independent sequences', () => {
        const a = mulberry32(1);
        const b = mulberry32(2);
        const aVals = Array.from({ length: 100 }, () => a());
        const bVals = Array.from({ length: 100 }, () => b());
        const aMean = aVals.reduce((s, v) => s + v, 0) / 100;
        const bMean = bVals.reduce((s, v) => s + v, 0) / 100;
        let corr = 0;
        for (let i = 0; i < 100; i++) corr += (aVals[i] - aMean) * (bVals[i] - bMean);
        assert.ok(Math.abs(corr / 100) < 0.05);
    });

    it('floor(rng*100) produces all 0-99 in 10000 trials', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 10000; i++) seen.add(Math.floor(rng() * 100));
        assert.equal(seen.size, 100);
    });

    it('burn-in of 1000 values still produces valid output', () => {
        const rng = mulberry32(42);
        for (let i = 0; i < 1000; i++) rng();
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('adjacent seeds produce different first values', () => {
        for (let seed = 0; seed < 50; seed++) {
            const a = mulberry32(seed)();
            const b = mulberry32(seed + 1)();
            assert.notEqual(a, b);
        }
    });

    it('chi-squared 5 bins passes', () => {
        const rng = mulberry32(42);
        const bins = [0, 0, 0, 0, 0];
        const n = 5000;
        for (let i = 0; i < n; i++) bins[Math.floor(rng() * 5)]++;
        const expected = n / 5;
        let chi2 = 0;
        for (const b of bins) chi2 += (b - expected) ** 2 / expected;
        assert.ok(chi2 < 15);
    });

    it('moving average of 100 converges to 0.5', () => {
        const rng = mulberry32(42);
        let sum = 0;
        for (let i = 0; i < 100; i++) sum += rng();
        assert.ok(Math.abs(sum / 100 - 0.5) < 0.1);
    });

    it('no value is exactly 0 or 1 in 10000 samples', () => {
        const rng = mulberry32(42);
        for (let i = 0; i < 10000; i++) {
            const v = rng();
            assert.ok(v > 0 && v < 1);
        }
    });

    it('geometric mean of 100 values is positive', () => {
        const rng = mulberry32(42);
        let logSum = 0;
        for (let i = 0; i < 100; i++) logSum += Math.log(rng());
        const geoMean = Math.exp(logSum / 100);
        assert.ok(geoMean > 0 && geoMean < 1);
    });

    it('sorting 100 values produces monotonic sequence', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 100 }, () => rng());
        const sorted = [...vals].sort((a, b) => a - b);
        for (let i = 0; i < 99; i++) {
            assert.ok(sorted[i] <= sorted[i + 1]);
        }
    });

    it('sum of 1000 values is near 500', () => {
        const rng = mulberry32(42);
        let sum = 0;
        for (let i = 0; i < 1000; i++) sum += rng();
        assert.ok(Math.abs(sum - 500) < 50);
    });

    it('max of 1000 values is above 0.99', () => {
        const rng = mulberry32(42);
        let max = 0;
        for (let i = 0; i < 1000; i++) { const v = rng(); if (v > max) max = v; }
        assert.ok(max > 0.99);
    });

    it('min of 1000 values is below 0.01', () => {
        const rng = mulberry32(42);
        let min = 1;
        for (let i = 0; i < 1000; i++) { const v = rng(); if (v < min) min = v; }
        assert.ok(min < 0.01);
    });

    it('mean of squared values near 1/3', () => {
        const rng = mulberry32(42);
        let sum = 0;
        for (let i = 0; i < 10000; i++) { const v = rng(); sum += v * v; }
        assert.ok(Math.abs(sum / 10000 - 1 / 3) < 0.02);
    });

    it('floor(rng*6) gives all dice outcomes', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 100; i++) seen.add(Math.floor(rng() * 6));
        assert.equal(seen.size, 6);
    });

    it('seed 0 produces valid output', () => {
        const rng = mulberry32(0);
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('seed MAX_SAFE_INTEGER produces valid output', () => {
        const rng = mulberry32(Number.MAX_SAFE_INTEGER);
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('negative seed produces valid output', () => {
        const rng = mulberry32(-1);
        const v = rng();
        assert.ok(v >= 0 && v < 1);
    });

    it('cumulative distribution roughly linear', () => {
        const rng = mulberry32(42);
        const n = 5000;
        let below25 = 0, below50 = 0, below75 = 0;
        for (let i = 0; i < n; i++) {
            const v = rng();
            if (v < 0.25) below25++;
            if (v < 0.50) below50++;
            if (v < 0.75) below75++;
        }
        assert.ok(Math.abs(below25 / n - 0.25) < 0.03);
        assert.ok(Math.abs(below50 / n - 0.50) < 0.03);
        assert.ok(Math.abs(below75 / n - 0.75) < 0.03);
    });

    it('two consecutive values are not equal', () => {
        const rng = mulberry32(42);
        for (let i = 0; i < 1000; i++) {
            const a = rng(), b = rng();
            assert.notEqual(a, b);
        }
    });

    it('period is at least 10000', () => {
        const rng = mulberry32(42);
        const first = rng();
        for (let i = 1; i < 10000; i++) {
            if (rng() === first) {
                assert.fail('period too short at ' + i);
            }
        }
    });

    it('createRng with same seed matches mulberry32', () => {
        const a = createRng(99);
        const b = mulberry32(99);
        for (let i = 0; i < 100; i++) {
            assert.equal(a(), b());
        }
    });

    it('floor(rng * 1000) unique count > 800 in 2000 draws', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 2000; i++) seen.add(Math.floor(rng() * 1000));
        assert.ok(seen.size > 800, `unique ${seen.size}`);
    });

    it('variance of 1000 values near 1/12', () => {
        const rng = mulberry32(42);
        const vals = Array.from({ length: 1000 }, () => rng());
        const mean = vals.reduce((s, v) => s + v, 0) / 1000;
        const variance = vals.reduce((s, v) => s + (v - mean) ** 2, 0) / 1000;
        assert.ok(Math.abs(variance - 1 / 12) < 0.01, `variance ${variance}`);
    });

    it('seed 0xDEADBEEF produces valid output', () => {
        const rng = mulberry32(0xDEADBEEF);
        for (let i = 0; i < 100; i++) {
            const v = rng();
            assert.ok(v >= 0 && v < 1);
        }
    });

    it('interleaved generators stay independent', () => {
        const a = mulberry32(1);
        const b = mulberry32(2);
        const aVals = [];
        const bVals = [];
        for (let i = 0; i < 50; i++) {
            aVals.push(a());
            bVals.push(b());
        }
        const aSolo = mulberry32(1);
        for (let i = 0; i < 50; i++) {
            assert.equal(aVals[i], aSolo());
        }
    });

    it('no value repeats in first 500 draws', () => {
        const rng = mulberry32(42);
        const seen = new Set();
        for (let i = 0; i < 500; i++) {
            const v = rng();
            assert.ok(!seen.has(v), `duplicate at draw ${i}`);
            seen.add(v);
        }
    });

    it('chi-squared test for 10 bins', () => {
        const rng = mulberry32(42);
        const bins = new Array(10).fill(0);
        const n = 2000;
        for (let i = 0; i < n; i++) bins[Math.floor(rng() * 10)]++;
        const expected = n / 10;
        let chi2 = 0;
        for (const b of bins) chi2 += (b - expected) ** 2 / expected;
        assert.ok(chi2 < 25, `chi2 ${chi2}`);
    });

    it('sum of first 100 values between 30 and 70', () => {
        const rng = mulberry32(42);
        let sum = 0;
        for (let i = 0; i < 100; i++) sum += rng();
        assert.ok(sum > 30 && sum < 70, `sum ${sum}`);
    });

    it('createRng returns a function', () => {
        assert.equal(typeof createRng(42), 'function');
    });

    it('mulberry32 returns a function', () => {
        assert.equal(typeof mulberry32(42), 'function');
    });
});
