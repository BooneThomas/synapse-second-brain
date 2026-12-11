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

## TF-IDF
Term Frequency–Inverse Document Frequency: a weighting scheme that gives higher weight to words that are frequent in a document but rare across the corpus. In Synapse, `sublinear_tf=True` uses `1 + ln(count)` instead of raw frequency. TF-IDF is the starting point for LSA.

## LSA (Latent Semantic Analysis)
A method that reduces the high-dimensional TF-IDF matrix to a smaller number of dimensions using SVD. Words that co-occur in similar contexts end up close in the reduced space, so "reinforcement" and "reward" may be near each other even without exact word matches. Synapse uses 48 LSA dimensions.

## SVD (Singular Value Decomposition)
A matrix factorisation that decomposes a matrix into three factors: U, Σ, V^T. TruncatedSVD keeps only the top k components (the most important "topics"). In Synapse, `TruncatedSVD(n_components=48)` extracts 48 latent dimensions from the TF-IDF matrix.

## UMAP (Uniform Manifold Approximation and Projection)
A dimensionality reduction method that preserves local neighbourhood structure. Given high-dimensional points, it finds a low-dimensional layout where nearby points stay nearby. Synapse uses UMAP to go from 48-d LSA vectors to 3D positions for the Galaxy view.

## Trustworthiness
A metric that measures how well a low-dimensional layout preserves the original high-dimensional neighbourhoods. If a point's k nearest neighbours in the original space are also near it in the layout, trustworthiness is high. Random positions give a low baseline; a good layout is well above it.

## k-means
A clustering algorithm that partitions n points into k groups by iteratively assigning each point to its nearest centroid and recomputing centroids. Synapse runs k-means for each k from 8 to 16 and picks the k with the highest silhouette score.

## Silhouette Score
A measure of how well each point fits its assigned cluster compared to the nearest other cluster. Ranges from -1 (wrong cluster) to +1 (well-clustered). The mean silhouette across all points summarises the overall clustering quality. Synapse compares the best k's silhouette to a random labelling.

## c-TF-IDF (Class-based TF-IDF)
A variant of TF-IDF computed per cluster: the mean TF-IDF of a cluster's documents minus the mean of all documents. The highest-scoring terms characterise the cluster. Synapse uses the top 3 c-TF-IDF terms as the automatic cluster label.

## Ellipsoid
A 3D shape like a stretched sphere, defined by a centre and three radii (one per axis). The brain volume in Synapse is built from several ellipsoids: two for the hemispheres, one for the cerebellum, and one for the brainstem. Surface folds are added with sinusoidal modulation.

## Hungarian Algorithm
An assignment algorithm that finds the minimum-cost one-to-one matching between two sets. Synapse uses it twice: to assign clusters to brain regions, and to place individual nodes inside their regions so that galaxy neighbours stay close in the brain.

## PCA (Principal Component Analysis)
A linear method that finds the directions of maximum variance in a dataset. Used in Synapse to orient the galaxy positions along consistent axes (so the layout does not randomly rotate between builds) and to align the galaxy to the brain frame.

## Vertex Shader
The GPU program that runs once per vertex (or point). It transforms the 3D position to screen coordinates and passes data to the fragment shader. In Synapse's neuron shader, it computes size attenuation (smaller when further away) and passes colour, highlight and fire values.

## Fragment Shader
The GPU program that runs once per pixel (fragment). It computes the final colour and transparency. In the neuron shader, it creates a soft circle with a Gaussian halo and applies the fire flash. In the synapse shader, it adds the travelling pulse.

## Additive Blending
A blending mode where the pixel's colour is added to what's already on screen, instead of replacing it. Bright overlapping regions become brighter, creating a glow effect. Used for both neurons and synapses in Synapse.

## Post-Processing
Effects applied to the rendered image after the 3D scene is drawn. Synapse uses a chain: render the scene → extract bright pixels → Gaussian blur → add the blur back (bloom) → tone-map and convert to sRGB. This is handled by three.js's `EffectComposer`.

## Raycasting
A technique for detecting which 3D object is under the mouse. A ray is cast from the camera through the mouse position into the scene; the first object it intersects is the hit. Synapse raycasts against the Points object with a distance-dependent threshold.

## Easing
A function that maps linear time [0, 1] to a curved value, making animations feel natural. Synapse uses ease-in-out cubic: `t < 0.5 ? 4t³ : 1 − (−2t + 2)³/2`, which starts and ends slowly with a faster middle.

## Hit@k
An information retrieval metric: 1 if any target document appears in the top k results, 0 otherwise. Hit@5 means "did a correct answer appear in the first 5 results?". Averaged over all queries, it gives the success rate.

## MRR (Mean Reciprocal Rank)
The reciprocal of the rank of the first correct result, averaged over all queries. If the correct answer is at position 1, MRR is 1; at position 3, it's 1/3. Higher is better. Synapse computes MRR for both LSA and TF-IDF baseline search.

## Parity
In this project, the guarantee that the browser search produces identical results to the Python reference search. Tested by running the same queries through both implementations and comparing the ranked lists. If 25/25 queries match, parity holds.

## BFS (Breadth-First Search)
A graph traversal that explores all neighbours at distance 1, then distance 2, and so on. Used for the thought pulse: BFS finds the shortest path between search results, and the pulse sprite travels along it.

## SYN2 (Binary Format)
The int8-quantized version of the search binary. Each float32 value is mapped to an int8 (-128 to 127) using per-dimension min/max scaling. Reduces file size by ~74% with negligible precision loss for cosine similarity. The browser-side parser detects SYN1 or SYN2 from the magic number and handles both.

## Int8 Quantization
Mapping floating-point values to 8-bit integers. For each dimension: `q = round((val - min) / range * 255 - 128)`. Dequantization: `val = (q + 128) * (range / 255) + min`. The error is at most 1/255 of the dimension's range.

## Sentence-Transformers
A library that produces dense vector representations of text using transformer neural networks. Used optionally in Synapse for UMAP layout (not for in-browser search, which stays LSA). The default model `all-MiniLM-L6-v2` produces 384-dimensional vectors.

## Recency Glow
A brightness modulation based on file modification time (`mtime`). In personal mode, recently modified notes glow brighter than older ones. The vertex shader reads an `aRecency` attribute (0–1 range, where 1 = most recent) and scales the base brightness accordingly.

## Repository Source
A Synapse source type that ingests code repositories. README files become hub notes, Python module/class/function docstrings become content notes. Configured with `type: repository` in the config.
