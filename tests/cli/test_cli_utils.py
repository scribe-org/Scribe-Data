# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for the CLI utils functionality.
"""

import unittest
from unittest.mock import MagicMock, patch

from scribe_data.cli.cli_utils import (
    correct_data_type,
    print_formatted_data,
    validate_languages_and_data_types,
)

# MARK: Utils


class TestCLIUtils(unittest.TestCase):
    def test_utils_correct_data_type(self) -> None:
        self.assertEqual(correct_data_type("emoji_keyword"), "emoji_keywords")
        self.assertEqual(correct_data_type("preposition"), "prepositions")
        self.assertEqual(correct_data_type("invalid"), None)

    def test_utils_correct_data_type_with_trailing_s(self) -> None:
        self.assertEqual(correct_data_type("emoji_keywords"), "emoji_keywords")
        self.assertEqual(correct_data_type("prepositions"), "prepositions")

    def test_utils_correct_data_type_invalid_input(self) -> None:
        self.assertIsNone(correct_data_type("invalid_data_type"))
        self.assertIsNone(correct_data_type(""))
        self.assertIsNone(correct_data_type(None))

    @patch("builtins.print")
    def test_utils_print_formatted_data_emoji_keywords(
        self, mock_print: MagicMock
    ) -> None:
        data = {"key1": [{"emoji": "😀"}, {"emoji": "😁"}], "key2": [{"emoji": "😂"}]}
        print_formatted_data(data, "emoji_keywords")
        mock_print.assert_any_call("key1 : 😀 😁")
        mock_print.assert_any_call("key2 : 😂")

    @patch("builtins.print")
    def test_utils_print_formatted_data_dict(self, mock_print: MagicMock) -> None:
        data = {
            "key1": {"subkey1": "value1", "subkey2": "value2"},
            "key2": ["item1", "item2"],
        }
        print_formatted_data(data, "dict_data")
        mock_print.assert_any_call("key1 : ")
        mock_print.assert_any_call("  subkey1 : value1")
        mock_print.assert_any_call("  subkey2 : value2")
        mock_print.assert_any_call("key2 : ")
        mock_print.assert_any_call("  item1")
        mock_print.assert_any_call("  item2")

    @patch("builtins.print")
    def test_utils_print_formatted_data_empty_data(self, mock_print: MagicMock) -> None:
        print_formatted_data({}, "emoji_keywords")
        mock_print.assert_called_once_with(
            "No data available for data type 'emoji_keywords'."
        )

    @patch("builtins.print")
    def test_utils_print_formatted_data_invalid_data_type(
        self, mock_print: MagicMock
    ) -> None:
        data = {"key1": "value1", "key2": "value2"}
        print_formatted_data(data, "invalid_data_type")
        mock_print.assert_any_call("key1 : value1")
        mock_print.assert_any_call("key2 : value2")

    @patch("builtins.print")
    def test_utils_print_formatted_data_list(self, mock_print: MagicMock) -> None:
        data = ["item1", "item2", "item3"]
        print_formatted_data(data, "list_data")
        mock_print.assert_any_call("item1")
        mock_print.assert_any_call("item2")
        mock_print.assert_any_call("item3")

    @patch("builtins.print")
    def test_utils_print_formatted_data_list_of_dicts(
        self, mock_print: MagicMock
    ) -> None:
        data = [{"key1": "value1"}, {"key2": "value2"}]
        print_formatted_data(data, "list_of_dicts")
        mock_print.assert_any_call("key1 : value1")
        mock_print.assert_any_call("key2 : value2")

    def test_utils_print_formatted_data_prepositions(self) -> None:
        data = {"key1": "value1", "key2": "value2"}
        with patch("builtins.print") as mock_print:
            print_formatted_data(data, "prepositions")
            mock_print.assert_any_call("key1 : value1")
            mock_print.assert_any_call("key2 : value2")

    def test_utils_print_formatted_data_nested_dict(self) -> None:
        data = {"key1": {"subkey1": "subvalue1", "subkey2": "subvalue2"}}
        with patch("builtins.print") as mock_print:
            print_formatted_data(data, "nested_dict")
            mock_print.assert_any_call("key1 : ")
            mock_print.assert_any_call("  subkey1 : subvalue1")
            mock_print.assert_any_call("  subkey2 : subvalue2")

    def test_utils_print_formatted_data_list_of_dicts_with_different_keys(self) -> None:
        data = [{"key1": "value1"}, {"key2": "value2"}]
        with patch("builtins.print") as mock_print:
            print_formatted_data(data, "list_of_dicts_different_keys")
            mock_print.assert_any_call("key1 : value1")
            mock_print.assert_any_call("key2 : value2")

    def test_utils_print_formatted_data_unknown_type(self) -> None:
        data = "unknown data type"
        with patch("builtins.print") as mock_print:
            print_formatted_data(data, "unknown")
            mock_print.assert_called_once_with("unknown data type")


# MARK: Validate


class TestValidateLanguageAndDataType(unittest.TestCase):
    def setUp(self) -> None:
        self.qid_mapping = {
            "english": "Q1860",
            "nouns": "Q1084",
            "verbs": "Q24905",
        }

    def mock_get_qid(self, input_value: str) -> str | None:
        """
        Returns QID based on the input language or data type.
        """
        return self.qid_mapping.get(input_value.lower())

    @patch("scribe_data.cli.total.query.get_qid_by_input")
    def test_utils_validate_languages_and_data_types_valid(
        self, mock_get_qid: MagicMock
    ) -> None:
        mock_get_qid.side_effect = self.mock_get_qid

        language_qids = [mock_get_qid("English")]
        data_type_qids = [mock_get_qid("nouns")]

        try:
            validate_languages_and_data_types(language_qids, data_type_qids)

        except ValueError:
            self.fail(
                "validate_languages_and_data_types raised ValueError unexpectedly!"
            )

    @patch("scribe_data.cli.total.query.get_qid_by_input")
    def test_utils_validate_languages_and_data_types_invalid_language(
        self, mock_get_qid: MagicMock
    ) -> None:
        mock_get_qid.side_effect = self.mock_get_qid

        language_qid = ["InvalidLanguage"]
        data_type_qid = ["nouns"]

        with self.assertRaises(ValueError) as context:
            validate_languages_and_data_types(
                languages=language_qid, data_types=data_type_qid
            )

        self.assertEqual(str(context.exception), "Invalid language 'InvalidLanguage'.")

    @patch("scribe_data.cli.total.query.get_qid_by_input")
    def test_utils_validate_languages_and_data_types_invalid_data_type(
        self, mock_get_qid: MagicMock
    ) -> None:
        mock_get_qid.side_effect = self.mock_get_qid

        language_qid = ["English"]
        data_type_qid = ["InvalidDataType"]

        with self.assertRaises(ValueError) as context:
            validate_languages_and_data_types(
                languages=language_qid, data_types=data_type_qid
            )

        self.assertEqual(str(context.exception), "Invalid data-type 'InvalidDataType'.")

    @patch("scribe_data.cli.total.query.get_qid_by_input")
    def test_utils_validate_languages_and_data_types_both_invalid(
        self, mock_get_qid: MagicMock
    ) -> None:
        mock_get_qid.side_effect = lambda x: None  # Simulate invalid inputs

        languages = ["InvalidLanguage"]
        data_types = ["InvalidDataType"]

        with self.assertRaises(ValueError) as context:
            validate_languages_and_data_types(
                languages=languages, data_types=data_types
            )

        self.assertEqual(
            str(context.exception),
            "Invalid language 'InvalidLanguage'.\nInvalid data-type 'InvalidDataType'.",
        )

    def test_utils_validate_languages_and_data_types_with_list(self) -> None:
        """
        Test validation with lists of languages and data types.
        """
        languages = ["English", "Spanish"]
        data_types = ["nouns", "verbs"]
        try:
            validate_languages_and_data_types(
                languages=languages, data_types=data_types
            )

        except ValueError:
            self.fail(
                "validate_languages_and_data_types raised ValueError unexpectedly with valid lists!"
            )

    def test_utils_validate_languages_and_data_types_with_strings(self) -> None:
        """
        Test validation with a single language and data type passed as strings.
        """
        self.assertTrue(
            validate_languages_and_data_types(languages="swedish", data_types="nouns")
        )

    def test_utils_validate_languages_and_data_types_invalid_strings(self) -> None:
        """
        Test that invalid strings give one error each, not one per character.
        """
        with self.assertRaises(ValueError) as context:
            validate_languages_and_data_types(
                languages="InvalidLanguage", data_types="InvalidDataType"
            )

        self.assertEqual(
            str(context.exception),
            "Invalid language 'InvalidLanguage'.\nInvalid data-type 'InvalidDataType'.",
        )

    def test_utils_validate_languages_and_data_types_with_qids(self) -> None:
        """
        Test validation directly with QIDs.
        """
        language_qids = ["Q1860"]  # QID for English
        data_type_qids = ["Q1084"]  # QID for nouns
        try:
            validate_languages_and_data_types(
                languages=language_qids, data_types=data_type_qids
            )
        except ValueError:
            self.fail(
                "validate_languages_and_data_types raised ValueError unexpectedly with valid QIDs!"
            )

    def test_utils_validate_languages_and_data_types_mixed_validity_in_lists(
        self,
    ) -> None:
        """
        Test validation with mixed valid and invalid entries in lists.
        """
        languages = ["English", "InvalidLanguage"]
        data_types = ["nouns", "InvalidDataType"]

        with self.assertRaises(ValueError) as context:
            validate_languages_and_data_types(
                languages=languages, data_types=data_types
            )

        self.assertIn("Invalid language 'InvalidLanguage'", str(context.exception))
        self.assertIn("Invalid data-type 'InvalidDataType'", str(context.exception))
