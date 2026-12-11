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


def test_load_config_repository(tmp_path: Path) -> None:
    cfg_data = {
        "name": "repo",
        "sources": [
            {
                "type": "repository",
                "folders": ["/tmp/repo"],
                "folder_nodes": True,
                "drop_code_blocks": False,
            }
        ],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.sources[0].type == "repository"
    assert cfg.sources[0].folder_nodes is True
    assert cfg.sources[0].drop_code_blocks is False


def test_load_config_embed_model(tmp_path: Path) -> None:
    cfg_data = {
        "name": "neural",
        "sources": [{"type": "markdown", "folders": ["/tmp/notes"]}],
        "output_dir": str(tmp_path / "out"),
        "embed_model": "all-MiniLM-L6-v2",
        "n_components": 96,
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.embed_model == "all-MiniLM-L6-v2"
    assert cfg.n_components == 96


def test_load_config_custom_k_range(tmp_path: Path) -> None:
    cfg_data = {
        "name": "custom",
        "sources": [{"type": "markdown", "folders": ["/tmp/notes"]}],
        "output_dir": str(tmp_path / "out"),
        "k_range": [4, 12],
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.k_range == (4, 12)


def test_load_config_multiple_sources(tmp_path: Path) -> None:
    cfg_data = {
        "name": "multi",
        "sources": [
            {"type": "wikipedia", "seeds_file": "seeds.txt"},
            {"type": "markdown", "folders": ["/tmp/notes"]},
        ],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert len(cfg.sources) == 2
    assert cfg.sources[0].type == "wikipedia"
    assert cfg.sources[1].type == "markdown"


def test_load_config_defaults(tmp_path: Path) -> None:
    cfg_data = {
        "name": "defaults",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.corpus_dir == "data/corpus"
    assert cfg.cache_dir == "data/cache"
    assert cfg.n_neighbors == 15
    assert cfg.min_dist == 0.15
    assert cfg.stopwords_file == "configs/stopwords.txt"
    assert cfg.embed_model is None
    assert cfg.cluster_names == {}


def test_load_config_cluster_names(tmp_path: Path) -> None:
    cfg_data = {
        "name": "named",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
        "cluster_names": {"0": "Neural Networks", "1": "Databases"},
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.cluster_names == {"0": "Neural Networks", "1": "Databases"}


def test_load_config_missing_name(tmp_path: Path) -> None:
    cfg_data = {
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    import pytest

    with pytest.raises(KeyError):
        load_config(str(cfg_file))


def test_load_config_stopwords_file(tmp_path: Path) -> None:
    cfg_data = {
        "name": "sw",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
        "stopwords_file": "custom_stopwords.txt",
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.stopwords_file == "custom_stopwords.txt"


def test_load_config_n_neighbors(tmp_path: Path) -> None:
    cfg_data = {
        "name": "nn",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
        "n_neighbors": 20,
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.n_neighbors == 20


def test_load_config_min_dist(tmp_path: Path) -> None:
    cfg_data = {
        "name": "md",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
        "min_dist": 0.3,
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.min_dist == 0.3


def test_config_path_properties(tmp_path: Path) -> None:
    cfg_data = {
        "name": "paths",
        "sources": [{"type": "markdown", "folders": ["/tmp/notes"]}],
        "output_dir": str(tmp_path / "out"),
        "corpus_dir": str(tmp_path / "corpus"),
        "cache_dir": str(tmp_path / "cache"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.corpus_path == Path(str(tmp_path / "corpus"))
    assert cfg.output_path == Path(str(tmp_path / "out"))
    assert cfg.cache_path == Path(str(tmp_path / "cache"))


def test_load_config_n_components(tmp_path: Path) -> None:
    cfg_data = {
        "name": "nc",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
        "n_components": 32,
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))

    cfg = load_config(str(cfg_file))
    assert cfg.n_components == 32
