"""Tests for discovery with empty CSV files."""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import patch

import pytest

from tap_csv.tap import CSVStream, TapCSV

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize("has_header", [False, True])
def test_discovery_handles_empty_csv_files(tmp_path: Path, has_header: bool) -> None:
    """Use the next file with a header or fail with a stream-specific error."""
    first = tmp_path / "empty.csv"
    first.touch()
    second = tmp_path / "people.csv"
    second.write_text("id,name\n1,Ada\n" if has_header else "", encoding="utf-8")

    file_config = {"entity": "people", "path": str(tmp_path), "keys": ["id"]}
    config = {"files": [file_config]}
    with patch.object(
        CSVStream, "get_file_paths", return_value=[str(first), str(second)]
    ):
        if not has_header:
            with pytest.raises(ValueError, match=r"Stream 'people'.*header"):
                TapCSV(config=config, catalog={})
            return

        tap = TapCSV(config=config, catalog={})
        stream = tap.streams["people"]
        assert list(stream.schema["properties"]) == ["id", "name"]
        assert list(stream.get_records(None)) == [{"id": "1", "name": "Ada"}]
