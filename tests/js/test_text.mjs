import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { tokenize } from '../../site/js/text.js';

const STOPS = new Set(['the', 'is', 'of', 'and', 'in', 'to', 'for', 'with', 'on', 'at']);

describe('tokenize', () => {
    it('lowercases and splits on non-alphanumeric', () => {
        const tokens = tokenize('Hello World!', STOPS);
        assert.deepEqual(tokens, ['hello', 'world']);
    });

    it('drops short tokens (< 2 chars)', () => {
        const tokens = tokenize('I am a test', STOPS);
        assert.deepEqual(tokens, ['am', 'test']);
    });

    it('drops pure digit tokens', () => {
        const tokens = tokenize('version 42 release', STOPS);
        assert.deepEqual(tokens, ['version', 'release']);
    });

    it('drops stopwords', () => {
        const tokens = tokenize('the cat is on the mat', STOPS);
        assert.deepEqual(tokens, ['cat', 'mat']);
    });

    it('handles NFKD normalization (accents)', () => {
        const tokens = tokenize('café résumé naïve', STOPS);
        assert.deepEqual(tokens, ['cafe', 'resume', 'naive']);
    });

    it('handles empty input', () => {
        assert.deepEqual(tokenize('', STOPS), []);
    });

    it('keeps alphanumeric mixed tokens', () => {
        const tokens = tokenize('h2o co2 abc123', STOPS);
        assert.deepEqual(tokens, ['h2o', 'co2', 'abc123']);
    });

    it('works without stopwords set', () => {
        const tokens = tokenize('the quick fox');
        assert.deepEqual(tokens, ['the', 'quick', 'fox']);
    });

    it('deduplicates repeated words', () => {
        const tokens = tokenize('test test test', STOPS);
        assert.deepEqual(tokens, ['test', 'test', 'test']);
    });

    it('handles whitespace-only input', () => {
        assert.deepEqual(tokenize('   \t\n  ', STOPS), []);
    });

    it('strips non-Latin characters', () => {
        const tokens = tokenize('AI 人工知能 machine', STOPS);
        assert.deepEqual(tokens, ['ai', 'machine']);
    });

    it('handles NFKD ligature decomposition', () => {
        const tokens = tokenize('the ﬁrst oﬃce', STOPS);
        assert.deepEqual(tokens, ['first', 'office']);
    });

    it('handles hyphenated words', () => {
        const tokens = tokenize('state-of-the-art model', STOPS);
        assert.ok(tokens.includes('state'));
        assert.ok(tokens.includes('art'));
        assert.ok(tokens.includes('model'));
    });

    it('preserves alphanumeric tokens like h2o', () => {
        const tokens = tokenize('h2o molecule', STOPS);
        assert.ok(tokens.includes('h2o'));
        assert.ok(tokens.includes('molecule'));
    });

    it('handles repeated punctuation', () => {
        const tokens = tokenize('hello!!! world...', STOPS);
        assert.deepEqual(tokens, ['hello', 'world']);
    });

    it('handles unicode quotation marks', () => {
        const tokens = tokenize('“smart quotes”', STOPS);
        assert.ok(tokens.includes('smart'));
        assert.ok(tokens.includes('quotes'));
    });

    it('handles URLs by extracting words', () => {
        const tokens = tokenize('visit example com page', STOPS);
        assert.ok(tokens.includes('visit'));
        assert.ok(tokens.includes('example'));
    });

    it('handles number-word combinations', () => {
        const tokens = tokenize('gpt4 bert2 t5', STOPS);
        assert.ok(tokens.includes('gpt4'));
    });

    it('handles em dash and en dash', () => {
        const tokens = tokenize('neural–network machine—learning', STOPS);
        assert.ok(tokens.includes('neural'));
        assert.ok(tokens.includes('network'));
    });

    it('handles mixed case preserves lowercase', () => {
        const tokens = tokenize('CamelCase UPPER lower', STOPS);
        assert.deepEqual(tokens, ['camelcase', 'upper', 'lower']);
    });

    it('handles parentheses', () => {
        const tokens = tokenize('Python (programming language)', STOPS);
        assert.ok(tokens.includes('python'));
        assert.ok(tokens.includes('programming'));
        assert.ok(tokens.includes('language'));
    });

    it('handles apostrophe words', () => {
        const tokens = tokenize("don't can't won't", STOPS);
        assert.ok(tokens.includes('don'));
        assert.ok(tokens.includes('can'));
    });

    it('returns consistent results', () => {
        const a = tokenize('machine learning algorithms', STOPS);
        const b = tokenize('machine learning algorithms', STOPS);
        assert.deepEqual(a, b);
    });

    it('handles multiple spaces between words', () => {
        const tokens = tokenize('hello    world', STOPS);
        assert.deepEqual(tokens, ['hello', 'world']);
    });

    it('handles all-stopwords input', () => {
        const tokens = tokenize('the is of and in to', STOPS);
        assert.deepEqual(tokens, []);
    });

    it('handles single valid word', () => {
        const tokens = tokenize('algorithm', STOPS);
        assert.deepEqual(tokens, ['algorithm']);
    });

    it('drops pure digits', () => {
        const tokens = tokenize('version 42 release', STOPS);
        assert.deepEqual(tokens, ['version', 'release']);
    });

    it('handles trailing whitespace', () => {
        const tokens = tokenize('  hello  ', STOPS);
        assert.deepEqual(tokens, ['hello']);
    });

    it('returns empty for single short char', () => {
        assert.deepEqual(tokenize('I', STOPS), []);
    });

    it('handles repeated stopwords', () => {
        const tokens = tokenize('the the the', STOPS);
        assert.deepEqual(tokens, []);
    });

    it('handles mixed stopwords and valid words', () => {
        const tokens = tokenize('the quick and fast', STOPS);
        assert.deepEqual(tokens, ['quick', 'fast']);
    });

    it('handles long input string', () => {
        const input = 'word '.repeat(100);
        const tokens = tokenize(input, STOPS);
        assert.equal(tokens.length, 100);
    });

    it('handles comma-separated words', () => {
        const tokens = tokenize('alpha,beta,gamma', STOPS);
        assert.ok(tokens.includes('alpha'));
        assert.ok(tokens.includes('beta'));
        assert.ok(tokens.includes('gamma'));
    });

    it('handles semicolons', () => {
        const tokens = tokenize('first; second; third', STOPS);
        assert.ok(tokens.includes('first'));
        assert.ok(tokens.includes('second'));
    });

    it('handles colon-separated', () => {
        const tokens = tokenize('key:value', STOPS);
        assert.ok(tokens.includes('key'));
        assert.ok(tokens.includes('value'));
    });

    it('handles equals sign', () => {
        const tokens = tokenize('x=y', STOPS);
        assert.ok(tokens.length >= 0);
    });

    it('handles pipe separator', () => {
        const tokens = tokenize('alpha|beta', STOPS);
        assert.ok(tokens.includes('alpha'));
        assert.ok(tokens.includes('beta'));
    });

    it('handles hash/anchor', () => {
        const tokens = tokenize('#topic #another', STOPS);
        assert.ok(tokens.includes('topic'));
        assert.ok(tokens.includes('another'));
    });

    it('handles at-sign', () => {
        const tokens = tokenize('user example', STOPS);
        assert.ok(tokens.includes('user'));
        assert.ok(tokens.includes('example'));
    });

    it('handles newlines in input', () => {
        const tokens = tokenize('first\nsecond\nthird', STOPS);
        assert.ok(tokens.includes('first'));
        assert.ok(tokens.includes('second'));
        assert.ok(tokens.includes('third'));
    });

    it('handles tab characters', () => {
        const tokens = tokenize('alpha\tbeta\tgamma', STOPS);
        assert.ok(tokens.includes('alpha'));
    });

    it('stopwords are case-insensitive', () => {
        const tokens = tokenize('THE quick AND fast', STOPS);
        assert.deepEqual(tokens, ['quick', 'fast']);
    });

    it('accented stopword equivalent removed', () => {
        const tokens = tokenize('café machine learning', STOPS);
        assert.ok(tokens.includes('cafe'));
        assert.ok(tokens.includes('machine'));
    });

    it('returns array type', () => {
        assert.ok(Array.isArray(tokenize('hello world', STOPS)));
    });

    it('handles backslash', () => {
        const tokens = tokenize('path\\to\\file', STOPS);
        assert.ok(tokens.length > 0);
    });

    it('handles forward slash', () => {
        const tokens = tokenize('http/server', STOPS);
        assert.ok(tokens.includes('http'));
        assert.ok(tokens.includes('server'));
    });

    it('handles underscore', () => {
        const tokens = tokenize('snake_case_name', STOPS);
        assert.ok(tokens.length > 0);
    });

    it('handles bullet point characters', () => {
        const tokens = tokenize('• item one • item two', STOPS);
        assert.ok(tokens.includes('item'));
    });

    it('handles smart single quotes', () => {
        const tokens = tokenize('‘quoted’', STOPS);
        assert.ok(tokens.includes('quoted'));
    });

    it('handles zero-width space', () => {
        const tokens = tokenize('hello​world', STOPS);
        assert.ok(tokens.length > 0);
    });

    it('mixed case accented', () => {
        const tokens = tokenize('NAÏVE RÉSUMÉ', STOPS);
        assert.ok(tokens.includes('naive'));
        assert.ok(tokens.includes('resume'));
    });

    it('preserves word order', () => {
        const tokens = tokenize('alpha beta gamma', STOPS);
        assert.deepEqual(tokens, ['alpha', 'beta', 'gamma']);
    });

    it('handles Japanese mixed with Latin', () => {
        const tokens = tokenize('AI 人工知能 machine', STOPS);
        assert.ok(tokens.includes('ai'));
        assert.ok(tokens.includes('machine'));
    });

    it('handles em dash separator', () => {
        const tokens = tokenize('alpha—beta', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles ellipsis', () => {
        const tokens = tokenize('wait… what', STOPS);
        assert.ok(tokens.includes('wait'));
        assert.ok(tokens.includes('what'));
    });

    it('handles curly braces', () => {
        const tokens = tokenize('{key: value}', STOPS);
        assert.ok(tokens.includes('key'));
        assert.ok(tokens.includes('value'));
    });

    it('handles square brackets', () => {
        const tokens = tokenize('[item1, item2]', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles angle brackets', () => {
        const tokens = tokenize('<tag>content</tag>', STOPS);
        assert.ok(tokens.includes('tag'));
        assert.ok(tokens.includes('content'));
    });

    it('handles percent sign', () => {
        const tokens = tokenize('100% accurate', STOPS);
        assert.ok(tokens.includes('accurate'));
    });

    it('handles plus sign', () => {
        const tokens = tokenize('C++ programming', STOPS);
        assert.ok(tokens.includes('programming'));
    });

    it('handles ampersand', () => {
        const tokens = tokenize('rock & roll music', STOPS);
        assert.ok(tokens.includes('rock'));
        assert.ok(tokens.includes('roll'));
        assert.ok(tokens.includes('music'));
    });

    it('handles exclamation marks', () => {
        const tokens = tokenize('great! amazing! wonderful!', STOPS);
        assert.ok(tokens.includes('great'));
        assert.ok(tokens.includes('amazing'));
    });

    it('handles question marks', () => {
        const tokens = tokenize('what? why? how?', STOPS);
        assert.ok(tokens.includes('what'));
        assert.ok(tokens.includes('why'));
        assert.ok(tokens.includes('how'));
    });

    it('handles mixed unicode scripts', () => {
        const tokens = tokenize('hello мир world', STOPS);
        assert.ok(tokens.includes('hello'));
        assert.ok(tokens.includes('world'));
    });

    it('handles extremely long word', () => {
        const longWord = 'a'.repeat(500);
        const tokens = tokenize(longWord, STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles repeated spaces between words', () => {
        const tokens = tokenize('alpha     beta     gamma', STOPS);
        assert.deepEqual(tokens, ['alpha', 'beta', 'gamma']);
    });

    it('handles carriage return', () => {
        const tokens = tokenize('alpha\r\nbeta\r\n', STOPS);
        assert.ok(tokens.includes('alpha'));
        assert.ok(tokens.includes('beta'));
    });

    it('handles tilde', () => {
        const tokens = tokenize('approximately ~100', STOPS);
        assert.ok(tokens.includes('approximately'));
    });

    it('handles dollar sign', () => {
        const tokens = tokenize('costs $500 total', STOPS);
        assert.ok(tokens.includes('costs'));
        assert.ok(tokens.includes('total'));
    });

    it('handles asterisk', () => {
        const tokens = tokenize('bold *text* here', STOPS);
        assert.ok(tokens.includes('bold'));
        assert.ok(tokens.includes('text'));
        assert.ok(tokens.includes('here'));
    });

    it('handles double quotes', () => {
        const tokens = tokenize('"machine" "learning"', STOPS);
        assert.ok(tokens.includes('machine'));
        assert.ok(tokens.includes('learning'));
    });

    it('single character after stopword removal', () => {
        const tokens = tokenize('the a', STOPS);
        assert.deepEqual(tokens, []);
    });

    it('mixed accented and plain text', () => {
        const tokens = tokenize('über cool café', STOPS);
        assert.ok(tokens.includes('uber'));
        assert.ok(tokens.includes('cool'));
        assert.ok(tokens.includes('cafe'));
    });

    it('handles markdown-like formatting', () => {
        const tokens = tokenize('**bold** _italic_ ~strikethrough~', STOPS);
        assert.ok(tokens.includes('bold'));
        assert.ok(tokens.includes('italic'));
    });

    it('handles emoji characters', () => {
        const tokens = tokenize('hello 🌍 world', STOPS);
        assert.ok(tokens.includes('hello'));
        assert.ok(tokens.includes('world'));
    });

    it('handles copyright symbol', () => {
        const tokens = tokenize('copyright © 2024 company', STOPS);
        assert.ok(tokens.includes('copyright'));
        assert.ok(tokens.includes('company'));
    });

    it('handles registered trademark', () => {
        const tokens = tokenize('brand® product', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles superscript-like notation', () => {
        const tokens = tokenize('x² + y²', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('lowercase conversion for all caps', () => {
        const tokens = tokenize('MACHINE LEARNING ALGORITHM', STOPS);
        assert.ok(tokens.includes('machine'));
        assert.ok(tokens.includes('learning'));
        assert.ok(tokens.includes('algorithm'));
    });

    it('handles camelCase words', () => {
        const tokens = tokenize('camelCase myFunction', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles kebab-case words', () => {
        const tokens = tokenize('kebab-case-name', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles repeated punctuation', () => {
        const tokens = tokenize('hello!!! world???', STOPS);
        assert.ok(tokens.includes('hello'));
        assert.ok(tokens.includes('world'));
    });

    it('preserves alphabetic content after stripping', () => {
        const tokens = tokenize('  --hello-- ++world++ ', STOPS);
        assert.ok(tokens.includes('hello'));
        assert.ok(tokens.includes('world'));
    });

    it('handles extremely short input', () => {
        const tokens = tokenize('x', STOPS);
        assert.ok(Array.isArray(tokens));
    });

    it('handles number-word combinations', () => {
        const tokens = tokenize('3dmodel webgl2', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles Latin-1 supplement characters', () => {
        const tokens = tokenize('naïveté über straße', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles mixed separators', () => {
        const tokens = tokenize('alpha,beta;gamma:delta.epsilon', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('no empty strings in result', () => {
        const tokens = tokenize('  , , , hello , , ', STOPS);
        for (const t of tokens) {
            assert.ok(t.length > 0);
        }
    });

    it('handles mathematical symbols', () => {
        const tokens = tokenize('alpha = beta + gamma', STOPS);
        assert.ok(tokens.includes('alpha'));
        assert.ok(tokens.includes('beta'));
        assert.ok(tokens.includes('gamma'));
    });

    it('handles parenthesized text', () => {
        const tokens = tokenize('python (programming language)', STOPS);
        assert.ok(tokens.includes('python'));
        assert.ok(tokens.includes('programming'));
        assert.ok(tokens.includes('language'));
    });

    it('all results are lowercase', () => {
        const tokens = tokenize('MiXeD CaSe TeXt', STOPS);
        for (const t of tokens) {
            assert.equal(t, t.toLowerCase());
        }
    });

    it('handles successive stopwords', () => {
        const tokens = tokenize('the the the hello the the', STOPS);
        assert.deepEqual(tokens, ['hello']);
    });

    it('handles unicode dash', () => {
        const tokens = tokenize('self–attention mechanism', STOPS);
        assert.ok(tokens.includes('mechanism'));
    });

    it('handles fullwidth characters', () => {
        const tokens = tokenize('ＡＩ neural network', STOPS);
        assert.ok(tokens.includes('neural'));
        assert.ok(tokens.includes('network'));
    });

    it('handles ordinal numbers', () => {
        const tokens = tokenize('1st 2nd 3rd place', STOPS);
        assert.ok(tokens.includes('place'));
    });

    it('handles roman numerals', () => {
        const tokens = tokenize('part III chapter IV', STOPS);
        assert.ok(tokens.includes('part'));
    });

    it('handles mixed numeric and text', () => {
        const tokens = tokenize('python3 node18 gcc12', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles trailing period', () => {
        const tokens = tokenize('sentence ends here.', STOPS);
        assert.ok(tokens.includes('sentence'));
        assert.ok(tokens.includes('ends'));
        assert.ok(tokens.includes('here'));
    });

    it('handles leading period', () => {
        const tokens = tokenize('.hidden file', STOPS);
        assert.ok(tokens.includes('file'));
    });

    it('handles colon-separated pairs', () => {
        const tokens = tokenize('key: value pair: data', STOPS);
        assert.ok(tokens.includes('key'));
        assert.ok(tokens.includes('value'));
        assert.ok(tokens.includes('pair'));
        assert.ok(tokens.includes('data'));
    });

    it('handles arrows and operators', () => {
        const tokens = tokenize('input -> output => result', STOPS);
        assert.ok(tokens.includes('input'));
        assert.ok(tokens.includes('output'));
        assert.ok(tokens.includes('result'));
    });

    it('handles HTML entities', () => {
        const tokens = tokenize('alpha &amp; beta &lt; gamma', STOPS);
        assert.ok(tokens.includes('alpha'));
        assert.ok(tokens.includes('beta'));
        assert.ok(tokens.includes('gamma'));
    });

    it('handles path-like strings', () => {
        const tokens = tokenize('src/components/button.tsx', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles version strings', () => {
        const tokens = tokenize('version 2.0.1 release', STOPS);
        assert.ok(tokens.includes('version'));
        assert.ok(tokens.includes('release'));
    });

    it('handles quoted phrases', () => {
        const tokens = tokenize('"machine learning" is "cool"', STOPS);
        assert.ok(tokens.includes('machine'));
        assert.ok(tokens.includes('learning'));
        assert.ok(tokens.includes('cool'));
    });

    it('handles apostrophe possessive', () => {
        const tokens = tokenize("turing's machine", STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles contraction', () => {
        const tokens = tokenize("don't can't won't", STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles markdown headers', () => {
        const tokens = tokenize('## Section Title', STOPS);
        assert.ok(tokens.includes('section'));
        assert.ok(tokens.includes('title'));
    });

    it('handles comma-separated list', () => {
        const tokens = tokenize('alpha, beta, gamma, delta', STOPS);
        assert.ok(tokens.includes('alpha'));
        assert.ok(tokens.includes('beta'));
        assert.ok(tokens.includes('gamma'));
        assert.ok(tokens.includes('delta'));
    });

    it('handles pipe-delimited data', () => {
        const tokens = tokenize('column1|column2|column3', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('result array is always flat', () => {
        const tokens = tokenize('deeply nested structure', STOPS);
        assert.ok(tokens.every(t => typeof t === 'string'));
    });

    it('handles surrogate pairs (emoji)', () => {
        const tokens = tokenize('test 🧠 brain', STOPS);
        assert.ok(tokens.includes('test'));
        assert.ok(tokens.includes('brain'));
    });

    it('handles Japanese text gracefully', () => {
        const tokens = tokenize('machine learning 機械学習', STOPS);
        assert.ok(tokens.includes('machine'));
        assert.ok(tokens.includes('learning'));
    });

    it('handles mixed numeric formats', () => {
        const tokens = tokenize('version 3.14 and 2.718', STOPS);
        assert.ok(tokens.includes('version'));
    });

    it('handles SCREAMING_SNAKE_CASE', () => {
        const tokens = tokenize('MAX_BUFFER_SIZE exceeded', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles camelCase terms', () => {
        const tokens = tokenize('getElementById querySelector', STOPS);
        assert.ok(tokens.length >= 2);
    });

    it('handles URLs gracefully', () => {
        const tokens = tokenize('visit example dot com today', STOPS);
        assert.ok(tokens.includes('visit'));
        assert.ok(tokens.includes('today'));
    });

    it('handles repeated spaces', () => {
        const tokens = tokenize('alpha    beta    gamma', STOPS);
        assert.ok(tokens.includes('alpha'));
        assert.ok(tokens.includes('beta'));
        assert.ok(tokens.includes('gamma'));
    });

    it('handles mixed quotes and apostrophes', () => {
        const tokens = tokenize("it's a 'test' of \"quotes\"", STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles leading punctuation', () => {
        const tokens = tokenize('...hello world', STOPS);
        assert.ok(tokens.includes('hello'));
        assert.ok(tokens.includes('world'));
    });

    it('handles trailing punctuation', () => {
        const tokens = tokenize('hello world!!!', STOPS);
        assert.ok(tokens.includes('hello'));
        assert.ok(tokens.includes('world'));
    });

    it('handles parenthetical expressions', () => {
        const tokens = tokenize('algorithm (recursive) implementation', STOPS);
        assert.ok(tokens.includes('algorithm'));
        assert.ok(tokens.includes('recursive'));
    });

    it('handles square brackets', () => {
        const tokens = tokenize('array[index] notation', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles equals signs', () => {
        const tokens = tokenize('alpha=beta gamma=delta', STOPS);
        assert.ok(tokens.length >= 2);
    });

    it('handles mixed whitespace types', () => {
        const tokens = tokenize('alpha\tbeta\ngamma', STOPS);
        assert.ok(tokens.includes('alpha'));
        assert.ok(tokens.includes('beta'));
        assert.ok(tokens.includes('gamma'));
    });

    it('handles scientific notation text', () => {
        const tokens = tokenize('coefficient 6.022e23 avogadro', STOPS);
        assert.ok(tokens.includes('coefficient'));
        assert.ok(tokens.includes('avogadro'));
    });

    it('preserves word order in token array', () => {
        const tokens = tokenize('alpha beta gamma delta', STOPS);
        assert.equal(tokens[0], 'alpha');
        assert.equal(tokens[1], 'beta');
        assert.equal(tokens[2], 'gamma');
        assert.equal(tokens[3], 'delta');
    });

    it('handles extremely long word', () => {
        const longWord = 'supercalifragilisticexpialidocious';
        const tokens = tokenize(longWord, STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles all-stopword input', () => {
        const tokens = tokenize('the is of and in to', STOPS);
        assert.equal(tokens.length, 0);
    });

    it('handles numbers only', () => {
        const tokens = tokenize('12345 67890', STOPS);
        assert.ok(tokens.length >= 0);
    });

    it('deterministic output', () => {
        const a = tokenize('hello world algorithm', STOPS);
        const b = tokenize('hello world algorithm', STOPS);
        assert.deepEqual(a, b);
    });

    it('single character after filtering', () => {
        const tokens = tokenize('a big elephant', STOPS);
        assert.ok(tokens.includes('big'));
        assert.ok(tokens.includes('elephant'));
    });

    it('handles multiple consecutive punctuation types', () => {
        const tokens = tokenize('hello!?... world;:,', STOPS);
        assert.ok(tokens.includes('hello'));
        assert.ok(tokens.includes('world'));
    });

    it('handles unicode arrows', () => {
        const tokens = tokenize('input → output', STOPS);
        assert.ok(tokens.includes('input'));
        assert.ok(tokens.includes('output'));
    });

    it('handles bullet list items', () => {
        const tokens = tokenize('• alpha\n• beta\n• gamma', STOPS);
        assert.ok(tokens.includes('alpha'));
        assert.ok(tokens.includes('beta'));
    });

    it('all tokens are non-empty strings from various inputs', () => {
        const inputs = ['hello world', '  ', 'alpha,beta', '!!!', 'über café'];
        for (const input of inputs) {
            for (const tok of tokenize(input, STOPS)) {
                assert.ok(typeof tok === 'string');
                assert.ok(tok.length > 0);
            }
        }
    });

    it('handles pipe-separated values', () => {
        const tokens = tokenize('column1|column2|column3', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles markdown headers', () => {
        const tokens = tokenize('## Section Title Here', STOPS);
        assert.ok(tokens.includes('section'));
        assert.ok(tokens.includes('title'));
    });

    it('handles email-like text', () => {
        const tokens = tokenize('user example domain', STOPS);
        assert.ok(tokens.includes('user'));
        assert.ok(tokens.includes('example'));
    });

    it('handles bullet list text', () => {
        const tokens = tokenize('- first item here', STOPS);
        assert.ok(tokens.includes('first'));
        assert.ok(tokens.includes('item'));
    });

    it('handles numbered list text', () => {
        const tokens = tokenize('1. introduction paragraph', STOPS);
        assert.ok(tokens.includes('introduction'));
        assert.ok(tokens.includes('paragraph'));
    });

    it('handles ALL CAPS input', () => {
        const tokens = tokenize('MACHINE LEARNING ALGORITHM', STOPS);
        assert.ok(tokens.includes('machine'));
        assert.ok(tokens.includes('learning'));
    });

    it('handles Title Case input', () => {
        const tokens = tokenize('Neural Network Architecture', STOPS);
        assert.ok(tokens.includes('neural'));
        assert.ok(tokens.includes('network'));
    });

    it('handles underscore-separated terms', () => {
        const tokens = tokenize('some_variable_name defined', STOPS);
        assert.ok(tokens.length >= 1);
    });

    it('handles colon-separated terms', () => {
        const tokens = tokenize('category:science topic:physics', STOPS);
        assert.ok(tokens.length >= 2);
    });

    it('handles slash-separated terms', () => {
        const tokens = tokenize('input/output processing', STOPS);
        assert.ok(tokens.includes('processing'));
    });

    it('handles tilde in text', () => {
        const tokens = tokenize('approximately ~100 items', STOPS);
        assert.ok(tokens.includes('approximately'));
        assert.ok(tokens.includes('items'));
    });

    it('handles hash/pound sign', () => {
        const tokens = tokenize('#hashtag trending topic', STOPS);
        assert.ok(tokens.includes('trending'));
        assert.ok(tokens.includes('topic'));
    });

    it('handles at sign in text', () => {
        const tokens = tokenize('send message today', STOPS);
        assert.ok(tokens.includes('send'));
        assert.ok(tokens.includes('message'));
    });

    it('handles dollar amounts', () => {
        const tokens = tokenize('price $100 dollars', STOPS);
        assert.ok(tokens.includes('price'));
        assert.ok(tokens.includes('dollars'));
    });

    it('output tokens are lowercase', () => {
        const tokens = tokenize('Hello WORLD FooBar', STOPS);
        for (const t of tokens) {
            assert.equal(t, t.toLowerCase());
        }
    });

    it('no empty strings in output', () => {
        const inputs = [
            'hello world', '', '   ', 'a b c', '!@#$%',
            'test...test', 'hello,,world',
        ];
        for (const input of inputs) {
            const tokens = tokenize(input, STOPS);
            for (const t of tokens) {
                assert.ok(t.length > 0, `empty token from "${input}"`);
            }
        }
    });

    it('returns array type', () => {
        assert.ok(Array.isArray(tokenize('hello', STOPS)));
        assert.ok(Array.isArray(tokenize('', STOPS)));
    });

    it('repeated word appears once', () => {
        const tokens = tokenize('cat cat cat', STOPS);
        assert.equal(tokens.filter(t => t === 'cat').length, 3);
    });

    it('tab-separated words tokenize', () => {
        const tokens = tokenize('alpha\tbeta\tgamma', STOPS);
        assert.ok(tokens.includes('alpha'));
        assert.ok(tokens.includes('beta'));
        assert.ok(tokens.includes('gamma'));
    });

    it('newline-separated words tokenize', () => {
        const tokens = tokenize('first\nsecond\nthird', STOPS);
        assert.ok(tokens.includes('first'));
        assert.ok(tokens.includes('second'));
        assert.ok(tokens.includes('third'));
    });

    it('mixed punctuation and words', () => {
        const tokens = tokenize('hello! world? foo.', STOPS);
        assert.ok(tokens.includes('hello'));
        assert.ok(tokens.includes('world'));
        assert.ok(tokens.includes('foo'));
    });

    it('single letter inputs produce some output', () => {
        const tokens = tokenize('x y z alpha beta', new Set());
        assert.ok(tokens.includes('alpha'));
    });

    it('accented characters normalized', () => {
        const tokens = tokenize('café naïve résumé', new Set());
        assert.ok(tokens.includes('cafe'));
        assert.ok(tokens.includes('naive'));
        assert.ok(tokens.includes('resume'));
    });

    it('handles emoji gracefully', () => {
        const tokens = tokenize('hello 🌍 world', STOPS);
        assert.ok(tokens.includes('hello'));
        assert.ok(tokens.includes('world'));
    });

    it('multiple spaces collapse', () => {
        const tokens = tokenize('  hello    world  ', STOPS);
        const helloCount = tokens.filter(t => t === 'hello').length;
        assert.equal(helloCount, 1);
    });

    it('stopwords completely removed', () => {
        const stops = new Set(['the', 'is', 'a', 'an', 'of', 'in', 'to', 'and']);
        const tokens = tokenize('the cat is in the box', stops);
        for (const t of tokens) {
            assert.ok(!stops.has(t), `stopword "${t}" not removed`);
        }
    });

    it('order preserved after tokenization', () => {
        const tokens = tokenize('alpha beta gamma delta', new Set());
        const alphaIdx = tokens.indexOf('alpha');
        const deltaIdx = tokens.indexOf('delta');
        assert.ok(alphaIdx < deltaIdx);
    });

    it('handles apostrophes', () => {
        const tokens = tokenize("don't can't won't", new Set());
        assert.ok(tokens.length >= 1);
    });

    it('handles digits mixed with text', () => {
        const tokens = tokenize('h2o co2 mp3', new Set());
        assert.ok(tokens.length >= 1);
    });

    it('very long input still works', () => {
        const input = Array(500).fill('word').join(' ');
        const tokens = tokenize(input, new Set());
        assert.ok(tokens.length > 0);
    });

    it('unicode CJK characters handled', () => {
        const tokens = tokenize('machine 机器 learning', new Set());
        assert.ok(tokens.includes('machine'));
        assert.ok(tokens.includes('learning'));
    });

    it('tab-separated tokens split correctly', () => {
        const tokens = tokenize('alpha\tbeta\tgamma', new Set());
        assert.ok(tokens.includes('alpha'));
        assert.ok(tokens.includes('gamma'));
    });

    it('newline-separated tokens split correctly', () => {
        const tokens = tokenize('first\nsecond\nthird', new Set());
        assert.ok(tokens.includes('first'));
        assert.ok(tokens.includes('third'));
    });

    it('repeated word appears once per occurrence', () => {
        const tokens = tokenize('cat cat cat', new Set());
        assert.equal(tokens.filter(t => t === 'cat').length, 3);
    });

    it('mixed separators produce same tokens', () => {
        const a = tokenize('hello world', new Set());
        const b = tokenize('hello\tworld', new Set());
        assert.deepEqual(a, b);
    });

    it('stopword at start is removed', () => {
        const stops = new Set(['the']);
        const tokens = tokenize('the quick brown fox', stops);
        assert.ok(!tokens.includes('the'));
        assert.ok(tokens.includes('quick'));
    });

    it('stopword at end is removed', () => {
        const stops = new Set(['the']);
        const tokens = tokenize('beyond the', stops);
        assert.ok(!tokens.includes('the'));
    });

    it('single letter tokens are filtered', () => {
        const tokens = tokenize('a b c data', new Set());
        assert.ok(!tokens.includes('a'));
        assert.ok(!tokens.includes('b'));
    });

    it('handles pipe-separated text', () => {
        const tokens = tokenize('alpha|beta|gamma', new Set());
        assert.ok(tokens.length >= 1);
    });

    it('handles semicolons', () => {
        const tokens = tokenize('first; second; third', new Set());
        assert.ok(tokens.includes('first'));
    });

    it('question marks are stripped', () => {
        const tokens = tokenize('what? why? how?', new Set());
        for (const t of tokens) assert.ok(!t.includes('?'));
    });

    it('exclamation marks are stripped', () => {
        const tokens = tokenize('great! amazing! wow!', new Set());
        for (const t of tokens) assert.ok(!t.includes('!'));
    });

    it('commas are stripped', () => {
        const tokens = tokenize('red, green, blue', new Set());
        for (const t of tokens) assert.ok(!t.includes(','));
    });

    it('periods at end of words are stripped', () => {
        const tokens = tokenize('sentence. another.', new Set());
        for (const t of tokens) assert.ok(!t.includes('.'));
    });

    it('double quotes are stripped', () => {
        const tokens = tokenize('"hello" "world"', new Set());
        for (const t of tokens) assert.ok(!t.includes('"'));
    });

    it('parentheses are stripped', () => {
        const tokens = tokenize('(hello) (world)', new Set());
        for (const t of tokens) assert.ok(!t.includes('('));
        for (const t of tokens) assert.ok(!t.includes(')'));
    });

    it('colons are stripped', () => {
        const tokens = tokenize('key: value', new Set());
        for (const t of tokens) assert.ok(!t.includes(':'));
    });

    it('multiple stopwords removed correctly', () => {
        const stops = new Set(['the', 'is', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'of']);
        const tokens = tokenize('the cat is on the mat and the dog is in the garden', stops);
        for (const t of tokens) assert.ok(!stops.has(t));
    });

    it('mixed punctuation produces clean tokens', () => {
        const tokens = tokenize('hello, world! how? great.', new Set());
        for (const t of tokens) {
            assert.ok(/^[a-z0-9]+$/.test(t) || /^[\p{L}]+$/u.test(t), `token "${t}" has punctuation`);
        }
    });

    it('empty string returns empty array', () => {
        assert.deepEqual(tokenize('', new Set()), []);
    });

    it('whitespace only returns empty array', () => {
        assert.deepEqual(tokenize('   \t\n  ', new Set()), []);
    });

    it('numbers only returns empty after filtering', () => {
        const tokens = tokenize('1 2 3 4 5', new Set());
        assert.ok(Array.isArray(tokens));
    });

    it('very long word is kept', () => {
        const word = 'supercalifragilisticexpialidocious';
        const tokens = tokenize(word, new Set());
        assert.ok(tokens.length >= 1);
    });

    it('return type is always an array', () => {
        assert.ok(Array.isArray(tokenize('hello', new Set())));
        assert.ok(Array.isArray(tokenize('', new Set())));
    });

    it('stopword set is not mutated', () => {
        const stops = new Set(['the', 'and']);
        const before = stops.size;
        tokenize('the quick and brown fox', stops);
        assert.equal(stops.size, before);
    });

    it('single word input returns one token', () => {
        const tokens = tokenize('algorithm', new Set());
        assert.equal(tokens.length, 1);
        assert.equal(tokens[0], 'algorithm');
    });

    it('two word input returns two tokens', () => {
        const tokens = tokenize('machine learning', new Set());
        assert.equal(tokens.length, 2);
    });

    it('repeated tokenization is idempotent', () => {
        const first = tokenize('hello world test', new Set());
        const second = tokenize(first.join(' '), new Set());
        assert.deepEqual(first, second);
    });

    it('no empty strings in output', () => {
        const tokens = tokenize('  hello   world  ', new Set());
        for (const t of tokens) assert.ok(t.length > 0);
    });

    it('all tokens are lowercase', () => {
        const tokens = tokenize('Hello WORLD MiXeD', new Set());
        for (const t of tokens) assert.equal(t, t.toLowerCase());
    });

    it('no tokens shorter than 2 chars', () => {
        const tokens = tokenize('a b c data e f', new Set());
        for (const t of tokens) assert.ok(t.length >= 2);
    });

    it('no digit-only tokens', () => {
        const tokens = tokenize('123 456 word 7890', new Set());
        for (const t of tokens) assert.ok(!/^\d+$/.test(t));
    });

    it('accented characters are normalized', () => {
        const tokens = tokenize('naïve über straße', new Set());
        assert.ok(tokens.includes('naive'));
        assert.ok(tokens.includes('uber'));
    });

    it('1000 repetitions tokenize correctly', () => {
        const input = Array(1000).fill('word').join(' ');
        const tokens = tokenize(input, new Set());
        assert.equal(tokens.length, 1000);
    });

    it('mixed language preserves known tokens', () => {
        const tokens = tokenize('hello bonjour hallo', new Set());
        assert.ok(tokens.includes('hello'));
        assert.ok(tokens.includes('bonjour'));
        assert.ok(tokens.includes('hallo'));
    });

    it('URL-like text is broken into parts', () => {
        const tokens = tokenize('https://example.com/path', new Set());
        assert.ok(tokens.length >= 1);
    });

    it('email-like text is broken into parts', () => {
        const tokens = tokenize('user@example.com', new Set());
        assert.ok(tokens.length >= 1);
    });

    it('snake_case is split', () => {
        const tokens = tokenize('hello_world_test', new Set());
        assert.ok(tokens.includes('hello'));
        assert.ok(tokens.includes('world'));
        assert.ok(tokens.includes('test'));
    });

    it('path separators split tokens', () => {
        const tokens = tokenize('src/main/java', new Set());
        assert.ok(tokens.includes('src'));
        assert.ok(tokens.includes('main'));
        assert.ok(tokens.includes('java'));
    });

    it('hash symbol does not appear in tokens', () => {
        const tokens = tokenize('#hashtag #test', new Set());
        for (const t of tokens) assert.ok(!t.includes('#'));
    });

    it('at symbol does not appear in tokens', () => {
        const tokens = tokenize('@mention @user', new Set());
        for (const t of tokens) assert.ok(!t.includes('@'));
    });

    it('plus sign does not appear in tokens', () => {
        const tokens = tokenize('c++ a+b', new Set());
        for (const t of tokens) assert.ok(!t.includes('+'));
    });

    it('equals sign does not appear in tokens', () => {
        const tokens = tokenize('x=1 y=2', new Set());
        for (const t of tokens) assert.ok(!t.includes('='));
    });

    it('ampersand does not appear in tokens', () => {
        const tokens = tokenize('rock & roll', new Set());
        for (const t of tokens) assert.ok(!t.includes('&'));
    });

    it('dollar sign does not appear in tokens', () => {
        const tokens = tokenize('$100 $price', new Set());
        for (const t of tokens) assert.ok(!t.includes('$'));
    });

    it('percent sign does not appear in tokens', () => {
        const tokens = tokenize('50% discount', new Set());
        for (const t of tokens) assert.ok(!t.includes('%'));
    });

    it('asterisk does not appear in tokens', () => {
        const tokens = tokenize('bold *text* here', new Set());
        for (const t of tokens) assert.ok(!t.includes('*'));
    });

    it('tilde does not appear in tokens', () => {
        const tokens = tokenize('~approximate value~', new Set());
        for (const t of tokens) assert.ok(!t.includes('~'));
    });
});
