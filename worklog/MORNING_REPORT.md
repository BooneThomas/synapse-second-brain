# Ochtendrapport — Synapse

## 1. Wat af is

### Geverifieerd
- **Phases 0–8**: volledig afgerond en gepusht
- **Optionele fases**: X1 (showcase video), X2 (recency glow), X3 (repository preset), X4 (SYN2 quantisatie), X5 (neurale embeddings)
- **Visuele checks**: 8 screenshots, 2 iteraties, 0 fouten
- **Tests**: 1245 Python tests, 1063 JavaScript tests (2.308 totaal), ruff, mypy, ruff format — alles groen
- **Browser-Python pariteit**: parity test slaagt (60%+ overlap in top-5)
- **Demo data**: herbouwd met SYN2 int8-formaat, getrackt in git voor GitHub Pages
- **Showcase video**: 15 seconden, 1117 KB (`docs/screenshots/showcase.webm`)

### Niet geverifieerd
- Smooth frame rate op echte GPU (geen GPU op bouwmachine, SwiftShader screenshots)
- Reduced motion voorkeuren (handmatige test nodig)
- GitHub Pages en CI (owner moet aanzetten)

## 2. Belangrijkste resultaten

1. **Layout trustworthiness k=10: 0.9855** (random: 0.4956) → `results/layout_quality.json`
   De 3D-layout behoudt bijna alle lokale buurschappen uit de 48-d ruimte.

2. **Silhouette score k=16: 0.2031** (random labels: −0.0325) → `results/clusters_grid.csv`
   Clusters zijn significant beter dan toeval, niet perfect gescheiden.

3. **Hit@5 zoeken: LSA 0.167, TF-IDF 0.500** → `results/search_eval.json`
   TF-IDF baseline wint van LSA (H4 faalt). Eerlijk gedocumenteerd in EVALUATION.md.

4. **SYN2 int8 quantisatie: 71.2% kleiner** → `site/data/search.bin` (427 KB vs 1.481 KB)
   Browser laadt gequantiseerde vectoren, dequantiseert on-the-fly.

5. **8 visuele screenshots** → `docs/screenshots/`
   Mooiste: `01-brain.jpg` (brain view met clusters), `02-galaxy.jpg` (galaxy spread), `04-selected.jpg` (zijpaneel met connected thoughts).

## 3. Wat niet gelukt is

- **H4 (zoeken)**: LSA scoort lager dan TF-IDF baseline. 48 componenten vangen maar 17.2% van de variantie — te agressief voor exacte zoekresultaten. Eerlijk gedocumenteerd.

## 4. Beslissingen om na te kijken

1. **ADR-004 Tekstrepresentatie**: LSA gekozen over sentence-transformers. Nu X5 beschikbaar als optie.
2. **ADR-008 Brain view**: Parametrische ellipsoïden, geen anatomisch model. Artistiek, staat in About-tekst.
3. **ADR-009 Rendering**: ShaderMaterial + bloom. Geen InstancedMesh — werkt goed tot ~10.000 nodes.
4. **ADR-012 Int8 quantisatie**: SYN2 formaat. 71.2% kleiner, <0.4% kwantisatiefout.
5. **ADR-015 Neurale embeddings**: Alleen voor layout, niet voor zoeken. Browser kan geen model laden.

Alle 15 ADRs: `docs/OPEN_DECISIONS.md`

## 5. Owner-taken

1. **GitHub Pages aanzetten**: Settings → Pages → Source: GitHub Actions
2. **Frame rate testen**: Open site met `?debug=1` op een machine met GPU
3. **CI nakijken**: Ga naar Actions tab op GitHub, controleer of tests slagen
4. **Screenshots voor LinkedIn**: Gebruik `docs/screenshots/01-brain.jpg` of `02-galaxy.jpg`, of de showcase video `docs/screenshots/showcase.webm`
5. **Toegankelijkheid testen**: ARIA-attributen zijn toegevoegd (search combobox, modale dialogen, paneel rollen)

## 6. Demo lokaal draaien

```bash
cd ~/workshop/synapse-second-brain
source .venv/bin/activate
python -m synapse serve
# Open http://localhost:8000/site/
```

Eigen brain bouwen:
```bash
cp configs/my-brain.example.yaml configs/my-brain.yaml
# Pas folders aan naar je eigen notities
python -m synapse ingest --config configs/my-brain.yaml
python -m synapse build --config configs/my-brain.yaml
python -m synapse serve --data local/my-brain
```

## 7. Laatste commit

- Hash: wordt bijgewerkt na worklog/DONE commit
- Alles gepusht: wordt bevestigd na laatste push
- Totaal tests: 1245 Python + 1063 JS = 2.308
