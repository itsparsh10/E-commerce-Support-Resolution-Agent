"""Smoke tests for bootstrap helpers (no network)."""

from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap import vector_index_ready


def test_vector_index_ready_false_on_empty_tmpdir(tmp_path: Path) -> None:
    assert vector_index_ready(tmp_path) is False


def test_vector_index_ready_true_when_files_exist(tmp_path: Path) -> None:
    vs = tmp_path / "vectorstore"
    vs.mkdir()
    (vs / "index.faiss").write_bytes(b"x")
    (vs / "index.pkl").write_bytes(b"x")
    assert vector_index_ready(tmp_path) is True
