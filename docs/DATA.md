# Data Card — Demo Wikipedia Corpus

## Source

English Wikipedia via the MediaWiki Action API (Action API, `en.wikipedia.org`).

**Licence:** CC BY-SA 4.0. Only short introductory extracts are stored; each article
includes a link to the full page and attribution.

**User-Agent:** `SynapseSecondBrain/0.1 (+https://github.com/BooneThomas/synapse-second-brain)`

## Seed selection

46 seed article titles from `configs/wikipedia_seeds.txt`, chosen to cover the core
subfields of artificial intelligence and computer science: machine learning, NLP,
computer vision, robotics, knowledge representation, search, optimization, neural
networks, and ethics.

- Seeds resolved: **46** (0 unresolved)
- Candidates found (1-hop links from seeds): **17,507**
- Articles selected after scoring and exclusion: **1,500**

## Corpus statistics

| Metric | Value |
|---|---|
| Total articles | 1,500 |
| With non-empty extract | 1,392 (92.8%) |
| Extract length (chars) min / median / max / mean | 36 / 1,071 / 1,217 / 902 |
| Links per article min / median / max / mean | 0 / 76 / 916 / 130.4 |

Source: `results/snapshot.json`, produced by `python -m synapse ingest --config configs/demo-wikipedia.yaml`.

## Best-connected articles (by outgoing link count within corpus)

| Rank | Article | Links |
|---|---|---|
| 1 | Artificial intelligence | 916 |
| 2 | Machine learning | 757 |
| 3 | Lists of open-source AI software | 697 |
| 4 | Neuro-symbolic AI | 683 |
| 5 | Reinforcement learning | 676 |
| 6 | Artificial Intelligence Cold War | 624 |
| 7 | Large language model | 583 |
| 8 | Knowledge representation and reasoning | 572 |
| 9 | Generative pre-trained transformer | 565 |
| 10 | Transformer (deep learning) | 548 |
| 11 | Deep learning | 539 |
| 12 | Data mining | 536 |
| 13 | Generative AI | 513 |
| 14 | Neural network (machine learning) | 511 |
| 15 | Data augmentation | 498 |

## Selection algorithm

1. Resolve seeds via the MediaWiki API (handle redirects).
2. Fetch outgoing links from each seed.
3. Score each candidate: `links_from_seeds + 0.3 * log(1 + links_from_other_candidates)`.
4. Exclude: disambiguation pages, list articles, year/date articles, stubs, non-English.
5. Take the top 1,500 by score.
6. Fetch intro extracts (up to 1,200 chars) and all outgoing links.

## Bias

The corpus is biased toward the neighbourhood of the 46 seeds. Topics that are not
linked from AI/CS articles (e.g. pure mathematics, biology) are underrepresented.
Within AI, topics linked by many seeds (foundational concepts like "neural network")
are overrepresented compared to niche subfields.

## Exclusion rules

- Disambiguation pages (via `pageprops.disambiguation`)
- Articles matching patterns: `List of`, `Lists of`, `Index of`, `Outline of`,
  `Glossary of`, `Category:`, `Portal:`, year pages (4-digit titles), date pages
- Articles shorter than 50 characters after extraction
- Articles outside the main namespace

## Reproducibility

```bash
python -m synapse ingest --config configs/demo-wikipedia.yaml
```

The API cache (`data/cache/wikipedia/`) makes reruns deterministic. The cache is
gitignored; to reproduce from scratch, delete it and re-run.
