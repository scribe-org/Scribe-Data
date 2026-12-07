# SPDX-License-Identifier: GPL-3.0-or-later
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from scribe_data.check.check_project_structure import (
    check_data_type_folders,
    check_for_sparql_files,
    check_project_structure,
)

MODULE = "scribe_data.check.check_project_structure"

# Small stand-ins for the project metadata so that test structures stay minimal.
TEST_DATA_TYPES = {"nouns", "verbs", "emoji_keywords"}
TEST_LANGUAGES = ["english", "norwegian"]
TEST_SUB_DIRECTORIES = {"norwegian": ["bokmal", "nynorsk"]}


def make_data_type(path: Path, data_type: str, *extra_files: str) -> None:
    """
    Create a valid data type folder with a query, format file and queried JSON.

    Parameters
    ----------
    path : Path
        The directory in which to create the data type folder.

    data_type : str
        The name of the data type folder to create.

    *extra_files : str
        Additional file names to create within the data type folder.
    """
    dt_path = path / data_type
    dt_path.mkdir(parents=True, exist_ok=True)
    for file in [
        f"query_{data_type}.sparql",
        f"format_{data_type}.py",
        f"{data_type}_queried.json",
        "__init__.py",
        *extra_files,
    ]:
        (dt_path / file).touch()


def make_language(path: Path) -> None:
    """
    Create a language directory containing all expected data types.

    Parameters
    ----------
    path : Path
        The language (or sub-language) directory to create.
    """
    for data_type in ["nouns", "verbs"]:
        make_data_type(path, data_type)


class TestCheckProjectStructure(unittest.TestCase):
    def test_check_for_sparql_files_true(self) -> None:
        """
        Test to check for sparql files. Creates a temporary directory. Returns True if a sparql file is found.
        """
        missing_queries = []
        data_type = "sparql"
        language = "sv"

        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            (tmp_path / "query_test.sparql").touch()

            self.assertTrue(
                check_for_sparql_files(
                    tmp_path, data_type, language, None, missing_queries
                )
            )

    def test_check_for_sparql_files_false(self) -> None:
        """
        Test to check for sparql files. Creates a temporary directory. No sparql file exists, should return false.
        """
        missing_queries = []
        data_type = "sparql"
        language = "sv"

        with tempfile.TemporaryDirectory() as temp_dir:
            tmp_path = Path(temp_dir)
            self.assertFalse(
                check_for_sparql_files(
                    tmp_path, data_type, language, None, missing_queries
                )
            )

    def test_check_data_type_folders(self) -> None:
        """
        Test to check for the data type files. Creates a temporary directory. Expect that this is returned when checking for data types.
        """
        errors = []
        missing_folders = []
        missing_queries = []

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir)
            (path / "unexpected_folder").mkdir()

            check_data_type_folders(
                str(path), "sv", None, errors, missing_folders, missing_queries
            )

        self.assertTrue(any("unexpected_folder" in error for error in errors))


# MARK: Data Type Folders


@patch(f"{MODULE}.DATA_TYPES", TEST_DATA_TYPES)
class TestCheckDataTypeFolders(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name)
        self.errors = []
        self.missing_folders = []
        self.missing_queries = []

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def _check(self, language: str = "english", subdir: str | None = None) -> None:
        check_data_type_folders(
            str(self.path),
            language,
            subdir,
            self.errors,
            self.missing_folders,
            self.missing_queries,
        )

    def test_valid_data_type_folders(self) -> None:
        make_language(self.path)
        (self.path / "__init__.py").touch()

        self._check()

        self.assertEqual(self.errors, [])
        self.assertEqual(self.missing_folders, [])
        self.assertEqual(self.missing_queries, [])

    def test_missing_data_type_folder(self) -> None:
        make_data_type(self.path, "nouns")

        self._check()

        # emoji_keywords is never required, so only verbs is reported.
        self.assertEqual(self.missing_folders, ["english/verbs"])
        self.assertEqual(self.errors, [])

    def test_missing_data_type_folder_in_sub_language(self) -> None:
        make_data_type(self.path, "nouns")

        self._check(language="norwegian", subdir="nynorsk")

        self.assertEqual(self.missing_folders, ["norwegian/nynorsk/verbs"])

    def test_missing_sparql_query(self) -> None:
        make_data_type(self.path, "nouns")
        (self.path / "verbs").mkdir()

        self._check()

        self.assertEqual(self.missing_queries, ["english/verbs/query_verbs.sparql"])

    def test_unexpected_file_in_data_type_folder(self) -> None:
        make_data_type(self.path, "nouns", "notes.txt")

        self._check()

        self.assertEqual(self.errors, ["Unexpected file in english/nouns: notes.txt"])

    def test_multiple_sparql_queries_allowed(self) -> None:
        make_language(self.path)
        (self.path / "nouns" / "query_nouns_2.sparql").touch()

        self._check()

        self.assertEqual(self.errors, [])

    def test_emoji_keywords_folder_is_skipped(self) -> None:
        make_language(self.path)
        (self.path / "emoji_keywords").mkdir()
        (self.path / "emoji_keywords" / "generate_emoji_keywords.py").touch()

        self._check()

        self.assertEqual(self.errors, [])
        self.assertEqual(self.missing_queries, [])

    def test_unexpected_file_with_missing_data_type(self) -> None:
        make_data_type(self.path, "nouns")
        (self.path / "extra.txt").touch()

        self._check()

        self.assertEqual(self.errors, ["Unexpected file found in english: extra.txt"])

    @unittest.expectedFailure
    def test_unexpected_file_with_all_data_types_present(self) -> None:
        # Known bug: subdir_name is only defined when a data type is missing, so
        # this raises UnboundLocalError instead of reporting the unexpected file.
        make_language(self.path)
        (self.path / "extra.txt").touch()

        self._check()

        self.assertEqual(self.errors, ["Unexpected file found in english: extra.txt"])

    @unittest.expectedFailure
    def test_unexpected_file_in_data_type_folder_with_all_data_types_present(
        self,
    ) -> None:
        # Same known bug as above, reached when reporting a file in a data type folder.
        make_language(self.path)
        (self.path / "nouns" / "notes.txt").touch()

        self._check()

        self.assertEqual(self.errors, ["Unexpected file in english/nouns: notes.txt"])


# MARK: Project Structure


@patch(f"{MODULE}.SUB_DIRECTORIES", TEST_SUB_DIRECTORIES)
@patch(f"{MODULE}.LANGUAGES", TEST_LANGUAGES)
@patch(f"{MODULE}.DATA_TYPES", TEST_DATA_TYPES)
@patch("builtins.print")
class TestCheckProjectStructureFunction(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.queries_dir = Path(self.temp_dir.name)

        # A valid base structure that each test then modifies. Only nouns are
        # included, as missing data types are not reported as errors and having
        # all of them present triggers the known subdir_name bug.
        (self.queries_dir / "__init__.py").touch()
        make_data_type(self.queries_dir / "english", "nouns")
        (self.queries_dir / "english" / "__init__.py").touch()
        for sub_language in TEST_SUB_DIRECTORIES["norwegian"]:
            make_data_type(self.queries_dir / "norwegian" / sub_language, "nouns")

        self.dir_patcher = patch(f"{MODULE}.WIKIDATA_QUERIES_DIR", self.queries_dir)
        self.dir_patcher.start()

    def tearDown(self) -> None:
        self.dir_patcher.stop()
        self.temp_dir.cleanup()

    def _run_expecting_errors(self, mock_print: MagicMock) -> list[str]:
        with self.assertRaises(SystemExit) as context:
            check_project_structure()

        self.assertEqual(context.exception.code, 1)
        printed = [c.args[0] for c in mock_print.call_args_list if c.args]
        self.assertEqual(printed[0], "Errors found:")

        return printed[1:]

    def test_valid_structure(self, mock_print: MagicMock) -> None:
        check_project_structure()

        mock_print.assert_called_once_with(
            "All directories and files are correctly named and organized, and no unexpected files or directories were found."
        )

    def test_missing_base_directory(self, mock_print: MagicMock) -> None:
        missing_dir = self.queries_dir / "does_not_exist"

        with patch(f"{MODULE}.WIKIDATA_QUERIES_DIR", missing_dir):
            with self.assertRaises(SystemExit) as context:
                check_project_structure()

        self.assertEqual(context.exception.code, 1)
        mock_print.assert_called_once_with(
            f"Error: Base directory '{missing_dir}' does not exist."
        )

    def test_unexpected_file_in_queries_directory(self, mock_print: MagicMock) -> None:
        (self.queries_dir / "stray.txt").touch()

        errors = self._run_expecting_errors(mock_print)

        self.assertEqual(
            errors, [" - Unexpected file found in the 'queries' files: stray.txt"]
        )

    def test_unexpected_language_directory(self, mock_print: MagicMock) -> None:
        (self.queries_dir / "klingon").mkdir()

        errors = self._run_expecting_errors(mock_print)

        self.assertEqual(errors, [" - Unexpected language directory given: klingon"])

    def test_unexpected_file_in_language_directory(self, mock_print: MagicMock) -> None:
        (self.queries_dir / "english" / "notes.txt").touch()

        errors = self._run_expecting_errors(mock_print)

        self.assertIn(
            " - Unexpected file found in english directory: notes.txt", errors
        )

    def test_unexpected_sub_language_directory(self, mock_print: MagicMock) -> None:
        make_data_type(self.queries_dir / "norwegian" / "riksmal", "nouns")

        errors = self._run_expecting_errors(mock_print)

        self.assertEqual(
            errors, [" - Unexpected sub-subdirectories in 'norwegian': {'riksmal'}"]
        )

    def test_missing_sub_language_directory(self, mock_print: MagicMock) -> None:
        nynorsk = self.queries_dir / "norwegian" / "nynorsk"
        for data_type in nynorsk.iterdir():
            for file in data_type.iterdir():
                file.unlink()
            data_type.rmdir()
        nynorsk.rmdir()

        errors = self._run_expecting_errors(mock_print)

        self.assertEqual(
            errors, [" - Missing sub-subdirectories in 'norwegian': {'nynorsk'}"]
        )

    def test_sub_language_contents_are_checked(self, mock_print: MagicMock) -> None:
        (self.queries_dir / "norwegian" / "bokmal" / "nouns" / "notes.txt").touch()

        errors = self._run_expecting_errors(mock_print)

        self.assertEqual(
            errors, [" - Unexpected file in norwegian/bokmal/nouns: notes.txt"]
        )


if __name__ == "__main__":
    unittest.main()
