"""Tests for config loading and validation."""

from pathlib import Path

import yaml

from synapse.config import SourceConfig, load_config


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


def test_load_config_source_ignore_globs(tmp_path: Path) -> None:
    cfg_data = {
        "name": "ig",
        "sources": [
            {
                "type": "repository",
                "folders": ["/tmp"],
                "ignore_globs": ["*.pyc", "__pycache__/**"],
            }
        ],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.sources[0].ignore_globs == ["*.pyc", "__pycache__/**"]


def test_load_config_output_dir_required(tmp_path: Path) -> None:
    import pytest

    cfg_data = {
        "name": "no-out",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    with pytest.raises(KeyError):
        load_config(str(cfg_file))


def test_load_config_empty_sources(tmp_path: Path) -> None:
    cfg_data = {
        "name": "empty",
        "sources": [],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.sources == []


def test_load_config_wikipedia_max_articles_default(tmp_path: Path) -> None:
    cfg_data = {
        "name": "wiki",
        "sources": [{"type": "wikipedia", "seeds_file": "seeds.txt"}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.sources[0].max_articles == 1500


def test_source_config_defaults(tmp_path: Path) -> None:
    cfg_data = {
        "name": "src",
        "sources": [{"type": "repository", "folders": ["/tmp/repo"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    src = cfg.sources[0]
    assert src.folder_nodes is False
    assert src.drop_code_blocks is True


def test_load_config_results_dir_default(tmp_path: Path) -> None:
    cfg_data = {
        "name": "res",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.results_dir == "results"


def test_load_config_max_articles_default(tmp_path: Path) -> None:
    cfg_data = {
        "name": "wiki",
        "sources": [{"type": "wikipedia", "seeds_file": "seeds.txt"}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.sources[0].max_articles == 1500


def test_load_config_returns_synapse_config(tmp_path: Path) -> None:
    from synapse.config import SynapseConfig

    cfg_data = {
        "name": "type-check",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg, SynapseConfig)


def test_config_has_corpus_path(tmp_path: Path) -> None:
    cfg_data = {
        "name": "cp",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert hasattr(cfg, "corpus_path")
    from pathlib import Path as P

    assert isinstance(cfg.corpus_path, P)


def test_config_has_n_components(tmp_path: Path) -> None:
    cfg_data = {
        "name": "nc",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg.n_components, int)
    assert cfg.n_components > 0


def test_load_fixture_config() -> None:
    cfg = load_config("configs/fixture.yaml")
    assert cfg.name == "Solar System (fixture)"
    assert len(cfg.sources) >= 1


def test_config_stopwords_file_exists() -> None:
    cfg = load_config("configs/fixture.yaml")
    assert Path(cfg.stopwords_file).exists()


def test_source_has_type_field() -> None:
    cfg = load_config("configs/fixture.yaml")
    for source in cfg.sources:
        assert hasattr(source, "type")
        assert source.type in ("markdown", "wikipedia", "repository")


def test_load_config_name_is_string(tmp_path: Path) -> None:
    cfg_data = {
        "name": "test-str",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg.name, str)


def test_load_config_sources_is_list(tmp_path: Path) -> None:
    cfg_data = {
        "name": "list-check",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg.sources, list)


def test_load_config_k_range_is_tuple(tmp_path: Path) -> None:
    cfg_data = {
        "name": "kr",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
        "k_range": [3, 10],
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg.k_range, tuple)
    assert len(cfg.k_range) == 2


def test_load_config_markdown_folders_list(tmp_path: Path) -> None:
    cfg_data = {
        "name": "folders",
        "sources": [{"type": "markdown", "folders": ["/tmp/a", "/tmp/b"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert len(cfg.sources[0].folders) == 2


def test_load_config_wikipedia_seeds_file(tmp_path: Path) -> None:
    cfg_data = {
        "name": "seeds",
        "sources": [{"type": "wikipedia", "seeds_file": "my_seeds.txt", "max_articles": 50}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.sources[0].seeds_file == "my_seeds.txt"


def test_config_output_path_type(tmp_path: Path) -> None:
    cfg_data = {
        "name": "op",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg.output_path, Path)


def test_config_cluster_names_default_empty(tmp_path: Path) -> None:
    cfg_data = {
        "name": "cn",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.cluster_names == {}


def test_config_embed_model_default_none(tmp_path: Path) -> None:
    cfg_data = {
        "name": "em",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.embed_model is None


def test_config_k_range_default(tmp_path: Path) -> None:
    cfg_data = {
        "name": "kr",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.k_range == (8, 16)


def test_config_n_components_default_48(tmp_path: Path) -> None:
    cfg_data = {
        "name": "nc48",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.n_components == 48


def test_config_min_dist_is_float(tmp_path: Path) -> None:
    cfg_data = {
        "name": "mdf",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg.min_dist, float)


def test_config_n_neighbors_is_int(tmp_path: Path) -> None:
    cfg_data = {
        "name": "ni",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg.n_neighbors, int)


def test_config_results_dir_is_string(tmp_path: Path) -> None:
    cfg_data = {
        "name": "rd",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg.results_dir, str)


def test_config_source_default_ignore_globs(tmp_path: Path) -> None:
    cfg_data = {
        "name": "ig",
        "sources": [{"type": "repository", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert ".git/**" in cfg.sources[0].ignore_globs


def test_config_source_max_articles_custom(tmp_path: Path) -> None:
    cfg_data = {
        "name": "ma",
        "sources": [{"type": "wikipedia", "seeds_file": "s.txt", "max_articles": 42}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.sources[0].max_articles == 42


def test_config_cache_path_is_path(tmp_path: Path) -> None:
    cfg_data = {
        "name": "cp",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
        "cache_dir": str(tmp_path / "cache"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg.cache_path, Path)


def test_source_config_all_defaults() -> None:
    s = SourceConfig(type="markdown")
    assert s.seeds_file is None
    assert s.max_articles == 1500
    assert s.folders == []
    assert s.folder_nodes is False
    assert s.drop_code_blocks is True


def test_source_config_folder_nodes() -> None:
    s = SourceConfig(type="markdown", folder_nodes=True)
    assert s.folder_nodes is True


def test_source_config_drop_code_blocks_false() -> None:
    s = SourceConfig(type="markdown", drop_code_blocks=False)
    assert s.drop_code_blocks is False


def test_config_corpus_dir_default(tmp_path: Path) -> None:
    cfg_data = {
        "name": "cd",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.corpus_dir == "data/corpus"


def test_config_cache_dir_default(tmp_path: Path) -> None:
    cfg_data = {
        "name": "ccd",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.cache_dir == "data/cache"


def test_config_stopwords_default(tmp_path: Path) -> None:
    cfg_data = {
        "name": "sw",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.stopwords_file == "configs/stopwords.txt"


def test_config_min_dist_default(tmp_path: Path) -> None:
    cfg_data = {
        "name": "mdd",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.min_dist == 0.15


def test_config_n_neighbors_default(tmp_path: Path) -> None:
    cfg_data = {
        "name": "nnd",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.n_neighbors == 15


def test_config_multiple_sources(tmp_path: Path) -> None:
    cfg_data = {
        "name": "ms",
        "sources": [
            {"type": "markdown", "folders": ["/tmp"]},
            {"type": "wikipedia", "seeds_file": "s.txt"},
        ],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert len(cfg.sources) == 2
    assert cfg.sources[0].type == "markdown"
    assert cfg.sources[1].type == "wikipedia"


def test_config_embed_model_set(tmp_path: Path) -> None:
    cfg_data = {
        "name": "emm",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
        "embed_model": "sentence-transformers/all-MiniLM-L6-v2",
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.embed_model == "sentence-transformers/all-MiniLM-L6-v2"


def test_config_cluster_names_set(tmp_path: Path) -> None:
    cfg_data = {
        "name": "cns",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
        "cluster_names": {"0": "Physics", "1": "Biology"},
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.cluster_names["0"] == "Physics"
    assert cfg.cluster_names["1"] == "Biology"


def test_config_three_sources(tmp_path: Path) -> None:
    cfg_data = {
        "name": "three",
        "sources": [
            {"type": "wikipedia", "seeds_file": "s.txt"},
            {"type": "markdown", "folders": ["/tmp/a"]},
            {"type": "repository", "folders": ["/tmp/b"]},
        ],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert len(cfg.sources) == 3
    types = [s.type for s in cfg.sources]
    assert "wikipedia" in types
    assert "markdown" in types
    assert "repository" in types


def test_config_stopwords_file_default(tmp_path: Path) -> None:
    cfg_data = {
        "name": "sd",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.stopwords_file == "configs/stopwords.txt"


def test_config_corpus_dir_is_string(tmp_path: Path) -> None:
    cfg_data = {
        "name": "cds",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg.corpus_dir, str)


def test_config_output_dir_matches(tmp_path: Path) -> None:
    out = str(tmp_path / "my-output")
    cfg_data = {
        "name": "odm",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": out,
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.output_dir == out


def test_config_name_preserved(tmp_path: Path) -> None:
    cfg_data = {
        "name": "my-brain",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.name == "my-brain"


def test_config_has_sources_attr(tmp_path: Path) -> None:
    cfg_data = {
        "name": "attr",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert hasattr(cfg, "sources")


def test_config_sources_nonempty(tmp_path: Path) -> None:
    cfg_data = {
        "name": "ne",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert len(cfg.sources) > 0


def test_source_config_type_is_string() -> None:
    s = SourceConfig(type="markdown")
    assert isinstance(s.type, str)


def test_source_config_max_articles_is_int() -> None:
    s = SourceConfig(type="wikipedia", max_articles=100)
    assert isinstance(s.max_articles, int)


def test_config_k_range_lower_less_than_upper(tmp_path: Path) -> None:
    cfg_data = {
        "name": "kr2",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
        "k_range": [4, 12],
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.k_range[0] < cfg.k_range[1]


def test_config_n_components_positive(tmp_path: Path) -> None:
    cfg_data = {
        "name": "ncp",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.n_components > 0


def test_config_min_dist_positive(tmp_path: Path) -> None:
    cfg_data = {
        "name": "mdp",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.min_dist > 0


def test_config_n_neighbors_positive(tmp_path: Path) -> None:
    cfg_data = {
        "name": "nnp",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert cfg.n_neighbors > 0


def test_source_config_ignore_globs_is_list() -> None:
    s = SourceConfig(type="repository")
    assert isinstance(s.ignore_globs, list)


def test_source_config_folders_is_list() -> None:
    s = SourceConfig(type="markdown", folders=["/tmp/a"])
    assert isinstance(s.folders, list)


def test_config_name_is_nonempty(tmp_path: Path) -> None:
    cfg_data = {
        "name": "myname",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert len(cfg.name) > 0


def test_config_corpus_path_is_path(tmp_path: Path) -> None:
    cfg_data = {
        "name": "cpp",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert isinstance(cfg.corpus_path, Path)


def test_source_config_seeds_file_none_by_default() -> None:
    s = SourceConfig(type="markdown")
    assert s.seeds_file is None


def test_source_config_folder_nodes_false_by_default() -> None:
    s = SourceConfig(type="markdown")
    assert s.folder_nodes is False


def test_source_config_drop_code_blocks_true_by_default() -> None:
    s = SourceConfig(type="markdown")
    assert s.drop_code_blocks is True


def test_config_results_dir_is_nonempty(tmp_path: Path) -> None:
    cfg_data = {
        "name": "rdn",
        "sources": [{"type": "markdown", "folders": ["/tmp"]}],
        "output_dir": str(tmp_path / "out"),
    }
    cfg_file = tmp_path / "test.yaml"
    cfg_file.write_text(yaml.dump(cfg_data))
    cfg = load_config(str(cfg_file))
    assert len(cfg.results_dir) > 0
