# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for the PyICU check and installation process.
"""

import importlib.metadata
import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests

from scribe_data.check.check_pyicu import (
    check_and_install_pyicu,
    check_if_pyicu_installed,
    download_wheel_file,
    fetch_wheel_releases,
    find_matching_wheel,
    get_python_version_and_architecture,
)

MODULE = "scribe_data.check.check_pyicu"

WHEELS = [
    ("PyICU-2.14-cp311-cp311-win_amd64.whl", "https://example.com/first.whl"),
    ("PyICU-2.14-1-cp311-cp311-win_amd64.whl", "https://example.com/second.whl"),
]


# MARK: Matching Wheel


@pytest.mark.parametrize(
    "wheels, python_version, architecture, expected_url",
    [
        (WHEELS[:1], "cp311", "win_amd64", "https://example.com/first.whl"),
        (WHEELS, "cp311", "win_amd64", "https://example.com/first.whl"),
        (WHEELS, "cp312", "win32", None),
        (WHEELS, "cp311", "win32", None),
        (WHEELS, "cp312", "win_amd64", None),
        ([], "cp311", "win_amd64", None),
    ],
)
def test_find_matching_wheel_returns_expected_url(
    wheels: list[tuple[str, str]],
    python_version: str,
    architecture: str,
    expected_url: str | None,
) -> None:
    assert find_matching_wheel(wheels, python_version, architecture) == expected_url


# MARK: Version and Architecture


@pytest.mark.parametrize(
    "maxsize, expected_architecture",
    [(2**63 - 1, "win_amd64"), (2**31 - 1, "win32")],
)
def test_get_python_version_and_architecture_returns_expected_values(
    monkeypatch: pytest.MonkeyPatch, maxsize: int, expected_architecture: str
) -> None:
    monkeypatch.setattr(sys, "maxsize", maxsize)

    expected_version = f"cp{sys.version_info.major}{sys.version_info.minor}"

    result = get_python_version_and_architecture()

    assert result == (expected_version, expected_architecture)


# MARK: Installed Check


@patch(f"{MODULE}.importlib.metadata.version", return_value="2.14")
def test_check_if_pyicu_installed_returns_true_when_installed(
    mock_version: MagicMock,
) -> None:
    assert check_if_pyicu_installed() is True
    mock_version.assert_called_once_with("PyICU")


@patch(
    f"{MODULE}.importlib.metadata.version",
    side_effect=importlib.metadata.PackageNotFoundError,
)
def test_check_if_pyicu_installed_returns_false_when_missing(
    mock_version: MagicMock,
) -> None:
    assert check_if_pyicu_installed() is False
    mock_version.assert_called_once_with("PyICU")


# MARK: Wheel Releases


@patch(f"{MODULE}.requests.get")
def test_fetch_wheel_releases_keeps_only_wheels_and_sums_size(
    mock_get: MagicMock,
) -> None:
    mock_get.return_value.json.return_value = [
        {
            "assets": [
                {
                    "name": "first.whl",
                    "browser_download_url": "https://example.com/first.whl",
                    "size": 1024 * 1024,
                },
                {
                    "name": "source.tar.gz",
                    "browser_download_url": "https://example.com/source.tar.gz",
                    "size": 5 * 1024 * 1024,
                },
            ]
        },
        {
            "assets": [
                {
                    "name": "second.whl",
                    "browser_download_url": "https://example.com/second.whl",
                    "size": 512 * 1024,
                }
            ]
        },
    ]

    wheels, total_size_mb = fetch_wheel_releases()

    assert wheels == [
        ("first.whl", "https://example.com/first.whl"),
        ("second.whl", "https://example.com/second.whl"),
    ]
    assert total_size_mb == 1.5
    mock_get.assert_called_once_with(
        "https://api.github.com/repos/cgohlke/pyicu-build/releases"
    )
    mock_get.return_value.raise_for_status.assert_called_once()


@patch(f"{MODULE}.requests.get")
def test_fetch_wheel_releases_returns_empty_when_no_releases(
    mock_get: MagicMock,
) -> None:
    mock_get.return_value.json.return_value = []

    assert fetch_wheel_releases() == ([], 0)
    mock_get.assert_called_once()


@patch(f"{MODULE}.requests.get")
def test_fetch_wheel_releases_raises_on_http_error(mock_get: MagicMock) -> None:
    mock_get.return_value.raise_for_status.side_effect = requests.HTTPError

    with pytest.raises(requests.HTTPError):
        fetch_wheel_releases()

    mock_get.return_value.json.assert_not_called()


# MARK: Download


@patch(f"{MODULE}.requests.get")
def test_download_wheel_file_writes_content_using_url_name(
    mock_get: MagicMock, tmp_path: Path
) -> None:
    mock_get.return_value.content = b"wheel content"
    url = "https://example.com/downloads/pyicu.whl"

    wheel_path = download_wheel_file(url, tmp_path)

    assert Path(wheel_path) == tmp_path / "pyicu.whl"
    assert Path(wheel_path).read_bytes() == b"wheel content"
    mock_get.assert_called_once_with(url)
    mock_get.return_value.raise_for_status.assert_called_once()


@patch(f"{MODULE}.requests.get")
def test_download_wheel_file_raises_on_http_error(
    mock_get: MagicMock, tmp_path: Path
) -> None:
    mock_get.return_value.raise_for_status.side_effect = requests.HTTPError

    with pytest.raises(requests.HTTPError):
        download_wheel_file("https://example.com/pyicu.whl", tmp_path)

    assert not (tmp_path / "pyicu.whl").exists()


# MARK: Check and Install


@patch(f"{MODULE}.fetch_wheel_releases", return_value=(WHEELS, 1.5))
@patch(f"{MODULE}.importlib.metadata.version", return_value="2.14")
def test_check_and_install_pyicu_returns_true_when_already_installed(
    mock_metadata_version: MagicMock,
    mock_fetch: MagicMock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert check_and_install_pyicu() is True

    assert "PyICU version: 2.14" in capsys.readouterr().out
    mock_metadata_version.assert_called_once_with("PyICU")
    mock_fetch.assert_not_called()


@patch(f"{MODULE}.subprocess.run")
@patch(f"{MODULE}.questionary.confirm")
@patch(f"{MODULE}.fetch_wheel_releases", return_value=(WHEELS, 1.5))
@patch(
    f"{MODULE}.importlib.metadata.version",
    side_effect=importlib.metadata.PackageNotFoundError,
)
def test_check_and_install_pyicu_returns_false_when_user_declines(
    mock_metadata_version: MagicMock,
    mock_fetch: MagicMock,
    mock_confirm: MagicMock,
    mock_run: MagicMock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    mock_confirm.return_value.ask.return_value = False

    assert check_and_install_pyicu() is False

    assert "Installation aborted by the user." in capsys.readouterr().out
    mock_confirm.assert_called_once()
    assert "1.50 MB" in mock_confirm.call_args.args[0]
    mock_run.assert_not_called()


@pytest.mark.parametrize("system", ["Linux", "Darwin"])
@patch(f"{MODULE}.subprocess.run")
@patch(f"{MODULE}.platform.system")
@patch(f"{MODULE}.questionary.confirm")
@patch(f"{MODULE}.fetch_wheel_releases", return_value=(WHEELS, 1.5))
@patch(
    f"{MODULE}.importlib.metadata.version",
    side_effect=importlib.metadata.PackageNotFoundError,
)
def test_check_and_install_pyicu_installs_with_pip_outside_windows(
    mock_metadata_version: MagicMock,
    mock_fetch: MagicMock,
    mock_confirm: MagicMock,
    mock_system: MagicMock,
    mock_run: MagicMock,
    capsys: pytest.CaptureFixture[str],
    system: str,
) -> None:
    mock_confirm.return_value.ask.return_value = True
    mock_system.return_value = system

    assert check_and_install_pyicu() is True

    assert "installed successfully" in capsys.readouterr().out
    mock_run.assert_called_once_with(
        [sys.executable, "-m", "pip", "install", "PyICU"], check=True
    )


@patch(f"{MODULE}.subprocess.run")
@patch(f"{MODULE}.platform.system", return_value="Linux")
@patch(f"{MODULE}.questionary.confirm")
@patch(f"{MODULE}.fetch_wheel_releases", return_value=(WHEELS, 1.5))
@patch(
    f"{MODULE}.importlib.metadata.version",
    side_effect=importlib.metadata.PackageNotFoundError,
)
def test_check_and_install_pyicu_returns_false_when_pip_fails_outside_windows(
    mock_metadata_version: MagicMock,
    mock_fetch: MagicMock,
    mock_confirm: MagicMock,
    mock_system: MagicMock,
    mock_run: MagicMock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    mock_confirm.return_value.ask.return_value = True
    mock_run.side_effect = subprocess.CalledProcessError(1, "pip")

    assert check_and_install_pyicu() is False

    assert "Error occurred while installing PyICU" in capsys.readouterr().out
    mock_run.assert_called_once()


@patch(f"{MODULE}.download_wheel_file", return_value="pyicu.whl")
@patch(f"{MODULE}.find_matching_wheel", return_value="https://example.com/first.whl")
@patch(
    f"{MODULE}.get_python_version_and_architecture", return_value=("cp311", "win_amd64")
)
@patch(f"{MODULE}.subprocess.run")
@patch(f"{MODULE}.platform.system", return_value="Windows")
@patch(f"{MODULE}.questionary.confirm")
@patch(f"{MODULE}.fetch_wheel_releases", return_value=(WHEELS, 1.5))
@patch(
    f"{MODULE}.importlib.metadata.version",
    side_effect=importlib.metadata.PackageNotFoundError,
)
def test_check_and_install_pyicu_returns_false_when_no_wheel_on_windows(
    mock_metadata_version: MagicMock,
    mock_fetch: MagicMock,
    mock_confirm: MagicMock,
    mock_system: MagicMock,
    mock_run: MagicMock,
    mock_python_info: MagicMock,
    mock_find: MagicMock,
    mock_download: MagicMock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    mock_confirm.return_value.ask.return_value = True
    mock_find.return_value = None

    assert check_and_install_pyicu() is False

    assert "No matching wheel file found" in capsys.readouterr().out
    mock_find.assert_called_once_with(WHEELS, "cp311", "win_amd64")
    mock_download.assert_not_called()
    mock_run.assert_not_called()


@patch(f"{MODULE}.os.remove")
@patch(f"{MODULE}.download_wheel_file", return_value="pyicu.whl")
@patch(f"{MODULE}.find_matching_wheel", return_value="https://example.com/first.whl")
@patch(
    f"{MODULE}.get_python_version_and_architecture", return_value=("cp311", "win_amd64")
)
@patch(f"{MODULE}.subprocess.run")
@patch(f"{MODULE}.platform.system", return_value="Windows")
@patch(f"{MODULE}.questionary.confirm")
@patch(f"{MODULE}.fetch_wheel_releases", return_value=(WHEELS, 1.5))
@patch(
    f"{MODULE}.importlib.metadata.version",
    side_effect=importlib.metadata.PackageNotFoundError,
)
def test_check_and_install_pyicu_installs_wheel_and_removes_it_on_windows(
    mock_metadata_version: MagicMock,
    mock_fetch: MagicMock,
    mock_confirm: MagicMock,
    mock_system: MagicMock,
    mock_run: MagicMock,
    mock_python_info: MagicMock,
    mock_find: MagicMock,
    mock_download: MagicMock,
    mock_remove: MagicMock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    mock_confirm.return_value.ask.return_value = True

    assert check_and_install_pyicu() is True

    assert "Removed temporary file: pyicu.whl" in capsys.readouterr().out
    mock_download.assert_called_once_with("https://example.com/first.whl", Path.cwd())
    mock_run.assert_called_once_with(
        [sys.executable, "-m", "pip", "install", "pyicu.whl"], check=True
    )
    mock_remove.assert_called_once_with("pyicu.whl")


@patch(f"{MODULE}.os.remove")
@patch(f"{MODULE}.download_wheel_file", return_value="pyicu.whl")
@patch(f"{MODULE}.find_matching_wheel", return_value="https://example.com/first.whl")
@patch(
    f"{MODULE}.get_python_version_and_architecture", return_value=("cp311", "win_amd64")
)
@patch(f"{MODULE}.subprocess.run")
@patch(f"{MODULE}.platform.system", return_value="Windows")
@patch(f"{MODULE}.questionary.confirm")
@patch(f"{MODULE}.fetch_wheel_releases", return_value=(WHEELS, 1.5))
@patch(
    f"{MODULE}.importlib.metadata.version",
    side_effect=importlib.metadata.PackageNotFoundError,
)
def test_check_and_install_pyicu_returns_false_when_wheel_install_fails_on_windows(
    mock_metadata_version: MagicMock,
    mock_fetch: MagicMock,
    mock_confirm: MagicMock,
    mock_system: MagicMock,
    mock_run: MagicMock,
    mock_python_info: MagicMock,
    mock_find: MagicMock,
    mock_download: MagicMock,
    mock_remove: MagicMock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    mock_confirm.return_value.ask.return_value = True
    mock_run.side_effect = subprocess.CalledProcessError(1, "pip")

    assert check_and_install_pyicu() is False

    assert "Error occurred while installing PyICU" in capsys.readouterr().out
    mock_download.assert_called_once()
    mock_run.assert_called_once()
    mock_remove.assert_not_called()
