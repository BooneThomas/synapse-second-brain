/**
 * Minimal tween utility with ease-in-out cubic.
 */

export function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

const tweens = [];

export function tween(from, to, duration, onUpdate, onComplete) {
    const start = performance.now();
    const entry = { from, to, duration, start, onUpdate, onComplete, done: false };
    tweens.push(entry);
    return entry;
}

export function updateTweens() {
    const now = performance.now();
    for (let i = tweens.length - 1; i >= 0; i--) {
        const tw = tweens[i];
        if (tw.done) { tweens.splice(i, 1); continue; }

        const elapsed = now - tw.start;
        const t = Math.min(elapsed / tw.duration, 1);
        const ease = easeInOutCubic(t);
        const value = tw.from + (tw.to - tw.from) * ease;
        tw.onUpdate(value, ease);

        if (t >= 1) {
            tw.done = true;
            if (tw.onComplete) tw.onComplete();
            tweens.splice(i, 1);
        }
    }
}
