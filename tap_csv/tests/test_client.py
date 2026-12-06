"""Tests client methods."""

from __future__ import annotations

import os

from tap_csv.tap import CSVStream, TapCSV


def test_get_file_paths_recursively():
    """Test get file paths recursively."""
    test_data_dir = os.path.dirname(os.path.abspath(__file__))

    SAMPLE_CONFIG = {
        "files": [
            {
                "entity": "test",
                "path": f"{test_data_dir}/data/subfolder1/",
                "keys": [],
            }
        ]
    }

    stream = CSVStream(
        tap=TapCSV(config=SAMPLE_CONFIG, catalog={}, state={}),
        name="test_recursive",
        file_config=SAMPLE_CONFIG.get("files")[0],
    )
    assert stream.get_file_paths() == [
        f"{test_data_dir}/data/subfolder1/alphabet.csv",
        f"{test_data_dir}/data/subfolder1/subfolder2/alphabet.csv",
    ]


def test_read_preserves_line_endings_in_quoted_fields(tmp_path):
    """Keep line endings inside fields while parsing CSV record boundaries."""
    path = tmp_path / "notes.csv"
    path.write_bytes(b'id,note\r\n1,"first\r\nsecond\rthird\nfourth"\r\n2,plain\r\n')
    file_config = {"entity": "notes", "path": str(path), "keys": ["id"]}
    tap = TapCSV(config={"files": [file_config]})
    stream = tap.streams["notes"]

    assert list(stream.get_records(None)) == [
        {"id": "1", "note": "first\r\nsecond\rthird\nfourth"},
        {"id": "2", "note": "plain"},
    ]
