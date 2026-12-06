# SPDX-License-Identifier: GPL-3.0-or-later
"""
Tests functionality from wikidata_lexeme_forms.py
"""

import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import MagicMock, patch

import yaml

from scribe_data.cli.audit.wikidata_lexeme_forms import (
    audit_wikidata_lexeme_forms,
    execute_sparql_query,
    generate_fallback_lexeme_query,
)

AUDIT_MODULE = "scribe_data.cli.audit.wikidata_lexeme_forms"


class TestExecuteSparqlQuery(unittest.TestCase):
    def test_execute_sparql_query_returns_bindings(self) -> None:
        """
        Tests that execute_sparql_query runs the given query and returns its result bindings.
        """
        bindings = [
            {
                "formQIDs": {"value": "Q131105 Q146786"},
                "totalForms": {"value": "10"},
            }
        ]

        with (
            patch(f"{AUDIT_MODULE}.sparql.setQuery") as mock_set_query,
            patch(f"{AUDIT_MODULE}.sparql.query") as mock_query,
        ):
            mock_query.return_value = MagicMock(
                convert=lambda: {"results": {"bindings": bindings}}
            )

            results = execute_sparql_query(query="SELECT ?formQIDs")

        mock_set_query.assert_called_once_with("SELECT ?formQIDs")
        self.assertEqual(results, bindings)

    def test_execute_sparql_query_returns_none_after_failures(self) -> None:
        """
        Tests that execute_sparql_query returns None when the query fails on all attempts.
        """
        with (
            patch(f"{AUDIT_MODULE}.sparql.setQuery"),
            patch(f"{AUDIT_MODULE}.sparql.query") as mock_query,
            patch(f"{AUDIT_MODULE}.time.sleep") as mock_sleep,
            patch("sys.stdout", new=StringIO()) as out,
        ):
            mock_query.side_effect = Exception("connection refused")

            results = execute_sparql_query(query="SELECT ?formQIDs")

        self.assertIsNone(results)
        # Delays before and between the retry attempts.
        self.assertEqual(mock_sleep.call_count, 3)
        self.assertIn("SPARQL query failed", out.getvalue())
        self.assertIn("Failed after", out.getvalue())


class TestGenerateFallbackLexemeQuery(unittest.TestCase):
    def test_generate_fallback_lexeme_query(self) -> None:
        """
        Tests that generate_fallback_lexeme_query saves a lexeme listing query for the given language and data type.
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            user_queries_dir = Path(temp_dir) / "user_queries"

            with (
                patch(f"{AUDIT_MODULE}.SCRIBE_DATA_USER_QUERIES_DIR", user_queries_dir),
                patch("sys.stdout", new=StringIO()) as out,
            ):
                generate_fallback_lexeme_query(
                    language="english",
                    data_type="nouns",
                    language_qid="Q1860",
                    data_type_qid="Q1084",
                )

            fallback_query = (
                user_queries_dir / "english" / "nouns" / "query_nouns.sparql"
            )
            self.assertTrue(fallback_query.exists())

            fallback_query_text = fallback_query.read_text(encoding="utf-8")
            self.assertIn("wd:Q1860", fallback_query_text)
            self.assertIn("wd:Q1084", fallback_query_text)
            self.assertIn("?lemma", fallback_query_text)
            self.assertIn("Generated fallback query", out.getvalue())


class TestAuditWikidataLexemeForms(unittest.TestCase):
    def _sparql_response(self, bindings: list) -> MagicMock:
        """
        Create a mocked SPARQL response that converts to the given bindings.
        """
        return MagicMock(convert=lambda: {"results": {"bindings": bindings}})

    def test_audit_wikidata_lexeme_forms_writes_results(self) -> None:
        """
        Tests that audit_wikidata_lexeme_forms writes form combinations to a YAML report ordered by decreasing total forms.
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            audit_results_dir = Path(temp_dir) / "audit_results"
            user_queries_dir = Path(temp_dir) / "user_queries"

            bindings = [
                # Plural and nominative.
                {
                    "formQIDs": {"value": "Q146786 Q131105"},
                    "totalForms": {"value": "40"},
                },
                # Masculine and nominative.
                {
                    "formQIDs": {"value": "Q499327 Q131105"},
                    "totalForms": {"value": "120"},
                },
            ]

            with (
                patch(f"{AUDIT_MODULE}.DEFAULT_AUDIT_RESULTS_DIR", audit_results_dir),
                patch(f"{AUDIT_MODULE}.SCRIBE_DATA_USER_QUERIES_DIR", user_queries_dir),
                patch(f"{AUDIT_MODULE}.sparql.setQuery") as mock_set_query,
                patch(f"{AUDIT_MODULE}.sparql.query") as mock_query,
                patch("sys.stdout", new=StringIO()) as out,
            ):
                mock_query.return_value = self._sparql_response(bindings)

                audit_wikidata_lexeme_forms(language="english", data_type="nouns")

            # Check that the query is based on the template with substituted values.
            sent_query = mock_set_query.call_args[0][0]
            self.assertIn("wd:Q1860", sent_query)
            self.assertIn("wd:Q1084", sent_query)
            self.assertIn(">= 50", sent_query)  # default noun minimum frequency
            self.assertIn("LIMIT\n      1000", sent_query)  # default maximum results

            # Check the audit YAML report.
            audit_file = audit_results_dir / "english" / "nouns_lexeme_forms_audit.yaml"
            self.assertTrue(audit_file.exists())

            audit_results = yaml.safe_load(audit_file.read_text(encoding="utf-8"))
            self.assertEqual(
                list(audit_results), ["NominativeMasculine", "NominativePlural"]
            )
            self.assertEqual(
                audit_results["NominativePlural"],
                {"qids": ["Q146786", "Q131105"], "total_forms": 40},
            )
            self.assertEqual(audit_results["NominativeMasculine"]["total_forms"], 120)
            self.assertIn("saved to", out.getvalue())

    def test_audit_wikidata_lexeme_forms_min_frequency_defaults(self) -> None:
        """
        Tests that audit_wikidata_lexeme_forms applies the default minimum frequencies for complex, moderate and simple data types, and that an explicit minimum frequency is used as is.
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            audit_results_dir = Path(temp_dir) / "audit_results"

            with (
                patch(f"{AUDIT_MODULE}.DEFAULT_AUDIT_RESULTS_DIR", audit_results_dir),
                patch(f"{AUDIT_MODULE}.SCRIBE_DATA_USER_QUERIES_DIR", Path(temp_dir)),
                patch(f"{AUDIT_MODULE}.sparql.setQuery") as mock_set_query,
                patch(f"{AUDIT_MODULE}.sparql.query") as mock_query,
            ):
                mock_query.return_value = self._sparql_response(
                    [
                        {
                            "formQIDs": {"value": "Q131105 Q146786"},
                            "totalForms": {"value": "40"},
                        }
                    ]
                )

                audit_wikidata_lexeme_forms(language="english", data_type="nouns")
                self.assertIn(">= 50", mock_set_query.call_args[0][0])

                audit_wikidata_lexeme_forms(language="english", data_type="adjectives")
                self.assertIn(">= 15", mock_set_query.call_args[0][0])

                audit_wikidata_lexeme_forms(language="english", data_type="pronouns")
                self.assertIn(">= 5", mock_set_query.call_args[0][0])

                audit_wikidata_lexeme_forms(
                    language="english", data_type="nouns", min_frequency=3
                )
                self.assertIn(">= 3", mock_set_query.call_args[0][0])

    def test_audit_wikidata_lexeme_forms_generates_fallback_when_query_fails(
        self,
    ) -> None:
        """
        Tests that audit_wikidata_lexeme_forms generates a fallback query and no audit report when the SPARQL query fails.
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            audit_results_dir = Path(temp_dir) / "audit_results"
            user_queries_dir = Path(temp_dir) / "user_queries"

            with (
                patch(f"{AUDIT_MODULE}.DEFAULT_AUDIT_RESULTS_DIR", audit_results_dir),
                patch(f"{AUDIT_MODULE}.SCRIBE_DATA_USER_QUERIES_DIR", user_queries_dir),
                patch(f"{AUDIT_MODULE}.sparql.setQuery"),
                patch(f"{AUDIT_MODULE}.sparql.query") as mock_query,
                patch(f"{AUDIT_MODULE}.time.sleep"),
                patch("sys.stdout", new=StringIO()) as out,
            ):
                mock_query.side_effect = Exception("service unavailable")

                audit_wikidata_lexeme_forms(language="english", data_type="nouns")

            self.assertTrue(
                (user_queries_dir / "english" / "nouns" / "query_nouns.sparql").exists()
            )
            self.assertFalse(
                (
                    audit_results_dir / "english" / "nouns_lexeme_forms_audit.yaml"
                ).exists()
            )
            self.assertIn("Feature combination query failed", out.getvalue())
            self.assertIn("Generating fallback", out.getvalue())

    def test_audit_wikidata_lexeme_forms_generates_fallback_when_no_results(
        self,
    ) -> None:
        """
        Tests that audit_wikidata_lexeme_forms generates a fallback query and no audit report when the query returns no matches.
        """
        with tempfile.TemporaryDirectory() as temp_dir:
            audit_results_dir = Path(temp_dir) / "audit_results"
            user_queries_dir = Path(temp_dir) / "user_queries"

            with (
                patch(f"{AUDIT_MODULE}.DEFAULT_AUDIT_RESULTS_DIR", audit_results_dir),
                patch(f"{AUDIT_MODULE}.SCRIBE_DATA_USER_QUERIES_DIR", user_queries_dir),
                patch(f"{AUDIT_MODULE}.sparql.setQuery"),
                patch(f"{AUDIT_MODULE}.sparql.query") as mock_query,
                patch("sys.stdout", new=StringIO()) as out,
            ):
                mock_query.return_value = self._sparql_response([])

                audit_wikidata_lexeme_forms(language="english", data_type="nouns")

            self.assertTrue(
                (user_queries_dir / "english" / "nouns" / "query_nouns.sparql").exists()
            )
            self.assertFalse(
                (
                    audit_results_dir / "english" / "nouns_lexeme_forms_audit.yaml"
                ).exists()
            )
            self.assertIn("No combinations meet threshold", out.getvalue())
            self.assertIn("Generating fallback", out.getvalue())


if __name__ == "__main__":
    unittest.main()
