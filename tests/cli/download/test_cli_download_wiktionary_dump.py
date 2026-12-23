# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for downloading Wiktionary dumps.
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests

from scribe_data.cli.download.wiktionary_dump import download_wiktionary_dumps
from scribe_data.utils import USER_AGENT_HEADER


def test_download_wiktionary_dumps_multiple_languages(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    en_resp = MagicMock()
    en_resp.headers = {"content-length": "4"}
    en_resp.iter_content.return_value = [b"en12", b""]

    de_resp = MagicMock()
    de_resp.headers = {"content-length": "4"}
    de_resp.iter_content.return_value = [b"de34"]

    with (
        patch("scribe_data.cli.download.wiktionary_dump.requests.head") as mock_head,
        patch(
            "scribe_data.cli.download.wiktionary_dump.requests.get",
            side_effect=[en_resp, de_resp],
        ) as mock_get,
    ):
        result = download_wiktionary_dumps(
            output_dir=tmp_path, language_isos=["en", "de"], dump_snapshot="20260101"
        )

    en_path = tmp_path / "enwiktionary-pages-articles.xml.bz2"
    de_path = tmp_path / "dewiktionary-pages-articles.xml.bz2"
    assert result == de_path
    assert en_path.read_bytes() == b"en12"
    assert de_path.read_bytes() == b"de34"
    assert mock_head.call_count == 2
    assert mock_get.call_count == 2
    mock_head.assert_any_call(
        "https://dumps.wikimedia.org/dewiktionary/20260101/dewiktionary-20260101-pages-articles.xml.bz2",
        headers=USER_AGENT_HEADER,
        timeout=30,
    )
    output = capsys.readouterr().out
    assert "The following isos were successfully downloaded: en, de" in output


def test_download_wiktionary_dumps_skip_then_download_next(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    existing = tmp_path / "enwiktionary-pages-articles.xml.bz2"
    existing.write_bytes(b"old-en")

    de_resp = MagicMock()
    de_resp.headers = {"content-length": "3"}
    de_resp.iter_content.return_value = [b"new"]

    with (
        patch("scribe_data.cli.download.wiktionary_dump.requests.head"),
        patch(
            "scribe_data.cli.download.wiktionary_dump.questionary.select"
        ) as mock_select,
        patch(
            "scribe_data.cli.download.wiktionary_dump.requests.get",
            return_value=de_resp,
        ) as mock_get,
    ):
        mock_select.return_value.ask.return_value = "Skip download"
        result = download_wiktionary_dumps(
            output_dir=tmp_path, language_isos=["en", "de"]
        )

    de_path = tmp_path / "dewiktionary-pages-articles.xml.bz2"
    assert result == de_path
    assert existing.read_bytes() == b"old-en"
    assert de_path.read_bytes() == b"new"
    mock_get.assert_called_once()
    output = capsys.readouterr().out
    assert "Skipping download." in output
    assert "The following iso was successfully downloaded: de" in output


def test_download_wiktionary_dumps_overwrite_and_defaults(tmp_path: Path) -> None:
    existing = tmp_path / "enwiktionary-pages-articles.xml.bz2"
    existing.write_bytes(b"stale")

    en_resp = MagicMock()
    en_resp.headers = {"content-length": "5"}
    en_resp.iter_content.return_value = [b"fresh"]

    with (
        patch("scribe_data.cli.download.wiktionary_dump.requests.head"),
        patch(
            "scribe_data.cli.download.wiktionary_dump.questionary.select"
        ) as mock_select,
        patch(
            "scribe_data.cli.download.wiktionary_dump.requests.get",
            return_value=en_resp,
        ),
    ):
        mock_select.return_value.ask.return_value = "Download and overwrite"
        result = download_wiktionary_dumps(output_dir=tmp_path)

    assert result == existing
    assert existing.read_bytes() == b"fresh"


def test_download_wiktionary_dumps_string_and_invalid_iso(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert (
        download_wiktionary_dumps(output_dir=tmp_path, language_isos="not_a_lang")
        is None
    )
    assert "not included: not_a_lang" in capsys.readouterr().out

    with patch(
        "scribe_data.cli.download.wiktionary_dump.requests.head",
        side_effect=requests.exceptions.RequestException("404"),
    ):
        assert (
            download_wiktionary_dumps(output_dir=tmp_path, language_isos="en") is None
        )
    assert "Invalid dump date or dump not found: 404" in capsys.readouterr().out


def test_download_wiktionary_dumps_get_failure(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with (
        patch("scribe_data.cli.download.wiktionary_dump.requests.head"),
        patch(
            "scribe_data.cli.download.wiktionary_dump.requests.get",
            side_effect=requests.exceptions.RequestException("timeout"),
        ),
    ):
        result = download_wiktionary_dumps(output_dir=tmp_path, language_isos=["en"])

    assert result is None
    assert "Download failed: timeout" in capsys.readouterr().out


def test_download_wiktionary_dumps_cancelled_overwrite_prompt(tmp_path: Path) -> None:
    existing = tmp_path / "enwiktionary-pages-articles.xml.bz2"
    existing.write_bytes(b"keep")

    with (
        patch("scribe_data.cli.download.wiktionary_dump.requests.head"),
        patch(
            "scribe_data.cli.download.wiktionary_dump.questionary.select"
        ) as mock_select,
    ):
        mock_select.return_value.ask.return_value = None
        result = download_wiktionary_dumps(output_dir=tmp_path, language_isos=["en"])

    assert result is None
    assert existing.read_bytes() == b"keep"
