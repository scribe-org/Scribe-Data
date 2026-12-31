# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for the CLI convert functionality.
"""

import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from scribe_data.cli.convert.wrapper import convert_wrapper

# MARK: Wrapper


@pytest.mark.parametrize(("output_type", "delimiter"), [("csv", ","), ("tsv", "\t")])
def test_convert_wrapper_csv_or_tsv_uses_default_file_for_each_data_type(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, output_type: str, delimiter: str
) -> None:
    monkeypatch.chdir(tmp_path)
    input_dir = tmp_path / "scribe_data_json_export" / "english"
    input_dir.mkdir(parents=True)
    (input_dir / "nouns.json").write_text('{"L1":{"plural":"cats"}}', encoding="utf-8")
    (input_dir / "verbs.json").write_text('{"L2":{"past":"walked"}}', encoding="utf-8")

    convert_wrapper(
        languages=["english"],
        data_types=["nouns", "verbs"],
        input_path=None,
        output_dir=None,
        output_type=output_type,
    )

    output_dir = tmp_path / f"scribe_data_{output_type}_export" / "english"
    assert (output_dir / f"nouns.{output_type}").read_text(encoding="utf-8") == (
        f"noun{delimiter}plural\nL1{delimiter}cats\n"
    )
    assert (output_dir / f"verbs.{output_type}").read_text(encoding="utf-8") == (
        f"verb{delimiter}past\nL2{delimiter}walked\n"
    )


@pytest.mark.parametrize(("output_type", "delimiter"), [("csv", ","), ("tsv", "\t")])
def test_convert_wrapper_csv_or_tsv_uses_explicit_input_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, output_type: str, delimiter: str
) -> None:
    monkeypatch.chdir(tmp_path)
    default_dir = tmp_path / "scribe_data_json_export" / "english"
    default_dir.mkdir(parents=True)
    (default_dir / "verbs.json").write_text(
        '{"L1":{"past":"walked"}}', encoding="utf-8"
    )
    input_file = tmp_path / "custom.json"
    input_file.write_text('{"L2":{"past":"ran"}}', encoding="utf-8")

    convert_wrapper(
        languages=["english"],
        data_types=["verbs"],
        input_path=input_file,
        output_dir=None,
        output_type=output_type,
    )

    output_dir = tmp_path / f"scribe_data_{output_type}_export" / "english"
    assert (output_dir / f"verbs.{output_type}").read_text(encoding="utf-8") == (
        f"verb{delimiter}past\nL2{delimiter}ran\n"
    )


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("bokmål", "bokmål norwegian"),
        ("Bokmål", "bokmål norwegian"),
        ("nb", "bokmål norwegian"),
        ("Bokmål Norwegian", "bokmål norwegian"),
        ("en", "english"),
        ("English", "english"),
    ],
)
@patch("scribe_data.cli.convert.wrapper.convert_to_sqlite", autospec=True)
def test_convert_wrapper_sqlite_resolves_language_names_and_iso_codes(
    mock_convert_to_sqlite: MagicMock, language: str, expected: str
) -> None:
    convert_wrapper(
        languages=[language],
        data_types=["nouns"],
        input_path=Path("file"),
        output_dir=Path("/output"),
        output_type="sqlite",
    )

    assert mock_convert_to_sqlite.call_args.kwargs["languages"] == [expected]


def test_convert_wrapper_csv_resolves_iso_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    input_dir = tmp_path / "scribe_data_json_export" / "english"
    input_dir.mkdir(parents=True)
    (input_dir / "nouns.json").write_text('{"L1":{"plural":"cats"}}', encoding="utf-8")

    convert_wrapper(
        languages=["EN"],
        data_types=["nouns"],
        input_path=None,
        output_dir=None,
        output_type="csv",
    )

    output_file = tmp_path / "scribe_data_csv_export" / "english" / "nouns.csv"
    assert output_file.read_text(encoding="utf-8") == "noun,plural\nL1,cats\n"


class TestCLIConvertWrapper(unittest.TestCase):
    @pytest.fixture(autouse=True)
    def _setup_fixtures(self, tmp_path):
        self.tmp_path = tmp_path

    @patch("scribe_data.cli.convert.wrapper.Path", autospec=True)
    @patch("scribe_data.cli.convert.wrapper.convert_to_sqlite", autospec=True)
    @patch("shutil.copy")
    def test_convert_wrapper_to_sqlite(
        self,
        mock_shutil_copy: MagicMock,
        mock_convert_to_sqlite: MagicMock,
        mock_path: MagicMock,
    ) -> None:
        mock_path.return_value.exists.return_value = True

        convert_wrapper(
            languages=["english"],
            data_types=["nouns"],
            input_path=Path("file"),
            output_dir=Path("/output"),
            output_type="sqlite",
            overwrite=True,
            identifier_case="camel",
        )

        mock_convert_to_sqlite.assert_called_with(
            languages=["english"],
            specific_tables=["nouns"],
            identifier_case="camel",
            input_path=Path("file"),
            output_file=Path("/output"),
            overwrite=True,
        )

    @patch("scribe_data.cli.convert.wrapper.Path", autospec=True)
    @patch("scribe_data.cli.convert.wrapper.convert_to_sqlite", autospec=True)
    def test_convert_wrapper_to_sqlite_no_output_dir(
        self, mock_convert_to_sqlite: MagicMock, mock_path: MagicMock
    ) -> None:
        mock_input_path = MagicMock()
        mock_input_path.exists.return_value = True

        mock_path.return_value = mock_input_path

        mock_input_path.parent = MagicMock()
        mock_input_path.parent.__truediv__.return_value = MagicMock()
        mock_input_path.parent.__truediv__.return_value.exists.return_value = False

        convert_wrapper(
            languages=["english"],
            data_types=["nouns"],
            input_path=Path(mock_input_path),
            output_dir=None,
            output_type="sqlite",
            overwrite=True,
            identifier_case="camel",
        )

        mock_convert_to_sqlite.assert_called_with(
            languages=["english"],
            specific_tables=["nouns"],
            identifier_case="camel",
            input_path=Path(mock_input_path),
            output_file=Path("scribe_data_sqlite_export"),
            overwrite=True,
        )

    @patch("scribe_data.cli.convert.wrapper.convert_to_sqlite", autospec=True)
    def test_convert_wrapper_german_wiktionary_translations_sqlite(
        self, mock_convert_to_sqlite: MagicMock
    ) -> None:
        convert_wrapper(
            languages=["german"],
            data_types=["wiktionary_translations"],
            input_path=Path("/input"),
            output_dir=Path("/output"),
            output_type="sqlite",
            overwrite=False,
            identifier_case="camel",
        )

        mock_convert_to_sqlite.assert_called_once_with(
            languages=["german"],
            specific_tables=["wiktionary_translations"],
            identifier_case="camel",
            input_path=Path("/input"),
            output_file=Path("/output"),
            overwrite=False,
        )

    @patch(
        "scribe_data.cli.convert.wrapper.DEFAULT_WIKTIONARY_JSON_EXPORT_DIR",
        new=Path("/mock_wiktionary_dir"),
    )
    @patch("scribe_data.cli.convert.wrapper.convert_to_sqlite", autospec=True)
    def test_convert_wrapper_wiktionary_no_input_path_uses_wiktionary_default(
        self, mock_convert_to_sqlite: MagicMock
    ) -> None:
        convert_wrapper(
            languages=["german"],
            data_types=["wiktionary_translations"],
            input_path=None,
            output_dir=Path("/output"),
            output_type="sqlite",
            overwrite=False,
        )

        mock_convert_to_sqlite.assert_called_once_with(
            languages=["german"],
            specific_tables=["wiktionary_translations"],
            identifier_case="camel",
            input_path=Path("/mock_wiktionary_dir"),
            output_file=Path("/output"),
            overwrite=False,
        )

    def test_convert_wrapper(self) -> None:
        with self.assertRaises(ValueError) as context:
            convert_wrapper(
                languages=["English"],
                data_types=["nouns"],
                input_path=Path("Data/ecode.csv"),
                output_dir=Path("/output_dir"),
                output_type="parquet",
                overwrite=True,
            )

        self.assertEqual(
            str(context.exception),
            "Unsupported output type 'parquet'. Must be 'json', 'csv', 'tsv' or 'sqlite'.",
        )
