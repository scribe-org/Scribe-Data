# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for generating Scribe-Data log files.
"""

import json
import re
from pathlib import Path

import pytest

from scribe_data.cli.log_file import generate


@pytest.fixture
def export_dir(tmp_path: Path) -> Path:
    """Write a small export with two languages and uneven field counts."""
    exports = tmp_path / "exports"
    english = exports / "english"
    french = exports / "french"
    english.mkdir(parents=True)
    french.mkdir()

    (english / "verbs.json").write_text(
        json.dumps(
            {
                "L1": {
                    "infinitive": "walk",
                    "simplePast": "walked",
                    "lastModified": "2026-01-01",
                },
                "L2": {"infinitive": "run", "lastModified": "2026-01-02"},
            }
        ),
        encoding="utf-8",
    )
    (french / "nouns.json").write_text(
        json.dumps({"L3": {"singular": "chat", "plural": "chats"}}), encoding="utf-8"
    )
    (exports / "README.txt").write_text("Export notes", encoding="utf-8")
    (english / "notes.txt").write_text("Language notes", encoding="utf-8")
    return exports


@pytest.mark.parametrize(
    ("include_fields", "log_type", "expected"),
    [
        pytest.param(
            False,
            "data_types",
            {"english": {"verbs": 2}, "french": {"nouns": 1}},
            id="data-types",
        ),
        pytest.param(
            True,
            "data_type_fields",
            {
                "english": {"verbs": {"infinitive": 2, "simplePast": 1}},
                "french": {"nouns": {"singular": 1, "plural": 1}},
            },
            id="fields",
        ),
    ],
)
def test_generate_log_file_writes_expected_counts(
    include_fields: bool,
    log_type: str,
    expected: dict[str, dict[str, int | dict[str, int]]],
    export_dir: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    log_dir = tmp_path / "logs"
    monkeypatch.setattr(generate, "DEFAULT_LOG_FILES_EXPORT_DIR", log_dir)

    generate.generate_log_file(output_dir=export_dir, include_fields=include_fields)

    (log_file,) = log_dir.iterdir()
    assert re.fullmatch(
        rf"scribe_data_log_file_{log_type}_[0-9]{{14}}\.json", log_file.name
    )
    assert json.loads(log_file.read_text(encoding="utf-8")) == expected
