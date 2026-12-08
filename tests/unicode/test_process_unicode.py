# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for generating the emoji lexicon from Unicode CLDR data.
"""

from collections.abc import Iterator
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from scribe_data.unicode.process_unicode import gen_emoji_lexicon

MODULE = "scribe_data.unicode.process_unicode"


def cldr_data(
    annotations: dict[str, list[str]], derived: dict[str, list[str]] | None = None
) -> list[dict]:
    """
    Build fake contents for the two CLDR files, in the order they are loaded.
    """
    first = {emoji: {"default": words} for emoji, words in annotations.items()}
    second = {emoji: {"default": words} for emoji, words in (derived or {}).items()}
    return [
        {"annotations": {"annotations": first}},
        {"annotationsDerived": {"annotations": second}},
    ]


def write_nouns_file(export_dir: Path, language: str) -> None:
    """
    Create the nouns file so it is detected. Its contents come from json.load.
    """
    language_dir = export_dir / language
    language_dir.mkdir()
    (language_dir / "nouns.json").write_text("{}", encoding="utf-8")


def emojis_for(result: dict[str, list], keyword: str) -> list[str]:
    """
    Return only the emoji characters suggested for a keyword.
    """
    return [suggestion["emoji"] for suggestion in result[keyword]]


@pytest.fixture
def fake_pyicu(tmp_path: Path) -> Iterator[MagicMock]:
    """
    Fake PyICU and keep the nouns lookup inside a temporary directory.
    """
    with (
        patch(f"{MODULE}.icu_installed", True),
        patch(f"{MODULE}.Char", create=True) as char,
        patch(f"{MODULE}.UProperty", create=True),
        patch(f"{MODULE}.DEFAULT_JSON_EXPORT_DIR", tmp_path),
    ):
        char.hasBinaryProperty.return_value = False
        yield char


# MARK: PyICU Missing


@patch(f"{MODULE}.icu_installed", False)
def test_gen_emoji_lexicon_raises_when_pyicu_missing() -> None:
    with pytest.raises(ImportError, match="PyICU"):
        gen_emoji_lexicon("english", 3)


# MARK: Keywords


@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_collects_single_word_keywords(
    mock_json: MagicMock, fake_pyicu: MagicMock
) -> None:
    mock_json.load.side_effect = cldr_data({"🐈": ["Cat", "pet"]})

    result = gen_emoji_lexicon("english", 3)

    assert result == {
        "cat": [{"emoji": "🐈", "is_base": False, "rank": 285}],
        "pet": [{"emoji": "🐈", "is_base": False, "rank": 285}],
    }


@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_skips_multi_word_keywords(
    mock_json: MagicMock, fake_pyicu: MagicMock
) -> None:
    mock_json.load.side_effect = cldr_data({"🐈": ["cat", "house cat"]})

    result = gen_emoji_lexicon("english", 3)

    assert list(result) == ["cat"]


@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_adds_keywords_from_derived_file(
    mock_json: MagicMock, fake_pyicu: MagicMock
) -> None:
    mock_json.load.side_effect = cldr_data({"🐈": ["cat"]}, derived={"🐱": ["cat"]})

    result = gen_emoji_lexicon("english", 3)

    assert emojis_for(result, "cat") == ["🐱", "🐈"]


# MARK: Emoji Filters


@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_skips_emoji_that_are_not_fully_qualified(
    mock_json: MagicMock, fake_pyicu: MagicMock
) -> None:
    # "☺" has no variation selector, and "a" is not an emoji at all.
    mock_json.load.side_effect = cldr_data(
        {"☺": ["smile"], "a": ["letter"], "🐈": ["cat"]}
    )

    result = gen_emoji_lexicon("english", 3)

    assert list(result) == ["cat"]


@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_skips_modifier_variants(
    mock_json: MagicMock, fake_pyicu: MagicMock
) -> None:
    fake_pyicu.hasBinaryProperty.return_value = True
    mock_json.load.side_effect = cldr_data({"👍🏽": ["thumb"], "🐈": ["cat"]})

    result = gen_emoji_lexicon("english", 3)

    # A single character is kept even when it is a modifier base.
    assert list(result) == ["cat"]
    assert result["cat"][0]["is_base"] is True


@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_skips_ignored_emoji(
    mock_json: MagicMock, fake_pyicu: MagicMock
) -> None:
    mock_json.load.side_effect = cldr_data({"🤰": ["pregnant"], "🐈": ["cat"]})

    result = gen_emoji_lexicon("english", 3)

    assert list(result) == ["cat"]


# MARK: Sorting and Limit


@patch(f"{MODULE}.csv")
@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_sorts_by_rank_with_unranked_last(
    mock_json: MagicMock, mock_csv: MagicMock, fake_pyicu: MagicMock
) -> None:
    # "🫠" is left out of the ranking so it has no rank.
    mock_csv.DictReader.return_value = [
        {"Emoji": "🐱", "Rank": "1"},
        {"Emoji": "😂", "Rank": "2"},
    ]
    mock_json.load.side_effect = cldr_data(
        {"🫠": ["face"], "😂": ["face"], "🐱": ["face"]}
    )

    result = gen_emoji_lexicon("english", 3)

    assert emojis_for(result, "face") == ["🐱", "😂", "🫠"]


@pytest.mark.parametrize(
    "limit, expected",
    [(2, ["😂", "🐱"]), (0, ["😂", "🐱", "🐈"])],
)
@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_limits_emojis_per_keyword(
    mock_json: MagicMock, fake_pyicu: MagicMock, limit: int, expected: list[str]
) -> None:
    mock_json.load.side_effect = cldr_data(
        {"🐈": ["face"], "🐱": ["face"], "😂": ["face"]}
    )

    result = gen_emoji_lexicon("english", limit)

    assert emojis_for(result, "face") == expected


# MARK: Plurals


@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_prints_note_when_nouns_file_missing(
    mock_json: MagicMock,
    fake_pyicu: MagicMock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    mock_json.load.side_effect = cldr_data({"🐈": ["cat"]})

    gen_emoji_lexicon("english", 3)

    assert "Getting a language's nouns" in capsys.readouterr().out
    assert mock_json.load.call_count == 2


@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_links_plurals_to_singular_emojis(
    mock_json: MagicMock,
    fake_pyicu: MagicMock,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    write_nouns_file(tmp_path, "english")
    nouns = {"cat": {"singular": "cat", "plural": "Cats"}}
    mock_json.load.side_effect = cldr_data({"🐈": ["cat"]}) + [nouns]

    result = gen_emoji_lexicon("english", 3)

    assert result["cats"] == result["cat"]
    assert "Nouns file detected" in capsys.readouterr().out


@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_keeps_existing_plural_keywords(
    mock_json: MagicMock, fake_pyicu: MagicMock, tmp_path: Path
) -> None:
    write_nouns_file(tmp_path, "english")
    nouns = {"cat": {"singular": "cat", "plural": "cats"}}
    mock_json.load.side_effect = cldr_data({"🐈": ["cat"], "🐱": ["cats"]}) + [nouns]

    result = gen_emoji_lexicon("english", 3)

    assert emojis_for(result, "cats") == ["🐱"]


@pytest.mark.parametrize("language", ["german", "russian"])
@patch(f"{MODULE}.json")
def test_gen_emoji_lexicon_uses_nominative_forms(
    mock_json: MagicMock, fake_pyicu: MagicMock, tmp_path: Path, language: str
) -> None:
    write_nouns_file(tmp_path, language)
    nouns = {"Katze": {"nominativeSingular": "Katze", "nominativePlural": "Katzen"}}
    mock_json.load.side_effect = cldr_data({"🐈": ["Katze"]}) + [nouns]

    result = gen_emoji_lexicon(language, 3)

    assert result["katzen"] == result["katze"]
