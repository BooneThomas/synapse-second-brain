# Glossary

Terms explained in 2–4 sentences, with an example from this project.

## Corpus
A collection of texts used as input for analysis. In Synapse, the corpus is a JSONL file where each line is a Note with an id, title, text, links and metadata. The demo corpus has ~1,500 Wikipedia articles about AI and computer science.

## Wikilink
A link in double brackets used in Obsidian and similar tools: `[[Note Title]]` or `[[Note|display text]]`. Synapse resolves wikilinks to note IDs by matching titles, file stems and aliases (case-insensitive).

## API Continuation
The MediaWiki API returns large result sets in pages. The response includes a `continue` object; passing it back in the next request gets the next page. The Wikipedia source follows continuations until all outgoing links are collected.

## CC BY-SA 4.0
The Creative Commons Attribution-ShareAlike 4.0 licence that covers Wikipedia article text. It requires attribution and that derivative works use the same licence. Synapse ships only short excerpts (at most 300 characters) with a link to the original article.

## Import Map
A JSON block in the HTML `<head>` that maps bare module specifiers (like `"three"`) to file paths. It lets the browser resolve ES module imports without a bundler.

## Shader
A small program that runs on the GPU (or SwiftShader on CPU) for each vertex or pixel. The vertex shader positions points; the fragment shader colours them. Synapse uses custom shaders for the neuron glow and the synapse pulse.

## Bloom
A post-processing effect that makes bright areas bleed light into their surroundings, simulating how bright lights look in cameras. three.js provides `UnrealBloomPass` which extracts bright pixels, blurs them, and adds the blur back.

## SwiftShader
A CPU-based implementation of Vulkan/OpenGL ES used by Chromium when no GPU is available. It renders correctly but slowly; frame rates from SwiftShader are meaningless for performance testing.
