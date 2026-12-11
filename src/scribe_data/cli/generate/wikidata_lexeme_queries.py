# SPDX-License-Identifier: GPL-3.0-or-later
"""
Functions to generate Wikidata lexeme queries based on Scribe-Data data contracts.
"""

import os
import re
import shutil
from pathlib import Path

import yaml

from scribe_data.cli.generate.generate_utils import (
    extract_data_contract_values,
    get_next_query_filename,
    sort_qids_by_position,
    split_lexeme_forms_by_identifier,
)
from scribe_data.utils import (
    DATA_CONTRACTS_DIR,
    WIKIDATA_QUERIES_DIR,
    data_type_metadata,
    get_language_from_iso,
    get_language_iso,
    language_metadata,
    lexeme_form_metadata,
    sub_languages,
)


def generate_wikidata_lexeme_queries(
    language: str | None = None,
    data_type: str | None = None,
    contracts_dir: str | Path = DATA_CONTRACTS_DIR,
    output_dir: str | Path | None = WIKIDATA_QUERIES_DIR,
    overwrite: bool = False,
) -> str | None:
    """
    Generate Wikidata SPARQL queries to derive data based on Scribe-Data data contract values.

    Parameters
    ----------
    language : str | None, optional
        The language to generate Wikidata queries for.

    data_type : str | None, optional
        The type of data to generate queries for (e.g. 'nouns', 'verbs').

    contracts_dir : str or Path, optional, default=DATA_CONTRACTS_DIR
        Directory containing the contracts to generate queries from.

    output_dir : str or Path, optional, default=WIKIDATA_QUERIES_DIR
        The directory to save the downloaded file.

    overwrite : bool
        Whether to overwrite existing query files.

    Returns
    -------
    str | None
        Path to the generated query file.

    Notes
    -----
    - Generates query files combining all forms for a given language depending on contract values.
    - Query files are named incrementally if duplicates exist.
    - Creates necessary directories if they don't exist.
    """
    # MARK: Resolve Arguments

    contracts_dir = Path(contracts_dir)

    if language:
        language_isos = [get_language_iso(language=language)]

    else:
        language_isos = sorted(
            [
                f.stem
                for f in contracts_dir.iterdir()
                if f.is_file() and str(f).endswith(".yaml")
            ]
        )

    sub_language_isos = []
    for v in sub_languages.values():
        sub_language_isos.extend(iter(v.keys()))

    # Filter for those data types that we get from Wikidata and thus have a QID.
    all_data_types = [dt for dt in data_type_metadata.keys() if data_type_metadata[dt]]

    output_dir = Path(output_dir or WIKIDATA_QUERIES_DIR)

    if os.path.isdir(output_dir):
        if overwrite:
            print(f"{output_dir} queries directory removed for overwrite.")
            shutil.rmtree(output_dir)

        else:
            response = (
                input(
                    f"Note that the {output_dir} queries directory already exists, so generated queries may be repeated. "
                    "Do you want to overwrite it? (y/[n]): "
                )
                .strip()
                .lower()
            )

            if response == "y":
                print(f"{output_dir} queries directory removed for overwrite.")
                shutil.rmtree(output_dir)

            else:
                print(
                    f"{output_dir} queries directory retained. Queries may be repeated."
                )

    # MARK: Load Contracts

    for lang_iso in language_isos:
        contract_values_dict = {}

        with open(contracts_dir / f"{lang_iso}.yaml", "r") as file:
            contract_text = yaml.safe_load(file)

        if data_type:
            all_data_types = [data_type]
            assert data_type in all_data_types, (
                f"{data_type} is not a valid Scribe-Data data type."
            )
            contract_values_dict[data_type] = extract_data_contract_values(
                contract_entry=contract_text[data_type]
            )

        else:
            for d in all_data_types:
                if d in contract_text:
                    contract_values_dict[d] = extract_data_contract_values(
                        contract_entry=contract_text[d]
                    )

        # MARK: Language Fields

        lang_name = get_language_from_iso(iso=lang_iso).lower()
        sub_lang_name = ""
        sub_lang_qid = ""
        if lang_name in language_metadata:
            lang_qid = language_metadata[lang_name]["qid"]

        elif lang_iso in sub_language_isos:
            for parent_language in sub_languages.keys():
                if lang_iso in sub_languages[parent_language].keys():
                    lang_name = parent_language
                    lang_qid = language_metadata[parent_language]["qid"]
                    sub_lang_name = sub_languages[parent_language][lang_iso]["name"]
                    sub_lang_qid = sub_languages[parent_language][lang_iso]["qid"]

        else:
            raise ValueError(f"{language} is not a valid Scribe-Data language.")

        # Determine which language name and QID to use in comments.
        if sub_lang_name:
            comment_language_name = sub_lang_name.capitalize() if sub_lang_name else ""
            comment_language_qid = sub_lang_qid

        else:
            comment_language_name = lang_name.capitalize() if lang_name else ""
            comment_language_qid = lang_qid

        for dt, contract_values in contract_values_dict.items():
            dt_qid = data_type_metadata[dt]
            query_dt_label = dt.replace("_", "")[:-1]

            # MARK: Get QIDs

            # Create a label to QID mappings from the metadata.
            label_to_qid = {}
            for category in lexeme_form_metadata.values():
                for element in category.values():
                    label_to_qid[element["label"]] = element["qid"]

            grouped_form_labels = split_lexeme_forms_by_identifier(
                language_entry={lang_qid: {dt_qid: contract_values}}
            )

            # Convert contracts to their Wikidata QIDs.
            contract_values_to_qids = []
            grouped_and_ordered_form_labels = []
            for lbls in grouped_form_labels:
                sub_list = []
                for cv in lbls:
                    cv = cv[0].upper() + cv[1:]
                    for lbl, qid in label_to_qid.items():
                        cv = cv.replace(lbl, qid)

                    sub_list.append(re.findall(r"Q\d+", cv))

                sorted_qids = sort_qids_by_position(nested_qids=sub_list)
                contract_values_to_qids.append(sorted_qids)

                sorted_indices = []
                for q in sorted_qids:
                    for i, orig_q in enumerate(sub_list):
                        if set(orig_q) == set(q) and i not in sorted_indices:
                            sorted_indices.append(i)
                            break

                grouped_and_ordered_form_labels.append(
                    [lbls[i] for i in sorted_indices]
                )

            for j in range(len(grouped_and_ordered_form_labels)):
                forms_for_query = [
                    {
                        "label": grouped_and_ordered_form_labels[j][k],
                        "qids": contract_values_to_qids[j][k],
                    }
                    for k in range(len(grouped_and_ordered_form_labels[j]))
                ]

                # MARK: Generate Query

                select_statement = f"""
SELECT
  (replace(str(?lexeme), "http://www.wikidata.org/entity/", "") AS ?lexemeID)
  ?lastModified
  ?{query_dt_label}
  """ + "\n  ".join(f"?{form}" for form in grouped_and_ordered_form_labels[j])

                where_clause = f"""\n
WHERE {{
  ?lexeme dct:language wd:{lang_qid};
    wikibase:lexicalCategory wd:{dt_qid};
    wikibase:lemma ?{query_dt_label};
    schema:dateModified ?lastModified.
"""

                if sub_lang_name:
                    where_clause += f"""
# Note: We need to filter for {lang_iso} to remove {sub_lang_name} ({lang_iso}) words.
FILTER(lang(?{query_dt_label}) = "{lang_iso}")
"""

                # Generate OPTIONAL clauses for all forms in one query.
                optional_clauses = ""

                # Note: We add gender explicitly for nouns as it's a property (PID).
                if "gender" in grouped_and_ordered_form_labels[j]:
                    forms_for_query = [
                        f for f in forms_for_query if "gender" not in f.values()
                    ]
                    optional_clauses += """
  OPTIONAL {
    ?lexeme wdt:P5185 ?nounGender.
  }
"""
                    # optional_clauses += """
                    #   OPTIONAL {
                    #     ?lexeme wdt:P5185 ?nounGender.
                    #     OPTIONAL {
                    #       ?nounGender rdfs:label ?gender.
                    #       filter(lang(?gender) = "en")
                    #     }
                    #   }
                    # """

                if "auxiliaryVerb" in grouped_and_ordered_form_labels[j]:
                    forms_for_query = [
                        f for f in forms_for_query if "auxiliaryVerb" not in f.values()
                    ]
                    optional_clauses += """
  OPTIONAL {
    ?lexeme wdt:P5401 ?auxiliaryVerbFrom .
  }
"""
                    # optional_clauses += """
                    #   OPTIONAL {
                    #     ?lexeme wdt:P5401 ?auxiliaryVerbFrom.
                    #     OPTIONAL {
                    #       ?auxiliaryVerbFrom rdfs:label ?auxiliaryVerb .
                    #       filter(lang(?auxiliaryVerb) = "en")
                    #     }
                    #   }
                    # """

                if "grammaticalCase" in grouped_and_ordered_form_labels[j]:
                    forms_for_query = [
                        f
                        for f in forms_for_query
                        if "grammaticalCase" not in f.values()
                    ]
                    optional_clauses += """
  OPTIONAL {
    ?lexeme wdt:P5713 ?caseForm.
  }
"""
                    # optional_clauses += """
                    #   OPTIONAL {
                    #     ?lexeme wdt:P5713 ?caseForm.
                    #     OPTIONAL {
                    #         ?caseForm rdfs:label ?grammaticalCase.
                    #         filter(lang(?grammaticalCase) = "en")
                    #     }
                    #   }
                    # """

                for form in forms_for_query:
                    qids = ", ".join(f"wd:{qid}" for qid in form["qids"])
                    form_abbreviation = str(form["label"][:3]) + "".join(
                        c + str(form["label"][3:][i + 1 : i + 3])
                        for i, c in enumerate(form["label"][3:])
                        if c.isupper()
                    )
                    optional_clauses += f"""
  OPTIONAL {{
    ?lexeme ontolex:lexicalForm ?{form_abbreviation}Form.
    ?{form_abbreviation}Form ontolex:representation ?{form["label"]};
    wikibase:grammaticalFeature {qids}.
  }}
"""

                if "gender" in grouped_and_ordered_form_labels[j]:
                    optional_clauses += """
  SERVICE wikibase:label {
    bd:serviceParam wikibase:language "en".
    ?nounGender rdfs:label ?gender.
  }
"""

                if "auxiliaryVerb" in grouped_and_ordered_form_labels[j]:
                    optional_clauses += """
  SERVICE wikibase:label {
    bd:serviceParam wikibase:language "en" .
    ?auxiliaryVerbFrom rdfs:label ?auxiliaryVerb .
  }
"""

                if "grammaticalCase" in grouped_and_ordered_form_labels[j]:
                    optional_clauses += """
  SERVICE wikibase:label {
    bd:serviceParam wikibase:language "en".
    ?lemma rdfs:label ?preposition.
    ?caseForm rdfs:label ?grammaticalCase.
  }
"""
                query_text = select_statement + where_clause + optional_clauses + "}\n"

                query_header = f"""# tool: scribe-data
# All {comment_language_name} ({comment_language_qid}) {dt} ({dt_qid}) and the given forms.
# Enter this query at https://query.wikidata.org/.
"""

                if "dct:" in query_text:
                    query_header += "\nPREFIX dct: <http://purl.org/dc/terms/>"
                if "ontolex:" in query_text:
                    query_header += (
                        "\nPREFIX ontolex: <http://www.w3.org/ns/lemon/ontolex#>"
                    )
                if "rdfs:" in query_text:
                    query_header += (
                        "\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>"
                    )
                if "schema:" in query_text:
                    query_header += "\nPREFIX schema: <http://schema.org/>"
                if "wd:" in query_text:
                    query_header += "\nPREFIX wd: <http://www.wikidata.org/entity/>"
                if "wdt:" in query_text:
                    query_header += (
                        "\nPREFIX wdt: <http://www.wikidata.org/prop/direct/>"
                    )
                if "wikibase:" in query_text:
                    query_header += "\nPREFIX wikibase: <http://wikiba.se/ontology#>"

                # Concatenate the complete query.
                final_query = query_header + "\n" + query_text

                # MARK: Save Query

                # Create base filename.
                # If this is a sub-language, place it under parent_language/sub_language/data_type/.
                # Otherwise, place it directly under language/data_type/.
                if sub_lang_name:
                    base_file_name = (
                        output_dir
                        / parent_language.lower()
                        / sub_lang_name.lower()
                        / dt
                        / f"query_{dt}.sparql"
                    )

                else:
                    base_file_name = output_dir / lang_name / dt / f"query_{dt}.sparql"

                # Get the next available filename.
                file_to_save_name = get_next_query_filename(str(base_file_name))

                # Create directory if it doesn't exist.
                os.makedirs(os.path.dirname(file_to_save_name), exist_ok=True)

                # Write query to file.
                with open(file_to_save_name, "w") as file:
                    file.write(final_query)

                print(f"Query file created: {file_to_save_name}")
