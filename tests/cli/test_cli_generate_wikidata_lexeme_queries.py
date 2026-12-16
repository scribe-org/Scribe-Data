# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for generating Wikidata lexeme queries from data contracts.
"""

from pathlib import Path

from scribe_data.cli.generate.wikidata_lexeme_queries import (
    generate_wikidata_lexeme_queries,
)


def test_generate_wikidata_lexeme_queries_uses_custom_contracts_dir(
    tmp_path: Path,
) -> None:
    contracts_dir = tmp_path / "contracts"
    contracts_dir.mkdir()
    # The bundled Swedish contract uses nominative plurals, so a genitive plural
    # can only come from this custom contract.
    (contracts_dir / "sv.yaml").write_text(
        "nouns:\n"
        "  numbers:\n"
        "    1:\n"
        "      singular: nominativeIndefiniteSingular\n"
        "      plural: genitiveIndefinitePlural\n",
        encoding="utf-8",
    )
    output_dir = tmp_path / "queries"

    # Directories are passed as strings, as they are from the CLI.
    generate_wikidata_lexeme_queries(
        language="swedish",
        data_type="nouns",
        contracts_dir=str(contracts_dir),
        output_dir=str(output_dir),
    )

    query = (output_dir / "swedish" / "nouns" / "query_nouns.sparql").read_text(
        encoding="utf-8"
    )
    assert "genitiveIndefinitePlural" in query
