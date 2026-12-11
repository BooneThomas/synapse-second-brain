"""Integration test: build the fixture vault end to end."""

import json
import struct
from pathlib import Path

import pytest

from synapse.config import load_config
from synapse.pipeline import run_build
from synapse.sources import ingest_all

FIXTURE_CONFIG = Path(__file__).parent.parent.parent / "configs" / "fixture.yaml"


@pytest.fixture(scope="module")
def fixture_build(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Build from the fixture vault and return the output directory."""
    out_dir = tmp_path_factory.mktemp("fixture-build")
    corpus_dir = tmp_path_factory.mktemp("fixture-corpus")

    # Modify config paths for the test
    cfg = load_config(str(FIXTURE_CONFIG))
    cfg.output_dir = str(out_dir)
    cfg.corpus_dir = str(corpus_dir)
    cfg.cache_dir = str(tmp_path_factory.mktemp("fixture-cache"))
    cfg.results_dir = str(tmp_path_factory.mktemp("fixture-results"))

    # Patch output/corpus paths
    object.__setattr__(cfg, "_output_dir", str(out_dir))
    object.__setattr__(cfg, "_corpus_dir", str(corpus_dir))

    # Ingest
    ingest_all(cfg)

    # Build
    run_build(cfg)

    return out_dir


class TestFixtureBuild:
    def test_graph_json_exists(self, fixture_build: Path) -> None:
        assert (fixture_build / "graph.json").exists()

    def test_search_bin_exists(self, fixture_build: Path) -> None:
        assert (fixture_build / "search.bin").exists()

    def test_shell_bin_exists(self, fixture_build: Path) -> None:
        assert (fixture_build / "shell.bin").exists()

    def test_meta_json_exists(self, fixture_build: Path) -> None:
        assert (fixture_build / "meta.json").exists()

    def test_node_count(self, fixture_build: Path) -> None:
        graph = json.loads((fixture_build / "graph.json").read_text())
        assert len(graph["nodes"]) == 12

    def test_cluster_count(self, fixture_build: Path) -> None:
        graph = json.loads((fixture_build / "graph.json").read_text())
        assert len(graph["clusters"]) >= 2

    def test_search_bin_header(self, fixture_build: Path) -> None:
        with open(fixture_build / "search.bin", "rb") as f:
            magic = f.read(4)
            assert magic == b"SYN2"
            n, t, d = struct.unpack("<III", f.read(12))
            assert n == 12
            assert t > 0
            assert d > 0

    def test_shell_bin_header(self, fixture_build: Path) -> None:
        with open(fixture_build / "shell.bin", "rb") as f:
            magic = f.read(4)
            assert magic == b"SHL1"
            (count,) = struct.unpack("<I", f.read(4))
            assert count > 0

    def test_deterministic(self, fixture_build: Path, tmp_path: Path) -> None:
        """Two builds from the same corpus should be byte-identical."""
        cfg = load_config(str(FIXTURE_CONFIG))
        out2 = tmp_path / "out2"
        out2.mkdir()
        cfg.output_dir = str(out2)

        # Read corpus from the fixture build's corpus
        # (we need to ingest again to a new corpus dir)
        corpus2 = tmp_path / "corpus2"
        cfg.corpus_dir = str(corpus2)
        cfg.cache_dir = str(tmp_path / "cache2")
        cfg.results_dir = str(tmp_path / "results2")
        ingest_all(cfg)
        run_build(cfg)

        for name in ["graph.json", "search.bin", "shell.bin"]:
            a = (fixture_build / name).read_bytes()
            b = (out2 / name).read_bytes()
            assert a == b, f"{name} differs between builds"
