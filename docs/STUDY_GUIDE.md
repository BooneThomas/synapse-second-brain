# Studiegids — Synapse: een levende 3D-kaart van kennis

> Dit document is in het Nederlands geschreven. Alle andere bestanden zijn in het Engels.

## Korte pitch (30 seconden)

Synapse maakt van een verzameling teksten een gloeiend 3D-netwerk dat je kunt verkennen in
je browser. Het gebruikt LSA om teksten om te zetten naar vectoren, UMAP om die vectoren in
3D te plaatsen, en k-means om clusters te vinden. De publieke demo toont 1.500 Wikipedia-
artikelen over AI. Dezelfde engine kan je eigen Obsidian-notities visualiseren.

## Langere pitch (2 minuten)

Kennistools zoals Obsidian tonen notities als een platte graaf van punten en lijnen. Synapse
maakt dat idee visueel aantrekkelijk en tegelijk inhoudelijk. Elk punt is een artikel,
geplaatst op basis van de inhoud (niet willekeurig), en geclusterd in groepen die automatisch
een naam krijgen. Je kunt zoeken: de zoekopdracht "how computers understand images" vindt
"Computer vision" zonder dat die woorden in het artikel hoeven te staan — dat is het verschil
met zoeken op trefwoorden. De "thought pulse" laat het kortste pad door het netwerk zien.

Er zijn twee weergaven: Galaxy (de echte posities uit UMAP) en Brain (een artistieke
brainvorm). De Brain-weergave ziet er indrukwekkend uit maar beweert niet dat de clusters
neurowetenschappelijk kloppen — dat staat expliciet in de About-tekst.

Alles draait statisch in de browser: geen server nodig, geen data naar buiten. Persoonlijke
notities blijven lokaal.

## Eén zoekopdracht van begin tot eind

Stel dat de gebruiker zoekt op "teaching machines from examples".

1. **Tokenize** (in de browser, `text.js`): NFKD-normalisatie, lowercase, `[a-z0-9]+` runs →
   `["teaching", "machines", "examples"]`. Stopwoorden en korte tokens verwijderd.
2. **TF-IDF query vector**: voor elke term: `(1 + log(count)) × idf[term]`, daarna
   L2-normaliseren. Resultaat: een sparse vector in de vocabulaire-ruimte (~5.000 termen).
3. **Project naar LSA-ruimte**: `z = SVD_components × query_vector`, L2-normaliseren.
   Resultaat: een 48-dimensionale vector.
4. **Score**: cosinus-similariteit `dot(nodeVector, z)` voor elk van de 1.500 nodes.
   Titelboost: +0.05 × overlap als querytermen in de titel voorkomen.
5. **Rank**: top-8 op score. Resultaat: "Machine learning" en "Supervised learning"
   komen bovenaan, ook al staan de woorden "teaching" en "examples" er niet letterlijk in.
6. **Thought pulse**: BFS vindt het kortste pad van resultaat 1 naar resultaat 2. Een
   lichtpunt reist langs dit pad; elke node flitst op bij aankomst.

## ADR-tabel

| # | Probleem | Gekozen | Afgewezen | Anders als... |
|---|---|---|---|---|
| 1 | Stack | Vanilla JS + three.js vendored | React Three Fiber | ...we een bestaand team hadden met React-ervaring |
| 2 | Teststrategie | pytest + Playwright | Jest + geen browser | ...we geen headless screenshots nodig hadden |
| 3 | Demacorpus | 1.500 artikelen via seed-uitbreiding | Handmatige lijst | ...we een breder domein wilden |
| 4 | Tekstrepresentatie | TF-IDF + SVD (LSA) | Word2Vec / BERT | ...we een GPU hadden voor training |
| 5 | 3D-layout | UMAP | t-SNE alleen | ...het corpus kleiner was dan 50 nodes |
| 6 | Clustering | k-means + silhouette | HDBSCAN | ...we niet-sferische clusters verwachtten |
| 7 | Display-edges | 8 per node, mutual preferred | Alle edges | ...het corpus kleiner was |
| 8 | Brain-weergave | Parametrische ellipsoïden | 3D-hersenmodel | ...neurowetenschappelijke nauwkeurigheid nodig was |
| 9 | Rendering | ShaderMaterial + bloom | InstancedMesh | ...we meer dan 50.000 nodes hadden |
| 10 | Zoeken | Binair SYN1-formaat in browser | JSON-index / server | ...het corpus groter was dan 50.000 |
| 11 | Persoonlijk | Output naar gitignored `local/` | Apart repo | ...we data wilden delen |
| 12 | Zoekindex-grootte | Int8-quantisatie (SYN2) | Float32 (SYN1) | ...de waarden hogere precisie nodig hadden |
| 13 | Repository-preset | AST docstring-extractie | Markdown hergebruiken | ...we niet-Python talen ondersteunden |
| 14 | Recentie-weergave | Helderheidsmodulatie van mtime | Kleurgradiënt | ...er meer visuele kanalen beschikbaar waren |
| 15 | Neurale embeddings | Layout-only met sentence-transformers | Alles neuraal | ...we een server hadden voor zoeken |

## 15 mogelijke interviewvragen met antwoorden

**1. Wat doet LSA, in eenvoudige woorden?**
LSA maakt een compacte samenvatting van de woorden in een tekst. Het begint met TF-IDF
(welke woorden zijn belangrijk in dit document vergeleken met alle documenten?) en gebruikt
SVD om die grote matrix te verkleinen naar 48 dimensies. Woorden die vaak samen voorkomen
(zoals "neural" en "network") eindigen dichtbij in deze ruimte.

**2. Waarom 48 dimensies?**
Te weinig dimensies (bijv. 10) verliezen nuance — alles lijkt op elkaar. Te veel (bijv. 200)
overfitting op ruis. 48 is een gangbare keuze voor een corpus van ~1.500 documenten.

**3. Wat meet trustworthiness?**
Het kijkt of de k dichtstbijzijnde buren in de originele 48-d ruimte ook dichtbij staan in
de 3D-layout. Een score van 1.0 is perfect; een willekeurige plaatsing geeft een lage
baseline. Onze score staat in `results/layout_quality.json`.

**4. Hoe werd k gekozen?**
We proberen k = 8 tot 16, trainen k-means voor elk, en kiezen de k met de hoogste gemiddelde
silhouette-score. De silhouette meet hoe goed elk punt bij zijn cluster past vergeleken met
het dichtstbijzijnde andere cluster.

**5. Hoe werken shaders?**
De vertex shader draait voor elk punt en bepaalt de positie op het scherm en de grootte
(kleiner als het verder weg is). De fragment shader draait voor elke pixel en maakt de zachte
cirkel met de gaussische gloed. Beide draaien op de GPU (of SwiftShader op CPU).

**6. Hoe maakt bloom de gloed?**
UnrealBloomPass doet drie dingen: (1) extract heldere pixels, (2) blur ze met een Gaussian,
(3) voeg het resultaat terug bij het origineel. Heldere punten "bloeden" licht naar hun
omgeving.

**7. Waarom één Points-object in plaats van 1.500 losse meshes?**
Eén draw call voor alle nodes. Met losse meshes zou de GPU 1.500 keer tekenen, wat te
langzaam is.

**8. Hoe werkt raycasting?**
Een ray wordt geschoten van de camera door de muispositie de 3D-scène in. Het eerste punt
dat de ray raakt is de hover. De drempel is afstandsafhankelijk zodat veraf gelegen punten
nog raakbaar zijn.

**9. Wat is het verschil tussen Brain en Galaxy view?**
Galaxy toont de echte semantische posities uit UMAP. Brain mapt clusters naar ellipsoïde
hersenregio's via het Hongaarse algoritme — het ziet er mooi uit maar beweert niet dat
"Machine learning" in de frontale kwab thuishoort.

**10. Hoe werkt de thought pulse?**
BFS vindt het kortste ongewogen pad tussen zoekresultaat 1 en 2 (max 6 hops). Een lichtpunt
reist langs dit pad met 90 eenheden/s. Elke node flitst bij aankomst.

**11. Hoe weet je dat de browserzoekopdracht dezelfde resultaten geeft als Python?**
De tokenizer in `text.js` volgt exact dezelfde regels als `text.py`. We testen dit met
25 queries in `eval/search_queries.yaml` en vergelijken de top-5 resultaten.

**12. Wat zou je verbeteren?**
De neurale embeddings (sentence-transformers) zijn al toegevoegd als optie voor de layout
(ADR-015). Volgende stap: een HNSW-index voor grotere corpora. Een echte brain atlas in
plaats van parametrische ellipsoïden.

**13. Waarom geen bundler?**
Import maps laten de browser ES-modules resolven zonder build step. Dit houdt het project
simpel en makkelijk uit te leggen.

**14. Hoe bescherm je persoonlijke data?**
De output gaat naar `local/` (gitignored). De site maakt geen externe verzoeken. De config
(`my-brain.yaml`) is ook gitignored.

**15. Hoe zou je dit project schalen naar 100.000 artikelen?**
LSA-vectoren passen nog in het geheugen. De bottleneck is de in-browser zoekopdracht (O(n×d)):
die zou ik vervangen door een HNSW-index. De 3D-scène zou LOD (level of detail) nodig hebben.

## Zwakke punten en hoe ze te benoemen

- **LSA begrijpt geen woordvolgorde.** "The cat sat on the mat" en "The mat sat on the cat"
  geven dezelfde vector. Zeg: "De in-browser zoekopdracht gebruikt LSA omdat het zonder model
  draait. Voor de layout kan optioneel sentence-transformers worden gebruikt (`embed_model` in
  config), wat betere clustering geeft."
- **De Brain-weergave is artistiek.** Zeg: "Ik vind het belangrijk om eerlijk te zijn; daarom
  staat er in de About-tekst dat het een artistieke weergave is."
- **Kleine corpus.** 1.500 artikelen is genoeg om de techniek te demonstreren, maar te klein
  voor productiegebruik.

## Getallen om te kennen

- 1.500 artikelen, ~6.000 unieke termen
- 48 LSA-dimensies (explained variance ratio: 0.172)
- Trustworthiness k=10: **0.9855** (random baseline: 0.4956) → `results/layout_quality.json`
- Silhouette: **0.2031** bij k=16 (random labels: −0.0325) → `results/clusters_grid.csv`
- Cluster–link agreement: **0.2498** (random: 0.0704) → `results/cluster_link_agreement.json`
- Brain neighbourhood overlap: **0.5281** (random: 0.1053) → `results/brain_neighbourhood.json`
- Zoekresultaten: zie `results/search_eval.json`

## Demoscript

| Actie | Verwacht resultaat | Wat te zeggen |
|---|---|---|
| Open de site | Brain-weergave met gloeiende clusters | "Dit is Synapse — elk punt is een Wikipedia-artikel over AI" |
| Hover op een punt | Label verschijnt, buren lichten op | "Je ziet de directe verbindingen van dit artikel" |
| Klik op een punt | Zijpaneel met titel, beschrijving, buren | "Het paneel toont de samenvatting en verbonden concepten" |
| Druk op B | Morph naar Galaxy-weergave | "Galaxy toont de echte semantische afstanden uit UMAP" |
| Zoek "how robots learn" | Resultaten met kleurstippen | "LSA vindt artikelen over reinforcement learning en robotica" |
| Bekijk de pulse | Lichtpunt reist langs het kortste pad | "De pulse toont hoe concepten verbonden zijn" |
| Klik op een cluster in de legenda | Solo-weergave | "Je kunt filteren op één cluster" |

## Cheat sheet (één pagina)

```
LSA = TF-IDF + SVD → 48-d vectoren
UMAP: 48-d → 3D (Galaxy view)
k-means: k gekozen op silhouette (k=8–16)
Brain: ellipsoïden + Hongaars algoritme
Rendering: Points + ShaderMaterial + UnrealBloomPass
Zoeken: TF-IDF query → project naar LSA → cosinus-score
Pulse: BFS kortste pad

Bestanden:
  graph.json = nodes + clusters + edges
  search.bin = SYN2 header + int8 vectors + int8 components + idf + vocab
  shell.bin  = SHL1 header + 3D punten

Commando's:
  python -m synapse ingest --config configs/demo-wikipedia.yaml
  python -m synapse build  --config configs/demo-wikipedia.yaml
  python -m synapse eval   --config configs/demo-wikipedia.yaml
  python -m synapse serve
  python -m synapse check-visual
```
