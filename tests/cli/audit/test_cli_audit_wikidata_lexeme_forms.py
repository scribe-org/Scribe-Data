# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests for the Wikidata lexeme forms audit.
"""

from pathlib import Path
from unittest.mock import Mock

import pytest
import yaml

from scribe_data.cli.audit import wikidata_lexeme_forms as audit


@pytest.fixture
def sparql_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Mock:
    """
    Replace the Wikidata client and isolate the audit output.

    Parameters
    ----------
    tmp_path : Path
        Temporary directory for the report and fallback query.
    monkeypatch : pytest.MonkeyPatch
        Fixture that restores the client and output directories after the test.

    Returns
    -------
    Mock
        SPARQL client whose converted results each test can configure.
    """
    monkeypatch.setattr(audit, "DEFAULT_AUDIT_RESULTS_DIR", tmp_path / "audit")
    monkeypatch.setattr(audit, "SCRIBE_DATA_USER_QUERIES_DIR", tmp_path / "queries")
    client = Mock(spec=["setQuery", "query"])
    monkeypatch.setattr(audit, "sparql", client)
    return client


def test_audit_writes_yaml_report(tmp_path: Path, sparql_client: Mock) -> None:
    sparql_client.query.return_value.convert.return_value = {
        "results": {
            "bindings": [
                {
                    "formQIDs": {"value": "Q110786 Q131105"},
                    "totalForms": {"value": "70"},
                },
                {
                    "formQIDs": {"value": "Q146786 Q131105"},
                    "totalForms": {"value": "100"},
                },
            ]
        }
    }

    audit.audit_wikidata_lexeme_forms(language="german", data_type="nouns")

    report_path = tmp_path / "audit" / "german" / "nouns_lexeme_forms_audit.yaml"
    report = yaml.safe_load(report_path.read_text(encoding="utf-8"))
    assert list(report.items()) == [
        ("NominativePlural", {"qids": ["Q146786", "Q131105"], "total_forms": 100}),
        ("NominativeSingular", {"qids": ["Q110786", "Q131105"], "total_forms": 70}),
    ]
    assert not (
        tmp_path / "queries" / "german" / "nouns" / "query_nouns.sparql"
    ).exists()


def test_audit_writes_fallback_query_when_no_forms_match(
    tmp_path: Path, sparql_client: Mock, capsys: pytest.CaptureFixture[str]
) -> None:
    sparql_client.query.return_value.convert.return_value = {
        "results": {"bindings": []}
    }

    audit.audit_wikidata_lexeme_forms(language="german", data_type="nouns")

    fallback_path = tmp_path / "queries" / "german" / "nouns" / "query_nouns.sparql"
    query = fallback_path.read_text(encoding="utf-8")
    assert "dct:language wd:Q188" in query
    assert "wikibase:lexicalCategory wd:Q1084" in query
    assert "?lexemeID" in query
    assert "wikibase:lemma ?lemma" in query
    assert "No combinations meet threshold" in capsys.readouterr().out
    assert not (
        tmp_path / "audit" / "german" / "nouns_lexeme_forms_audit.yaml"
    ).exists()
