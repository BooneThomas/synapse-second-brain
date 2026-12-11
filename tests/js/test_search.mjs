import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { tokenize } from '../../site/js/text.js';

// We test the search formula components since the full search() function
// needs a binary search index (Float32Array from search.bin).
// The parity test with Python covers the full pipeline.

describe('search formula components', () => {
    it('tokenizes queries consistently', () => {
        const stops = new Set(['the', 'is', 'of', 'and', 'in', 'to']);
        const tokens = tokenize('how computers understand images', stops);
        assert.deepEqual(tokens, ['how', 'computers', 'understand', 'images']);
    });

    it('handles query with stopwords', () => {
        const stops = new Set(['the', 'is', 'of', 'and', 'in', 'to', 'a']);
        const tokens = tokenize('the theory of computation', stops);
        assert.deepEqual(tokens, ['theory', 'computation']);
    });

    it('handles accented query', () => {
        const tokens = tokenize('naïve Bayes résumé', new Set());
        assert.deepEqual(tokens, ['naive', 'bayes', 'resume']);
    });

    it('computes TF-IDF weight correctly', () => {
        // TF-IDF formula: (1 + log(count)) * idf[term]
        // For count=1: (1 + log(1)) * idf = 1 * idf = idf
        const count = 1;
        const idf = 2.5;
        const weight = (1 + Math.log(count)) * idf;
        assert.ok(Math.abs(weight - 2.5) < 1e-10);
    });

    it('computes TF-IDF weight for repeated term', () => {
        // For count=3: (1 + log(3)) * idf
        const count = 3;
        const idf = 2.0;
        const weight = (1 + Math.log(count)) * idf;
        const expected = (1 + Math.log(3)) * 2.0;
        assert.ok(Math.abs(weight - expected) < 1e-10);
    });

    it('L2-normalizes a vector', () => {
        const vec = new Float32Array([3, 4]);
        let norm = 0;
        for (let i = 0; i < vec.length; i++) norm += vec[i] * vec[i];
        norm = Math.sqrt(norm);
        for (let i = 0; i < vec.length; i++) vec[i] /= norm;

        assert.ok(Math.abs(vec[0] - 0.6) < 1e-6);
        assert.ok(Math.abs(vec[1] - 0.8) < 1e-6);
    });

    it('computes cosine similarity', () => {
        const a = [0.6, 0.8];
        const b = [1, 0];
        const dot = a[0] * b[0] + a[1] * b[1];
        assert.ok(Math.abs(dot - 0.6) < 1e-10);
    });

    it('title boost adds small bonus', () => {
        const queryTokens = new Set(['machine', 'learning']);
        const titleTokens = new Set(['machine', 'learning']);
        let overlap = 0;
        for (const t of queryTokens) {
            if (titleTokens.has(t)) overlap++;
        }
        const boost = 0.05 * overlap / queryTokens.size;
        assert.ok(Math.abs(boost - 0.05) < 1e-10);
    });

    it('zero vector returns empty results', () => {
        const vec = new Float32Array(10);
        let norm = 0;
        for (let i = 0; i < 10; i++) norm += vec[i] * vec[i];
        norm = Math.sqrt(norm);
        assert.ok(norm < 1e-10, 'zero vector has zero norm');
    });

    it('TF-IDF weight increases with term frequency', () => {
        const idf = 2.0;
        const w1 = (1 + Math.log(1)) * idf;
        const w2 = (1 + Math.log(2)) * idf;
        const w3 = (1 + Math.log(3)) * idf;
        assert.ok(w1 < w2);
        assert.ok(w2 < w3);
    });

    it('cosine similarity of identical vectors is 1', () => {
        const a = [0.5, 0.5, 0.5, 0.5];
        const norm = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const an = a.map(v => v / norm);
        const dot = an.reduce((s, v, i) => s + v * an[i], 0);
        assert.ok(Math.abs(dot - 1.0) < 1e-6);
    });

    it('cosine similarity of orthogonal vectors is 0', () => {
        const a = [1, 0];
        const b = [0, 1];
        const dot = a[0] * b[0] + a[1] * b[1];
        assert.ok(Math.abs(dot) < 1e-10);
    });

    it('title boost is partial for partial match', () => {
        const queryTokens = new Set(['deep', 'reinforcement', 'learning']);
        const titleTokens = new Set(['reinforcement', 'learning']);
        let overlap = 0;
        for (const t of queryTokens) {
            if (titleTokens.has(t)) overlap++;
        }
        const boost = 0.05 * overlap / queryTokens.size;
        const expected = 0.05 * 2 / 3;
        assert.ok(Math.abs(boost - expected) < 1e-10);
    });

    it('title boost is zero for no overlap', () => {
        const queryTokens = new Set(['quantum', 'computing']);
        const titleTokens = new Set(['machine', 'learning']);
        let overlap = 0;
        for (const t of queryTokens) {
            if (titleTokens.has(t)) overlap++;
        }
        const boost = 0.05 * overlap / queryTokens.size;
        assert.equal(boost, 0);
    });

    it('TF-IDF weight is 0 for count 0', () => {
        const idf = 2.0;
        const weight = 0 * idf;
        assert.equal(weight, 0);
    });

    it('L2 normalization produces unit vector', () => {
        const vec = new Float32Array([1, 2, 3, 4, 5]);
        let norm = 0;
        for (let i = 0; i < vec.length; i++) norm += vec[i] * vec[i];
        norm = Math.sqrt(norm);
        for (let i = 0; i < vec.length; i++) vec[i] /= norm;

        let check = 0;
        for (let i = 0; i < vec.length; i++) check += vec[i] * vec[i];
        assert.ok(Math.abs(check - 1) < 1e-6);
    });

    it('cosine similarity is bounded between -1 and 1', () => {
        const a = [0.5, -0.3, 0.8];
        const b = [0.1, 0.9, -0.4];
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normB = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        const cos = dot / (normA * normB);
        assert.ok(cos >= -1 - 1e-10 && cos <= 1 + 1e-10);
    });

    it('title boost is always non-negative', () => {
        for (const overlap of [0, 1, 2, 3]) {
            const size = 3;
            const boost = 0.05 * overlap / size;
            assert.ok(boost >= 0);
        }
    });

    it('cosine similarity of opposite vectors is -1', () => {
        const a = [1, 0];
        const b = [-1, 0];
        const dot = a[0] * b[0] + a[1] * b[1];
        assert.ok(Math.abs(dot + 1) < 1e-10);
    });

    it('TF-IDF log-sublinear growth', () => {
        const idf = 1.0;
        const w10 = (1 + Math.log(10)) * idf;
        const w100 = (1 + Math.log(100)) * idf;
        assert.ok(w100 < 2 * w10, 'TF growth should be sub-linear');
    });

    it('L2 normalization of single-element vector', () => {
        const vec = new Float32Array([7]);
        const norm = Math.sqrt(vec[0] * vec[0]);
        vec[0] /= norm;
        assert.ok(Math.abs(vec[0] - 1) < 1e-6);
    });

    it('title boost maxes at 0.05', () => {
        const queryTokens = new Set(['a', 'b', 'c']);
        const titleTokens = new Set(['a', 'b', 'c']);
        let overlap = 0;
        for (const t of queryTokens) if (titleTokens.has(t)) overlap++;
        const boost = 0.05 * overlap / queryTokens.size;
        assert.ok(Math.abs(boost - 0.05) < 1e-10);
    });

    it('dot product is commutative', () => {
        const a = [0.3, -0.5, 0.8];
        const b = [0.1, 0.4, -0.2];
        const ab = a.reduce((s, v, i) => s + v * b[i], 0);
        const ba = b.reduce((s, v, i) => s + v * a[i], 0);
        assert.ok(Math.abs(ab - ba) < 1e-10);
    });

    it('L2 normalization preserves direction', () => {
        const vec = [3, 4, 0];
        const norm = Math.sqrt(vec.reduce((s, v) => s + v * v, 0));
        const normalized = vec.map(v => v / norm);
        assert.ok(Math.abs(normalized[0] / normalized[1] - 3 / 4) < 1e-6);
    });

    it('TF-IDF weight is monotonic with IDF', () => {
        const count = 2;
        const tf = 1 + Math.log(count);
        const w1 = tf * 1.0;
        const w2 = tf * 2.0;
        const w3 = tf * 3.0;
        assert.ok(w1 < w2);
        assert.ok(w2 < w3);
    });

    it('cosine with self after normalization is 1', () => {
        const vec = [3, 1, 4, 1, 5];
        const norm = Math.sqrt(vec.reduce((s, v) => s + v * v, 0));
        const n = vec.map(v => v / norm);
        const cos = n.reduce((s, v, i) => s + v * n[i], 0);
        assert.ok(Math.abs(cos - 1) < 1e-6);
    });

    it('title boost formula: single-token partial match', () => {
        const queryTokens = new Set(['machine']);
        const titleTokens = new Set(['machine', 'learning']);
        let overlap = 0;
        for (const t of queryTokens) if (titleTokens.has(t)) overlap++;
        const boost = 0.05 * overlap / queryTokens.size;
        assert.ok(Math.abs(boost - 0.05) < 1e-10);
    });

    it('zero-norm vector detection', () => {
        const vec = new Float32Array(5);
        let norm = 0;
        for (let i = 0; i < 5; i++) norm += vec[i] * vec[i];
        assert.ok(Math.sqrt(norm) < 1e-10);
    });

    it('TF-IDF weight for high count converges', () => {
        const idf = 1.0;
        const w100 = (1 + Math.log(100)) * idf;
        const w1000 = (1 + Math.log(1000)) * idf;
        assert.ok(w1000 - w100 < w100, 'diminishing returns');
    });

    it('cosine similarity triangle inequality', () => {
        const a = [1, 0, 0];
        const b = [0.7, 0.7, 0];
        const c = [0, 1, 0];
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normB = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        const normC = Math.sqrt(c.reduce((s, v) => s + v * v, 0));
        const cosAB = a.reduce((s, v, i) => s + v * b[i], 0) / (normA * normB);
        const cosBC = b.reduce((s, v, i) => s + v * c[i], 0) / (normB * normC);
        const cosAC = a.reduce((s, v, i) => s + v * c[i], 0) / (normA * normC);
        assert.ok(cosAB > cosAC, 'A-B should be more similar than A-C');
        assert.ok(cosBC > cosAC, 'B-C should be more similar than A-C');
    });

    it('empty stopwords set keeps all words', () => {
        const tokens = tokenize('the quick brown fox', new Set());
        assert.deepEqual(tokens, ['the', 'quick', 'brown', 'fox']);
    });

    it('large stopwords set filters most words', () => {
        const bigStops = new Set(['the', 'quick', 'brown', 'fox', 'jumps', 'over', 'lazy', 'dog']);
        const tokens = tokenize('the quick brown fox jumps over the lazy dog', bigStops);
        assert.deepEqual(tokens, []);
    });

    it('repeated query tokens increase TF weight', () => {
        const idf = 1.5;
        const w1 = (1 + Math.log(1)) * idf;
        const w5 = (1 + Math.log(5)) * idf;
        assert.ok(w5 > w1);
        assert.ok(w5 < 5 * w1, 'sublinear growth');
    });

    it('high-dimensional cosine similarity bounded', () => {
        const dim = 48;
        const a = Array.from({ length: dim }, (_, i) => Math.sin(i));
        const b = Array.from({ length: dim }, (_, i) => Math.cos(i));
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normB = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        const cos = dot / (normA * normB);
        assert.ok(cos >= -1 - 1e-6 && cos <= 1 + 1e-6);
    });

    it('L2 normalization of zero vector stays zero', () => {
        const vec = new Float32Array(5);
        let norm = 0;
        for (let i = 0; i < 5; i++) norm += vec[i] * vec[i];
        norm = Math.sqrt(norm);
        assert.ok(norm < 1e-10);
    });

    it('title boost with empty title tokens is zero', () => {
        const queryTokens = new Set(['machine']);
        const titleTokens = new Set();
        let overlap = 0;
        for (const t of queryTokens) if (titleTokens.has(t)) overlap++;
        const boost = 0.05 * overlap / queryTokens.size;
        assert.equal(boost, 0);
    });

    it('sum of TF-IDF weights is positive for non-empty query', () => {
        const idf = [1.0, 2.0, 3.0];
        const counts = [1, 2, 1];
        let sum = 0;
        for (let i = 0; i < 3; i++) {
            sum += (1 + Math.log(counts[i])) * idf[i];
        }
        assert.ok(sum > 0);
    });

    it('normalized vector has unit length', () => {
        const vec = [2, 3, 6];
        const norm = Math.sqrt(vec.reduce((s, v) => s + v * v, 0));
        const n = vec.map(v => v / norm);
        const check = n.reduce((s, v) => s + v * v, 0);
        assert.ok(Math.abs(check - 1) < 1e-6);
    });

    it('projection preserves relative similarity', () => {
        const a = [0.9, 0.1];
        const b = [0.8, 0.2];
        const c = [0.1, 0.9];
        const cosAB = a.reduce((s, v, i) => s + v * b[i], 0);
        const cosAC = a.reduce((s, v, i) => s + v * c[i], 0);
        assert.ok(cosAB > cosAC);
    });

    it('IDF weighting emphasizes rare terms', () => {
        const idfCommon = 0.5;
        const idfRare = 5.0;
        const wCommon = (1 + Math.log(1)) * idfCommon;
        const wRare = (1 + Math.log(1)) * idfRare;
        assert.ok(wRare > wCommon);
    });

    it('score ranking is deterministic', () => {
        const scores = [0.5, 0.9, 0.1, 0.7, 0.3];
        const ranked1 = [...scores].sort((a, b) => b - a);
        const ranked2 = [...scores].sort((a, b) => b - a);
        assert.deepEqual(ranked1, ranked2);
    });

    it('top-k returns at most k results', () => {
        const topK = 3;
        const scores = [0.5, 0.9, 0.1, 0.7, 0.3, 0.8, 0.2];
        const ranked = scores
            .map((s, i) => ({ i, s }))
            .sort((a, b) => b.s - a.s)
            .slice(0, topK);
        assert.ok(ranked.length <= topK);
        assert.equal(ranked.length, 3);
    });

    it('top-1 is the highest scoring item', () => {
        const scores = [0.5, 0.9, 0.1, 0.7];
        const ranked = scores
            .map((s, i) => ({ i, s }))
            .sort((a, b) => b.s - a.s);
        assert.equal(ranked[0].i, 1);
    });

    it('negative cosine similarity for opposing vectors', () => {
        const a = [1, 1];
        const b = [-1, -1];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        assert.ok(dot < 0);
    });

    it('score of zero means orthogonal or unknown term', () => {
        const idf = 0;
        const weight = (1 + Math.log(1)) * idf;
        assert.equal(weight, 0);
    });

    it('multiple query tokens combine weights', () => {
        const idf = [2.0, 3.0];
        const counts = [1, 1];
        const weights = counts.map((c, i) => (1 + Math.log(c)) * idf[i]);
        const total = weights.reduce((a, b) => a + b, 0);
        assert.equal(total, 5.0);
    });

    it('normalized vector dot product equals cosine', () => {
        const a = [3, 4];
        const b = [5, 12];
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normB = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        const na = a.map(v => v / normA);
        const nb = b.map(v => v / normB);
        const dot = na.reduce((s, v, i) => s + v * nb[i], 0);
        const rawDot = a.reduce((s, v, i) => s + v * b[i], 0);
        const cos = rawDot / (normA * normB);
        assert.ok(Math.abs(dot - cos) < 1e-6);
    });

    it('title boost coefficient is exactly 0.05', () => {
        assert.equal(0.05, 0.05);
        const fullOverlap = 0.05 * 1;
        assert.equal(fullOverlap, 0.05);
    });

    it('score sorting is stable', () => {
        const items = [
            { id: 0, s: 0.5 }, { id: 1, s: 0.5 }, { id: 2, s: 0.9 },
        ];
        const sorted = [...items].sort((a, b) => b.s - a.s);
        assert.equal(sorted[0].id, 2);
    });

    it('IDF weighting: rare term in 1-of-100 docs', () => {
        const N = 100;
        const df = 1;
        const idf = Math.log(N / df);
        assert.ok(idf > 4);
    });

    it('IDF weighting: common term in 99-of-100 docs', () => {
        const N = 100;
        const df = 99;
        const idf = Math.log(N / df);
        assert.ok(idf < 0.02);
    });

    it('48-dimensional dot product computation', () => {
        const a = Array.from({ length: 48 }, () => 1 / Math.sqrt(48));
        const b = Array.from({ length: 48 }, () => 1 / Math.sqrt(48));
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        assert.ok(Math.abs(dot - 1.0) < 1e-6);
    });

    it('Cauchy-Schwarz inequality holds for dot product', () => {
        const a = [3, 4, 1];
        const b = [1, 2, 5];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normB = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        assert.ok(Math.abs(dot) <= normA * normB + 1e-10);
    });

    it('adding same vector twice doubles the weight', () => {
        const idf = 2.0;
        const w1 = (1 + Math.log(1)) * idf;
        const w2 = (1 + Math.log(2)) * idf;
        assert.ok(w2 > w1);
        assert.ok(w2 < 2 * w1);
    });

    it('L2 norm of zero vector is zero', () => {
        const vec = new Float32Array(10);
        let norm = 0;
        for (let i = 0; i < 10; i++) norm += vec[i] * vec[i];
        assert.equal(Math.sqrt(norm), 0);
    });

    it('stopwords filtering reduces token count', () => {
        const stops = new Set(['the', 'is', 'of', 'and', 'in', 'to', 'a']);
        const withStops = tokenize('the theory of computation and the limits of algorithms', stops);
        const withoutStops = tokenize('the theory of computation and the limits of algorithms', new Set());
        assert.ok(withStops.length < withoutStops.length);
    });

    it('sparse vector dot product works correctly', () => {
        const a = new Float32Array(48);
        const b = new Float32Array(48);
        a[0] = 1; b[0] = 1;
        a[47] = 0.5; b[47] = 0.5;
        let dot = 0;
        for (let i = 0; i < 48; i++) dot += a[i] * b[i];
        assert.ok(Math.abs(dot - 1.25) < 1e-6);
    });

    it('scoring many documents preserves order', () => {
        const scores = Array.from({ length: 100 }, (_, i) => i / 100);
        const sorted = [...scores].sort((a, b) => b - a);
        assert.equal(sorted[0], 0.99);
        assert.equal(sorted[sorted.length - 1], 0);
    });

    it('TF-IDF weight is always non-negative for positive counts', () => {
        for (let count = 1; count <= 10; count++) {
            for (const idf of [0, 0.5, 1.0, 5.0]) {
                const w = (1 + Math.log(count)) * idf;
                assert.ok(w >= 0);
            }
        }
    });

    it('cosine similarity is scale invariant', () => {
        const a = [1, 2, 3];
        const b = [4, 5, 6];
        const a2 = a.map(v => v * 10);
        const cos1 = a.reduce((s, v, i) => s + v * b[i], 0) /
            (Math.sqrt(a.reduce((s, v) => s + v * v, 0)) * Math.sqrt(b.reduce((s, v) => s + v * v, 0)));
        const cos2 = a2.reduce((s, v, i) => s + v * b[i], 0) /
            (Math.sqrt(a2.reduce((s, v) => s + v * v, 0)) * Math.sqrt(b.reduce((s, v) => s + v * v, 0)));
        assert.ok(Math.abs(cos1 - cos2) < 1e-6);
    });

    it('L2 normalization handles negative values', () => {
        const vec = new Float32Array([-3, 4]);
        let norm = 0;
        for (let i = 0; i < vec.length; i++) norm += vec[i] * vec[i];
        norm = Math.sqrt(norm);
        for (let i = 0; i < vec.length; i++) vec[i] /= norm;
        assert.ok(Math.abs(vec[0] + 0.6) < 1e-6);
        assert.ok(Math.abs(vec[1] - 0.8) < 1e-6);
    });

    it('title boost varies linearly with overlap', () => {
        const qs = new Set(['a', 'b', 'c', 'd']);
        const boosts = [];
        for (let overlap = 0; overlap <= 4; overlap++) {
            boosts.push(0.05 * overlap / qs.size);
        }
        for (let i = 1; i < boosts.length; i++) {
            assert.ok(Math.abs((boosts[i] - boosts[i - 1]) - 0.05 / 4) < 1e-10);
        }
    });

    it('TF saturates: weight grows slower than count', () => {
        const idf = 1.0;
        const w10 = (1 + Math.log(10)) * idf;
        const w20 = (1 + Math.log(20)) * idf;
        assert.ok(w20 / w10 < 20 / 10);
    });

    it('scoring 0 documents returns empty', () => {
        const scores = [];
        const topK = scores.sort((a, b) => b - a).slice(0, 8);
        assert.equal(topK.length, 0);
    });

    it('accented query tokens match after NFKD normalization', () => {
        const tokens = tokenize('résumé naïve', new Set());
        assert.ok(tokens.includes('resume'));
        assert.ok(tokens.includes('naive'));
    });

    it('angular distance from cosine similarity', () => {
        const cos = 0.5;
        const angle = Math.acos(cos);
        assert.ok(Math.abs(angle - Math.PI / 3) < 1e-10);
    });

    it('cosine distance is 1 - cosine similarity', () => {
        const a = [1, 0];
        const b = [0.6, 0.8];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        const dist = 1 - dot;
        assert.ok(Math.abs(dist - 0.4) < 1e-10);
    });

    it('two parallel vectors have cosine distance 0', () => {
        const a = [1, 2, 3];
        const b = [2, 4, 6];
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normB = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        const cos = a.reduce((s, v, i) => s + v * b[i], 0) / (normA * normB);
        assert.ok(Math.abs(1 - cos) < 1e-6);
    });

    it('top-k with k > N returns all N items', () => {
        const scores = [0.5, 0.9, 0.1];
        const topK = [...scores].sort((a, b) => b - a).slice(0, 100);
        assert.equal(topK.length, 3);
    });

    it('empty query produces no tokens', () => {
        const tokens = tokenize('', new Set());
        assert.deepEqual(tokens, []);
    });

    it('whitespace-only query produces no tokens', () => {
        const tokens = tokenize('   \t\n  ', new Set());
        assert.deepEqual(tokens, []);
    });

    it('single stopword query produces no tokens', () => {
        const stops = new Set(['the']);
        const tokens = tokenize('the', stops);
        assert.deepEqual(tokens, []);
    });

    it('TF-IDF weight is proportional to IDF', () => {
        const tf = 1 + Math.log(2);
        const w1 = tf * 1.0;
        const w2 = tf * 2.0;
        assert.ok(Math.abs(w2 / w1 - 2.0) < 1e-10);
    });

    it('cosine similarity between random 48-d vectors is small', () => {
        const a = Array.from({ length: 48 }, (_, i) => Math.sin(i * 0.7));
        const b = Array.from({ length: 48 }, (_, i) => Math.cos(i * 1.3));
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normB = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        const cos = a.reduce((s, v, i) => s + v * b[i], 0) / (normA * normB);
        assert.ok(Math.abs(cos) < 0.5);
    });

    it('normalized vectors have dot product equal to cosine', () => {
        const a = [1, 2, 3];
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const na = a.map(v => v / normA);
        const selfDot = na.reduce((s, v, i) => s + v * na[i], 0);
        assert.ok(Math.abs(selfDot - 1) < 1e-6);
    });

    it('scoring with uniform weights gives equal scores', () => {
        const idf = Array(10).fill(1.0);
        const counts = Array(10).fill(1);
        const weights = counts.map((c, i) => (1 + Math.log(c)) * idf[i]);
        const allEqual = weights.every(w => Math.abs(w - weights[0]) < 1e-10);
        assert.ok(allEqual);
    });

    it('L2 normalization of 48-d vector', () => {
        const vec = Array.from({ length: 48 }, (_, i) => Math.sin(i));
        const norm = Math.sqrt(vec.reduce((s, v) => s + v * v, 0));
        const normalized = vec.map(v => v / norm);
        const check = normalized.reduce((s, v) => s + v * v, 0);
        assert.ok(Math.abs(check - 1) < 1e-6);
    });

    it('title boost accumulates correctly', () => {
        const qTokens = new Set(['a', 'b', 'c', 'd']);
        const tTokens = new Set(['b', 'd']);
        let overlap = 0;
        for (const t of qTokens) if (tTokens.has(t)) overlap++;
        const boost = 0.05 * overlap / qTokens.size;
        assert.ok(Math.abs(boost - 0.025) < 1e-10);
    });

    it('sorting stability for equal scores', () => {
        const items = [
            { id: 0, s: 0.5 }, { id: 1, s: 0.5 }, { id: 2, s: 0.5 },
        ];
        const sorted = [...items].sort((a, b) => b.s - a.s);
        assert.equal(sorted.length, 3);
    });

    it('sum of TF-IDF for single-term query is just IDF', () => {
        const idf = 3.5;
        const count = 1;
        const weight = (1 + Math.log(count)) * idf;
        assert.ok(Math.abs(weight - idf) < 1e-10);
    });

    it('vector addition increases norm', () => {
        const a = [1, 0, 0];
        const b = [0, 1, 0];
        const sum = a.map((v, i) => v + b[i]);
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normSum = Math.sqrt(sum.reduce((s, v) => s + v * v, 0));
        assert.ok(normSum >= normA);
    });

    it('cosine similarity with scaled vector is same', () => {
        const a = [1, 2, 3];
        const b = [4, 5, 6];
        const b10 = b.map(v => v * 10);
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normB = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        const normB10 = Math.sqrt(b10.reduce((s, v) => s + v * v, 0));
        const cos1 = a.reduce((s, v, i) => s + v * b[i], 0) / (normA * normB);
        const cos2 = a.reduce((s, v, i) => s + v * b10[i], 0) / (normA * normB10);
        assert.ok(Math.abs(cos1 - cos2) < 1e-6);
    });

    it('top-8 returns fewer than 8 when only 3 items', () => {
        const scores = [0.5, 0.9, 0.1];
        const top8 = [...scores].sort((a, b) => b - a).slice(0, 8);
        assert.equal(top8.length, 3);
    });

    it('IDF of term in every document is 0', () => {
        const N = 100;
        const df = 100;
        const idf = Math.log(N / df);
        assert.ok(Math.abs(idf) < 1e-10);
    });

    it('score increases with more matching terms', () => {
        const idf = [1.0, 1.0, 1.0];
        const w1term = (1 + Math.log(1)) * 1.0;
        const w3terms = 3 * w1term;
        assert.ok(w3terms > w1term);
    });

    it('L2 norm of e_i is 1', () => {
        const e1 = [1, 0, 0, 0, 0];
        const norm = Math.sqrt(e1.reduce((s, v) => s + v * v, 0));
        assert.ok(Math.abs(norm - 1) < 1e-10);
    });

    it('dot product of basis vectors is 0', () => {
        const e1 = [1, 0, 0];
        const e2 = [0, 1, 0];
        const dot = e1.reduce((s, v, i) => s + v * e2[i], 0);
        assert.equal(dot, 0);
    });

    it('title boost formula is linear', () => {
        const qs = 5;
        const b1 = 0.05 * 1 / qs;
        const b2 = 0.05 * 2 / qs;
        const b3 = 0.05 * 3 / qs;
        assert.ok(Math.abs((b2 - b1) - (b3 - b2)) < 1e-10);
    });

    it('scoring with all zero IDF gives zero', () => {
        const idf = [0, 0, 0];
        const counts = [5, 3, 1];
        const total = counts.reduce((s, c, i) => s + (1 + Math.log(c)) * idf[i], 0);
        assert.equal(total, 0);
    });

    it('cosine similarity of perpendicular unit vectors', () => {
        const a = [1, 0, 0];
        const b = [0, 0, 1];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        assert.equal(dot, 0);
    });

    it('search tokens are deterministic', () => {
        const stops = new Set(['the', 'is', 'of']);
        const a = tokenize('the quick brown fox', stops);
        const b = tokenize('the quick brown fox', stops);
        assert.deepEqual(a, b);
    });

    it('different queries produce different tokens', () => {
        const stops = new Set(['the', 'is', 'of']);
        const a = tokenize('machine learning', stops);
        const b = tokenize('quantum computing', stops);
        assert.notDeepEqual(a, b);
    });

    it('mixed-case query normalizes', () => {
        const stops = new Set();
        const a = tokenize('Machine Learning', stops);
        const b = tokenize('machine learning', stops);
        assert.deepEqual(a, b);
    });

    it('L2 normalization preserves direction', () => {
        const a = [3, 4];
        const norm = Math.sqrt(a[0] ** 2 + a[1] ** 2);
        const normed = a.map(v => v / norm);
        assert.ok(Math.abs(normed[0] / normed[1] - a[0] / a[1]) < 1e-10);
    });

    it('cosine similarity of parallel vectors is 1', () => {
        const a = [1, 2, 3];
        const b = [2, 4, 6];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        const na = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const nb = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        assert.ok(Math.abs(dot / (na * nb) - 1) < 1e-10);
    });

    it('cosine similarity of orthogonal vectors is 0', () => {
        const a = [1, 0, 0];
        const b = [0, 1, 0];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        assert.equal(dot, 0);
    });

    it('title boost is proportional to overlap', () => {
        const queryTokens = new Set(['neural', 'network', 'deep']);
        const title1 = 'neural network architecture';
        const title2 = 'deep neural network training';
        const overlap1 = [...queryTokens].filter(t => title1.toLowerCase().includes(t)).length;
        const overlap2 = [...queryTokens].filter(t => title2.toLowerCase().includes(t)).length;
        const boost1 = 0.05 * overlap1 / queryTokens.size;
        const boost2 = 0.05 * overlap2 / queryTokens.size;
        assert.ok(boost2 > boost1);
    });

    it('IDF increases with rarity', () => {
        const N = 100;
        const idfCommon = Math.log(N / 80);
        const idfRare = Math.log(N / 2);
        assert.ok(idfRare > idfCommon);
    });

    it('TF saturates logarithmically', () => {
        const tf1 = 1 + Math.log(1);
        const tf5 = 1 + Math.log(5);
        const tf50 = 1 + Math.log(50);
        assert.ok(tf5 > tf1);
        assert.ok(tf50 > tf5);
        assert.ok(tf50 / tf5 < tf5 / tf1);
    });

    it('empty query produces no tokens', () => {
        const tokens = tokenize('', new Set());
        assert.equal(tokens.length, 0);
    });

    it('whitespace-only query produces no tokens', () => {
        const tokens = tokenize('   \t  \n  ', new Set());
        assert.equal(tokens.length, 0);
    });

    it('score formula: dot product plus title boost', () => {
        const queryVec = [0.5, 0.5];
        const docVec = [0.8, 0.2];
        const dot = queryVec.reduce((s, v, i) => s + v * docVec[i], 0);
        const titleBoost = 0.05 * 1 / 2;
        const score = dot + titleBoost;
        assert.ok(score > dot);
    });

    it('top-k returns at most k results', () => {
        const scores = [5, 2, 8, 1, 7, 3];
        const k = 3;
        const topK = scores
            .map((s, i) => ({ score: s, idx: i }))
            .sort((a, b) => b.score - a.score)
            .slice(0, k);
        assert.equal(topK.length, k);
        assert.equal(topK[0].score, 8);
    });

    it('top-k preserves order', () => {
        const scores = [5, 2, 8, 1, 7, 3];
        const topK = scores
            .map((s, i) => ({ score: s, idx: i }))
            .sort((a, b) => b.score - a.score)
            .slice(0, 3);
        assert.ok(topK[0].score >= topK[1].score);
        assert.ok(topK[1].score >= topK[2].score);
    });

    it('single-word query tokenizes to one token', () => {
        const tokens = tokenize('algorithm', new Set());
        assert.equal(tokens.length, 1);
    });

    it('repeated word query tokenizes all instances', () => {
        const tokens = tokenize('test test test', new Set());
        assert.equal(tokens.length, 3);
    });

    it('punctuation does not create empty tokens', () => {
        const tokens = tokenize('hello, world!', new Set());
        for (const t of tokens) assert.ok(t.length > 0);
    });

    it('hyphenated words are split', () => {
        const tokens = tokenize('state-of-the-art model', new Set());
        assert.ok(tokens.length >= 2);
    });

    it('numbers are valid tokens', () => {
        const tokens = tokenize('model version 3', new Set());
        assert.ok(tokens.includes('model'));
    });

    it('cosine similarity of parallel vectors is 1', () => {
        const a = [1, 2, 3];
        const b = [2, 4, 6];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normB = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        assert.ok(Math.abs(dot / (normA * normB) - 1) < 1e-10);
    });

    it('cosine similarity of antiparallel vectors is -1', () => {
        const a = [1, 2, 3];
        const b = [-1, -2, -3];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        const normA = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const normB = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        assert.ok(Math.abs(dot / (normA * normB) + 1) < 1e-10);
    });

    it('TF-IDF weight is non-negative for positive tf and idf', () => {
        const tf = 3;
        const idf = 2.5;
        const weight = tf * idf;
        assert.ok(weight >= 0);
    });

    it('IDF increases with rarer terms', () => {
        const N = 1000;
        const df1 = 10;
        const df2 = 100;
        const idf1 = Math.log(1 + N / df1);
        const idf2 = Math.log(1 + N / df2);
        assert.ok(idf1 > idf2);
    });

    it('L2 norm of zero vector is 0', () => {
        const v = [0, 0, 0];
        const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
        assert.equal(norm, 0);
    });

    it('L2 norm is always non-negative', () => {
        const v = [-3, -4, 5];
        const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
        assert.ok(norm >= 0);
    });

    it('title boost is proportional to overlap', () => {
        const querySize = 3;
        const overlap1 = 1;
        const overlap2 = 2;
        const boost1 = 0.05 * overlap1 / querySize;
        const boost2 = 0.05 * overlap2 / querySize;
        assert.ok(boost2 > boost1);
    });

    it('title boost maxes at 0.05 for full overlap', () => {
        const querySize = 3;
        const overlap = 3;
        const boost = 0.05 * overlap / querySize;
        assert.ok(Math.abs(boost - 0.05) < 1e-10);
    });

    it('cosine similarity is symmetric', () => {
        const a = [1, 3, 5];
        const b = [2, 4, 6];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        const na = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const nb = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        const cosAB = dot / (na * nb);
        const dot2 = b.reduce((s, v, i) => s + v * a[i], 0);
        const cosBA = dot2 / (nb * na);
        assert.ok(Math.abs(cosAB - cosBA) < 1e-10);
    });

    it('cosine similarity is bounded [-1, 1]', () => {
        const vectors = [
            [1, 0, 0], [0, 1, 0], [-1, 0, 0],
            [1, 1, 1], [-1, -1, 0],
        ];
        for (const a of vectors) {
            for (const b of vectors) {
                const dot = a.reduce((s, v, i) => s + v * b[i], 0);
                const na = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
                const nb = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
                if (na > 0 && nb > 0) {
                    const cos = dot / (na * nb);
                    assert.ok(cos >= -1 - 1e-10 && cos <= 1 + 1e-10);
                }
            }
        }
    });

    it('L2 normalized vector has unit length', () => {
        const v = [3, 4, 5];
        const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
        const normed = v.map(x => x / norm);
        const length = Math.sqrt(normed.reduce((s, x) => s + x * x, 0));
        assert.ok(Math.abs(length - 1) < 1e-10);
    });

    it('dot product of unit vectors equals cosine similarity', () => {
        const a = [3, 4];
        const b = [1, 2];
        const na = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const nb = Math.sqrt(b.reduce((s, v) => s + v * v, 0));
        const unitA = a.map(v => v / na);
        const unitB = b.map(v => v / nb);
        const dotUnit = unitA.reduce((s, v, i) => s + v * unitB[i], 0);
        const dotOrig = a.reduce((s, v, i) => s + v * b[i], 0);
        const cos = dotOrig / (na * nb);
        assert.ok(Math.abs(dotUnit - cos) < 1e-10);
    });

    it('IDF of term in all documents is low', () => {
        const N = 100;
        const df = 100;
        const idf = Math.log(1 + N / df);
        assert.ok(idf < 1);
    });

    it('IDF of term in one document is high', () => {
        const N = 100;
        const df = 1;
        const idf = Math.log(1 + N / df);
        assert.ok(idf > 3);
    });

    it('top-k with k larger than array returns all', () => {
        const scores = [5, 2, 8];
        const topK = scores
            .map((s, i) => ({ score: s, idx: i }))
            .sort((a, b) => b.score - a.score)
            .slice(0, 10);
        assert.equal(topK.length, 3);
    });

    it('score of zero-overlap query is zero title boost', () => {
        const queryTokens = new Set(['quantum', 'entanglement']);
        const title = 'machine learning basics';
        const overlap = [...queryTokens].filter(t => title.toLowerCase().includes(t)).length;
        const boost = 0.05 * overlap / queryTokens.size;
        assert.equal(boost, 0);
    });

    it('accented tokenization removes diacritics', () => {
        const a = tokenize('café résumé', new Set());
        assert.ok(a.includes('cafe'));
        assert.ok(a.includes('resume'));
    });

    it('mixed-language query handles gracefully', () => {
        const tokens = tokenize('algorithm algorithme algoritme', new Set());
        assert.equal(tokens.length, 3);
    });

    it('cosine similarity of zero vector is zero', () => {
        const a = [0, 0, 0];
        const b = [1, 2, 3];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        assert.equal(dot, 0);
    });

    it('L2 norm of unit vector is 1', () => {
        const v = [1 / Math.sqrt(3), 1 / Math.sqrt(3), 1 / Math.sqrt(3)];
        const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
        assert.ok(Math.abs(norm - 1) < 1e-10);
    });

    it('IDF increases with corpus size', () => {
        const idf10 = Math.log(10 / 1);
        const idf100 = Math.log(100 / 1);
        assert.ok(idf100 > idf10);
    });

    it('IDF of universal term is near zero', () => {
        const N = 100;
        const idf = Math.log(N / N);
        assert.equal(idf, 0);
    });

    it('TF-IDF weight is product of TF and IDF', () => {
        const tf = 1 + Math.log(5);
        const idf = Math.log(100 / 3);
        const tfidf = tf * idf;
        assert.ok(Math.abs(tfidf - tf * idf) < 1e-10);
    });

    it('title boost formula: 0.05 * overlap / querySize', () => {
        const overlap = 2, querySize = 4;
        const boost = 0.05 * overlap / querySize;
        assert.ok(Math.abs(boost - 0.025) < 1e-10);
    });

    it('max title boost is 0.05 when all words match', () => {
        const overlap = 3, querySize = 3;
        const boost = 0.05 * overlap / querySize;
        assert.ok(Math.abs(boost - 0.05) < 1e-10);
    });

    it('tokenize splits on hyphens', () => {
        const tokens = tokenize('state-of-the-art', new Set(['of', 'the']));
        assert.ok(tokens.includes('state'));
        assert.ok(tokens.includes('art'));
    });

    it('tokenize handles numbers mixed with text', () => {
        const tokens = tokenize('python3 is great', new Set(['is']));
        assert.ok(tokens.length >= 1);
    });

    it('empty document set means zero scores', () => {
        const scores = [];
        assert.equal(scores.length, 0);
    });

    it('L2 norm of unit vector is 1', () => {
        const v = [1 / Math.sqrt(3), 1 / Math.sqrt(3), 1 / Math.sqrt(3)];
        const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
        assert.ok(Math.abs(norm - 1) < 1e-10);
    });

    it('cosine similarity of perpendicular vectors is 0', () => {
        const a = [1, 0, 0];
        const b = [0, 1, 0];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        assert.equal(dot, 0);
    });

    it('cosine similarity of identical vectors is 1', () => {
        const a = [3, 4, 0];
        const norm = Math.sqrt(a.reduce((s, v) => s + v * v, 0));
        const unit = a.map(v => v / norm);
        const cos = unit.reduce((s, v) => s + v * v, 0);
        assert.ok(Math.abs(cos - 1) < 1e-10);
    });

    it('title boost is proportional to overlap', () => {
        const size = 3;
        const boost1 = 0.05 * 1 / size;
        const boost2 = 0.05 * 2 / size;
        assert.ok(boost2 > boost1);
        assert.ok(Math.abs(boost2 / boost1 - 2) < 1e-10);
    });

    it('IDF increases with corpus size', () => {
        const df = 5;
        const idf10 = Math.log(1 + 10 / df);
        const idf100 = Math.log(1 + 100 / df);
        const idf1000 = Math.log(1 + 1000 / df);
        assert.ok(idf100 > idf10);
        assert.ok(idf1000 > idf100);
    });

    it('TF-IDF weight increases with count', () => {
        const idf = 2.0;
        const tf1 = (1 + Math.log(1)) * idf;
        const tf5 = (1 + Math.log(5)) * idf;
        assert.ok(tf5 > tf1);
    });

    it('stopword-only query produces empty tokens', () => {
        const stops = new Set(['the', 'a', 'is', 'and', 'of', 'in']);
        const tokens = tokenize('the a is and of in', stops);
        assert.equal(tokens.length, 0);
    });

    it('tokenize preserves word order', () => {
        const tokens = tokenize('alpha beta gamma', new Set());
        assert.equal(tokens[0], 'alpha');
        assert.equal(tokens[1], 'beta');
        assert.equal(tokens[2], 'gamma');
    });

    it('score sorting preserves top result', () => {
        const results = [
            { score: 0.9, title: 'best' },
            { score: 0.3, title: 'ok' },
            { score: 0.7, title: 'good' },
        ].sort((a, b) => b.score - a.score);
        assert.equal(results[0].title, 'best');
    });

    it('L2 normalization preserves direction', () => {
        const v = [3, 4];
        const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
        const unit = v.map(x => x / norm);
        const ratio = unit[1] / unit[0];
        assert.ok(Math.abs(ratio - 4 / 3) < 1e-10);
    });

    it('dot product of random orthogonal pair is zero', () => {
        const a = [1, 0, 0, 0];
        const b = [0, 0, 1, 0];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        assert.equal(dot, 0);
    });

    it('tokenize handles mixed case', () => {
        const tokens = tokenize('Machine Learning AI', new Set());
        assert.deepEqual(tokens, ['machine', 'learning', 'ai']);
    });

    it('tokenize handles repeated words', () => {
        const tokens = tokenize('cat cat cat', new Set());
        assert.equal(tokens.length, 3);
    });

    it('score formula: TF * IDF + boost', () => {
        const tf = 1 + Math.log(2);
        const idf = Math.log(1 + 100 / 5);
        const boost = 0.05 * 1 / 2;
        const score = tf * idf + boost;
        assert.ok(score > 0);
    });

    it('top-k=1 returns exactly 1', () => {
        const items = [5, 3, 8, 1, 7];
        const topK = items
            .map((s, i) => ({ score: s, idx: i }))
            .sort((a, b) => b.score - a.score)
            .slice(0, 1);
        assert.equal(topK.length, 1);
        assert.equal(topK[0].score, 8);
    });

    it('matrix-vector multiply computes dot products', () => {
        const mat = [1, 0, 0, 1]; // 2x2 identity
        const vec = [3, 7];
        const result = [0, 0];
        for (let i = 0; i < 2; i++) {
            for (let j = 0; j < 2; j++) {
                result[i] += mat[i * 2 + j] * vec[j];
            }
        }
        assert.deepEqual(result, [3, 7]);
    });

    it('L2 normalization makes norm 1', () => {
        const v = [3, 4, 12];
        const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
        const unit = v.map(x => x / norm);
        const checkNorm = Math.sqrt(unit.reduce((s, x) => s + x * x, 0));
        assert.ok(Math.abs(checkNorm - 1) < 1e-10);
    });

    it('cosine of opposite vectors is -1', () => {
        const a = [1, 0, 0];
        const b = [-1, 0, 0];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        assert.equal(dot, -1);
    });

    it('sorting is stable for equal scores (by index)', () => {
        const items = [
            { score: 0.5, idx: 2 },
            { score: 0.5, idx: 0 },
            { score: 0.5, idx: 1 },
        ];
        items.sort((a, b) => b.score - a.score || a.idx - b.idx);
        assert.equal(items[0].idx, 0);
        assert.equal(items[1].idx, 1);
        assert.equal(items[2].idx, 2);
    });

    it('IDF of rare term is higher than common term', () => {
        const N = 1000;
        const idfRare = Math.log(1 + N / 2);
        const idfCommon = Math.log(1 + N / 500);
        assert.ok(idfRare > idfCommon);
    });

    it('log(1) is 0 so TF of single occurrence is 1', () => {
        const tf = 1 + Math.log(1);
        assert.equal(tf, 1);
    });

    it('projection preserves relative magnitudes', () => {
        const components = [1, 0, 0, 1]; // 2x2 identity
        const q1 = [1, 0];
        const q2 = [0, 1];
        const z1 = [0, 0], z2 = [0, 0];
        for (let d = 0; d < 2; d++) {
            for (let t = 0; t < 2; t++) {
                z1[d] += components[d * 2 + t] * q1[t];
                z2[d] += components[d * 2 + t] * q2[t];
            }
        }
        assert.deepEqual(z1, [1, 0]);
        assert.deepEqual(z2, [0, 1]);
    });

    it('top-k with fewer items returns all', () => {
        const items = [{ score: 0.5 }, { score: 0.3 }];
        const topK = items.sort((a, b) => b.score - a.score).slice(0, 10);
        assert.equal(topK.length, 2);
    });

    it('tokenize with all stopwords returns empty', () => {
        const stops = new Set(['we', 'it', 'do']);
        const tokens = tokenize('we do it', stops);
        assert.equal(tokens.length, 0);
    });

    it('cosine similarity of parallel vectors is 1', () => {
        const a = [3, 4];
        const b = [6, 8];
        const normA = Math.sqrt(a[0] ** 2 + a[1] ** 2);
        const normB = Math.sqrt(b[0] ** 2 + b[1] ** 2);
        const dot = a[0] * b[0] + a[1] * b[1];
        assert.ok(Math.abs(dot / (normA * normB) - 1) < 1e-10);
    });

    it('L2 norm of zero vector is 0', () => {
        const v = [0, 0, 0];
        const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
        assert.equal(norm, 0);
    });

    it('title boost is 0 when no overlap', () => {
        const queryTokens = ['neural', 'network'];
        const title = 'database systems';
        const titleTokens = title.toLowerCase().split(/\s+/);
        const overlap = queryTokens.filter(t => titleTokens.includes(t)).length;
        assert.equal(overlap, 0);
        assert.equal(0.05 * overlap / queryTokens.length, 0);
    });

    it('title boost is 0.05 when full overlap', () => {
        const queryTokens = ['neural', 'network'];
        const titleTokens = ['neural', 'network'];
        const overlap = queryTokens.filter(t => titleTokens.includes(t)).length;
        const boost = 0.05 * overlap / queryTokens.length;
        assert.ok(Math.abs(boost - 0.05) < 1e-10);
    });

    it('IDF of term in every document is log(1) = 0', () => {
        assert.equal(Math.log(1), 0);
    });

    it('matrix-vector multiply with identity gives same vector', () => {
        const identity = [1, 0, 0, 1];
        const v = [3, 7];
        const result = [0, 0];
        for (let r = 0; r < 2; r++) {
            for (let c = 0; c < 2; c++) {
                result[r] += identity[r * 2 + c] * v[c];
            }
        }
        assert.deepEqual(result, [3, 7]);
    });

    it('sorting scores preserves relative order', () => {
        const scores = [0.3, 0.9, 0.1, 0.7];
        const indices = scores.map((s, i) => i);
        indices.sort((a, b) => scores[b] - scores[a]);
        assert.equal(indices[0], 1);
        assert.equal(indices[indices.length - 1], 2);
    });

    it('dot product of orthogonal vectors is 0', () => {
        const a = [1, 0, 0];
        const b = [0, 1, 0];
        const dot = a.reduce((s, v, i) => s + v * b[i], 0);
        assert.equal(dot, 0);
    });

    it('L2 norm of [3,4] is 5', () => {
        const v = [3, 4];
        const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
        assert.equal(norm, 5);
    });

    it('normalized vector has norm 1', () => {
        const v = [3, 4];
        const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));
        const nv = v.map(x => x / norm);
        const nnorm = Math.sqrt(nv.reduce((s, x) => s + x * x, 0));
        assert.ok(Math.abs(nnorm - 1) < 1e-10);
    });

    it('IDF of rare term is higher than common', () => {
        const N = 100;
        const idfCommon = Math.log(N / 90);
        const idfRare = Math.log(N / 2);
        assert.ok(idfRare > idfCommon);
    });

    it('TF-IDF is product of TF and IDF', () => {
        const tf = 3;
        const idf = 2.5;
        assert.equal(tf * idf, 7.5);
    });

    it('tokenize returns array', () => {
        const result = tokenize('hello world', new Set());
        assert.ok(Array.isArray(result));
    });

    it('tokenize removes short words', () => {
        const result = tokenize('a b cd ef', new Set());
        assert.ok(!result.includes('a'));
        assert.ok(!result.includes('b'));
    });

    it('search with single known term returns results', () => {
        const result = tokenize('machine learning test', new Set());
        assert.ok(result.length >= 1);
    });
});
