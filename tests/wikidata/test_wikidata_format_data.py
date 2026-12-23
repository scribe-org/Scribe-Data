# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for formatting queried Wikidata JSON exports.
"""

import json
from pathlib import Path

import pytest

from scribe_data.wikidata.format_data import format_data


def test_format_data_sorts_entries_without_multiple_forms_note(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    lang_dir = tmp_path / "german"
    lang_dir.mkdir(parents=True)
    raw_file = lang_dir / "nouns.json"
    queried_file = lang_dir / "nouns_queried.json"
    queried_file.write_text("[]", encoding="utf-8")

    raw_rows = [
        {
            "lexemeID": "L200",
            "lastModified": "2026-01-02T00:00:00Z",
            "noun": "Haus",
            "gender": "neuter",
        },
        {
            "lexemeID": "L100",
            "lastModified": "2026-01-01T00:00:00Z",
            "noun": "Baum",
            "gender": "masculine",
        },
    ]
    raw_file.write_text(json.dumps(raw_rows), encoding="utf-8")

    format_data(dir_path=tmp_path, language="German", data_type="nouns")

    exported = json.loads(raw_file.read_text(encoding="utf-8"))
    assert list(exported.keys()) == ["L100", "L200"]
    assert exported["L100"] == {
        "lastModified": "2026-01-01T00:00:00Z",
        "noun": "Baum",
        "gender": "masculine",
    }
    assert not queried_file.exists()
    assert (
        "Multiple versions of forms have been returned" not in capsys.readouterr().out
    )


def test_format_data_merges_duplicate_lexeme_fields_and_prints_note(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    lang_dir = tmp_path / "german"
    lang_dir.mkdir(parents=True)
    raw_file = lang_dir / "verbs.json"

    raw_rows = [
        {
            "lexemeID": "L10",
            "lastModified": "2026-01-01T00:00:00Z",
            "infinitive": "gehen",
            "auxiliary": "",
        },
        {
            "lexemeID": "L10",
            "lastModified": "2026-01-02T00:00:00Z",
            "infinitive": "gehn",
            "auxiliary": "sein",
            "pastParticiple": "gegangen",
            "unusedEmpty": "",
        },
        {
            "lexemeID": "L10",
            "lastModified": "2026-01-03T00:00:00Z",
            "infinitive": "gehen",
        },
    ]
    raw_file.write_text(json.dumps(raw_rows), encoding="utf-8")

    format_data(dir_path=tmp_path, language="German", data_type="verbs")

    exported = json.loads(raw_file.read_text(encoding="utf-8"))
    assert exported == {
        "L10": {
            "lastModified": "2026-01-01T00:00:00Z",
            "infinitive": "gehen | gehn",
            "auxiliary": "sein",
            "pastParticiple": "gegangen",
        }
    }
    assert "Multiple versions of forms have been returned" in capsys.readouterr().out
