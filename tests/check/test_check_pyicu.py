# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests functionality from check_pyicu.py
"""

import subprocess
import unittest
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from scribe_data.check.check_pyicu import (
    check_and_install_pyicu,
    check_if_pyicu_installed,
    download_wheel_file,
    fetch_wheel_releases,
    find_matching_wheel,
    get_python_version_and_architecture,
)

CHECK_PYICU_MODULE = "scribe_data.check.check_pyicu"


class TestCheckIfPyicuInstalled(unittest.TestCase):
    def test_check_if_pyicu_installed(self) -> None:
        """
        Tests that check_if_pyicu_installed returns True when PyICU is installed.
        """
        with patch(
            f"{CHECK_PYICU_MODULE}.importlib.metadata.version", return_value="2.14"
        ):
            self.assertTrue(check_if_pyicu_installed())

    def test_check_if_pyicu_not_installed(self) -> None:
        """
        Tests that check_if_pyicu_installed returns False when PyICU is not installed.
        """
        import importlib.metadata

        with patch(
            f"{CHECK_PYICU_MODULE}.importlib.metadata.version",
            side_effect=importlib.metadata.PackageNotFoundError("PyICU"),
        ):
            self.assertFalse(check_if_pyicu_installed())


class TestGetPythonVersionAndArchitecture(unittest.TestCase):
    def test_get_python_version_and_architecture(self) -> None:
        """
        Tests that get_python_version_and_architecture returns the Python version in 'cpXY' format and the architecture derived from the platform word size.
        """
        for maxsize, expected_architecture in ((2**33, "win_amd64"), (2**31, "win32")):
            with patch(
                f"{CHECK_PYICU_MODULE}.sys",
                SimpleNamespace(
                    version_info=SimpleNamespace(major=3, minor=12),
                    maxsize=maxsize,
                ),
            ):
                python_version, architecture = get_python_version_and_architecture()

            self.assertEqual(python_version, "cp312")
            self.assertEqual(architecture, expected_architecture)


class TestFetchWheelReleases(unittest.TestCase):
    def test_fetch_wheel_releases(self) -> None:
        """
        Tests that fetch_wheel_releases returns wheel assets with their download URLs and their total size in MB, skipping non-wheel assets.
        """
        releases = [
            {
                "assets": [
                    {
                        "name": "PyICU-2.14-cp312-cp312-win_amd64.whl",
                        "browser_download_url": "https://example.com/PyICU-2.14-cp312-win_amd64.whl",
                        "size": 2 * 1024 * 1024,
                    },
                    {
                        "name": "PyICU-2.14-cp311-cp311-win32.whl",
                        "browser_download_url": "https://example.com/PyICU-2.14-cp311-win32.whl",
                        "size": 1024 * 1024,
                    },
                    {
                        "name": "PyICU-2.14.tar.gz",
                        "browser_download_url": "https://example.com/PyICU-2.14.tar.gz",
                        "size": 10 * 1024 * 1024,
                    },
                ]
            }
        ]

        mock_response = MagicMock(json=lambda: releases, raise_for_status=lambda: None)

        with (
            patch(f"{CHECK_PYICU_MODULE}.requests.get", return_value=mock_response),
        ):
            wheels, total_size_mb = fetch_wheel_releases()

        self.assertEqual(
            wheels,
            [
                (
                    "PyICU-2.14-cp312-cp312-win_amd64.whl",
                    "https://example.com/PyICU-2.14-cp312-win_amd64.whl",
                ),
                (
                    "PyICU-2.14-cp311-cp311-win32.whl",
                    "https://example.com/PyICU-2.14-cp311-win32.whl",
                ),
            ],
        )
        self.assertEqual(total_size_mb, 3.0)


class TestDownloadWheelFile(unittest.TestCase):
    def test_download_wheel_file(self) -> None:
        """
        Tests that download_wheel_file saves the wheel file to the output directory and returns its path.
        """
        mock_response = MagicMock(content=b"wheel-bytes", raise_for_status=lambda: None)

        with TemporaryDirectory() as temp_dir:
            with (
                patch(f"{CHECK_PYICU_MODULE}.requests.get", return_value=mock_response),
            ):
                wheel_path = download_wheel_file(
                    "https://example.com/PyICU-2.14-cp312-win_amd64.whl",
                    Path(temp_dir),
                )

            expected_path = str(Path(temp_dir) / "PyICU-2.14-cp312-win_amd64.whl")
            self.assertEqual(wheel_path, expected_path)
            self.assertEqual(Path(wheel_path).read_bytes(), b"wheel-bytes")


class TestFindMatchingWheel(unittest.TestCase):
    def test_find_matching_wheel(self) -> None:
        """
        Tests that find_matching_wheel returns the URL of the wheel matching the Python version and architecture, and None when there is no match.
        """
        wheels = [
            (
                "PyICU-2.14-cp312-cp312-win_amd64.whl",
                "https://example.com/PyICU-2.14-cp312-win_amd64.whl",
            ),
            (
                "PyICU-2.14-cp311-cp311-win32.whl",
                "https://example.com/PyICU-2.14-cp311-win32.whl",
            ),
        ]

        self.assertEqual(
            find_matching_wheel(wheels, "cp312", "win_amd64"),
            "https://example.com/PyICU-2.14-cp312-win_amd64.whl",
        )
        self.assertIsNone(find_matching_wheel(wheels, "cp313", "win_amd64"))
        self.assertIsNone(find_matching_wheel([], "cp312", "win_amd64"))


class TestCheckAndInstallPyicu(unittest.TestCase):
    def test_check_and_install_pyicu_when_installed(self) -> None:
        """
        Tests that check_and_install_pyicu reports the installed version and returns True when PyICU is already installed.
        """
        with (
            patch(
                f"{CHECK_PYICU_MODULE}.importlib.metadata.version",
                return_value="2.14",
            ),
            patch("sys.stdout", new=StringIO()) as out,
        ):
            self.assertTrue(check_and_install_pyicu())

        self.assertIn("PyICU version: 2.14", out.getvalue())

    def test_check_and_install_pyicu_aborts_when_user_declines(self) -> None:
        """
        Tests that check_and_install_pyicu aborts without installing when the user declines the installation.
        """
        import importlib.metadata

        with (
            patch(
                f"{CHECK_PYICU_MODULE}.importlib.metadata.version",
                side_effect=importlib.metadata.PackageNotFoundError("PyICU"),
            ),
            patch(
                f"{CHECK_PYICU_MODULE}.fetch_wheel_releases",
                return_value=([], 10.5),
            ),
            patch(f"{CHECK_PYICU_MODULE}.questionary.confirm") as mock_confirm,
            patch(f"{CHECK_PYICU_MODULE}.subprocess.run") as mock_run,
            patch("sys.stdout", new=StringIO()) as out,
        ):
            mock_confirm.return_value.ask.return_value = False

            self.assertFalse(check_and_install_pyicu())

        mock_run.assert_not_called()
        self.assertIn("Installation aborted by the user", out.getvalue())

    def test_check_and_install_pyicu_on_non_windows(self) -> None:
        """
        Tests that check_and_install_pyicu installs PyICU with pip on non-Windows systems when the user confirms.
        """
        import importlib.metadata

        with (
            patch(
                f"{CHECK_PYICU_MODULE}.importlib.metadata.version",
                side_effect=importlib.metadata.PackageNotFoundError("PyICU"),
            ),
            patch(
                f"{CHECK_PYICU_MODULE}.fetch_wheel_releases",
                return_value=([], 10.5),
            ),
            patch(f"{CHECK_PYICU_MODULE}.questionary.confirm") as mock_confirm,
            patch(f"{CHECK_PYICU_MODULE}.platform.system", return_value="Linux"),
            patch(f"{CHECK_PYICU_MODULE}.subprocess.run") as mock_run,
            patch(f"{CHECK_PYICU_MODULE}.sys.executable", "/usr/bin/python3"),
            patch("sys.stdout", new=StringIO()) as out,
        ):
            mock_confirm.return_value.ask.return_value = True

            self.assertTrue(check_and_install_pyicu())

        mock_run.assert_called_once_with(
            ["/usr/bin/python3", "-m", "pip", "install", "PyICU"], check=True
        )
        self.assertIn("PyICU has been installed successfully", out.getvalue())

    def test_check_and_install_pyicu_on_non_windows_install_fails(self) -> None:
        """
        Tests that check_and_install_pyicu returns False when the pip installation fails on non-Windows systems.
        """
        import importlib.metadata

        with (
            patch(
                f"{CHECK_PYICU_MODULE}.importlib.metadata.version",
                side_effect=importlib.metadata.PackageNotFoundError("PyICU"),
            ),
            patch(
                f"{CHECK_PYICU_MODULE}.fetch_wheel_releases",
                return_value=([], 10.5),
            ),
            patch(f"{CHECK_PYICU_MODULE}.questionary.confirm") as mock_confirm,
            patch(f"{CHECK_PYICU_MODULE}.platform.system", return_value="Linux"),
            patch(
                f"{CHECK_PYICU_MODULE}.subprocess.run",
                side_effect=subprocess.CalledProcessError(returncode=1, cmd="pip"),
            ),
            patch("sys.stdout", new=StringIO()) as out,
        ):
            mock_confirm.return_value.ask.return_value = True

            self.assertFalse(check_and_install_pyicu())

        self.assertIn("Error occurred while installing PyICU", out.getvalue())

    def test_check_and_install_pyicu_on_windows_without_matching_wheel(self) -> None:
        """
        Tests that check_and_install_pyicu returns False on Windows when no wheel matches the Python version and architecture.
        """
        import importlib.metadata

        with (
            patch(
                f"{CHECK_PYICU_MODULE}.importlib.metadata.version",
                side_effect=importlib.metadata.PackageNotFoundError("PyICU"),
            ),
            patch(
                f"{CHECK_PYICU_MODULE}.fetch_wheel_releases",
                return_value=([], 10.5),
            ),
            patch(f"{CHECK_PYICU_MODULE}.questionary.confirm") as mock_confirm,
            patch(f"{CHECK_PYICU_MODULE}.platform.system", return_value="Windows"),
            patch(
                f"{CHECK_PYICU_MODULE}.get_python_version_and_architecture",
                return_value=("cp312", "win_amd64"),
            ),
            patch(f"{CHECK_PYICU_MODULE}.subprocess.run") as mock_run,
            patch("sys.stdout", new=StringIO()) as out,
        ):
            mock_confirm.return_value.ask.return_value = True

            self.assertFalse(check_and_install_pyicu())

        mock_run.assert_not_called()
        self.assertIn("No matching wheel file found", out.getvalue())

    def test_check_and_install_pyicu_on_windows(self) -> None:
        """
        Tests that check_and_install_pyicu downloads and installs the matching wheel, and removes the wheel file afterwards on Windows.
        """
        import importlib.metadata

        wheels = [
            (
                "PyICU-2.14-cp312-cp312-win_amd64.whl",
                "https://example.com/PyICU-2.14-cp312-win_amd64.whl",
            )
        ]
        wheel_path = "PyICU-2.14-cp312-win_amd64.whl"

        with (
            patch(
                f"{CHECK_PYICU_MODULE}.importlib.metadata.version",
                side_effect=importlib.metadata.PackageNotFoundError("PyICU"),
            ),
            patch(
                f"{CHECK_PYICU_MODULE}.fetch_wheel_releases",
                return_value=(wheels, 10.5),
            ),
            patch(f"{CHECK_PYICU_MODULE}.questionary.confirm") as mock_confirm,
            patch(f"{CHECK_PYICU_MODULE}.platform.system", return_value="Windows"),
            patch(
                f"{CHECK_PYICU_MODULE}.get_python_version_and_architecture",
                return_value=("cp312", "win_amd64"),
            ),
            patch(
                f"{CHECK_PYICU_MODULE}.download_wheel_file", return_value=wheel_path
            ) as mock_download,
            patch(f"{CHECK_PYICU_MODULE}.subprocess.run") as mock_run,
            patch(f"{CHECK_PYICU_MODULE}.sys.executable", "/usr/bin/python3"),
            patch(f"{CHECK_PYICU_MODULE}.os.remove") as mock_remove,
            patch("sys.stdout", new=StringIO()) as out,
        ):
            mock_confirm.return_value.ask.return_value = True

            self.assertTrue(check_and_install_pyicu())

        mock_download.assert_called_once_with(
            "https://example.com/PyICU-2.14-cp312-win_amd64.whl", Path.cwd()
        )
        mock_run.assert_called_once_with(
            ["/usr/bin/python3", "-m", "pip", "install", wheel_path], check=True
        )
        mock_remove.assert_called_once_with(wheel_path)
        self.assertIn("PyICU has been installed successfully", out.getvalue())
        self.assertIn(f"Removed temporary file: {wheel_path}", out.getvalue())


if __name__ == "__main__":
    unittest.main()
