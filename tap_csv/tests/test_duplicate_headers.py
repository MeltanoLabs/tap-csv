"""Tests for rejecting CSV headers that cannot map to unique fields."""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import patch

import pytest

from tap_csv.tap import CSVStream, TapCSV

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("header", "add_metadata", "duplicate"),
    [
        ("id,email,email", False, "email"),
        ("id,name,_sdc_source_file", True, "_sdc_source_file"),
    ],
)
def test_discovery_rejects_duplicate_columns(
    tmp_path: Path,
    header: str,
    add_metadata: bool,
    duplicate: str,
) -> None:
    """Refuse to silently overwrite one field with another."""
    path = tmp_path / "customers.csv"
    path.write_text(f"{header}\n1,first,second\n", encoding="utf-8")
    config = {
        "add_metadata_columns": add_metadata,
        "files": [{"entity": "customers", "path": str(path), "keys": ["id"]}],
    }
    with pytest.raises(ValueError, match=rf"customers\.csv.*duplicate.*{duplicate}"):
        TapCSV(config=config, catalog={})


def test_sync_rejects_duplicate_columns_in_a_later_file(tmp_path: Path) -> None:
    """Check each file, including those not used for discovery."""
    first = tmp_path / "first.csv"
    second = tmp_path / "second.csv"
    first.write_text("id,name,email\n1,Ada,ada@example.test\n", encoding="utf-8")
    second.write_text("id,email,email\n2,one,two\n", encoding="utf-8")
    config = {"files": [{"entity": "people", "path": str(tmp_path), "keys": ["id"]}]}

    with patch.object(
        CSVStream, "get_file_paths", return_value=[str(first), str(second)]
    ):
        stream = TapCSV(config=config, catalog={}).streams["people"]
        with pytest.raises(ValueError, match=r"second\.csv.*duplicate.*email"):
            list(stream.get_records(None))
