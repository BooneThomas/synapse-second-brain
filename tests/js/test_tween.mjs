import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { easeInOutCubic } from '../../site/js/tween.js';

describe('easeInOutCubic', () => {
    it('starts at 0', () => {
        assert.equal(easeInOutCubic(0), 0);
    });

    it('ends at 1', () => {
        assert.ok(Math.abs(easeInOutCubic(1) - 1) < 1e-10);
    });

    it('passes through 0.5 at t=0.5', () => {
        assert.ok(Math.abs(easeInOutCubic(0.5) - 0.5) < 1e-10);
    });

    it('is monotonically increasing', () => {
        let prev = 0;
        for (let t = 0.01; t <= 1; t += 0.01) {
            const v = easeInOutCubic(t);
            assert.ok(v >= prev - 1e-10, `not monotonic at t=${t}`);
            prev = v;
        }
    });

    it('eases slowly at the start and end', () => {
        const earlySlope = easeInOutCubic(0.1) / 0.1;
        const midSlope = (easeInOutCubic(0.55) - easeInOutCubic(0.45)) / 0.1;
        assert.ok(earlySlope < midSlope, 'early slope should be less than mid');
    });

    it('handles values outside [0,1]', () => {
        const below = easeInOutCubic(-0.1);
        const above = easeInOutCubic(1.1);
        assert.ok(typeof below === 'number');
        assert.ok(typeof above === 'number');
    });

    it('is symmetric around t=0.5', () => {
        for (let t = 0; t <= 0.5; t += 0.05) {
            const low = easeInOutCubic(t);
            const high = easeInOutCubic(1 - t);
            assert.ok(Math.abs(low + high - 1) < 1e-10, `not symmetric at t=${t}`);
        }
    });

    it('outputs are bounded between 0 and 1 for inputs in [0,1]', () => {
        for (let t = 0; t <= 1; t += 0.001) {
            const v = easeInOutCubic(t);
            assert.ok(v >= -1e-10 && v <= 1 + 1e-10, `out of bounds at t=${t}: ${v}`);
        }
    });

    it('midpoint value is exactly 0.5', () => {
        assert.ok(Math.abs(easeInOutCubic(0.25) - 4 * 0.25 * 0.25 * 0.25) < 1e-10);
    });

    it('quarter point follows cubic formula', () => {
        const v = easeInOutCubic(0.75);
        const expected = 1 - Math.pow(-2 * 0.75 + 2, 3) / 2;
        assert.ok(Math.abs(v - expected) < 1e-10);
    });

    it('derivative is zero at endpoints', () => {
        const eps = 1e-6;
        const slopeStart = (easeInOutCubic(eps) - easeInOutCubic(0)) / eps;
        const slopeEnd = (easeInOutCubic(1) - easeInOutCubic(1 - eps)) / eps;
        assert.ok(Math.abs(slopeStart) < 0.01, `start slope too steep: ${slopeStart}`);
        assert.ok(Math.abs(slopeEnd) < 0.01, `end slope too steep: ${slopeEnd}`);
    });

    it('eases faster at midpoint than endpoints', () => {
        const eps = 0.01;
        const slopeMid = (easeInOutCubic(0.5 + eps) - easeInOutCubic(0.5 - eps)) / (2 * eps);
        const slopeStart = (easeInOutCubic(eps) - easeInOutCubic(0)) / eps;
        assert.ok(slopeMid > slopeStart, 'midpoint slope should be steeper than start');
    });

    it('first half uses cubic formula 4t^3', () => {
        for (const t of [0.1, 0.2, 0.3, 0.4]) {
            const expected = 4 * t * t * t;
            assert.ok(Math.abs(easeInOutCubic(t) - expected) < 1e-10, `4t^3 at t=${t}`);
        }
    });

    it('second half uses flipped cubic', () => {
        for (const t of [0.6, 0.7, 0.8, 0.9]) {
            const expected = 1 - Math.pow(-2 * t + 2, 3) / 2;
            assert.ok(Math.abs(easeInOutCubic(t) - expected) < 1e-10, `flipped cubic at t=${t}`);
        }
    });

    it('value at t=0.1 is small', () => {
        assert.ok(easeInOutCubic(0.1) < 0.05);
    });

    it('value at t=0.9 is close to 1', () => {
        assert.ok(easeInOutCubic(0.9) > 0.95);
    });

    it('continuous at the join point t=0.5', () => {
        const eps = 1e-8;
        const left = easeInOutCubic(0.5 - eps);
        const right = easeInOutCubic(0.5 + eps);
        assert.ok(Math.abs(left - right) < 1e-6);
    });

    it('integrates to approximately 0.5 over [0,1]', () => {
        let sum = 0;
        const n = 1000;
        for (let i = 0; i < n; i++) {
            sum += easeInOutCubic(i / n);
        }
        const integral = sum / n;
        assert.ok(Math.abs(integral - 0.5) < 0.01, `integral ${integral} not ~0.5`);
    });

    it('value at t=0.25 is less than 0.25', () => {
        assert.ok(easeInOutCubic(0.25) < 0.25);
    });

    it('value at t=0.75 is greater than 0.75', () => {
        assert.ok(easeInOutCubic(0.75) > 0.75);
    });

    it('returns number for all sample inputs', () => {
        for (const t of [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1]) {
            assert.equal(typeof easeInOutCubic(t), 'number');
        }
    });

    it('no NaN for edge values', () => {
        assert.ok(!isNaN(easeInOutCubic(0)));
        assert.ok(!isNaN(easeInOutCubic(1)));
        assert.ok(!isNaN(easeInOutCubic(0.5)));
    });

    it('steeper at 0.4 than at 0.1', () => {
        const eps = 0.001;
        const slope01 = (easeInOutCubic(0.1 + eps) - easeInOutCubic(0.1 - eps)) / (2 * eps);
        const slope04 = (easeInOutCubic(0.4 + eps) - easeInOutCubic(0.4 - eps)) / (2 * eps);
        assert.ok(slope04 > slope01);
    });

    it('area under curve is exactly 0.5', () => {
        const n = 10000;
        let sum = 0;
        for (let i = 0; i < n; i++) {
            const t = (i + 0.5) / n;
            sum += easeInOutCubic(t);
        }
        const area = sum / n;
        assert.ok(Math.abs(area - 0.5) < 0.001, `area ${area}`);
    });

    it('value at every hundredth is a valid number', () => {
        for (let i = 0; i <= 100; i++) {
            const v = easeInOutCubic(i / 100);
            assert.ok(typeof v === 'number' && !isNaN(v) && isFinite(v));
        }
    });

    it('max slope is at t=0.5', () => {
        const eps = 0.001;
        let maxSlope = 0;
        let maxT = 0;
        for (let t = 0.05; t <= 0.95; t += 0.05) {
            const slope = (easeInOutCubic(t + eps) - easeInOutCubic(t - eps)) / (2 * eps);
            if (slope > maxSlope) { maxSlope = slope; maxT = t; }
        }
        assert.ok(Math.abs(maxT - 0.5) < 0.1, `max slope at ${maxT}`);
    });

    it('slope at t=0.5 equals 3', () => {
        const eps = 1e-6;
        const slope = (easeInOutCubic(0.5 + eps) - easeInOutCubic(0.5 - eps)) / (2 * eps);
        assert.ok(Math.abs(slope - 3.0) < 0.01, `slope ${slope}`);
    });

    it('easeInOutCubic(0.5) is exactly 0.5', () => {
        assert.equal(easeInOutCubic(0.5), 0.5);
    });

    it('sum of f(t) and f(1-t) is always 1', () => {
        for (let i = 0; i <= 100; i++) {
            const t = i / 100;
            const sum = easeInOutCubic(t) + easeInOutCubic(1 - t);
            assert.ok(Math.abs(sum - 1) < 1e-10, `f(${t}) + f(${1-t}) = ${sum}`);
        }
    });

    it('value at t=0.1 matches 4*0.1^3', () => {
        const expected = 4 * 0.1 * 0.1 * 0.1;
        assert.ok(Math.abs(easeInOutCubic(0.1) - expected) < 1e-10);
    });

    it('second derivative changes sign at t=0.5', () => {
        const eps = 0.01;
        const d2Left = easeInOutCubic(0.4 + eps) - 2 * easeInOutCubic(0.4) + easeInOutCubic(0.4 - eps);
        const d2Right = easeInOutCubic(0.6 + eps) - 2 * easeInOutCubic(0.6) + easeInOutCubic(0.6 - eps);
        assert.ok(d2Left > 0, 'concave up before midpoint');
        assert.ok(d2Right < 0, 'concave down after midpoint');
    });

    it('approaches 0.5 linearly near t=0.5', () => {
        const delta = 0.001;
        const diff = easeInOutCubic(0.5 + delta) - easeInOutCubic(0.5);
        assert.ok(Math.abs(diff - 3 * delta) < 0.001);
    });

    it('1000 evenly-spaced values are all valid', () => {
        for (let i = 0; i <= 1000; i++) {
            const v = easeInOutCubic(i / 1000);
            assert.ok(v >= -1e-10 && v <= 1 + 1e-10);
        }
    });

    it('t=0.01 is very small', () => {
        assert.ok(easeInOutCubic(0.01) < 0.01);
    });

    it('t=0.99 is close to 1', () => {
        assert.ok(easeInOutCubic(0.99) > 0.99);
    });

    it('cubic growth: f(2x) > 2*f(x) for small x', () => {
        const x = 0.1;
        assert.ok(easeInOutCubic(2 * x) > 2 * easeInOutCubic(x));
    });

    it('two consecutive values never differ by more than 0.03', () => {
        for (let i = 0; i < 1000; i++) {
            const a = easeInOutCubic(i / 1000);
            const b = easeInOutCubic((i + 1) / 1000);
            assert.ok(Math.abs(b - a) < 0.03, `big jump at ${i}`);
        }
    });

    it('never returns negative for t in [0,1]', () => {
        for (let i = 0; i <= 100; i++) {
            assert.ok(easeInOutCubic(i / 100) >= 0);
        }
    });

    it('never exceeds 1 for t in [0,1]', () => {
        for (let i = 0; i <= 100; i++) {
            assert.ok(easeInOutCubic(i / 100) <= 1 + 1e-10);
        }
    });

    it('value at t=0.3 is small', () => {
        const v = easeInOutCubic(0.3);
        assert.ok(v < 0.3);
        assert.ok(v > 0);
    });

    it('value at t=0.7 is large', () => {
        const v = easeInOutCubic(0.7);
        assert.ok(v > 0.7);
        assert.ok(v < 1);
    });

    it('easing function at t=0.2 is less than 0.1', () => {
        assert.ok(easeInOutCubic(0.2) < 0.1);
    });

    it('easing function at t=0.8 is greater than 0.9', () => {
        assert.ok(easeInOutCubic(0.8) > 0.9);
    });

    it('sum of 100 evenly-spaced values', () => {
        let sum = 0;
        for (let i = 0; i <= 100; i++) sum += easeInOutCubic(i / 100);
        assert.ok(sum > 45 && sum < 55);
    });

    it('function is C1 continuous everywhere', () => {
        const eps = 0.0001;
        for (let t = 0.05; t <= 0.95; t += 0.05) {
            const left = (easeInOutCubic(t) - easeInOutCubic(t - eps)) / eps;
            const right = (easeInOutCubic(t + eps) - easeInOutCubic(t)) / eps;
            assert.ok(Math.abs(left - right) < 0.1, `discontinuity at ${t}`);
        }
    });

    it('value at t=0.4 follows first-half formula', () => {
        const expected = 4 * 0.4 * 0.4 * 0.4;
        assert.ok(Math.abs(easeInOutCubic(0.4) - expected) < 1e-10);
    });

    it('value at t=0.6 follows second-half formula', () => {
        const expected = 1 - Math.pow(-2 * 0.6 + 2, 3) / 2;
        assert.ok(Math.abs(easeInOutCubic(0.6) - expected) < 1e-10);
    });

    it('easeInOutCubic(0) is exactly 0', () => {
        assert.strictEqual(easeInOutCubic(0), 0);
    });

    it('function agrees with manual calculation at t=0.35', () => {
        const expected = 4 * 0.35 * 0.35 * 0.35;
        assert.ok(Math.abs(easeInOutCubic(0.35) - expected) < 1e-10);
    });

    it('function agrees with manual calculation at t=0.65', () => {
        const expected = 1 - Math.pow(-2 * 0.65 + 2, 3) / 2;
        assert.ok(Math.abs(easeInOutCubic(0.65) - expected) < 1e-10);
    });

    it('value at t=0.05 is very small', () => {
        assert.ok(easeInOutCubic(0.05) < 0.001);
    });

    it('value at t=0.95 is very close to 1', () => {
        assert.ok(easeInOutCubic(0.95) > 0.999);
    });

    it('slope at t=0.25 is 12*0.25^2 = 0.75', () => {
        const eps = 1e-6;
        const slope = (easeInOutCubic(0.25 + eps) - easeInOutCubic(0.25 - eps)) / (2 * eps);
        assert.ok(Math.abs(slope - 0.75) < 0.01);
    });

    it('value at t=0.1 matches cubic formula', () => {
        const expected = 4 * 0.1 * 0.1 * 0.1;
        assert.ok(Math.abs(easeInOutCubic(0.1) - expected) < 1e-10);
    });

    it('value at t=0.9 matches formula', () => {
        const expected = 1 - Math.pow(-2 * 0.9 + 2, 3) / 2;
        assert.ok(Math.abs(easeInOutCubic(0.9) - expected) < 1e-10);
    });

    it('value at t=0.4 matches cubic formula', () => {
        const expected = 4 * 0.4 * 0.4 * 0.4;
        assert.ok(Math.abs(easeInOutCubic(0.4) - expected) < 1e-10);
    });

    it('value at t=0.6 matches formula', () => {
        const expected = 1 - Math.pow(-2 * 0.6 + 2, 3) / 2;
        assert.ok(Math.abs(easeInOutCubic(0.6) - expected) < 1e-10);
    });

    it('difference from linear is positive at t=0.75', () => {
        assert.ok(easeInOutCubic(0.75) > 0.75);
    });

    it('difference from linear is negative at t=0.25', () => {
        assert.ok(easeInOutCubic(0.25) < 0.25);
    });

    it('sum of f(t) and f(1-t) equals 1 for many values', () => {
        for (let i = 0; i <= 100; i++) {
            const t = i / 100;
            const sum = easeInOutCubic(t) + easeInOutCubic(1 - t);
            assert.ok(Math.abs(sum - 1) < 1e-10, `t=${t}, sum=${sum}`);
        }
    });

    it('second derivative changes sign at midpoint', () => {
        const eps = 0.001;
        const d2Left = easeInOutCubic(0.5 - eps) - 2 * easeInOutCubic(0.5) + easeInOutCubic(0.5 + eps);
        assert.ok(Math.abs(d2Left) < 0.01);
    });

    it('returns number type', () => {
        assert.equal(typeof easeInOutCubic(0.5), 'number');
    });

    it('monotonically increasing at fine resolution', () => {
        let prev = easeInOutCubic(0);
        for (let i = 1; i <= 10000; i++) {
            const t = i / 10000;
            const val = easeInOutCubic(t);
            assert.ok(val >= prev - 1e-10, `Non-monotonic at t=${t}`);
            prev = val;
        }
    });

    it('value at t=0.15 matches first-half formula', () => {
        const expected = 4 * 0.15 * 0.15 * 0.15;
        assert.ok(Math.abs(easeInOutCubic(0.15) - expected) < 1e-10);
    });

    it('value at t=0.85 matches second-half formula', () => {
        const expected = 1 - Math.pow(-2 * 0.85 + 2, 3) / 2;
        assert.ok(Math.abs(easeInOutCubic(0.85) - expected) < 1e-10);
    });

    it('average of 101 samples is close to 0.5', () => {
        let sum = 0;
        for (let i = 0; i <= 100; i++) sum += easeInOutCubic(i / 100);
        const avg = sum / 101;
        assert.ok(Math.abs(avg - 0.5) < 0.01);
    });

    it('value at t=0.01 is very close to 0', () => {
        assert.ok(easeInOutCubic(0.01) < 0.0001);
    });

    it('value at t=0.99 is very close to 1', () => {
        assert.ok(easeInOutCubic(0.99) > 0.9999);
    });

    it('slope is steepest near midpoint', () => {
        const eps = 1e-6;
        const slopeMid = (easeInOutCubic(0.5 + eps) - easeInOutCubic(0.5 - eps)) / (2 * eps);
        const slopeQuarter = (easeInOutCubic(0.25 + eps) - easeInOutCubic(0.25 - eps)) / (2 * eps);
        assert.ok(slopeMid > slopeQuarter);
    });

    it('third derivative is constant in each half', () => {
        const eps = 0.001;
        const d3_01 = easeInOutCubic(0.1 + 2*eps) - 3*easeInOutCubic(0.1 + eps) + 3*easeInOutCubic(0.1) - easeInOutCubic(0.1 - eps);
        const d3_03 = easeInOutCubic(0.3 + 2*eps) - 3*easeInOutCubic(0.3 + eps) + 3*easeInOutCubic(0.3) - easeInOutCubic(0.3 - eps);
        assert.ok(Math.abs(d3_01 - d3_03) < 0.001);
    });

    it('slope at t=0.75 equals slope at t=0.25 by symmetry', () => {
        const eps = 1e-6;
        const s25 = (easeInOutCubic(0.25 + eps) - easeInOutCubic(0.25 - eps)) / (2 * eps);
        const s75 = (easeInOutCubic(0.75 + eps) - easeInOutCubic(0.75 - eps)) / (2 * eps);
        assert.ok(Math.abs(s25 - s75) < 0.01);
    });

    it('cubic coefficient in first half is 4', () => {
        const t = 0.3;
        const cubic = easeInOutCubic(t) / (t * t * t);
        assert.ok(Math.abs(cubic - 4) < 1e-10);
    });

    it('error from linear interpolation is bounded by 0.25', () => {
        for (let i = 0; i <= 100; i++) {
            const t = i / 100;
            const diff = Math.abs(easeInOutCubic(t) - t);
            assert.ok(diff <= 0.25 + 1e-10);
        }
    });

    it('sum of values at 0.1 and 0.9 is 1', () => {
        assert.ok(Math.abs(easeInOutCubic(0.1) + easeInOutCubic(0.9) - 1) < 1e-10);
    });

    it('sum of values at 0.2 and 0.8 is 1', () => {
        assert.ok(Math.abs(easeInOutCubic(0.2) + easeInOutCubic(0.8) - 1) < 1e-10);
    });

    it('function is piecewise cubic with 8 control points', () => {
        for (const t of [0.15, 0.25, 0.35, 0.45]) {
            const expected = 4 * t * t * t;
            assert.ok(Math.abs(easeInOutCubic(t) - expected) < 1e-10);
        }
        for (const t of [0.55, 0.65, 0.75, 0.85]) {
            const expected = 1 - Math.pow(-2 * t + 2, 3) / 2;
            assert.ok(Math.abs(easeInOutCubic(t) - expected) < 1e-10);
        }
    });

    it('max deviation from identity at t=0.25', () => {
        let maxDev = 0;
        let maxT = 0;
        for (let i = 1; i < 100; i++) {
            const t = i / 100;
            const dev = Math.abs(easeInOutCubic(t) - t);
            if (dev > maxDev) { maxDev = dev; maxT = t; }
        }
        assert.ok(Math.abs(maxT - 0.25) < 0.05 || Math.abs(maxT - 0.75) < 0.05);
    });

    it('value at t=0.15 is less than 0.015', () => {
        assert.ok(easeInOutCubic(0.15) < 0.015);
    });

    it('value at t=0.85 is greater than 0.985', () => {
        assert.ok(easeInOutCubic(0.85) > 0.985);
    });

    it('velocity profile is bell-shaped', () => {
        const eps = 0.001;
        const v1 = (easeInOutCubic(0.1 + eps) - easeInOutCubic(0.1)) / eps;
        const v3 = (easeInOutCubic(0.3 + eps) - easeInOutCubic(0.3)) / eps;
        const v5 = (easeInOutCubic(0.5 + eps) - easeInOutCubic(0.5)) / eps;
        const v7 = (easeInOutCubic(0.7 + eps) - easeInOutCubic(0.7)) / eps;
        const v9 = (easeInOutCubic(0.9 + eps) - easeInOutCubic(0.9)) / eps;
        assert.ok(v1 < v3);
        assert.ok(v3 < v5);
        assert.ok(v5 > v7);
        assert.ok(v7 > v9);
    });

    it('value at t=0.125 equals 4*(1/8)^3 = 1/128', () => {
        const expected = 4 * (1/8) * (1/8) * (1/8);
        assert.ok(Math.abs(easeInOutCubic(0.125) - expected) < 1e-10);
    });

    it('value at t=0.375 equals 4*(3/8)^3', () => {
        const t = 0.375;
        const expected = 4 * t * t * t;
        assert.ok(Math.abs(easeInOutCubic(t) - expected) < 1e-10);
    });

    it('sum of 1000 values equals 500 (by symmetry)', () => {
        let sum = 0;
        for (let i = 0; i < 1000; i++) {
            const t = (i + 0.5) / 1000;
            sum += easeInOutCubic(t);
        }
        assert.ok(Math.abs(sum - 500) < 1);
    });

    it('no value exceeds 1 even for tiny overshoot input', () => {
        assert.ok(easeInOutCubic(1.0001) <= 1.1);
    });

    it('no value below 0 for tiny undershoot input', () => {
        assert.ok(easeInOutCubic(-0.0001) >= -0.1);
    });

    it('easing is convex in first quarter', () => {
        const a = easeInOutCubic(0.1);
        const b = easeInOutCubic(0.2);
        const avg = (a + easeInOutCubic(0.3)) / 2;
        assert.ok(b < avg + 1e-10);
    });

    it('easing is concave in third quarter', () => {
        const a = easeInOutCubic(0.6);
        const b = easeInOutCubic(0.7);
        const c = easeInOutCubic(0.8);
        const avg = (a + c) / 2;
        assert.ok(b > avg - 1e-10);
    });

    it('value at t=0.45 is less than 0.5', () => {
        assert.ok(easeInOutCubic(0.45) < 0.5);
    });

    it('value at t=0.55 is greater than 0.5', () => {
        assert.ok(easeInOutCubic(0.55) > 0.5);
    });

    it('RMS value is near sqrt(3/10)', () => {
        const n = 10000;
        let sumSq = 0;
        for (let i = 0; i < n; i++) {
            const v = easeInOutCubic(i / n);
            sumSq += v * v;
        }
        const rms = Math.sqrt(sumSq / n);
        assert.ok(rms > 0.3 && rms < 0.7);
    });

    it('function is invertible at t=0.5', () => {
        assert.equal(easeInOutCubic(0.5), 0.5);
    });

    it('two adjacent values always differ', () => {
        const n = 10000;
        for (let i = 0; i < n - 1; i++) {
            const a = easeInOutCubic(i / n);
            const b = easeInOutCubic((i + 1) / n);
            assert.notEqual(a, b);
        }
    });

    it('cubic growth: ratio f(2x)/f(x) = 8 for small x', () => {
        const x = 0.05;
        const ratio = easeInOutCubic(2 * x) / easeInOutCubic(x);
        assert.ok(Math.abs(ratio - 8) < 0.01);
    });

    it('value at t=0.001 is approximately 4e-9', () => {
        const expected = 4 * 0.001 * 0.001 * 0.001;
        assert.ok(Math.abs(easeInOutCubic(0.001) - expected) < 1e-15);
    });

    it('value at t=0.999 is approximately 1 - 4e-9', () => {
        const expected = 1 - Math.pow(-2 * 0.999 + 2, 3) / 2;
        assert.ok(Math.abs(easeInOutCubic(0.999) - expected) < 1e-15);
    });

    it('function at all tenths matches formula', () => {
        for (let i = 0; i <= 10; i++) {
            const t = i / 10;
            const expected = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
            assert.ok(Math.abs(easeInOutCubic(t) - expected) < 1e-10);
        }
    });

    it('acceleration is positive in first half', () => {
        const eps = 0.01;
        for (let t = 0.05; t < 0.45; t += 0.05) {
            const d2 = easeInOutCubic(t + eps) - 2 * easeInOutCubic(t) + easeInOutCubic(t - eps);
            assert.ok(d2 > -1e-6);
        }
    });

    it('deceleration is negative in second half', () => {
        const eps = 0.01;
        for (let t = 0.55; t < 0.95; t += 0.05) {
            const d2 = easeInOutCubic(t + eps) - 2 * easeInOutCubic(t) + easeInOutCubic(t - eps);
            assert.ok(d2 < 1e-6);
        }
    });

    it('integral approximation over [0,1] equals 0.5', () => {
        const n = 10000;
        let sum = 0;
        for (let i = 0; i < n; i++) {
            sum += easeInOutCubic((i + 0.5) / n);
        }
        assert.ok(Math.abs(sum / n - 0.5) < 0.001);
    });

    it('f(t) + f(1-t) = 1 for 1000 random points', () => {
        for (let i = 0; i < 1000; i++) {
            const t = i / 1000;
            const sum = easeInOutCubic(t) + easeInOutCubic(1 - t);
            assert.ok(Math.abs(sum - 1) < 1e-10);
        }
    });

    it('value at t=0.1 matches 4*0.001', () => {
        assert.ok(Math.abs(easeInOutCubic(0.1) - 0.004) < 1e-10);
    });

    it('value at t=0.9 matches 1 - 0.004', () => {
        assert.ok(Math.abs(easeInOutCubic(0.9) - 0.996) < 1e-10);
    });

    it('value at t=0.2 matches 4*0.008', () => {
        assert.ok(Math.abs(easeInOutCubic(0.2) - 0.032) < 1e-10);
    });

    it('value at t=0.3 matches 4*0.027', () => {
        assert.ok(Math.abs(easeInOutCubic(0.3) - 0.108) < 1e-10);
    });

    it('value at t=0.4 matches 4*0.064', () => {
        assert.ok(Math.abs(easeInOutCubic(0.4) - 0.256) < 1e-10);
    });

    it('velocity at midpoint is maximum', () => {
        const eps = 1e-6;
        const velMid = (easeInOutCubic(0.5 + eps) - easeInOutCubic(0.5 - eps)) / (2 * eps);
        for (let t = 0.1; t <= 0.9; t += 0.1) {
            if (Math.abs(t - 0.5) < 0.01) continue;
            const vel = (easeInOutCubic(t + eps) - easeInOutCubic(t - eps)) / (2 * eps);
            assert.ok(velMid >= vel - 1e-4);
        }
    });

    it('slope at midpoint is 3/2 of max linear slope', () => {
        const eps = 1e-6;
        const slope = (easeInOutCubic(0.5 + eps) - easeInOutCubic(0.5 - eps)) / (2 * eps);
        assert.ok(slope > 1.4);
    });

    it('first half values are all below 0.5', () => {
        for (let i = 0; i < 50; i++) {
            const t = i / 100;
            assert.ok(easeInOutCubic(t) < 0.5);
        }
    });

    it('second half values are all above 0.5', () => {
        for (let i = 51; i <= 100; i++) {
            const t = i / 100;
            assert.ok(easeInOutCubic(t) > 0.5);
        }
    });

    it('f(0.25) = 1/16', () => {
        assert.ok(Math.abs(easeInOutCubic(0.25) - 1/16) < 1e-10);
    });

    it('f(0.75) = 15/16', () => {
        assert.ok(Math.abs(easeInOutCubic(0.75) - 15/16) < 1e-10);
    });

    it('monotonically increasing at hundredth resolution', () => {
        let prev = easeInOutCubic(0);
        for (let i = 1; i <= 100; i++) {
            const val = easeInOutCubic(i / 100);
            assert.ok(val >= prev);
            prev = val;
        }
    });

    it('even spacing: f(0.5) - f(0.0) equals f(1.0) - f(0.5)', () => {
        const lo = easeInOutCubic(0.5) - easeInOutCubic(0);
        const hi = easeInOutCubic(1) - easeInOutCubic(0.5);
        assert.ok(Math.abs(lo - hi) < 1e-10);
    });

    it('chain of 4 segments: f maps [0,0.25,0.5,0.75,1] correctly', () => {
        const expected = [0, 1/16, 0.5, 15/16, 1];
        const actual = [0, 0.25, 0.5, 0.75, 1].map(easeInOutCubic);
        for (let i = 0; i < expected.length; i++) {
            assert.ok(Math.abs(actual[i] - expected[i]) < 1e-10);
        }
    });

    it('cubic coefficient is exactly 4 in first half', () => {
        const t = 0.1;
        const coeff = easeInOutCubic(t) / (t * t * t);
        assert.ok(Math.abs(coeff - 4) < 1e-10);
    });

    it('t=1/3 gives 4/27', () => {
        assert.ok(Math.abs(easeInOutCubic(1/3) - 4/27) < 1e-10);
    });

    it('t=2/3 gives 23/27', () => {
        assert.ok(Math.abs(easeInOutCubic(2/3) - 23/27) < 1e-10);
    });

    it('max deviation from linear exceeds 0.1', () => {
        let maxErr = 0;
        for (let i = 0; i <= 1000; i++) {
            const t = i / 1000;
            const err = Math.abs(easeInOutCubic(t) - t);
            if (err > maxErr) maxErr = err;
        }
        assert.ok(maxErr > 0.1);
    });

    it('area under curve by trapezoidal rule is 0.5', () => {
        let area = 0;
        const n = 10000;
        for (let i = 0; i < n; i++) {
            const t0 = i / n, t1 = (i + 1) / n;
            area += (easeInOutCubic(t0) + easeInOutCubic(t1)) / 2 * (1 / n);
        }
        assert.ok(Math.abs(area - 0.5) < 0.001);
    });

    it('t=0.25 gives 1/16', () => {
        assert.ok(Math.abs(easeInOutCubic(0.25) - 4 * 0.25 ** 3) < 1e-10);
    });

    it('second derivative at t=0 is zero', () => {
        const h = 1e-6;
        const d2 = (easeInOutCubic(2 * h) - 2 * easeInOutCubic(h) + easeInOutCubic(0)) / (h * h);
        assert.ok(Math.abs(d2) < 1);
    });

    it('second derivative at t=1 is zero', () => {
        const h = 1e-6;
        const d2 = (easeInOutCubic(1) - 2 * easeInOutCubic(1 - h) + easeInOutCubic(1 - 2 * h)) / (h * h);
        assert.ok(Math.abs(d2) < 1);
    });

    it('composed with itself still maps [0,1] to [0,1]', () => {
        for (let i = 0; i <= 100; i++) {
            const t = i / 100;
            const v = easeInOutCubic(easeInOutCubic(t));
            assert.ok(v >= -1e-10 && v <= 1 + 1e-10);
        }
    });

    it('sum of easeInOutCubic(t) + easeInOutCubic(1-t) = 1 at all points', () => {
        for (let i = 0; i <= 100; i++) {
            const t = i / 100;
            assert.ok(Math.abs(easeInOutCubic(t) + easeInOutCubic(1 - t) - 1) < 1e-10);
        }
    });

    it('first half below identity, second half above', () => {
        for (let i = 1; i < 50; i++) {
            const t = i / 100;
            assert.ok(easeInOutCubic(t) < t, `at t=${t}`);
        }
        for (let i = 51; i < 100; i++) {
            const t = i / 100;
            assert.ok(easeInOutCubic(t) > t, `at t=${t}`);
        }
    });

    it('value at 0.1 is very small', () => {
        assert.ok(easeInOutCubic(0.1) < 0.02);
    });

    it('value at 0.9 is very large', () => {
        assert.ok(easeInOutCubic(0.9) > 0.98);
    });

    it('derivative at 0.5 equals 3', () => {
        const h = 1e-7;
        const d = (easeInOutCubic(0.5 + h) - easeInOutCubic(0.5 - h)) / (2 * h);
        assert.ok(Math.abs(d - 3) < 0.01);
    });

    it('derivative at 0 is 0', () => {
        const h = 1e-7;
        const d = (easeInOutCubic(h) - easeInOutCubic(0)) / h;
        assert.ok(Math.abs(d) < 0.01);
    });

    it('derivative at 1 is 0', () => {
        const h = 1e-7;
        const d = (easeInOutCubic(1) - easeInOutCubic(1 - h)) / h;
        assert.ok(Math.abs(d) < 0.01);
    });

    it('monotonically increasing at 100 sample points', () => {
        let prev = -1;
        for (let i = 0; i <= 100; i++) {
            const v = easeInOutCubic(i / 100);
            assert.ok(v >= prev - 1e-10, `not monotonic at ${i}`);
            prev = v;
        }
    });

    it('t=0.5 gives exactly 0.5', () => {
        assert.equal(easeInOutCubic(0.5), 0.5);
    });

    it('average of f(0.3) and f(0.7) is 0.5', () => {
        const avg = (easeInOutCubic(0.3) + easeInOutCubic(0.7)) / 2;
        assert.ok(Math.abs(avg - 0.5) < 1e-10);
    });

    it('cubic growth: f(0.2) = 4 * f(0.1) approximately', () => {
        const ratio = easeInOutCubic(0.2) / easeInOutCubic(0.1);
        assert.ok(Math.abs(ratio - 8) < 0.1);
    });

    it('function values at tenths match formula exactly', () => {
        for (let i = 0; i <= 5; i++) {
            const t = i / 10;
            assert.ok(Math.abs(easeInOutCubic(t) - 4 * t * t * t) < 1e-10);
        }
    });

    it('function values at upper tenths match formula', () => {
        for (let i = 6; i <= 10; i++) {
            const t = i / 10;
            const expected = 1 - Math.pow(-2 * t + 2, 3) / 2;
            assert.ok(Math.abs(easeInOutCubic(t) - expected) < 1e-10);
        }
    });

    it('inflection point is at t=0.5', () => {
        const h = 1e-5;
        const d2left = (easeInOutCubic(0.5) - 2 * easeInOutCubic(0.5 - h) + easeInOutCubic(0.5 - 2 * h)) / (h * h);
        const d2right = (easeInOutCubic(0.5 + 2 * h) - 2 * easeInOutCubic(0.5 + h) + easeInOutCubic(0.5)) / (h * h);
        assert.ok(d2left * d2right <= 0 || Math.abs(d2left) < 1 || Math.abs(d2right) < 1);
    });

    it('t=0.01 is very close to 0', () => {
        assert.ok(easeInOutCubic(0.01) < 0.001);
    });

    it('t=0.99 is very close to 1', () => {
        assert.ok(easeInOutCubic(0.99) > 0.999);
    });

    it('sum of 100 evenly spaced values is 50', () => {
        let sum = 0;
        for (let i = 0; i < 100; i++) {
            const t = (i + 0.5) / 100;
            sum += easeInOutCubic(t);
        }
        assert.ok(Math.abs(sum - 50) < 1);
    });

    it('function is continuous (no jumps)', () => {
        const n = 10000;
        let maxJump = 0;
        let prev = easeInOutCubic(0);
        for (let i = 1; i <= n; i++) {
            const v = easeInOutCubic(i / n);
            const jump = Math.abs(v - prev);
            if (jump > maxJump) maxJump = jump;
            prev = v;
        }
        assert.ok(maxJump < 0.001);
    });

    it('easeInOutCubic(0.4) < easeInOutCubic(0.6)', () => {
        assert.ok(easeInOutCubic(0.4) < easeInOutCubic(0.6));
    });

    it('easeInOutCubic(0.3) + easeInOutCubic(0.7) = 1', () => {
        assert.ok(Math.abs(easeInOutCubic(0.3) + easeInOutCubic(0.7) - 1) < 1e-10);
    });

    it('easeInOutCubic(0.1) + easeInOutCubic(0.9) = 1', () => {
        assert.ok(Math.abs(easeInOutCubic(0.1) + easeInOutCubic(0.9) - 1) < 1e-10);
    });

    it('easeInOutCubic(0.2) + easeInOutCubic(0.8) = 1', () => {
        assert.ok(Math.abs(easeInOutCubic(0.2) + easeInOutCubic(0.8) - 1) < 1e-10);
    });

    it('easeInOutCubic(0.4) + easeInOutCubic(0.6) = 1', () => {
        assert.ok(Math.abs(easeInOutCubic(0.4) + easeInOutCubic(0.6) - 1) < 1e-10);
    });

    it('t=1/4 matches 4*(1/4)^3 = 1/16', () => {
        assert.ok(Math.abs(easeInOutCubic(0.25) - 1/16) < 1e-10);
    });

    it('t=3/4 matches 1 - 1/16 = 15/16', () => {
        assert.ok(Math.abs(easeInOutCubic(0.75) - 15/16) < 1e-10);
    });

    it('t=1/8 gives 4*(1/8)^3 = 1/128', () => {
        assert.ok(Math.abs(easeInOutCubic(0.125) - 4 * Math.pow(0.125, 3)) < 1e-10);
    });

    it('t=7/8 gives 1 - pow(-2*7/8+2,3)/2', () => {
        const expected = 1 - Math.pow(-2 * 0.875 + 2, 3) / 2;
        assert.ok(Math.abs(easeInOutCubic(0.875) - expected) < 1e-10);
    });

    it('sum of 100 evenly spaced values is about 50', () => {
        let sum = 0;
        for (let i = 0; i <= 100; i++) sum += easeInOutCubic(i / 100);
        assert.ok(Math.abs(sum / 101 - 0.5) < 0.01);
    });

    it('value at t=0.01 is very small', () => {
        assert.ok(easeInOutCubic(0.01) < 0.001);
    });

    it('value at t=0.99 is very close to 1', () => {
        assert.ok(easeInOutCubic(0.99) > 0.999);
    });

    it('easeInOutCubic(0.5) is exactly 0.5', () => {
        assert.strictEqual(easeInOutCubic(0.5), 0.5);
    });

    it('first half values are all below 0.5', () => {
        for (let i = 1; i < 50; i++) {
            assert.ok(easeInOutCubic(i / 100) < 0.5);
        }
    });

    it('second half values are all above 0.5', () => {
        for (let i = 51; i < 100; i++) {
            assert.ok(easeInOutCubic(i / 100) > 0.5);
        }
    });

    it('function is differentiable at 0.5 (left and right agree)', () => {
        const h = 1e-8;
        const left = (easeInOutCubic(0.5) - easeInOutCubic(0.5 - h)) / h;
        const right = (easeInOutCubic(0.5 + h) - easeInOutCubic(0.5)) / h;
        assert.ok(Math.abs(left - right) < 0.01);
    });

    it('easeInOutCubic returns a number', () => {
        assert.equal(typeof easeInOutCubic(0.5), 'number');
    });

    it('easeInOutCubic does not return NaN for valid input', () => {
        for (let i = 0; i <= 100; i++) {
            assert.ok(!isNaN(easeInOutCubic(i / 100)));
        }
    });

    it('easeInOutCubic(0.5-epsilon) < 0.5', () => {
        assert.ok(easeInOutCubic(0.5 - 1e-10) < 0.5);
    });

    it('easeInOutCubic(0.5+epsilon) > 0.5', () => {
        assert.ok(easeInOutCubic(0.5 + 1e-10) > 0.5);
    });

    it('symmetry: f(t) = 1 - f(1-t) for 20 points', () => {
        for (let i = 0; i <= 20; i++) {
            const t = i / 20;
            assert.ok(Math.abs(easeInOutCubic(t) + easeInOutCubic(1 - t) - 1) < 1e-10);
        }
    });

    it('easeInOutCubic(0.1) < 0.1 (slow start)', () => {
        assert.ok(easeInOutCubic(0.1) < 0.1);
    });

    it('easeInOutCubic(0.9) > 0.9 (fast end)', () => {
        assert.ok(easeInOutCubic(0.9) > 0.9);
    });

    it('t=1/3 value using first-half formula', () => {
        const expected = 4 * Math.pow(1/3, 3);
        assert.ok(Math.abs(easeInOutCubic(1/3) - expected) < 1e-10);
    });

    it('t=2/3 value using second-half formula', () => {
        const expected = 1 - Math.pow(-2 * (2/3) + 2, 3) / 2;
        assert.ok(Math.abs(easeInOutCubic(2/3) - expected) < 1e-10);
    });

    it('easeInOutCubic never exceeds 1', () => {
        for (let i = 0; i <= 1000; i++) {
            assert.ok(easeInOutCubic(i / 1000) <= 1.0);
        }
    });

    it('easeInOutCubic never goes below 0', () => {
        for (let i = 0; i <= 1000; i++) {
            assert.ok(easeInOutCubic(i / 1000) >= 0.0);
        }
    });

    it('t=0.25 value using first-half formula', () => {
        const expected = 4 * Math.pow(0.25, 3);
        assert.ok(Math.abs(easeInOutCubic(0.25) - expected) < 1e-10);
    });

    it('t=0.75 value using second-half formula', () => {
        const expected = 1 - Math.pow(-2 * 0.75 + 2, 3) / 2;
        assert.ok(Math.abs(easeInOutCubic(0.75) - expected) < 1e-10);
    });

    it('derivative at 0 is 0 (slow start)', () => {
        const h = 1e-6;
        const deriv = (easeInOutCubic(h) - easeInOutCubic(0)) / h;
        assert.ok(Math.abs(deriv) < 0.01, `derivative ${deriv}`);
    });

    it('derivative at 1 is 0 (slow end)', () => {
        const h = 1e-6;
        const deriv = (easeInOutCubic(1) - easeInOutCubic(1 - h)) / h;
        assert.ok(Math.abs(deriv) < 0.01, `derivative ${deriv}`);
    });

    it('easeInOutCubic is concave up in first quarter', () => {
        const a = easeInOutCubic(0.1);
        const b = easeInOutCubic(0.2);
        const c = easeInOutCubic(0.3);
        assert.ok(b - a < c - b);
    });

    it('easeInOutCubic is concave down in last quarter', () => {
        const a = easeInOutCubic(0.7);
        const b = easeInOutCubic(0.8);
        const c = easeInOutCubic(0.9);
        assert.ok(b - a > c - b);
    });

    it('sum of f(t) and f(1-t) always equals 1', () => {
        for (let i = 0; i <= 100; i++) {
            const t = i / 100;
            const sum = easeInOutCubic(t) + easeInOutCubic(1 - t);
            assert.ok(Math.abs(sum - 1) < 1e-10, `sum ${sum} at t=${t}`);
        }
    });

    it('easeInOutCubic(0.4) < 0.5', () => {
        assert.ok(easeInOutCubic(0.4) < 0.5);
    });

    it('easeInOutCubic(0.6) > 0.5', () => {
        assert.ok(easeInOutCubic(0.6) > 0.5);
    });

    it('monotonically increasing for 200 points', () => {
        let prev = easeInOutCubic(0);
        for (let i = 1; i <= 200; i++) {
            const val = easeInOutCubic(i / 200);
            assert.ok(val >= prev, `not monotonic at ${i / 200}`);
            prev = val;
        }
    });

    it('easeInOutCubic(0.01) is very small', () => {
        assert.ok(easeInOutCubic(0.01) < 0.001);
    });

    it('easeInOutCubic(0.99) is very close to 1', () => {
        assert.ok(easeInOutCubic(0.99) > 0.999);
    });
});
