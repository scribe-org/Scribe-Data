# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for the contract checking functionality in the CLI.
"""

import json
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from scribe_data.cli.contracts.check import (
    check_contract_data_completeness,
    check_contracts,
    print_missing_forms,
)


@pytest.fixture
def mock_export_dir(tmp_path: Path) -> Path:
    """
    Create a mock export directory structure for testing.
    """
    # Create language directories.
    en_dir = tmp_path / "english"
    es_dir = tmp_path / "spanish"
    en_dir.mkdir()
    es_dir.mkdir()

    en_nouns = {
        "word1": {"singular": "word1", "plural": "words1"},
        "word2": {"singular": "word2", "plural": "words2"},
    }
    en_verbs = {
        "verb1": {"infinitive": "verb1", "present": "verbs1", "past": "verbed1"},
        "verb2": {"infinitive": "verb2", "present": "verbs2", "past": "verbed2"},
    }
    es_nouns = {
        "palabra1": {
            "singular": "palabra1",
            "plural": "palabras1",
            "masculine": "m",
            "feminine": "f",
        },
        "palabra2": {
            "singular": "palabra2",
            "plural": "palabras2",
            "masculine": "m",
            "feminine": "f",
        },
    }

    with open(en_dir / "nouns.json", "w") as f:
        json.dump(en_nouns, f)
    with open(en_dir / "verbs.json", "w") as f:
        json.dump(en_verbs, f)
    with open(es_dir / "nouns.json", "w") as f:
        json.dump(es_nouns, f)

    return tmp_path


@pytest.fixture
def mock_contract_metadata() -> dict[str, Any]:
    """
    Mock contract metadata with proper structure.
    """
    return {
        "nouns": ["singular", "plural"],
        "verbs": ["infinitive", "present", "past", "future"],
    }


@patch("scribe_data.cli.contracts.check.check_contract_data_completeness")
@patch("scribe_data.cli.contracts.check.print_missing_forms")
def test_cli_contracts_with_dir(
    mock_print: MagicMock, mock_check: MagicMock, mock_export_dir: Path
) -> None:
    """
    Test check_contracts with a specified directory.
    """
    mock_check.return_value = {}

    check_contracts(output_dir=str(mock_export_dir))

    mock_check.assert_called_once_with(mock_export_dir)
    mock_print.assert_called_once_with({})


@patch("scribe_data.cli.contracts.check.check_contract_data_completeness")
@patch("scribe_data.cli.contracts.check.print_missing_forms")
def test_cli_contracts_default_dir(
    mock_print: MagicMock, mock_check: MagicMock
) -> None:
    """
    Test check_contracts with default directory.
    """
    mock_check.return_value = {}

    with patch("scribe_data.cli.contracts.check.Path") as mock_path:
        mock_path.return_value.exists.return_value = True

        check_contracts()

        mock_check.assert_called_once()
        mock_print.assert_called_once_with({})


@patch("scribe_data.cli.contracts.check.Path")
def test_cli_contracts_nonexistent_dir(mock_path: MagicMock) -> None:
    """
    Test check_contracts with a nonexistent directory.
    """
    mock_path.return_value.exists.return_value = False

    with patch("builtins.print") as mock_print:
        with pytest.raises(SystemExit) as exc_info:
            check_contracts(output_dir="nonexistent_dir")

    assert exc_info.value.code == 1
    mock_print.assert_called_once()
    assert "Error: Directory" in mock_print.call_args[0][0]
    assert "does not exist" in mock_print.call_args[0][0]


@patch("scribe_data.cli.contracts.check.data_contracts_langs", ["English"])
@patch("scribe_data.cli.contracts.check.get_language_iso")
@patch("scribe_data.cli.contracts.check.filter_contract_metadata")
def test_cli_contracts_data_completeness_json_error(
    mock_filter_metadata: MagicMock,
    mock_get_iso: MagicMock,
    mock_export_dir: Path,
    mock_contract_metadata: dict[str, Any],
) -> None:
    """
    Test handling of JSON errors in data files.
    """
    mock_get_iso.return_value = "en"
    mock_filter_metadata.return_value = mock_contract_metadata

    # Execute with patched open to cause JSON error.
    with patch("pathlib.Path.exists") as mock_exists:
        mock_exists.return_value = True  # make paths exist
        with patch("builtins.open", side_effect=json.JSONDecodeError("Error", "", 0)):
            with patch("builtins.print") as mock_print:
                check_contract_data_completeness(mock_export_dir)

                mock_print.assert_called()
                assert "Error reading" in mock_print.call_args[0][0]


@patch("scribe_data.cli.contracts.check.data_contracts_langs", ["English", "Spanish"])
@patch("scribe_data.cli.contracts.check.get_language_iso")
@patch("scribe_data.cli.contracts.check.filter_contract_metadata")
def test_cli_contracts_data_completeness_missing_forms(
    mock_filter_metadata: MagicMock,
    mock_get_iso: MagicMock,
    mock_export_dir: Path,
    mock_contract_metadata: dict[str, Any],
) -> None:
    """
    Test that forms in the contract that are missing from the exported data are reported.
    """
    mock_get_iso.side_effect = lambda lang: {"english": "en", "spanish": "es"}[lang]
    mock_filter_metadata.return_value = mock_contract_metadata

    with patch("builtins.print"):
        missing_forms = check_contract_data_completeness(mock_export_dir)

    assert missing_forms == {
        "English": {"verbs": ["future"]},
        "Spanish": {"verbs": ["infinitive", "present", "past", "future"]},
    }


def test_cli_contracts_print_missing_forms_none() -> None:
    """
    Test print_missing_forms with no missing forms.
    """
    # Execute with mock print to capture output.
    with patch("builtins.print") as mock_print:
        print_missing_forms({})

        mock_print.assert_called_once_with(
            "All languages have complete data contracts!"
        )


def test_cli_contracts_print_missing_forms_with_missing() -> None:
    """
    Test print_missing_forms with missing forms.
    """
    missing_forms = {
        "English": {
            "nouns": ["genitive", "dative"],
            "verbs": ["future", "conditional"],
        },
        "Spanish": {"verbs": ["subjunctive"]},
    }

    # Execute with mock print to capture output.
    with patch("builtins.print") as mock_print:
        print_missing_forms(missing_forms)

        # Get all print calls without examining specific order.
        call_strings = [call[0][0] for call in mock_print.call_args_list]
        assert "Missing Forms:" in call_strings
        assert any("English:" in s for s in call_strings)
        assert any("  Nouns:" in s for s in call_strings)
        assert any("    - genitive" in s for s in call_strings)
        assert any("    - dative" in s for s in call_strings)
        assert any("  Verbs:" in s for s in call_strings)
        assert any("    - future" in s for s in call_strings)
        assert any("    - conditional" in s for s in call_strings)
        assert any("Spanish:" in s for s in call_strings)
        assert any("  Verbs:" in s for s in call_strings)
        assert any("    - subjunctive" in s for s in call_strings)
