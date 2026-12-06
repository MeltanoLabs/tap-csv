"""Regression tests for reading several CSV files as one stream."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tap_csv.client import CSVStream
from tap_csv.tap import TapCSV

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize("add_metadata", [False, True])
def test_directory_rows_use_their_own_headers(
    tmp_path: Path, add_metadata: bool
) -> None:
    """Bind streamed values by each file's column names."""
    first = tmp_path / "first.csv"
    second = tmp_path / "second.csv"
    first.write_text("id,name\n1,Ada\n", encoding="utf-8")
    second.write_text("name,id\nGrace,2\n", encoding="utf-8")
    tap = TapCSV(
        config={
            "add_metadata_columns": add_metadata,
            "files": [{"entity": "people", "path": str(tmp_path), "keys": ["id"]}],
        }
    )
    stream = tap.streams["people"]
    assert isinstance(stream, CSVStream)
    stream.file_paths = [str(first), str(second)]

    records = list(stream.get_records(None))

    assert [(record["id"], record["name"]) for record in records] == [
        ("1", "Ada"),
        ("2", "Grace"),
    ]
    if add_metadata:
        assert records[1]["_sdc_source_file"] == str(second)
        assert records[1]["_sdc_source_lineno"] == 1


def test_directory_rejects_incompatible_headers(tmp_path: Path) -> None:
    """Fail explicitly when a file has a different schema."""
    first = tmp_path / "first.csv"
    second = tmp_path / "second.csv"
    first.write_text("id,name\n1,Ada\n", encoding="utf-8")
    second.write_text("id,email\n2,grace@example.test\n", encoding="utf-8")
    tap = TapCSV(
        config={
            "files": [{"entity": "people", "path": str(tmp_path), "keys": ["id"]}],
        }
    )
    stream = tap.streams["people"]
    assert isinstance(stream, CSVStream)
    stream.file_paths = [str(first), str(second)]

    with pytest.raises(ValueError, match=r"second\.csv.*columns"):
        list(stream.get_records(None))
