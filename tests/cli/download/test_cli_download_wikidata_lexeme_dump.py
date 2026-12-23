# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for the CLI download functionality.
"""

import unittest
from datetime import date
from io import BytesIO
from pathlib import Path
from unittest.mock import MagicMock, mock_open, patch

import pytest
import requests

from scribe_data.cli.download.wikidata_lexeme_dump import (
    available_closest_lexeme_dump_file,
    download_wd_lexeme_dump,
    parse_date,
    wd_lexeme_dump_download_wrapper,
)
from scribe_data.utils import USER_AGENT_HEADER, check_lexeme_dump_prompt_download


class TestDownloadCLI(unittest.TestCase):
    def test_parse_date_valid_formats(self) -> None:
        """
        Test parse_date function with valid date formats.
        """
        self.assertEqual(parse_date("20240101"), date(2024, 1, 1))
        self.assertEqual(parse_date("2024/01/01"), date(2024, 1, 1))
        self.assertEqual(parse_date("2024-01-01"), date(2024, 1, 1))

    def test_parse_date_invalid_format(self) -> None:
        """
        Test parse_date function with invalid date formats.
        """
        self.assertIsNone(parse_date("99-16-77"))
        self.assertIsNone(parse_date("invalid-date"))

    @patch("scribe_data.cli.download.wikidata_lexeme_dump.requests.get")
    def test_available_closest_lexeme_dump_file(self, mock_get: MagicMock) -> None:
        """
        Test finding closest available lexeme dump file.

        Tests a scenario where three dates are available: 20240101, 20240105, 20240110.
        Should return the closest date that appears first.
        """
        mock_check_func = MagicMock(
            side_effect=lambda d: (
                True if d in ["20240101", "20240105", "20240110"] else None
            )
        )
        target_date = "20240103"
        other_old_dumps = ["20240101", "20240105", "20240110"]
        closest = available_closest_lexeme_dump_file(
            target_date, other_old_dumps, mock_check_func
        )
        self.assertEqual(closest, "20240101")

    @patch("scribe_data.cli.download.wikidata_lexeme_dump.requests.get")
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.re.findall")
    def test_cli_download_wd_lexeme_dump_latest(
        self, mock_findall: MagicMock, mock_get: MagicMock
    ) -> None:
        """
        Test downloading latest Wikidata lexeme dump.
        """
        mock_get.return_value.text = 'href="latest-all.json.bz2"'
        mock_get.return_value.raise_for_status = MagicMock()
        mock_findall.return_value = ["latest-all.json.bz2"]
        url = download_wd_lexeme_dump("latest-lexemes")
        self.assertEqual(
            url,
            "https://dumps.wikimedia.org/wikidatawiki/entities/latest-lexemes.json.bz2",
        )
        mock_get.assert_called_with(
            "https://dumps.wikimedia.org/wikidatawiki/entities",
            headers=USER_AGENT_HEADER,
            timeout=30,
        )

    @patch("scribe_data.cli.download.wikidata_lexeme_dump.requests.get")
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.re.findall")
    def test_cli_download_wd_lexeme_dump_by_date(
        self, mock_findall: MagicMock, mock_get: MagicMock
    ) -> None:
        """
        Test downloading Wikidata lexeme dump for a specific date.
        """
        mock_get.return_value.text = 'href="wikidata-20241127-lexemes.json.bz2"'
        mock_get.return_value.raise_for_status = MagicMock()
        mock_findall.return_value = ["wikidata-20241127-lexemes.json.bz2"]
        url = download_wd_lexeme_dump("2024-11-27")
        self.assertEqual(
            url,
            "https://dumps.wikimedia.org/wikidatawiki/entities/20241127/wikidata-20241127-lexemes.json.bz2",
        )

    @patch("scribe_data.cli.download.wikidata_lexeme_dump.requests.get")
    @patch(
        "scribe_data.cli.download.wikidata_lexeme_dump.check_lexeme_dump_prompt_download",
        return_value=False,
    )
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.open", new_callable=mock_open)
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.tqdm")
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.os.makedirs")
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.questionary.confirm")
    def test_wd_lexeme_dump_download_wrapper_latest(
        self,
        mock_confirm: MagicMock,
        mock_makedirs: MagicMock,
        mock_tqdm: MagicMock,
        mock_file: MagicMock,
        mock_check_prompt: MagicMock,
        mock_get: MagicMock,
    ) -> None:
        """
        Test wrapper function for downloading latest Wikidata lexeme dump.
        """
        mock_confirm.return_value.ask.return_value = True

        mock_get.return_value.text = 'href="latest-all.json.bz2"'
        mock_get.return_value.raise_for_status = MagicMock()
        mock_get.return_value.__enter__.return_value = mock_get.return_value
        mock_get.return_value.headers = {"content-length": "100"}
        mock_get.return_value.iter_content = lambda chunk_size: [b"data"] * 10

        # Mock DEFAULT_WIKIDATA_DUMP_EXPORT_DIR.
        with patch(
            "scribe_data.utils.DEFAULT_WIKIDATA_DUMP_EXPORT_DIR",
            new=Path("test_export_dir"),
        ):
            download_path = wd_lexeme_dump_download_wrapper(
                output_dir=Path("test_export_dir")
            )
            self.assertIsNotNone(download_path, "Download path should not be None")
            self.assertIn("latest-lexemes.json.bz2", str(download_path))
            mock_makedirs.assert_called_with(Path("test_export_dir"), exist_ok=True)
            mock_confirm.assert_called_once()

            # tqdm desc must be str; PosixPath is not subscriptable and breaks the bar.
            mock_tqdm.assert_called()
            tqdm_kwargs = mock_tqdm.call_args.kwargs
            self.assertEqual(tqdm_kwargs["desc"], "latest-lexemes.json.bz2")
            self.assertIsInstance(tqdm_kwargs["desc"], str)

            # Wikimedia dumps require a User-Agent header.
            for call in mock_get.call_args_list:
                self.assertEqual(call.kwargs.get("headers"), USER_AGENT_HEADER)

    @patch("scribe_data.cli.download.wikidata_lexeme_dump.requests.get")
    @patch(
        "scribe_data.cli.download.wikidata_lexeme_dump.check_lexeme_dump_prompt_download",
        return_value=False,
    )
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.open", new_callable=mock_open)
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.tqdm")
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.os.makedirs")
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.questionary.confirm")
    def test_wd_lexeme_dump_download_wrapper_accepts_str_output_dir(
        self,
        mock_confirm: MagicMock,
        mock_makedirs: MagicMock,
        mock_tqdm: MagicMock,
        mock_file: MagicMock,
        mock_check_prompt: MagicMock,
        mock_get: MagicMock,
    ) -> None:
        """
        CLI passes -wdp as str; Path join must not raise TypeError.
        """
        mock_confirm.return_value.ask.return_value = True
        mock_get.return_value.text = 'href="latest-all.json.bz2"'
        mock_get.return_value.raise_for_status = MagicMock()
        mock_get.return_value.__enter__.return_value = mock_get.return_value
        mock_get.return_value.headers = {"content-length": "100"}
        mock_get.return_value.iter_content = lambda chunk_size: [b"data"] * 10

        download_path = wd_lexeme_dump_download_wrapper(
            output_dir="./scribe_data_wikidata_dumps_export"
        )
        self.assertIsNotNone(download_path)
        self.assertEqual(
            download_path,
            Path("scribe_data_wikidata_dumps_export") / "latest-lexemes.json.bz2",
        )
        mock_makedirs.assert_called_with(
            Path("scribe_data_wikidata_dumps_export"), exist_ok=True
        )

    @patch("scribe_data.utils.questionary.select")
    @patch(
        "scribe_data.utils.Path.glob",
        return_value=[Path("dump1.json.bz2"), Path("latest-lexemes.json.bz2")],
    )
    def test_check_lexeme_dump_prompt_download_existing(
        self, mock_glob: MagicMock, mock_select: MagicMock
    ) -> None:
        """
        Test prompt for using existing lexeme dump files.
        """
        # Mock the select dialog to return "Use existing latest dump".
        mock_select.return_value.ask.return_value = "Use existing latest dump"

        result = check_lexeme_dump_prompt_download(
            "scribe_data/tests/cli/test_export_dir"
        )
        self.assertEqual(result.name, "latest-lexemes.json.bz2")

    @patch("scribe_data.utils.questionary.select")
    @patch(
        "scribe_data.utils.Path.glob",
        return_value=[Path("dump1.json.bz2"), Path("latest-lexemes.json.bz2")],
    )
    def test_check_lexeme_dump_prompt_download_delete(
        self, mock_glob: MagicMock, mock_select: MagicMock
    ) -> None:
        """
        Test prompt for deleting existing lexeme dump files.
        """
        # Configure the mock to return "Delete existing dumps" first and then "No".
        mock_select.side_effect = [
            MagicMock(ask=MagicMock(return_value="Delete existing dumps")),
            MagicMock(ask=MagicMock(return_value="No")),
        ]

        with patch("scribe_data.utils.Path.unlink") as mock_unlink:
            result = check_lexeme_dump_prompt_download(
                "scribe_data/tests/cli/test_export_dir"
            )
            self.assertTrue(mock_unlink.called)
            self.assertTrue(result)

    @patch("scribe_data.cli.download.wikidata_lexeme_dump.requests.get")
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.questionary.confirm")
    def test_cli_download_wd_lexeme_dump_http_error(
        self, mock_confirm: MagicMock, mock_get: MagicMock
    ) -> None:
        """
        Test handling of HTTP errors when downloading Wikidata lexeme dump.
        """
        # Create a proper mock response object.
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.text = ""  # add empty text attribute
        http_error = requests.exceptions.HTTPError("404 Client Error")
        http_error.response = mock_response
        mock_response.raise_for_status.side_effect = http_error
        mock_get.return_value = mock_response

        # Mock the questionary confirm to return False.
        mock_confirm.return_value.ask.return_value = False

        with patch("builtins.print") as mock_print:
            result = download_wd_lexeme_dump("2024-01-01")
            self.assertIsNone(result)
            mock_print.assert_any_call(
                "We could not find your requested Wikidata lexeme dump."
            )

    @patch("scribe_data.cli.download.wikidata_lexeme_dump.requests.get")
    def test_cli_download_wd_lexeme_dump_request_exception(
        self, mock_get: MagicMock
    ) -> None:
        """
        Test handling of general request exceptions when downloading latest dump.
        """
        mock_get.side_effect = requests.exceptions.RequestException("Connection error")

        with patch("builtins.print") as mock_print:
            result = download_wd_lexeme_dump()
            self.assertIsNone(result)
            mock_print.assert_called_with("An error occurred: Connection error")

    @patch("scribe_data.cli.download.wikidata_lexeme_dump.requests.get")
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.questionary.confirm")
    def test_cli_download_wd_lexeme_dump_find_closest(
        self, mock_confirm: MagicMock, mock_get: MagicMock
    ) -> None:
        """
        Test finding closest available dump when requested date is not available.
        """
        # Mock responses for each request.
        error_response = MagicMock()
        error_response.status_code = 404
        error_response.text = ""  # add empty text attribute
        http_error = requests.exceptions.HTTPError("404 Client Error")
        http_error.response = error_response
        error_response.raise_for_status.side_effect = http_error

        list_response = MagicMock()
        list_response.text = 'href="20240101/"'
        list_response.raise_for_status.return_value = None

        dump_response = MagicMock()
        dump_response.text = 'href="wikidata-20240101-lexemes.json.bz2"'
        dump_response.raise_for_status.return_value = None

        mock_get.side_effect = [error_response, list_response, dump_response]
        mock_confirm.return_value.ask.return_value = True

        result = download_wd_lexeme_dump("2024-01-02")
        self.assertIsNotNone(result)
        self.assertIn("20240101", result)

    @patch("scribe_data.cli.download.wikidata_lexeme_dump.requests.get")
    @patch("scribe_data.cli.download.wikidata_lexeme_dump.questionary.confirm")
    def test_cli_download_wd_lexeme_dump_user_declines_closest(
        self, mock_confirm: MagicMock, mock_get: MagicMock
    ) -> None:
        """
        Test user declining to see closest available dumps.
        """
        # Create proper mock response for HTTP error.
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.text = ""  # add empty text attribute
        http_error = requests.exceptions.HTTPError("404 Client Error")
        http_error.response = mock_response
        mock_response.raise_for_status.side_effect = http_error
        mock_get.return_value = mock_response
        mock_confirm.return_value.ask.return_value = False

        result = download_wd_lexeme_dump("2024-01-01")
        self.assertIsNone(result)

    def test_wd_lexeme_dump_download_wrapper_default_flag(self) -> None:
        """
        Test wrapper function with default flag set to True.
        """
        with patch(
            "scribe_data.cli.download.wikidata_lexeme_dump.download_wd_lexeme_dump"
        ) as mock_download:
            mock_download.return_value = None

            result = wd_lexeme_dump_download_wrapper(default=True)
            self.assertFalse(result)

    @patch("scribe_data.cli.download.wikidata_lexeme_dump.requests.get")
    def test_cli_download_wd_lexeme_dump_invalid_date(
        self, mock_get: MagicMock
    ) -> None:
        """
        Test downloading with invalid date format.
        """
        # Add mock response with text attribute.
        mock_get.return_value = MagicMock(text="")

        with patch("builtins.print") as mock_print:
            result = download_wd_lexeme_dump("invalid-date")
            self.assertIsNone(result)
            expected_msg = "Invalid date format: invalid-date. Expected formats: YYYYMMDD, YYYY/MM/DD, or YYYY-MM-DD."
            calls = [call[0][0] for call in mock_print.call_args_list]
            self.assertIn(expected_msg, calls)


@pytest.mark.parametrize("status", [404, 503])
@pytest.mark.parametrize("existing", [False, True])
def test_download_http_error_leaves_destination_untouched(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], status: int, existing: bool
) -> None:
    destination = tmp_path / "wikidata-20240101-lexemes.json.bz2"
    if existing:
        destination.write_bytes(b"previous dump")

    listing = MagicMock(text=f'href="{destination.name}"')
    response = requests.Response()
    response.status_code = status
    response.raw = BytesIO(b"error page")

    with patch("requests.get", side_effect=[listing, response]):
        result = wd_lexeme_dump_download_wrapper(
            dump_snapshot="20240101", output_dir=tmp_path, default=True
        )

    if existing:
        assert destination.read_bytes() == b"previous dump"
    else:
        assert not destination.exists()
    assert result is None
    assert response.raw.closed
    output = capsys.readouterr().out
    assert "Error downloading dump" in output
    assert "completed successfully" not in output
