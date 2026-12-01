# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for comparing Scribe-Data log files.
"""

import json
from pathlib import Path

import pytest

from scribe_data.cli.log_file import compare


@pytest.fixture
def log_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(compare, "DEFAULT_LOG_FILES_EXPORT_DIR", tmp_path)
    return tmp_path


def write_field_log(log_dir: Path, timestamp: str, counts: dict[str, int]) -> None:
    log_file = log_dir / f"scribe_data_log_file_data_type_fields_{timestamp}.json"
    log_file.write_text(json.dumps({"english": {"verbs": counts}}), encoding="utf-8")


def test_compare_log_files_ignores_field_only_in_earlier_log(
    log_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_field_log(
        log_dir, "20260101000000", {"infinitive": 100, "englishPastParticiple": 50}
    )
    write_field_log(log_dir, "20260102000000", {"infinitive": 90})

    compare.compare_log_files(include_fields=True, fail_under=90)

    output = capsys.readouterr().out
    assert "- English verbs infinitive: -10" in output
    assert "englishPastParticiple" not in output


def test_compare_log_files_rejects_shared_field_below_threshold(log_dir: Path) -> None:
    write_field_log(log_dir, "20260101000000", {"infinitive": 100})
    write_field_log(log_dir, "20260102000000", {"infinitive": 89})

    with pytest.raises(ValueError, match=r"English verbs infinitive: 89(?:\.0+)?%"):
        compare.compare_log_files(include_fields=True, fail_under=90)
