# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for the CLI convert functionality.
"""

import csv
import json
import unittest
from pathlib import Path

import pytest

from scribe_data.cli.convert.to_csv_or_tsv import convert_to_csv_or_tsv

# MARK: CSV or TSV


class TestCLIConvertToCSVorTSV(unittest.TestCase):
    @pytest.fixture(autouse=True)
    def _setup_fixtures(self, tmp_path):
        self.tmp_path = tmp_path

    def test_cli_convert_to_csv_or_json_empty_language(self) -> None:
        json_data = '{"key1": "value1", "key2": "value2"}'

        input_path = self.tmp_path / "test.json"
        input_path.write_text(json_data, encoding="utf-8")
        output_dir = self.tmp_path / "output"
        output_dir.mkdir(parents=True, exist_ok=True)

        with self.assertRaises(ValueError) as context:
            convert_to_csv_or_tsv(
                language="",
                data_types="nouns",
                input_path=input_path,
                output_dir=output_dir,
                output_type="csv",
                overwrite=True,
            )

        self.assertEqual(str(context.exception), "Language '' is not recognized.")

    def test_cli_convert_to_csv_or_tsv_standard_dict_to_csv(self) -> None:
        json_data = '{"a": "1", "b": "2"}'
        expected_csv_output = "preposition,value\na,1\nb,2\n"

        input_path = self.tmp_path / "test.json"
        input_path.write_text(json_data, encoding="utf-8")
        output_dir = self.tmp_path / "output"
        output_dir.mkdir(parents=True, exist_ok=True)

        convert_to_csv_or_tsv(
            language="English",
            data_types="prepositions",
            input_path=input_path,
            output_dir=output_dir,
            output_type="csv",
            overwrite=True,
        )

        output_file = output_dir / "English" / "prepositions.csv"
        actual_content = output_file.read_text(encoding="utf-8")
        assert actual_content == expected_csv_output

    def test_cli_convert_to_csv_or_tsv_standard_dict_to_tsv(self) -> None:
        json_data = '{"a": "1", "b": "2"}'
        expected_tsv_output = "preposition\tvalue\na\t1\nb\t2\n"

        input_path = self.tmp_path / "test.json"
        input_path.write_text(json_data, encoding="utf-8")
        output_dir = self.tmp_path / "output"
        output_dir.mkdir(parents=True, exist_ok=True)

        convert_to_csv_or_tsv(
            language="English",
            data_types="prepositions",
            input_path=input_path,
            output_dir=output_dir,
            output_type="tsv",
            overwrite=True,
        )

        output_file = output_dir / "English" / "prepositions.tsv"
        actual_content = output_file.read_text(encoding="utf-8")
        assert actual_content == expected_tsv_output

    def test_cli_convert_to_csv_or_tsv_nested_dict_to_csv(self) -> None:
        json_data = (
            '{"a": {"value1": "1", "value2": "x"}, "b": {"value1": "2", "value2": "y"}}'
        )
        expected_csv_output = "noun,value1,value2\na,1,x\nb,2,y\n"

        input_path = self.tmp_path / "test.json"
        input_path.write_text(json_data, encoding="utf-8")
        output_dir = self.tmp_path / "output"
        output_dir.mkdir(parents=True, exist_ok=True)

        convert_to_csv_or_tsv(
            language="English",
            data_types="nouns",
            input_path=input_path,
            output_dir=output_dir,
            output_type="csv",
            overwrite=True,
        )

        output_file = output_dir / "English" / "nouns.csv"
        actual_content = output_file.read_text(encoding="utf-8")
        assert actual_content == expected_csv_output

    def test_cli_convert_to_csv_or_tsv_nested_dict_to_tsv(self) -> None:
        json_data = (
            '{"a": {"value1": "1", "value2": "x"}, "b": {"value1": "2", "value2": "y"}}'
        )
        expected_tsv_output = "noun\tvalue1\tvalue2\na\t1\tx\nb\t2\ty\n"

        input_path = self.tmp_path / "test.json"
        input_path.write_text(json_data, encoding="utf-8")
        output_dir = self.tmp_path / "output"
        output_dir.mkdir(parents=True, exist_ok=True)

        convert_to_csv_or_tsv(
            language="English",
            data_types="nouns",
            input_path=input_path,
            output_dir=output_dir,
            output_type="tsv",
            overwrite=True,
        )

        output_file = output_dir / "English" / "nouns.tsv"
        actual_content = output_file.read_text(encoding="utf-8")
        assert actual_content == expected_tsv_output

    def test_cli_convert_to_csv_or_tsv_list_of_dicts_to_csv(self) -> None:
        json_data = '{"a": [{"emoji": "😀", "is_base": true, "rank": 1}, {"emoji": "😅", "is_base": false, "rank": 2}]}'
        expected_csv_output = "word,emoji,is_base,rank\na,😀,True,1\na,😅,False,2\n"

        input_path = self.tmp_path / "test.json"
        input_path.write_text(json_data, encoding="utf-8")
        output_dir = self.tmp_path / "output"
        output_dir.mkdir(parents=True, exist_ok=True)

        convert_to_csv_or_tsv(
            language="English",
            data_types="emoji-keywords",
            input_path=input_path,
            output_dir=output_dir,
            output_type="csv",
            overwrite=True,
        )

        output_file = output_dir / "English" / "emoji-keywords.csv"
        actual_content = output_file.read_text(encoding="utf-8")
        assert actual_content == expected_csv_output

    def test_cli_convert_to_csv_or_tsv_list_of_dicts_to_tsv(self) -> None:
        json_data = '{"a": [{"emoji": "😀", "is_base": true, "rank": 1}, {"emoji": "😅", "is_base": false, "rank": 2}]}'
        expected_tsv_output = (
            "word\temoji\tis_base\trank\na\t😀\tTrue\t1\na\t😅\tFalse\t2\n"
        )

        input_path = self.tmp_path / "test.json"
        input_path.write_text(json_data, encoding="utf-8")
        output_dir = self.tmp_path / "output"
        output_dir.mkdir(parents=True, exist_ok=True)

        convert_to_csv_or_tsv(
            language="English",
            data_types="emoji-keywords",
            input_path=input_path,
            output_dir=output_dir,
            output_type="tsv",
            overwrite=True,
        )

        output_file = output_dir / "English" / "emoji-keywords.tsv"
        actual_content = output_file.read_text(encoding="utf-8")
        assert actual_content == expected_tsv_output


@pytest.mark.parametrize(("output_type", "delimiter"), [("csv", ","), ("tsv", "\t")])
@pytest.mark.parametrize(
    ("identifier_case", "column"), [("snake", "form_label"), ("camel", "formLabel")]
)
def test_list_of_records_preserves_values(
    tmp_path: Path, output_type: str, delimiter: str, identifier_case: str, column: str
) -> None:
    """
    Verify that changing a column header does not change the JSON key used for values.
    """
    input_path = tmp_path / "input.json"
    input_path.write_text(
        json.dumps({"run": [{"formLabel": "infinitive"}, {"formLabel": "base"}]}),
        encoding="utf-8",
    )
    output_dir = tmp_path / "output"

    convert_to_csv_or_tsv(
        language="English",
        data_types="verbs",
        input_path=input_path,
        output_dir=output_dir,
        output_type=output_type,
        identifier_case=identifier_case,
    )

    with (output_dir / "English" / f"verbs.{output_type}").open(
        encoding="utf-8", newline=""
    ) as output_file:
        assert list(csv.reader(output_file, delimiter=delimiter)) == [
            ["verb", column],
            ["run", "infinitive"],
            ["run", "base"],
        ]


@pytest.mark.parametrize(("output_type", "delimiter"), [("csv", ","), ("tsv", "\t")])
def test_nested_dict_keeps_columns_missing_from_first_entry(
    tmp_path: Path, output_type: str, delimiter: str
) -> None:
    """
    Verify that a column only later entries have is still written.
    """
    input_path = tmp_path / "input.json"
    input_path.write_text(
        json.dumps(
            {
                "L1": {"singular": "house", "plural": "houses"},
                "L2": {"singular": "tree", "plural": "trees", "gender": "masculine"},
            }
        ),
        encoding="utf-8",
    )
    output_dir = tmp_path / "output"

    convert_to_csv_or_tsv(
        language="German",
        data_types="nouns",
        input_path=input_path,
        output_dir=output_dir,
        output_type=output_type,
    )

    with (output_dir / "German" / f"nouns.{output_type}").open(
        encoding="utf-8", newline=""
    ) as output_file:
        assert list(csv.reader(output_file, delimiter=delimiter)) == [
            ["noun", "gender", "plural", "singular"],
            ["L1", "", "houses", "house"],
            ["L2", "masculine", "trees", "tree"],
        ]


@pytest.mark.parametrize(("output_type", "delimiter"), [("csv", ","), ("tsv", "\t")])
def test_list_of_records_keeps_columns_missing_from_first_record(
    tmp_path: Path, output_type: str, delimiter: str
) -> None:
    """
    Verify that a column only later records have is still written.
    """
    input_path = tmp_path / "input.json"
    input_path.write_text(
        json.dumps(
            {
                "run": [
                    {"formLabel": "infinitive"},
                    {"formLabel": "past", "tense": "past"},
                ],
                "go": [{"formLabel": "base", "mood": "indicative"}],
            }
        ),
        encoding="utf-8",
    )
    output_dir = tmp_path / "output"

    convert_to_csv_or_tsv(
        language="English",
        data_types="verbs",
        input_path=input_path,
        output_dir=output_dir,
        output_type=output_type,
    )

    with (output_dir / "English" / f"verbs.{output_type}").open(
        encoding="utf-8", newline=""
    ) as output_file:
        assert list(csv.reader(output_file, delimiter=delimiter)) == [
            ["verb", "formLabel", "tense", "mood"],
            ["run", "infinitive", "", ""],
            ["run", "past", "past", ""],
            ["go", "base", "", "indicative"],
        ]


@pytest.mark.parametrize(("output_type", "delimiter"), [("csv", ","), ("tsv", "\t")])
def test_string_lists_keep_values_beyond_first_entry_length(
    tmp_path: Path, output_type: str, delimiter: str
) -> None:
    """
    Verify that a later list longer than the first one keeps all its values.
    """
    input_path = tmp_path / "input.json"
    input_path.write_text(
        json.dumps({"hello": ["world"], "good": ["morning", "night", "bye"]}),
        encoding="utf-8",
    )
    output_dir = tmp_path / "output"

    convert_to_csv_or_tsv(
        language="English",
        data_types="autosuggestions",
        input_path=input_path,
        output_dir=output_dir,
        output_type=output_type,
    )

    with (output_dir / "English" / f"autosuggestions.{output_type}").open(
        encoding="utf-8", newline=""
    ) as output_file:
        assert list(csv.reader(output_file, delimiter=delimiter)) == [
            [
                "autosuggestion",
                "autosuggestion_1",
                "autosuggestion_2",
                "autosuggestion_3",
            ],
            ["hello", "world", "", ""],
            ["good", "morning", "night", "bye"],
        ]
