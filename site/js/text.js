/**
 * Browser tokenizer — must produce identical output to src/synapse/text.py.
 *
 * Rules:
 * 1. Unicode NFKD; remove combining marks.
 * 2. Lowercase.
 * 3. Tokens = maximal runs of [a-z0-9].
 * 4. Drop tokens shorter than 2 characters, pure digits, and stop words.
 */

export function tokenize(text, stopwords) {
    const stops = stopwords || new Set();

    // NFKD normalization, then strip combining marks (Unicode category M)
    const nfkd = text.normalize('NFKD');
    const noMarks = nfkd.replace(/\p{M}/gu, '');

    const lower = noMarks.toLowerCase();

    const rawTokens = lower.match(/[a-z0-9]+/g) || [];

    const result = [];
    for (const t of rawTokens) {
        if (t.length < 2) continue;
        if (/^\d+$/.test(t)) continue;
        if (stops.has(t)) continue;
        result.push(t);
    }
    return result;
}
