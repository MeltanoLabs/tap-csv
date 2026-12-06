"""Tests for rejecting CSV headers that cannot map to unique fields."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tap_csv.tap import TapCSV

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
