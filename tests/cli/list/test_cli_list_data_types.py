# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for the CLI list data types functionality.
"""

import unittest
from unittest.mock import MagicMock, call, patch

from scribe_data.cli.list.data_types import list_data_types
from scribe_data.cli.main import main


class TestCLIListDataTypes(unittest.TestCase):
    @patch("builtins.print")
    def test_cli_list_data_types_all_languages(self, mock_print: MagicMock) -> None:
        list_data_types()
        print(mock_print.mock_calls)
        expected_calls = [
            call(),
            call("Available data types: All languages"),
            call("==================================="),
            call("emoji-keywords"),
            call("nouns"),
            call("prepositions"),
            call("verbs"),
            call(),
        ]
        mock_print.assert_has_calls(expected_calls)

    @patch("builtins.print")
    def test_cli_list_data_types_specific_language(self, mock_print: MagicMock) -> None:
        list_data_types("english")

        expected_calls = [
            call(),
            call("Available data types: English"),
            call("============================="),
            call("emoji-keywords"),
            call("nouns"),
            call("verbs"),
            call(),
        ]
        mock_print.assert_has_calls(expected_calls)

    @patch("builtins.print")
    def test_cli_list_data_types_language_name_case_and_iso(
        self, mock_print: MagicMock
    ) -> None:
        expected_calls = [
            call(),
            call("Available data types: English"),
            call("============================="),
            call("emoji-keywords"),
            call("nouns"),
            call("verbs"),
            call(),
        ]

        for language in ["English", "en", " EN "]:
            with self.subTest(language=language):
                mock_print.reset_mock()
                list_data_types(language)
                mock_print.assert_has_calls(expected_calls)

    @patch("builtins.print")
    def test_cli_list_data_types_sub_language(self, mock_print: MagicMock) -> None:
        for language in ["nynorsk", "Nynorsk Norwegian", "nn"]:
            with self.subTest(language=language):
                mock_print.reset_mock()
                list_data_types(language)
                mock_print.assert_any_call("Available data types: Nynorsk")
                mock_print.assert_any_call("emoji-keywords")

    @patch("builtins.print")
    def test_cli_list_data_types_language_without_query_directory(
        self, mock_print: MagicMock
    ) -> None:
        list_data_types("arabic")

        expected_calls = [
            call(),
            call("Available data types: Arabic"),
            call("============================"),
            call("emoji-keywords"),
            call(),
        ]
        mock_print.assert_has_calls(expected_calls)

    def test_cli_list_data_types_invalid_language(self) -> None:
        with self.assertRaises(ValueError):
            list_data_types("InvalidLanguage")

    def test_cli_list_data_types_no_data_types(self) -> None:
        with self.assertRaises(ValueError):
            list_data_types("Klingon")

    @patch("scribe_data.cli.list.wrapper.list_data_types")
    def test_cli_list_data_types_command(self, mock_list_data_types: MagicMock) -> None:
        test_args = ["main.py", "list", "--data-type"]
        with patch("sys.argv", test_args):
            main()

        mock_list_data_types.assert_called_once()
