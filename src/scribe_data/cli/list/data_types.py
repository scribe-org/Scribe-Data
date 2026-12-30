# SPDX-License-Identifier: GPL-3.0-or-later
"""
Functions for listing data types for the Scribe-Data CLI.
"""

import os
from pathlib import Path

from scribe_data.utils import (
    WIKIDATA_QUERIES_DIR,
    format_sublanguage_name,
    get_language_from_iso,
    language_metadata,
    list_all_languages,
    resolve_lang_iso,
)

# MARK: Data Types


def _resolve_language_name_and_iso(language: str) -> tuple[str, str]:
    """
    Resolve a language or sub-language name or ISO code to its name and ISO code.

    Parameters
    ----------
    language : str
        The language as passed to the CLI (e.g. 'English', 'en' or 'Nynorsk Norwegian').

    Returns
    -------
    tuple[str, str]
        The lowercase name of the language and its ISO code.

    Raises
    ------
    ValueError
        If the language is not recognized.
    """
    iso = resolve_lang_iso(language)
    if iso is None:
        raise ValueError(f"Language '{language.capitalize()}' is not recognized.")

    return get_language_from_iso(iso).lower(), iso


def list_data_types(language: str = "") -> None:
    """
    List all data types or those available for a given language.

    Parameters
    ----------
    language : str
        The language to potentially list data types for.
    """
    languages = list_all_languages(language_metadata)
    if language:
        language, iso = _resolve_language_name_and_iso(language)
        language_dir = WIKIDATA_QUERIES_DIR / language
        data_types = (
            {f.name for f in language_dir.iterdir() if f.is_dir()}
            if language_dir.is_dir()
            else set()
        )

        # Add emoji keywords if available.
        path_to_cldr_annotations = (
            Path(__file__).parent.parent.parent
            / "unicode"
            / "cldr-annotations-full"
            / "annotations"
        )
        if iso in os.listdir(path_to_cldr_annotations):
            data_types.add("emoji-keywords")

        if not data_types:
            raise ValueError(
                f"No data types available for language '{language.capitalize()}'."
            )

        table_header = f"Available data types: {language.capitalize()}"

    else:
        data_types = set()
        for lang in languages:
            language_dir = WIKIDATA_QUERIES_DIR / format_sublanguage_name(
                lang, language_metadata
            )
            if language_dir.is_dir():
                data_types.update(f.name for f in language_dir.iterdir() if f.is_dir())

        data_types.add("emoji-keywords")

        table_header = "Available data types: All languages"

    table_line_length = max(len(table_header), max(len(dt) for dt in data_types))

    print()
    print(table_header)
    print("=" * table_line_length)

    data_types = sorted(data_types)
    for dt in data_types:
        print(dt.replace("_", "-"))

    print()
