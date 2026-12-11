"""Tests for config loading and validation."""

from pathlib import Path

import yaml

from synapse.config import load_config


def test_load_config_basic(tmp_path: Path) -> None:
    cfg_data = {
        "name": "test",
        "sources": [{"type": "markdown", "folders": ["/tmp/notes"]}],
        "output_dir": str(tmp_path / "out"),
        "corpus_dir": str(tmp_path / "corpus"),
        "cache_dir": str(tmp_path / "cache"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.name == "test"
    assert len(cfg.sources) == 1
    assert cfg.sources[0].type == "markdown"
    assert cfg.n_components == 48
    assert cfg.k_range == (8, 16)


def test_load_config_wikipedia(tmp_path: Path) -> None:
    cfg_data = {
        "name": "wiki",
        "sources": [{"type": "wikipedia", "seeds_file": "seeds.txt", "max_articles": 100}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.sources[0].type == "wikipedia"
    assert cfg.sources[0].max_articles == 100
