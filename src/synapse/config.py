"""Configuration loading and validation."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class SourceConfig:
    type: str
    seeds_file: str | None = None
    max_articles: int = 1500
    folders: list[str] = field(default_factory=list)
    ignore_globs: list[str] = field(
        default_factory=lambda: [
            ".git/**",
            ".obsidian/**",
            "node_modules/**",
            ".venv/**",
            "**/.pytest_cache/**",
        ]
    )
    folder_nodes: bool = False
    drop_code_blocks: bool = True


@dataclass
class SynapseConfig:
    name: str
    sources: list[SourceConfig]
    output_dir: str
    corpus_dir: str
    cache_dir: str
    n_components: int = 48
    n_neighbors: int = 15
    min_dist: float = 0.15
    k_range: tuple[int, int] = (8, 16)
    cluster_names: dict[str, str] = field(default_factory=dict)
    stopwords_file: str = "configs/stopwords.txt"
    results_dir: str = "results"
    embed_model: str | None = None

    @property
    def corpus_path(self) -> Path:
        return Path(self.corpus_dir)

    @property
    def output_path(self) -> Path:
        return Path(self.output_dir)

    @property
    def cache_path(self) -> Path:
        return Path(self.cache_dir)


def load_config(path: str) -> SynapseConfig:
    """Load and validate a build config from a YAML file."""
    with open(path) as f:
        raw: dict[str, Any] = yaml.safe_load(f)

    sources = []
    for s in raw.get("sources", []):
        sources.append(
            SourceConfig(
                type=s["type"],
                seeds_file=s.get("seeds_file"),
                max_articles=s.get("max_articles", 1500),
                folders=s.get("folders", []),
                ignore_globs=s.get(
                    "ignore_globs",
                    [
                        ".git/**",
                        ".obsidian/**",
                        "node_modules/**",
                        ".venv/**",
                        "**/.pytest_cache/**",
                    ],
                ),
                folder_nodes=s.get("folder_nodes", False),
                drop_code_blocks=s.get("drop_code_blocks", True),
            )
        )

    k_range_raw = raw.get("k_range", [8, 16])
    return SynapseConfig(
        name=raw["name"],
        sources=sources,
        output_dir=raw["output_dir"],
        corpus_dir=raw.get("corpus_dir", "data/corpus"),
        cache_dir=raw.get("cache_dir", "data/cache"),
        n_components=raw.get("n_components", 48),
        n_neighbors=raw.get("n_neighbors", 15),
        min_dist=raw.get("min_dist", 0.15),
        k_range=(k_range_raw[0], k_range_raw[1]),
        cluster_names=raw.get("cluster_names", {}),
        stopwords_file=raw.get("stopwords_file", "configs/stopwords.txt"),
        embed_model=raw.get("embed_model"),
    )
