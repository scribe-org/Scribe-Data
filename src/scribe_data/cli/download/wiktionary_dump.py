# SPDX-License-Identifier: GPL-3.0-or-later
"""
Functions for downloading Wiktionary dumps.
"""

from pathlib import Path

import questionary
import requests
from rich import print as rprint
from tqdm import tqdm

from scribe_data.utils import (
    DEFAULT_WIKTIONARY_DUMP_EXPORT_DIR,
    USER_AGENT_HEADER,
    resolve_lang_iso,
)

# MARK: Download Dump


def _resolve_language_isos(
    language_isos: list[str] | str | None,
) -> list[str] | None:
    """
    Normalize requested language names or ISO codes and validate them.

    Parameters
    ----------
    language_isos : list[str] | str | None
        One or more language names or ISO-2 codes, defaulting to ``['en']``.

    Returns
    -------
    list[str] | None
        List of resolved ISO-2 codes, or ``None`` if any requested language
        is unsupported.
    """
    if language_isos is None:
        raw_languages = ["en"]

    elif isinstance(language_isos, str):
        raw_languages = [language_isos]

    else:
        raw_languages = language_isos

    resolved_isos = []
    not_included_isos = []
    for lang in raw_languages:
        iso = resolve_lang_iso(lang)
        if iso:
            resolved_isos.append(iso)

        else:
            not_included_isos.append(lang)

    if not_included_isos:
        iso_or_isos = "iso" if len(not_included_isos) == 1 else "isos"
        is_or_are = "is" if len(not_included_isos) == 1 else "are"
        rprint(
            f"[bold red]The following {iso_or_isos} {is_or_are} not included: {', '.join(not_included_isos)}[/bold red]"
        )
        return None

    return resolved_isos


def _download_single_wiktionary_dump(
    iso: str,
    wiktionary: str,
    base_url: str,
    output_dir: Path,
    dump_snapshot: str | None,
) -> tuple[Path | None, bool]:
    """
    Validate and download a single Wiktionary dump archive.

    Parameters
    ----------
    iso : str
        Normalized language ISO code.

    wiktionary : str
        Wiktionary project prefix (for example ``'enwiktionary'``).

    base_url : str
        Base URL on dumps.wikimedia.org for the language Wiktionary.

    output_dir : Path
        Directory where the dump archive should be saved.

    dump_snapshot : str | None
        Snapshot identifier (for example ``'latest'`` or ``'20250101'``).

    Returns
    -------
    tuple[Path | None, bool]
        Path to the local dump file (or ``None`` on error/cancel) and whether
        a fresh download occurred (``False`` when skipped).
    """
    # Note: Remove the snapshot from the resulting filename so Scribe-Server always looks for one file.
    filename = f"{wiktionary}-pages-articles.xml.bz2"
    download_filename = f"{wiktionary}-{dump_snapshot}-pages-articles.xml.bz2"
    download_url = f"{base_url}/{dump_snapshot}/{download_filename}"

    rprint(f"[bold blue]Checking dump validity at {download_url}...[/bold blue]")
    try:
        response = requests.head(download_url, headers=USER_AGENT_HEADER, timeout=30)
        response.raise_for_status()

    except requests.exceptions.RequestException as e:
        rprint(f"[bold red]Invalid dump date or dump not found: {e}[/bold red]")
        return None, False

    output_path = output_dir / filename
    if output_path.exists():
        rprint(f"[bold yellow]Dump already exists: {output_path}[/bold yellow]")
        user_input = questionary.select(
            "Do you want to:",
            choices=[
                "Skip download",
                "Download and overwrite",
            ],
        ).ask()
        if user_input == "Skip download":
            rprint("[bold green]Skipping download.[/bold green]")
            return output_path, False
        if user_input is None:
            return None, False

    rprint(f"[bold blue]Downloading to {output_path}...[/bold blue]")
    try:
        response = requests.get(
            download_url, headers=USER_AGENT_HEADER, stream=True, timeout=30
        )
        response.raise_for_status()
        total_size = int(response.headers.get("content-length", 0))

        with open(output_path, "wb") as f:
            with tqdm(
                total=total_size,
                unit="iB",
                unit_scale=True,
                desc=download_filename,
            ) as pbar:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        pbar.update(len(chunk))

        rprint(
            f"[bold green]{iso.upper()}Wiktionary dump download completed successfully![/bold green]"
        )
        return output_path, True

    except requests.exceptions.RequestException as e:
        rprint(f"[bold red]Download failed: {e}[/bold red]")
        return None, False


def download_wiktionary_dumps(
    output_dir: Path = DEFAULT_WIKTIONARY_DUMP_EXPORT_DIR,
    language_isos: list[str] | str | None = None,
    dump_snapshot: str | None = "latest",
) -> Path | None:
    """
    Download the latest Wiktionary pages-articles dump based on passed language isos.

    Parameters
    ----------
    output_dir : Path, optional, default=DEFAULT_WIKTIONARY_DUMP_EXPORT_DIR
        Directory to save the dump. Defaults to DEFAULT_WIKTIONARY_DUMP_EXPORT_DIR.

    language_isos : list[str] | str | None, optional, default=None
        One or more ISO-2 codes (or language names) for desired Wiktionary dumps.
        Defaults to ``['en']`` when ``None``.

    dump_snapshot : str, optional, default='latest'
        The Wiktionary dump snapshot to be downloaded.

    Returns
    -------
    Path
        Path to the last downloaded or skipped dump file, or None if aborted/failed.
    """
    resolved_isos = _resolve_language_isos(language_isos)
    if resolved_isos is None:
        return None

    wiktionaries = [f"{iso}wiktionary" for iso in resolved_isos]
    wiktionary_urls = [f"https://dumps.wikimedia.org/{w}" for w in wiktionaries]

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    available_paths: list[Path] = []
    downloaded_isos: list[str] = []

    for iso, wiktionary, base_url in zip(resolved_isos, wiktionaries, wiktionary_urls):
        dump_path, did_download = _download_single_wiktionary_dump(
            iso=iso,
            wiktionary=wiktionary,
            base_url=base_url,
            output_dir=output_dir,
            dump_snapshot=dump_snapshot,
        )
        if dump_path is not None:
            available_paths.append(dump_path)
            if did_download:
                downloaded_isos.append(iso)

    if downloaded_isos:
        iso_or_isos = "iso" if len(downloaded_isos) == 1 else "isos"
        was_or_were = "was" if len(downloaded_isos) == 1 else "were"
        rprint(
            f"[bold green]The following {iso_or_isos} {was_or_were} successfully downloaded: {', '.join(downloaded_isos)}[/bold green]"
        )

    return available_paths[-1] if available_paths else None
