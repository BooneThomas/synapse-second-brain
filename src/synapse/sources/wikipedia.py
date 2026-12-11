"""Wikipedia source: download articles via MediaWiki Action API."""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Any

import requests

from synapse.notes import Note

logger = logging.getLogger("synapse.sources.wikipedia")

API_URL = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "SynapseSecondBrain/0.1 (+https://github.com/BooneThomas/synapse-second-brain)"
REQUEST_DELAY = 0.5  # seconds between requests


def _api_get(params: dict[str, str], cache_dir: Path | None = None) -> dict[str, Any]:
    """Make a cached, polite GET to the Wikipedia API."""
    params = {**params, "format": "json", "formatversion": "2", "maxlag": "5"}

    # Cache
    if cache_dir:
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache_key = json.dumps(sorted(params.items()), sort_keys=True)
        import hashlib

        cache_file = cache_dir / f"{hashlib.md5(cache_key.encode()).hexdigest()}.json"
        if cache_file.exists():
            result: dict[str, Any] = json.loads(cache_file.read_text())
            return result

    headers = {"User-Agent": USER_AGENT, "Accept-Encoding": "gzip"}

    for attempt in range(3):
        try:
            resp = requests.get(API_URL, params=params, headers=headers, timeout=30)
            resp.raise_for_status()
            data: dict[str, Any] = resp.json()

            if "error" in data:
                if data["error"].get("code") == "maxlag":
                    wait = min(10, 2**attempt)
                    logger.warning("maxlag, waiting %ds", wait)
                    time.sleep(wait)
                    continue
                raise RuntimeError(f"API error: {data['error']}")

            if cache_dir and cache_file:
                cache_file.write_text(json.dumps(data, ensure_ascii=False))

            time.sleep(REQUEST_DELAY)
            return data
        except requests.RequestException as e:
            if attempt < 2:
                wait = 2**attempt
                logger.warning("request failed (%s), retry in %ds", e, wait)
                time.sleep(wait)
            else:
                raise

    raise RuntimeError("API request failed after 3 attempts")


def _resolve_redirects(titles: list[str], cache_dir: Path | None = None) -> dict[str, str]:
    """Resolve redirects for a list of titles. Returns mapping original → resolved."""
    result: dict[str, str] = {}
    batch_size = 50

    for i in range(0, len(titles), batch_size):
        batch = titles[i : i + batch_size]
        data = _api_get(
            {
                "action": "query",
                "titles": "|".join(batch),
                "redirects": "1",
            },
            cache_dir,
        )

        # Build redirect mapping
        redirects = {r["from"]: r["to"] for r in data.get("query", {}).get("redirects", [])}
        normalized = {n["from"]: n["to"] for n in data.get("query", {}).get("normalized", [])}

        for title in batch:
            resolved = normalized.get(title, title)
            resolved = redirects.get(resolved, resolved)
            result[title] = resolved

    return result


def _get_links(titles: list[str], cache_dir: Path | None = None) -> dict[str, list[str]]:
    """Get outgoing article links for a batch of titles."""
    result: dict[str, list[str]] = {t: [] for t in titles}
    batch_size = 10

    for i in range(0, len(titles), batch_size):
        batch = titles[i : i + batch_size]
        params = {
            "action": "query",
            "titles": "|".join(batch),
            "prop": "links",
            "pllimit": "max",
            "plnamespace": "0",
        }

        data = _api_get(params, cache_dir)
        pages = data.get("query", {}).get("pages", [])

        for page in pages:
            title = page.get("title", "")
            links = [lnk["title"] for lnk in page.get("links", [])]
            result[title] = links

        # Handle continuation
        cont = data.get("continue")
        while cont:
            params_cont = {**params, **cont}
            data = _api_get(params_cont, cache_dir)
            pages = data.get("query", {}).get("pages", [])
            for page in pages:
                title = page.get("title", "")
                links = [lnk["title"] for lnk in page.get("links", [])]
                result.setdefault(title, []).extend(links)
            cont = data.get("continue")

    return result


def _get_extracts_and_descriptions(
    titles: list[str], cache_dir: Path | None = None
) -> dict[str, dict[str, Any]]:
    """Get short descriptions and intro extracts for articles."""
    result: dict[str, dict[str, Any]] = {}
    batch_size = 20

    for i in range(0, len(titles), batch_size):
        batch = titles[i : i + batch_size]
        data = _api_get(
            {
                "action": "query",
                "titles": "|".join(batch),
                "prop": "extracts|description|pageprops",
                "exintro": "1",
                "explaintext": "1",
                "exchars": "1200",
            },
            cache_dir,
        )

        pages = data.get("query", {}).get("pages", [])
        for page in pages:
            title = page.get("title", "")
            result[title] = {
                "extract": page.get("extract", ""),
                "description": page.get("description", ""),
                "pageprops": page.get("pageprops", {}),
            }

    return result


def _is_excluded(title: str, pageprops: dict[str, Any]) -> tuple[bool, str]:
    """Check if a title should be excluded."""
    if "disambiguation" in pageprops:
        return True, "disambiguation"

    prefixes = ["List of", "Index of", "Outline of", "Timeline of", "Glossary of"]
    for prefix in prefixes:
        if title.startswith(prefix):
            return True, f"prefix:{prefix}"

    # Only a number or year
    stripped = title.strip()
    if stripped.isdigit():
        return True, "number"

    return False, ""


def ingest_wikipedia(source: Any, cfg: Any) -> list[Note]:
    """Ingest Wikipedia articles based on seeds."""
    cache_dir = cfg.cache_path / "wikipedia"
    max_articles = source.max_articles

    # Load seeds
    seeds_file = source.seeds_file or "configs/wikipedia_seeds.txt"
    with open(seeds_file) as f:
        raw_seeds = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    logger.info("resolving %d seeds", len(raw_seeds))

    # Resolve redirects
    redirects = _resolve_redirects(raw_seeds, cache_dir)
    resolved_seeds = list(set(redirects.values()))
    unresolved = [s for s in raw_seeds if redirects.get(s) == s and s not in resolved_seeds]

    logger.info("resolved to %d unique seeds (%d unresolved)", len(resolved_seeds), len(unresolved))

    # Get links from all seeds
    logger.info("fetching links from seeds")
    seed_links = {}
    for seed in resolved_seeds:
        links_batch = _get_links([seed], cache_dir)
        seed_links[seed] = links_batch.get(seed, [])

    # Score candidates
    candidate_scores: dict[str, int] = {}
    for _seed_title, links in seed_links.items():
        for link in links:
            candidate_scores[link] = candidate_scores.get(link, 0) + 1

    # Get pageprops for exclusion filtering
    all_candidates = list(candidate_scores.keys())
    logger.info("checking %d candidates for exclusions", len(all_candidates))

    candidate_info = _get_extracts_and_descriptions(all_candidates[: max_articles * 2], cache_dir)

    # Filter and sort
    exclusion_counts: dict[str, int] = {}
    valid_candidates: list[tuple[str, int]] = []

    for title, score in sorted(candidate_scores.items(), key=lambda x: (-x[1], x[0])):
        info = candidate_info.get(title, {})
        pageprops: dict[str, Any] = info.get("pageprops", {})
        excluded, reason = _is_excluded(title, pageprops)
        if excluded:
            exclusion_counts[reason] = exclusion_counts.get(reason, 0) + 1
            continue
        valid_candidates.append((title, score))

    # Keep seeds + best candidates up to max_articles
    selected_titles = set(resolved_seeds)
    for title, _score in valid_candidates:
        if len(selected_titles) >= max_articles:
            break
        selected_titles.add(title)

    logger.info("selected %d articles", len(selected_titles))

    # Get extracts and descriptions for all selected
    logger.info("fetching extracts for %d articles", len(selected_titles))
    selected_list = sorted(selected_titles)
    all_info: dict[str, dict[str, Any]] = {}

    for i in range(0, len(selected_list), 20):
        batch = selected_list[i : i + 20]
        batch_info = _get_extracts_and_descriptions(batch, cache_dir)
        all_info.update(batch_info)

    # Get all links for selected articles
    logger.info("fetching links for %d articles", len(selected_list))
    all_links: dict[str, list[str]] = {}
    for i in range(0, len(selected_list), 10):
        batch = selected_list[i : i + 10]
        batch_links = _get_links(batch, cache_dir)
        all_links.update(batch_links)

    # Build notes
    notes = []
    for title in selected_list:
        info = all_info.get(title, {})
        extract = info.get("extract", "")
        description = info.get("description", "")

        # Keep only links within the selected set
        raw_links = all_links.get(title, [])
        internal_links = [lnk for lnk in raw_links if lnk in selected_titles and lnk != title]

        note_id = f"wikipedia:{title}"
        wiki_url = f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"
        notes.append(
            Note(
                id=note_id,
                title=title,
                description=description,
                text=extract,
                url=wiki_url,
                links=[f"wikipedia:{lnk}" for lnk in internal_links],
                tags=["wikipedia"],
                source="wikipedia",
                extra={"seed": title in resolved_seeds},
            )
        )

    # Snapshot
    snapshot = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_articles": len(notes),
        "seeds_requested": len(raw_seeds),
        "seeds_resolved": len(resolved_seeds),
        "seeds_unresolved": unresolved,
        "candidates_total": len(candidate_scores),
        "exclusions": exclusion_counts,
        "max_articles": max_articles,
        "articles_with_extract": sum(1 for n in notes if n.text),
        "articles_with_description": sum(1 for n in notes if n.description),
    }

    results_dir = Path("results")
    results_dir.mkdir(parents=True, exist_ok=True)
    with open(results_dir / "snapshot.json", "w") as f:
        json.dump(snapshot, f, indent=2, sort_keys=True)

    logger.info(
        "wikipedia ingest: %d articles, %d with extract",
        len(notes),
        snapshot["articles_with_extract"],
    )
    return notes
