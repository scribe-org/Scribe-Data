# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for the utility functions used to generate Wikidata lexeme queries.
"""

from pathlib import Path

from scribe_data.cli.generate.generate_utils import (
    extract_data_contract_values,
    get_next_query_filename,
    split_lexeme_forms_by_identifier,
)

# MARK: Contract Values


def test_extract_data_contract_values_only_uses_value_keys() -> None:
    contract_entry = {
        "tenseForms": {
            1: {"label": "infinitiv", "value": "activeInfinitive"},
            2: {"label": "presens", "value": "activePresent"},
        }
    }

    assert extract_data_contract_values(contract_entry) == [
        "activeInfinitive",
        "activePresent",
    ]


def test_extract_data_contract_values_uses_all_end_values_without_value_keys() -> None:
    contract_entry = {
        "genders": {"canonical": [], "feminines": []},
        "numbers": {1: {"singular": "singular", "plural": "plural"}},
    }

    assert extract_data_contract_values(contract_entry) == ["plural", "singular"]


def test_extract_data_contract_values_gets_end_values_of_nested_value() -> None:
    contract_entry = {"forms": [{"value": ["nominativeSingular", "genitiveSingular"]}]}

    assert extract_data_contract_values(contract_entry) == [
        "genitiveSingular",
        "nominativeSingular",
    ]


def test_extract_data_contract_values_removes_ignored_words() -> None:
    contract_entry = {
        "perfect": {"value": "[have] englishPastParticiple"},
        "progressive": {"value": "[am] {auxiliaryVerb} presentParticiple"},
    }

    assert extract_data_contract_values(contract_entry) == [
        "auxiliaryVerb",
        "englishPastParticiple",
        "presentParticiple",
    ]


def test_extract_data_contract_values_removes_duplicates() -> None:
    contract_entry = {
        "firstPerson": {"value": "[am] presentParticiple"},
        "thirdPerson": {"value": "[is] presentParticiple"},
    }

    assert extract_data_contract_values(contract_entry) == ["presentParticiple"]


# MARK: Query Filename


def test_get_next_query_filename_when_dir_does_not_exist(tmp_path: Path) -> None:
    base_path = str(tmp_path / "missing" / "query_verbs.sparql")

    assert get_next_query_filename(base_path) == base_path


def test_get_next_query_filename_when_dir_is_empty(tmp_path: Path) -> None:
    base_path = str(tmp_path / "query_verbs.sparql")

    assert get_next_query_filename(base_path) == base_path


def test_get_next_query_filename_ignores_other_query_files(tmp_path: Path) -> None:
    (tmp_path / "query_nouns_3.sparql").touch()
    (tmp_path / "query_verbs_5.txt").touch()
    base_path = str(tmp_path / "query_verbs.sparql")

    assert get_next_query_filename(base_path) == base_path


def test_get_next_query_filename_renames_existing_base_file(tmp_path: Path) -> None:
    (tmp_path / "query_verbs.sparql").write_text("base query", encoding="utf-8")

    next_filename = get_next_query_filename(str(tmp_path / "query_verbs.sparql"))

    assert next_filename == str(tmp_path / "query_verbs_2.sparql")
    assert not (tmp_path / "query_verbs.sparql").exists()
    assert (tmp_path / "query_verbs_1.sparql").read_text(encoding="utf-8") == (
        "base query"
    )


def test_get_next_query_filename_uses_highest_number(tmp_path: Path) -> None:
    (tmp_path / "query_verbs_1.sparql").touch()
    (tmp_path / "query_verbs_3.sparql").touch()

    next_filename = get_next_query_filename(str(tmp_path / "query_verbs.sparql"))

    assert next_filename == str(tmp_path / "query_verbs_4.sparql")


# MARK: Split Forms


def split_forms(forms: list[str]) -> list[list[str]]:
    """
    Split the forms of one data type, as query generation does.
    """
    return split_lexeme_forms_by_identifier({"Q188": {"Q24905": forms}})


def test_split_lexeme_forms_keeps_small_group_together() -> None:
    forms = ["femininePlural", "feminineSingular"]

    assert split_forms(forms) == [forms]


def test_split_lexeme_forms_keeps_group_of_max_size_together() -> None:
    forms = [
        "indicativePresentFirstPersonPlural",
        "indicativePresentFirstPersonSingular",
        "indicativePresentSecondPersonPlural",
        "indicativePresentSecondPersonSingular",
        "indicativePresentThirdPersonPlural",
        "indicativePresentThirdPersonSingular",
    ]

    assert split_forms(forms) == [forms]


def test_split_lexeme_forms_combines_small_groups() -> None:
    forms = [
        "femininePlural",
        "feminineSingular",
        "masculinePlural",
        "masculineSingular",
    ]

    groups = split_forms(forms)

    # Small groups are combined smallest first, so only the forms are compared and not their order.
    assert len(groups) == 1
    assert sorted(groups[0]) == forms


def test_split_lexeme_forms_splits_large_group_into_max_size_chunks() -> None:
    present_forms = [
        f"indicativePresent{person}"
        for person in [
            "FirstPersonPlural",
            "FirstPersonSingular",
            "SecondPersonPlural",
            "SecondPersonSingular",
            "ThirdPersonPlural",
            "ThirdPersonSingular",
        ]
    ]
    preterite_forms = [form.replace("Present", "Preterite") for form in present_forms]
    forms = ["auxiliaryVerb", "pastParticiple", *present_forms, *preterite_forms]

    groups = split_forms(forms)

    assert groups == [
        ["auxiliaryVerb", "pastParticiple"],
        present_forms,
        preterite_forms,
    ]


def test_split_lexeme_forms_splits_large_group_by_second_identifier() -> None:
    past_forms = [
        "pastFirstPerson",
        "pastSecondPerson",
        "pastThirdPerson",
        "pastPlural",
    ]
    present_forms = [form.replace("past", "present") for form in past_forms]
    forms = past_forms + present_forms

    groups = split_forms(forms)

    assert groups == [past_forms, present_forms]


def test_split_lexeme_forms_with_no_forms() -> None:
    assert split_forms([]) == []
