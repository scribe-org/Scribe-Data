# SPDX-License-Identifier: GPL-3.0-or-later
"""
Functions for checking data exports against their contracts.
"""

import json
import sys
from pathlib import Path

from scribe_data.cli.contracts.filter import filter_contract_metadata
from scribe_data.utils import (
    DATA_CONTRACTS_DIR,
    DEFAULT_JSON_EXPORT_DIR,
    get_language_from_iso,
)

# MARK: Check Contracts


def check_contracts(
    contracts_dir: str | Path | None = None, output_dir: str | None = None
) -> None:
    """
    Check data contracts in the specified or default output directory to ensure data completeness.

    Parameters
    ----------
    contracts_dir : str or Path, optional, default=DATA_CONTRACTS_DIR
        Directory containing the contracts to check data against.

    output_dir : str, optional
        Directory containing exported contract data.
        If None, uses the default DEFAULT_JSON_EXPORT_DIR.
    """
    export_dir = Path(output_dir or DEFAULT_JSON_EXPORT_DIR)

    if not export_dir.exists():
        print(
            f"Error: Directory {export_dir} does not exist.\nPlease use export JSON first."
        )
        sys.exit(1)

    contracts_path = Path(contracts_dir) if contracts_dir else DATA_CONTRACTS_DIR
    if not contracts_path.is_dir():
        print(
            f"Error: Contracts directory {contracts_path} does not exist or is not a directory."
        )
        sys.exit(1)

    contracts_by_language = _get_contracts_by_language(contracts_dir=contracts_path)
    if not contracts_by_language:
        print(
            f"Error: No usable contracts found in {contracts_path}. "
            "Name contract files by ISO language code, for example en.yaml."
        )
        sys.exit(1)

    missing_forms = check_contract_data_completeness(
        export_dir=export_dir, contracts_by_language=contracts_by_language
    )
    print_missing_forms(missing_forms)
    if missing_forms:
        sys.exit(1)


# MARK: Check Data


def _get_contracts_by_language(contracts_dir: Path) -> dict[str, Path]:
    """
    Index the contract files by their lowercase language names.

    Parameters
    ----------
    contracts_dir : Path
        Directory containing language contracts named by ISO code.

    Returns
    -------
    dict[str, Path]
        Contract paths keyed by lowercase language name.
    """
    contracts_by_language = {}
    for contract_file in contracts_dir.glob("*.yaml"):
        if not contract_file.is_file():
            continue

        try:
            contract_language = get_language_from_iso(contract_file.stem)
        except ValueError:
            print(
                f"Warning: Skipping {contract_file.name}, as '{contract_file.stem}' "
                "is not a supported ISO language code."
            )
            continue

        contracts_by_language[contract_language.lower()] = contract_file

    return contracts_by_language


def check_contract_data_completeness(
    export_dir: Path,
    language: str | None = None,
    contracts_by_language: dict[str, Path] | None = None,
) -> dict[str, dict[str, list[str]]]:
    """
    Validate exported data contracts against their metadata requirements.

    This function checks if the exported data for a given language (or all languages)
    contains all the required forms specified in the data contracts.

    Parameters
    ----------
    export_dir : Path
        Directory containing exported contract data.

    language : str, optional
        Specific language to check. If None, checks all languages in the directory.

    contracts_by_language : dict[str, Path], optional
        Contract paths keyed by lowercase language name. Uses the bundled
        contracts if omitted.

    Returns
    -------
    dict[str, dict[str, list[str]]]
        A nested dictionary containing missing forms by language and data type.

        {
            'Language Name': {
                'nouns': ['missing_noun_form1', 'missing_noun_form2'],
                'verbs': ['missing_verb_form1']
            }
        }

        The above is the expected structure.
    """
    # Determine languages to check.
    if language:
        languages_to_check = [language]

    elif export_dir.exists():
        unique_dirs = {}
        for item in export_dir.iterdir():
            if item.is_dir():
                lower_name = item.name.lower()
                # Prioritize strictly lowercase directory names to avoid checking capitalized duplicates.
                if lower_name not in unique_dirs or item.name == lower_name:
                    unique_dirs[lower_name] = item.name

        languages_to_check = list(unique_dirs.values())

    else:
        return {}

    if contracts_by_language is None:
        contracts_by_language = _get_contracts_by_language(DATA_CONTRACTS_DIR)

    missing_forms = {}
    for lang_dir_name in languages_to_check:
        if (contract_file := contracts_by_language.get(lang_dir_name.lower())) is None:
            continue

        lang = " ".join(word.capitalize() for word in lang_dir_name.split("_"))
        contract_metadata = filter_contract_metadata(contract_file)
        export_lang_dir = export_dir / lang_dir_name

        # Check missing forms for all data types in the contract.
        lang_missing_forms = {}
        for data_type, required_forms in contract_metadata.items():
            exported_data_file = export_lang_dir / f"{data_type}.json"

            if not exported_data_file.exists():
                print(f"Warning: No exported data found for {lang} {data_type}")
                if required_forms:
                    lang_missing_forms[data_type] = required_forms
                continue

            try:
                with open(exported_data_file, "r", encoding="utf-8") as f:
                    exported_data = json.load(f)

            except (json.JSONDecodeError, IOError) as e:
                print(f"Error reading {exported_data_file}: {e}")
                if required_forms:
                    lang_missing_forms[data_type] = required_forms
                continue

            if missing_type_forms := [
                form
                for form in required_forms
                if all(
                    form not in lexeme_data for lexeme_data in exported_data.values()
                )
            ]:
                lang_missing_forms[data_type] = missing_type_forms

        # Add to overall missing forms if any.
        if lang_missing_forms:
            missing_forms[lang] = lang_missing_forms

    return missing_forms


def print_missing_forms(missing_forms: dict[str, dict[str, list[str]]]) -> None:
    """
    Print missing forms from data contracts.

    Parameters
    ----------
    missing_forms : dict[str, dict[str, list[str]]]
        A dictionary of missing forms, structured as returned by
        check_contract_data_completeness().
    """
    if not missing_forms:
        print("All languages have complete data contracts!")
        return

    print("Missing Forms:")
    for lang, data_types in missing_forms.items():
        print(f"\n{lang}:")
        for data_type, forms in data_types.items():
            print(f"  {data_type.capitalize()}:")
            for form in forms:
                print(f"    - {form}")
