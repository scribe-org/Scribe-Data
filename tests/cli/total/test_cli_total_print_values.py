# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for the CLI total print values functionality.
"""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, call, patch

from scribe_data.cli.total.print_values import get_datatype_list, print_total_lexemes

HEADER = f"{'Language':<20} {'Data Type':<25} {'Total Wikidata Lexemes':<25}"
DIVIDER = "=" * 70

# MARK: Data Types


class TestGetDatatypeList(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.queries_dir = Path(self.temp_dir.name)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _make_dirs(self, *paths: str) -> None:
        for p in paths:
            (self.queries_dir / p).mkdir(parents=True, exist_ok=True)

    def test_get_datatype_list_language_returns_sorted_data_types(self) -> None:
        self._make_dirs("english/verbs", "english/nouns", "english/adjectives")
        # Files in the language directory should not be counted as data types.
        (self.queries_dir / "english" / "__init__.py").touch()

        with patch(
            "scribe_data.cli.total.print_values.WIKIDATA_QUERIES_DIR", self.queries_dir
        ):
            result = get_datatype_list("English")

        self.assertEqual(result, ["adjectives", "nouns", "verbs"])

    def test_get_datatype_list_missing_language_directory(self) -> None:
        with patch(
            "scribe_data.cli.total.print_values.WIKIDATA_QUERIES_DIR", self.queries_dir
        ):
            with self.assertRaisesRegex(ValueError, "does not exist"):
                get_datatype_list("English")

    def test_get_datatype_list_language_without_data_types(self) -> None:
        self._make_dirs("english")

        with patch(
            "scribe_data.cli.total.print_values.WIKIDATA_QUERIES_DIR", self.queries_dir
        ):
            with self.assertRaisesRegex(ValueError, "No data types available"):
                get_datatype_list("English")

    def test_get_datatype_list_sub_languages_deduplicated_and_sorted(self) -> None:
        self._make_dirs("nb/verbs", "nb/nouns", "nn/nouns")
        metadata = {
            "norwegian": {
                "qid": "Q9043",
                "sub_languages": {
                    "bokmål": {"iso": "nb", "qid": "Q25167"},
                    "nynorsk": {"iso": "nn", "qid": "Q25164"},
                },
            }
        }

        with (
            patch(
                "scribe_data.cli.total.print_values.WIKIDATA_QUERIES_DIR",
                self.queries_dir,
            ),
            patch("scribe_data.cli.total.print_values.language_metadata", metadata),
            patch(
                "scribe_data.cli.total.print_values.list_all_languages",
                return_value=["norwegian"],
            ),
        ):
            result = get_datatype_list("Norwegian")

        self.assertEqual(result, ["nouns", "verbs"])

    def test_get_datatype_list_sub_languages_without_data_types(self) -> None:
        metadata = {
            "norwegian": {
                "qid": "Q9043",
                "sub_languages": {"nynorsk": {"iso": "nn", "qid": "Q25164"}},
            }
        }

        with (
            patch(
                "scribe_data.cli.total.print_values.WIKIDATA_QUERIES_DIR",
                self.queries_dir,
            ),
            patch("scribe_data.cli.total.print_values.language_metadata", metadata),
            patch(
                "scribe_data.cli.total.print_values.list_all_languages",
                return_value=["norwegian"],
            ),
        ):
            with self.assertRaisesRegex(ValueError, "No data types available"):
                get_datatype_list("Norwegian")

    @patch("scribe_data.cli.total.print_values.data_type_metadata", {"nouns": "Q1084"})
    def test_get_datatype_list_not_in_language_list_returns_metadata(self) -> None:
        # A QID is not one of the listed languages, so all data types are returned.
        self.assertEqual(get_datatype_list("Q1860"), {"nouns": "Q1084"})


# MARK: Print Values


@patch("builtins.print")
@patch("scribe_data.cli.total.print_values.query_total_lexemes", return_value=1234)
class TestPrintTotalLexemes(unittest.TestCase):
    @patch(
        "scribe_data.cli.total.print_values.get_datatype_list",
        side_effect=lambda lang: {
            "english": ["nouns", "proper_nouns"],
            "german": ["verbs"],
        }[lang],
    )
    @patch(
        "scribe_data.cli.total.print_values.list_all_languages",
        return_value=["english", "german"],
    )
    def test_print_total_lexemes_all_languages(
        self,
        mock_list_languages: MagicMock,
        mock_get_datatypes: MagicMock,
        mock_query: MagicMock,
        mock_print: MagicMock,
    ) -> None:
        print_total_lexemes()

        mock_query.assert_has_calls(
            [
                call(language="english", data_type="nouns", do_print=False),
                call(language="english", data_type="proper_nouns", do_print=False),
                call(language="german", data_type="verbs", do_print=False),
            ]
        )
        mock_print.assert_has_calls(
            [
                call("Returning total counts for all languages and data types...\n"),
                call(HEADER),
                call(DIVIDER),
                call(f"{'English':<20} {'nouns':<25} {'1,234':<25}"),
                call(f"{'':<20} {'proper nouns':<25} {'1,234':<25}"),
                call(),
                call(HEADER),
                call(DIVIDER),
                call(f"{'German':<20} {'verbs':<25} {'1,234':<25}"),
                call(),
            ]
        )

    @patch(
        "scribe_data.cli.total.print_values.get_datatype_list",
        return_value=["personal_pronouns", "verbs"],
    )
    def test_print_total_lexemes_single_language(
        self,
        mock_get_datatypes: MagicMock,
        mock_query: MagicMock,
        mock_print: MagicMock,
    ) -> None:
        print_total_lexemes(language="english")

        mock_get_datatypes.assert_called_once_with("english")
        self.assertEqual(mock_query.call_count, 2)
        mock_print.assert_has_calls(
            [
                call("Returning total counts for English data types...\n"),
                call(HEADER),
                call(DIVIDER),
                # The header row formats underscores as hyphens.
                call(f"{'English':<20} {'personal-pronouns':<25} {'1,234':<25}"),
                call(f"{'':<20} {'verbs':<25} {'1,234':<25}"),
                call(),
            ]
        )

    @patch(
        "scribe_data.cli.total.print_values.get_datatype_list",
        return_value=["nouns"],
    )
    @patch(
        "scribe_data.cli.total.print_values.check_qid_is_language",
        return_value="English",
    )
    def test_print_total_lexemes_qid_resolved_to_language(
        self,
        mock_check_qid: MagicMock,
        mock_get_datatypes: MagicMock,
        mock_query: MagicMock,
        mock_print: MagicMock,
    ) -> None:
        print_total_lexemes(language="Q1860")

        mock_check_qid.assert_called_once_with(qid="Q1860")
        mock_get_datatypes.assert_called_once_with("English")
        mock_query.assert_called_once_with(
            language="English", data_type="nouns", do_print=False
        )
        mock_print.assert_any_call(
            "Wikidata QID Q1860 passed. Checking validity and then all data types."
        )
        mock_print.assert_any_call(f"{'English':<20} {'nouns':<25} {'1,234':<25}")

    @patch(
        "scribe_data.cli.total.print_values.check_qid_is_language",
        return_value="Q1860",
    )
    def test_print_total_lexemes_qid_uses_all_data_types_except_emoji_keywords(
        self,
        mock_check_qid: MagicMock,
        mock_query: MagicMock,
        mock_print: MagicMock,
    ) -> None:
        # A fresh dict is patched in, as this code path deletes keys from it.
        with patch(
            "scribe_data.cli.total.print_values.data_type_metadata",
            {"nouns": "Q1084", "emoji_keywords": None, "verbs": "Q24905"},
        ):
            print_total_lexemes(language="Q1860")

        queried_data_types = [c.kwargs["data_type"] for c in mock_query.call_args_list]
        self.assertEqual(queried_data_types, ["nouns", "verbs"])

    @patch(
        "scribe_data.cli.total.print_values.check_qid_is_language",
        side_effect=ValueError("The passed Wikidata QID is not a language."),
    )
    def test_print_total_lexemes_invalid_qid(
        self,
        mock_check_qid: MagicMock,
        mock_query: MagicMock,
        mock_print: MagicMock,
    ) -> None:
        with self.assertRaises(ValueError):
            print_total_lexemes(language="Q42")

        mock_query.assert_not_called()


if __name__ == "__main__":
    unittest.main()
