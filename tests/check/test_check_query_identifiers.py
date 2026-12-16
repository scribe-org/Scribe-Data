# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for check_query_identifiers.
"""

from pathlib import Path

import pytest

from scribe_data.check import check_query_identifiers as checker


def test_is_valid_language_top_level() -> None:
    query_file = Path("queries/Arabic/nouns/query_nouns.sparql")

    assert checker.is_valid_language(query_file, "Q13955") is True
    assert checker.is_valid_language(query_file, "Q999999") is False


def test_is_valid_language_sub_language_with_and_without_parent_qid(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    hindi_query = Path("queries/Hindi/nouns/query_nouns.sparql")

    assert checker.is_valid_language(hindi_query, "Q1568") is True
    assert checker.is_valid_language(hindi_query, "Q11051") is True
    assert checker.is_valid_language(hindi_query, "Q999999") is False

    monkeypatch.setitem(
        checker.language_metadata,
        "test_parent",
        {"sub_languages": {"sub_no_parent": {"iso": "snp", "qid": "Q424242"}}},
    )
    sub_query = Path("queries/Sub_No_Parent/nouns/query_nouns.sparql")

    assert checker.is_valid_language(sub_query, "Q424242") is True
    assert checker.is_valid_language(sub_query, "Q999999") is False


def test_is_valid_language_unknown() -> None:
    unknown_query = Path("queries/NotALanguage/nouns/query_nouns.sparql")

    assert checker.is_valid_language(unknown_query, "Q13955") is False


def test_is_valid_data_type() -> None:
    nouns_query = Path("queries/Arabic/nouns/query_nouns.sparql")
    unknown_type_query = Path("queries/Arabic/unknown_type/query.sparql")

    assert checker.is_valid_data_type(nouns_query, "Q1084") is True
    assert checker.is_valid_data_type(nouns_query, "Q999999") is False
    assert checker.is_valid_data_type(unknown_type_query, "Q1084") is False


def test_extract_qid_from_sparql(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    query_file = tmp_path / "query_nouns.sparql"
    query_file.write_text(
        "?lexeme dct:language wd:Q13955 ;\n"
        "        wikibase:lexicalCategory\n"
        "        wd:Q1084 .\n",
        encoding="utf-8",
    )

    assert (
        checker.extract_qid_from_sparql(query_file, r"\?lexeme dct:language wd:Q\d+")
        == "Q13955"
    )
    assert (
        checker.extract_qid_from_sparql(
            query_file, r"wikibase:lexicalCategory\s+wd:Q\d+"
        )
        == "Q1084"
    )
    assert checker.extract_qid_from_sparql(query_file, r"dct:missing wd:Q\d+") is None

    missing_file = tmp_path / "missing.sparql"
    assert checker.extract_qid_from_sparql(missing_file, r"wd:Q\d+") is None
    assert f"Error reading {missing_file}:" in capsys.readouterr().out


def test_check_query_identifiers_valid(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    arabic_query = tmp_path / "Arabic" / "nouns" / "query_nouns.sparql"
    hindi_query = tmp_path / "Hindi" / "nouns" / "query_nouns.sparql"
    urdu_query = tmp_path / "Urdu" / "nouns" / "query_nouns.sparql"
    blank_query = tmp_path / "Arabic" / "nouns" / "query_empty.sparql"

    for path in (arabic_query, hindi_query, urdu_query, blank_query):
        path.parent.mkdir(parents=True, exist_ok=True)

    arabic_query.write_text(
        "?lexeme dct:language wd:Q13955 ; wikibase:lexicalCategory wd:Q1084 .",
        encoding="utf-8",
    )
    hindi_query.write_text(
        "?lexeme dct:language wd:Q1568 ; wikibase:lexicalCategory wd:Q1084 .",
        encoding="utf-8",
    )
    urdu_query.write_text(
        "?lexeme dct:language wd:Q11051 ; wikibase:lexicalCategory wd:Q1084 .",
        encoding="utf-8",
    )
    blank_query.write_text("# comment only\n", encoding="utf-8")

    monkeypatch.setattr(checker, "WIKIDATA_QUERIES_DIR", tmp_path)

    checker.check_query_identifiers()

    assert (
        capsys.readouterr().out.strip()
        == "All query language and data type QIDs are correct."
    )


def test_check_query_identifiers_invalid_exits_with_errors(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    bad_lang_query = tmp_path / "Arabic" / "nouns" / "bad_lang.sparql"
    bad_type_query = tmp_path / "Arabic" / "nouns" / "bad_type.sparql"
    bad_lang_query.parent.mkdir(parents=True, exist_ok=True)

    bad_lang_query.write_text(
        "?lexeme dct:language wd:Q999999 ; wikibase:lexicalCategory wd:Q1084 .",
        encoding="utf-8",
    )
    bad_type_query.write_text(
        "?lexeme dct:language wd:Q13955 ; wikibase:lexicalCategory wd:Q999999 .",
        encoding="utf-8",
    )

    monkeypatch.setattr(checker, "WIKIDATA_QUERIES_DIR", tmp_path)

    with pytest.raises(SystemExit) as exc_info:
        checker.check_query_identifiers()

    assert exc_info.value.code == 1
    output = capsys.readouterr().out
    assert "Incorrect Language QIDs found in the following files:" in output
    assert str(bad_lang_query) in output
    assert "Incorrect Data Type QIDs found in the following files:" in output
    assert str(bad_type_query) in output
