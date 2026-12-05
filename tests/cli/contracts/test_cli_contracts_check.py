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
    DATA_CONTRACTS_DIR,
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

    mock_check.assert_called_once()
    args, kwargs = mock_check.call_args
    assert args == (mock_export_dir,)
    assert kwargs["contracts_by_language"]["english"] == DATA_CONTRACTS_DIR / "en.yaml"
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


@pytest.mark.parametrize(
    ("command", "contracts_option"),
    [("check_contracts", "--contracts-dir"), ("cc", "-cd")],
)
def test_cli_contracts_uses_custom_directory(
    command: str,
    contracts_option: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """An export satisfying a custom contract passes the check."""
    from scribe_data.cli.main import main

    contracts_dir = tmp_path / "contracts"
    contracts_dir.mkdir()
    (contracts_dir / "en.yaml").write_text(
        "nouns:\n  numbers:\n    singular: singular\n", encoding="utf-8"
    )
    export_dir = tmp_path / "data"
    english_dir = export_dir / "english"
    english_dir.mkdir(parents=True)
    (english_dir / "nouns.json").write_text(
        json.dumps({"cat": {"singular": "cat"}}), encoding="utf-8"
    )

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "sys.argv",
        ["scribe-data", command, contracts_option, "contracts", "--output-dir", "data"],
    )
    main()

    assert "All languages have complete data contracts!" in capsys.readouterr().out


def test_cli_contracts_reports_missing_custom_form(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A custom contract can validate a language with no bundled contract."""
    contracts_dir = tmp_path / "contracts"
    contracts_dir.mkdir()
    (contracts_dir / "da.yaml").write_text(
        "nouns:\n  numbers:\n    plural: plural\n", encoding="utf-8"
    )
    export_dir = tmp_path / "data"
    danish_dir = export_dir / "danish"
    danish_dir.mkdir(parents=True)
    (danish_dir / "nouns.json").write_text(
        json.dumps({"kat": {"singular": "kat"}}), encoding="utf-8"
    )

    with pytest.raises(SystemExit) as exc_info:
        check_contracts(contracts_dir=contracts_dir, output_dir=str(export_dir))

    assert exc_info.value.code == 1
    assert "Danish:\n  Nouns:\n    - plural" in capsys.readouterr().out


def test_cli_contracts_rejects_missing_custom_directory(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The check fails if the requested contracts directory does not exist."""
    contracts_dir = tmp_path / "missing"

    with pytest.raises(SystemExit) as exc_info:
        check_contracts(contracts_dir=str(contracts_dir), output_dir=str(tmp_path))

    assert exc_info.value.code == 1
    assert (
        f"Contracts directory {contracts_dir} does not exist" in capsys.readouterr().out
    )


@pytest.mark.parametrize(
    "contract_name", [None, "english.yaml"], ids=["empty", "misnamed"]
)
def test_cli_contracts_rejects_directory_without_usable_contracts(
    contract_name: str | None,
    tmp_path: Path,
    mock_export_dir: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """An empty directory or a folder with only misnamed contracts fails the check."""
    contracts_dir = tmp_path / "contracts"
    contracts_dir.mkdir()
    if contract_name is not None:
        (contracts_dir / contract_name).write_text(
            "nouns:\n  numbers:\n    singular: singular\n", encoding="utf-8"
        )

    with pytest.raises(SystemExit) as exc_info:
        check_contracts(contracts_dir=contracts_dir, output_dir=str(mock_export_dir))

    assert exc_info.value.code == 1
    output = capsys.readouterr().out
    assert f"No usable contracts found in {contracts_dir}" in output
    assert "en.yaml" in output
    assert "All languages have complete data contracts!" not in output


def test_cli_contracts_warns_about_misnamed_contract(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A misnamed contract next to valid ones is skipped with a warning."""
    contracts_dir = tmp_path / "contracts"
    contracts_dir.mkdir()
    for contract_name in ["en.yaml", "english.yaml"]:
        (contracts_dir / contract_name).write_text(
            "nouns:\n  numbers:\n    singular: singular\n", encoding="utf-8"
        )
    export_dir = tmp_path / "data"
    english_dir = export_dir / "english"
    english_dir.mkdir(parents=True)
    (english_dir / "nouns.json").write_text(
        json.dumps({"cat": {"singular": "cat"}}), encoding="utf-8"
    )

    check_contracts(contracts_dir=contracts_dir, output_dir=str(export_dir))

    output = capsys.readouterr().out
    assert "Warning: Skipping english.yaml" in output
    assert "Skipping en.yaml" not in output
    assert "All languages have complete data contracts!" in output


@patch("scribe_data.cli.contracts.check.filter_contract_metadata")
def test_cli_contracts_data_completeness_json_error(
    mock_filter_metadata: MagicMock,
    mock_export_dir: Path,
    mock_contract_metadata: dict[str, Any],
) -> None:
    """
    Test handling of JSON errors in data files.
    """
    mock_filter_metadata.return_value = mock_contract_metadata

    # Execute with patched open to cause JSON error.
    with patch("pathlib.Path.exists") as mock_exists:
        mock_exists.return_value = True  # make paths exist
        with patch("builtins.open", side_effect=json.JSONDecodeError("Error", "", 0)):
            with patch("builtins.print") as mock_print:
                check_contract_data_completeness(mock_export_dir, language="english")

                mock_print.assert_called()
                assert "Error reading" in mock_print.call_args[0][0]


@patch("scribe_data.cli.contracts.check.filter_contract_metadata")
def test_cli_contracts_data_completeness_missing_forms(
    mock_filter_metadata: MagicMock,
    mock_export_dir: Path,
    mock_contract_metadata: dict[str, Any],
) -> None:
    """
    Test that forms in the contract that are missing from the exported data are reported.
    """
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
