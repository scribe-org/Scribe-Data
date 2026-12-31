# Changelog

See the [releases for Scribe-Data](https://github.com/scribe-org/Scribe-Data/releases) for an up to date list of versions and their release dates.

Scribe-Data tries to follow [semantic versioning](https://semver.org/), a MAJOR.MINOR.PATCH version where increments are made of the:

- MAJOR version when we make incompatible API changes
- MINOR version when we add functionality in a backwards compatible manner
- PATCH version when we make backwards compatible bug fixes

Emojis for the following are chosen based on [gitmoji](https://gitmoji.dev/).

## [Upcoming] Scribe-Data v6.X.Y

### 🐞 Bug Fixes

- The Russian data contract now uses the grammatical terms for article and conjunction ([#784](https://github.com/scribe-org/Scribe-Data/issues/784)).
- `total` now counts only the given language when it is a sub-language with its main language (e.g. `"Hindi Hindustani"`) or an ISO code, instead of counting every language on Wikidata ([#788](https://github.com/scribe-org/Scribe-Data/issues/788)).

## Scribe-Data v6.3.0

### 🐞 Bug Fixes

- Scribe-Data data contracts and the `lexeme_form_metadata.yaml` file were updated to fix issues with data being parsed appropriately given conflicting names of forms.
- All Scribe-Data SPARQL queries were updated given the changes to the contracts and lexeme metadata file.
- Auxiliary verbs are now derived for German verbs during Wikidata lexeme dump parsing.

### ⬆️ Dependencies

- All production dependencies were updated.

## Scribe-Data v6.2.0

### 🐞 Bug Fixes

- CSV and TSV conversion preserves values in lists of records when `--identifier-case snake` is used.
- CSV and TSV conversion now finds JSON files in the default export directory when `--input-file` is omitted ([#741](https://github.com/scribe-org/Scribe-Data/issues/741)).
- All data contracts were updated to the latest available data forms for Wikidata lexemes ([#732](https://github.com/scribe-org/Scribe-Data/issues/732)).
- Wikidata lexeme queries were updated given the updates to the data contracts ([#732](https://github.com/scribe-org/Scribe-Data/issues/732)).
- `check_contracts` now validates exports against the directory supplied with `--contracts-dir` ([#737](https://github.com/scribe-org/Scribe-Data/issues/737)).
- `generate_wd_lexeme_queries` now reads contracts from the directory supplied with `--contracts-dir` and accepts a custom `--output-dir` ([#758](https://github.com/scribe-org/Scribe-Data/issues/758)).
- `generate_log_file` now writes UTC timestamps on systems without a time zone database.
- The `list` and `total` commands now accept a single language or data type instead of checking it one character at a time ([#756](https://github.com/scribe-org/Scribe-Data/issues/756)).
- An alert is shown to the user when there is no query for a language and data type combination.

### ✅ Tests

- Added test coverage for data type and field counts in `generate_log_file` ([#715](https://github.com/scribe-org/Scribe-Data/issues/715)).

### ⬆️ Dependencies

- All development dependencies were updated.

## Scribe-Data v6.1.1

### 🐞 Bug Fixes

- The `check_contracts` functionality of the CLI now exists with `1` in case the check fails.

### ✅ Tests

- Added test coverage for earlier-only fields and `--fail-under` in `compare_log_files` ([#735](https://github.com/scribe-org/Scribe-Data/issues/735)).

### ⬆️ Dependencies

- All development dependencies were updated.

## Scribe-Data v6.1.0

### ✨ Features

- Emoji data was updated with the latest CLDR emoji annotations ([#729](https://github.com/scribe-org/Scribe-Data/pull/729)).
- Plurals of profane words are also returned from Wikidata for use in filtering autosuggestions and autocompletions ([#730](https://github.com/scribe-org/Scribe-Data/pull/730)).
- The Scribe-Data contracts were updated ([#728](https://github.com/scribe-org/Scribe-Data/pull/728)).
- The `generate-log-file` (`glf`) and `compare-log-files` (`clf`) commands were added to check and compare the total data from runs of Scribe-Data ([#728](https://github.com/scribe-org/Scribe-Data/pull/728)).
- `.yaml`, `.sparql` and `cldr-annotations` files were included in the package data to assure that they're accessible when the package is installed rather than cloned.

### ✅ Tests

- Tests have been added to check the project structure.
- Tests were added for Unicode data updates ([#733](https://github.com/scribe-org/Scribe-Data/pull/733)).

### ♻️ Code Refactoring

- The CLI command descriptions were standardized.

### ⬆️ Dependencies

- All development dependencies were updated.

## Scribe-Data 6.0.6

### 🐞 Bug Fixes

- Verb infinitives are now always included in verb outputs of Wikidata dump parses to match the functionality of generated queries ([#725](https://github.com/scribe-org/Scribe-Data/issues/725)).

### ⬆️ Dependencies

- All dependencies for the project were updated.

## Scribe-Data 6.0.5

### 🐞 Bug Fixes

- Form abbreviations in queries are now based on three letter combinations of the lexeme component label instead of one to avoid repeat forms.
- The past participle verb form in English was fixed to be `Q1230649` instead of `Q12717679`, which is used in other languages.

### ♻️ Code Refactoring

- An unneeded check on generated Wikidata lexeme queries was removed from CI.

## Scribe-Data 6.0.4

### ✨ Features

- Work was done to prepare Scribe-Data for the QLever Wikidata Query Service endpoint.
  - Changes needed for the label service are saved and commented out.
- SPARQL prefixes were added to all queries.
- HTTP error codes are shown to the user so reasons for queries not working are more clear.

### 🐞 Bug Fixes

- English and German participles in verb queries were fixed via adjustments to the lexeme form metadata.

### ♻️ Code Refactoring

- Intermediary form labels in queries were switched to abbreviations.
- All queries were regenerated to account for the above changes.

## Scribe-Data 6.0.3

### 🐞 Bug Fixes

- The user agent for the project is now properly set via a hard coded repo URL. A custom user agent is also set in SPARQLWrapper for Wikidata queries.

### ⬆️ Dependencies

- Development dependencies were updated.

## Scribe-Data 6.0.2

### ✨ Features

- An overwrite flag has been added to the `generate_wd_lexeme_queries` CLI argument.
- The Spanish future verb tense was added.

### 🐞 Bug Fixes

- Filtering data by contracts and checking data against contracts now read the nested data type sections of the contracts, as previously all noun and verb data was removed when filtering and all contract checks passed ([#720](https://github.com/scribe-org/Scribe-Data/issues/720)).
- Contract values that include `[word]` values no longer result in an empty field being required by the contract.
- The Spanish contract was updated for the imperfect verb tense and the Italian contract was updated for imperfect and preterite verb tenses.

## Scribe-Data 6.0.1

### ✨ Features

- Unicode CLDR data was updated for the project.

### ⬆️ Dependencies

- Dependencies were updated given vulnerabilities.

## Scribe-Data 6.0.0

### ✨ Features

- The SPARQL queries for the Scribe-Data CLI are generated by a process that reads data contracts and creates queries to fulfill the contracts ([#669](https://github.com/scribe-org/Scribe-Data/issues/669)).
- The available data on Wikidata can also be audited, with simple contracts for the data being generated to then generate queries from ([#617](https://github.com/scribe-org/Scribe-Data/issues/669)).
- Scribe-Data can now be used to generate nine emojis per word instead of just three ([#670](https://github.com/scribe-org/Scribe-Data/issues/670)).
- A profanity table is also generated by the Scribe-Data process to allow for Scribe end applications to filter out these words ([#710](https://github.com/scribe-org/Scribe-Data/issues/710)).

### 🐞 Bug Fixes

- The handling of missing language directories in the SQLite conversion process has been dramatically improved to communicate to the user which languages are missing and also alert them that no SQLite databases will be created if no data is available for any of the desired languages.

### ✅ Tests

- Testing for various parts of the CLI was expanded ([#623](https://github.com/scribe-org/Scribe-Data/issues/623)).
- Local pre-commit hooks are now ran with [prek](https://prek.j178.dev/) instead of `pre-commit`.

### 📝 Documentation

- An [architecture diagram](./ARCHITECTURE.md) was created to detail the various functionalities of the CLI ([#712](https://github.com/scribe-org/Scribe-Data/issues/712)).

### ♻️ Code Refactoring

- Various refactors of the code happened to improve quality in regards to the changes above.

### ⬆️ Dependencies

- Dependencies were updated given dependabot warnings.
- All dependencies for the package were updated to the highest feasible level.
- Dependency management was switched over to using [uv](https://docs.astral.sh/uv/).

## Scribe-Data 5.1.4

### 🐞 Bug Fixes

- Allow the convert parser to accept multiple data types ([#634](https://github.com/scribe-org/Scribe-Data/issues/634)).

## Scribe-Data 5.1.3

### 🐞 Bug Fixes

- Fixed data conversion not handling multiple explicitly passed languages and data types ([#632](https://github.com/scribe-org/Scribe-Data/issues/632)).

## Scribe-Data 5.1.2

### 🐞 Bug Fixes

- Fixed data conversion not handling multiple explicitly passed languages ([#630](https://github.com/scribe-org/Scribe-Data/issues/630)).

## Scribe-Data 5.1.1

### 🐞 Bug Fixes

- The path to the contracts was fixed in data filtration to assure that it's a `pathlib.Path` value ([#627](https://github.com/scribe-org/Scribe-Data/issues/627)).

### ✅ Tests

- The upgrade functionality of the CLI is now comprehensively tested ([#624](https://github.com/scribe-org/Scribe-Data/issues/624)).

### ♻️ Code Refactoring

- The upgrade message instructs the user to use the built in upgrade functionality.

## Scribe-Data 5.1.0

### ✨ Features

- The upgrade command now upgrades the package via pip rather than bringing down GitHub files and installing them directly.

## Scribe-Data 5.0.1

### ♻️ Code Refactoring

- The requirement files have been updated to fix package install errors ([#621](https://github.com/scribe-org/Scribe-Data/issues/621)).

### ⬆️ Dependencies

- Update minimum Python version to 3.11.

## Scribe-Data 5.0.0

### ✨ Features

- Scribe-Data now has the ability to download the most recent or a specific Wikidata lexemes dump ([#517](https://github.com/scribe-org/Scribe-Data/issues/517)).
  - The user is prompted to download a dump for calls for all data ([#518](https://github.com/scribe-org/Scribe-Data/issues/518)).
  - Scribe-Data must now use a lexeme dump to download all Wikidata lexeme data ([#519](https://github.com/scribe-org/Scribe-Data/issues/519)).
  - The total command can be ran against a Wikidata lexeme dump ([#520](https://github.com/scribe-org/Scribe-Data/issues/520), [#524](https://github.com/scribe-org/Scribe-Data/issues/524)).
  - Translations can be parsed from Wikidata dumps ([#525](https://github.com/scribe-org/Scribe-Data/issues/525)).
- Wikidata SPARQL queries are now autogenerated and maintained via Wikidata dumps ([#513](https://github.com/scribe-org/Scribe-Data/issues/513)).
  - Forms are separated into files based on their identifiers while ignoring maintainer set queries ([#575](https://github.com/scribe-org/Scribe-Data/issues/575)).
  - Queries have been expanded for all languages and data forms based on the Wikidata dump process.
- The date of last modification for Wikidata lexemes has been added to query and dump parsing outputs ([#562](https://github.com/scribe-org/Scribe-Data/issues/562)).
- Interactive mode now functions throughout the CLI functionality where the user is presented with options for data extraction.
- The is now a top level interactive mode command for accessing all Scribe-Data functionality ([#523](https://github.com/scribe-org/Scribe-Data/issues/523)).
- Repeat forms are combined with vertical bars (`"|"`) as a separator ([#544](https://github.com/scribe-org/Scribe-Data/issues/544), [#573](https://github.com/scribe-org/Scribe-Data/issues/573)).
- A workflow has been created to update the emoji data on a regular basis ([#542](https://github.com/scribe-org/Scribe-Data/issues/542)).
- Resulting data can be filtered based on data contracts ([#581](https://github.com/scribe-org/Scribe-Data/issues/581)).
  - Contracts can be checked against data to assure that they're valid given the data's field names ([#561](https://github.com/scribe-org/Scribe-Data/issues/561)).
- The Wikipedia based autosuggestion functionality is now CLI based instead of using a Jupyter notebook ([#206](https://github.com/scribe-org/Scribe-Data/issues/206)).

### ⚖️ Legal

- SPDX license identifiers have been added for all files ([#553](https://github.com/scribe-org/Scribe-Data/issues/553)).

### 🐞 Bug Fixes

- The version command was fixed to account for cases where the version has a `v` before it ([#534](https://github.com/scribe-org/Scribe-Data/issues/534)).
- The functionality to check for current data and prompt its deletion was centralized and messages to the user were made more clear ([#336](https://github.com/scribe-org/Scribe-Data/issues/336)).
- If Wikidata queries can't be completed, Scribe-Data now includes dramatically better error messages and directs the user to leverage commands that use Wikidata dumps ([#549](https://github.com/scribe-org/Scribe-Data/issues/549)).
- General bug fixes for a more fluid developer experience.

### ✅ Tests

- Tests have been written for all new functionalities ([#570](https://github.com/scribe-org/Scribe-Data/issues/570)).
- CI testing now includes a coverage check that breaks if coverage falls below a given percentage.

### 📝 Documentation

- Documentation has been expanded for all functionalities of the CLI.

### ♻️ Code Refactoring

- All numpydoc docstrings have been fixed and unneeded code has been removed ([#547](https://github.com/scribe-org/Scribe-Data/issues/547)).

## Scribe-Data 4.1.0

### ✨ Features

- Queries for noun genders and other properties that require the Wikidata label service now return their English label rather than auto label that was returning just the Wikidata QID.
- SPARQL queries for English and Portuguese prepositions were added to allow the CLI to query these types of data.
- The convert functionality once again works for lists of languages all data types for them.

### 🐞 Bug Fixes

- SQLite conversion was fixed for all queries ([#527](https://github.com/scribe-org/Scribe-Data/issues/527)).
- The data conversion process outputs were improved including capitalizing language names and repeat notices to the user were removed.
- The CLI's `get` command now returns all data types if none is passed.
- The Portuguese verbs query was fixed as it wasn't formatted correctly.
- The emoji keyword functionality was fixed given the new lexeme ID based form of the data.
  - Arguments were fixed that were breaking the functionality.
  - Languages for the user were capitalized.
- `case` has been renamed `grammaticalCase` in preposition queries to assure that SQLite reserved keywords are not used.

## Scribe-Data 4.0.0

### ✨ Features

- Queries for countless data types for countless languages were expanded and added ❤️
- Scribe-Data is now a fully functional CLI.
  - Querying Wikidata lexicographical data can be done via the `get` command ([#159](https://github.com/scribe-org/Scribe-Data/issues/159)).
  - The output type of queries can be in JSON, CSV, TSV and SQLite, with converting output types also being possible ([#145](https://github.com/scribe-org/Scribe-Data/issues/145), [#146](https://github.com/scribe-org/Scribe-Data/issues/146))
  - Output paths can be set for query results ([#144](https://github.com/scribe-org/Scribe-Data/issues/144)).
  - The version of the CLI can be printed to the command line and the CLI can further be used to upgrade itself ([#186](https://github.com/scribe-org/Scribe-Data/issues/186), [#157 ](https://github.com/scribe-org/Scribe-Data/issues/157)).
  - Total Wikidata lexemes for languages and data types can be derived with the `total` command ([#147](https://github.com/scribe-org/Scribe-Data/issues/147)).
  - Interactive and total commands can be used via an interactive mode with the `--interactive` argument ([#158](https://github.com/scribe-org/Scribe-Data/issues/158), [#203](https://github.com/scribe-org/Scribe-Data/issues/203)).
  - Outputs were standardized to assure that the CLI experience is consistent
- The machine translation process has been removed to make way for the Wiktionary based implementation ([#292](https://github.com/scribe-org/Scribe-Data/issues/292)).
- Package metadata files were standardized for languages, data types and Wikidata lexeme forms.
- CLI commands have an argument check that can suggest correct languages and data types ([#341](https://github.com/scribe-org/Scribe-Data/issues/341)).

### 🐞 Bug Fixes

- Wikidata query process stages no longer trigger the tqdm progress bar when they're unsuccessful ([#155](https://github.com/scribe-org/Scribe-Data/issues/155)).

### ✅ Tests

- Tests have been written for the CLI to assure that it's functionality remains consistent.
- Workflows were created to assure that the Wikidata queries and project structure are consistent to assure package functionality ([#339](https://github.com/scribe-org/Scribe-Data/issues/339), [#357](https://github.com/scribe-org/Scribe-Data/issues/357))
  - Project queries and its structure have been updated to match the rules developed for the checks.

### 📝 Documentation

- The CLI's functionality has been fully documented ([#152](https://github.com/scribe-org/Scribe-Data/issues/152), [#208](https://github.com/scribe-org/Scribe-Data/issues/208)).
- Documentation was created to show how to write Scribe-Data queries ([#395](https://github.com/scribe-org/Scribe-Data/issues/395)).

### ♻️ Code Refactoring

- `word_type` has been switched to `data_type` throughout the codebase ([#160](https://github.com/scribe-org/Scribe-Data/issues/160)).
- Case, gender and annotation utility functions were removed as the formatting process that used them has changed.
- The SPARQLWrapper access method has been extracted to the Wikidata utils and is imported into the files that need it ([#164](https://github.com/scribe-org/Scribe-Data/issues/164)).
- Export data paths have been converted to centrally saved variables to reduce hard coded string repetition.
- Many files were renamed including `update_data.py` being renamed `query_data.py`
- Paths within the package have been updated to work for all operating systems via `pathlib` ([#125](https://github.com/scribe-org/Scribe-Data/issues/125)).
- The language formatting scripts have been dramatically simplified given changes to export paths all being the same.
- The `update_files` directory was removed in preparation of other means of showing data totals.
- The `language_data_extraction` directory was moved under the Wikidata directory as it's only used for those processes now ([#446](https://github.com/scribe-org/Scribe-Data/issues/446)).
- The emoji keyword process was centralized to simplify project maintenance ([#359](https://github.com/scribe-org/Scribe-Data/issues/359)).
- PyICU was removed as a dependency and a process was made to install it and its needed dependencies given the operating system of the user ([#196](https://github.com/scribe-org/Scribe-Data/issues/196)).
- The data formatting step was centralized such that we only have one for all languages ([#142](https://github.com/scribe-org/Scribe-Data/issues/142)).
- Sub-query processes are now no longer hard coded such that we'd need to maintain the total possible sub-queries within the `query_data.py` process.

## Scribe-Data 3.3.0

### ✨ Features

- The translation process has been updated to allow for translations from non-English languages ([#72](https://github.com/scribe-org/Scribe-Data/issues/72), [#73](https://github.com/scribe-org/Scribe-Data/issues/73), [#74](https://github.com/scribe-org/Scribe-Data/issues/74), [#75](https://github.com/scribe-org/Scribe-Data/issues/75), [#75](https://github.com/scribe-org/Scribe-Data/issues/75), [#76](https://github.com/scribe-org/Scribe-Data/issues/76), [#77](https://github.com/scribe-org/Scribe-Data/issues/77), [#78](https://github.com/scribe-org/Scribe-Data/issues/78), [#79](https://github.com/scribe-org/Scribe-Data/issues/79)).

### 🐞 Bug Fixes

- Annotation bugs were removed like repeat or empty values.
- Perfect tenses of Portuguese verbs were fixed via finding the appropriate PID ([#68](https://github.com/scribe-org/Scribe-Data/issues/68)).
  - Note that the most common past perfect property is not the standard one, so this will need to be fixed.

### 📝 Documentation

- The documentation has been given a new layout with the logo in the top left ([#90](https://github.com/scribe-org/Scribe-Data/issues/90)).
- The documentation now has links to the code at the top of each page ([#91](https://github.com/scribe-org/Scribe-Data/issues/91)).

### ♻️ Code Refactoring

- [pre-commit](https://pre-commit.com/) have been added to the repo to improve the development experience ([#137](https://github.com/scribe-org/Scribe-Data/issues/137)).
- Code formatting was shifted from [black](https://github.com/psf/black) to [Ruff](https://github.com/astral-sh/ruff).
- A Ruff based GitHub workflow was added to check the code formatting and lint the codebase on each pull request ([#109](https://github.com/scribe-org/Scribe-Data/issues/109)).
- The `_update_files` directory was renamed `update_files` as these files are used in non-internal manners now ([#57](https://github.com/scribe-org/Scribe-Data/issues/57)).
- A common function has been created to map Wikidata ids to noun genders ([#69](https://github.com/scribe-org/Scribe-Data/issues/69)).
- The project now is installed locally for development and command line usage, so usages of `sys.path` have been removed from files ([#122](https://github.com/scribe-org/Scribe-Data/issues/122)).
- The directory structure has been dramatically streamlined and includes folders for future projects where language data could come from other sources like Wiktionary ([#139](https://github.com/scribe-org/Scribe-Data/issues/139)).
  - Translation files are moved to their own directory.
  - The `extract_transform` directory has been removed and all files within it have been moved one level up.
  - The `languages` directory has been renamed `language_data_extraction`.
  - All files within `wikidata/_resources` have been moved to the `resources` directory.
  - The gender and case annotations for data formatting have now been commonly defined.
  - All language directory `formatted_data` files have been now moved to the `scribe_data_json_export` directory to prepare for outputs being required to be directed to a directory outside of the package.
  - Path computing has been refactored throughout the codebase, and unneeded functions for data transfers have been removed.

## Scribe-Data 3.2.2

- Minor fixes to documentation index and file docstrings to fix errors.
- Revert change to package path definition to hopefully register the resources directory.

## Scribe-Data 3.2.1

### ♻️ Code Refactoring

- The docs and tests were grafted into the package using `MANIFEST.in`.
- Minor fixes to file and function docstrings and documentation files.
- `include_package_data=True` is used in `setup.py` to hopefully include all files in the package distribution.

## Scribe-Data 3.2.0

### ✨ Features

- The data and process needed for an English keyboard has been added ([#39](https://github.com/scribe-org/Scribe-Data/issues/39)).
  - The Wikidata queries for English have been updated to get all nouns and verbs.
  - Formatting scripts have been written to prepare the queried data and load it into an SQLite database.
- The data update process has been cleaned up in preparation for future changes to Scribe-Data and to implement better practices.
- Language data was extracted into a JSON file for more succinct referencing ([#52](https://github.com/scribe-org/Scribe-Data/issues/52)).
- Language codes are now checked with the package [langcodes](https://github.com/rspeer/langcodes) for easier expansion.
- A process has been created to check and update words that can be translated for each Scribe language ([#44](https://github.com/scribe-org/Scribe-Data/issues/44)).
- The baseline data returned from Wikidata queries is now removed once a formatted data file is created.

### 🐞 Bug Fixes

- Tensorflow was removed from the download wiki process to fix build problems on Macs.

### ✅ Tests

- A full testing suite has been added to run on GitHub Actions ([#37](https://github.com/scribe-org/Scribe-Data/issues/37)).
- Unit tests have been added for Wikidata queries ([#48](https://github.com/scribe-org/Scribe-Data/issues/48)) and utility functions ([#50](https://github.com/scribe-org/Scribe-Data/issues/50)).

### ♻️ Code Refactoring

- The Anaconda based virtual environment was removed and documentation was updated to reflect this.
- Language data processes were moved into the `src/scribe_data/extract_transform/languages` directory to clean up the structure.
- Code formatting processes were defined with common structures based on language and word type variables defined at the top of files.

## Scribe-Data 3.1.0

### ✨ Features

- The word "Scribe" is now added to language database nouns files if it's not already present ([#35](https://github.com/scribe-org/Scribe-Data/issues/35)).
- German contracted prepositions have been added to the German prepositions formatting process ([#34](https://github.com/scribe-org/Scribe-Data/issues/34)).
- Words that are upper case are now better included in the autocomplete lexicon with their lower case equivalents being removed.
- Words with apostrophes have been removed from the autocomplete lexicon.

### ♻️ Code Refactoring

- Database output column names are now zero indexed to better align with Python and other language standards.

## Scribe-Data 3.0.0

### ✨ Features

- Scribe-Data now has the ability to generate SQLite databases from formatted language data.
  - `data_to_sqlite.py` is used to read available JSON files and input their information into the databases.
- These databases are now sent to Scribe apps via defined paths.
  - `send_dbs_to_scribe.py` finds all available language databases and copies them.
  - Separating this step from the data update is in preparation for data import in the future where this will be an individual step.
- Scribe-Data now also creates autocomplete lexicons for each language within `data_to_sqlite.py`.
- JSON data is no longer able to be uploaded to Scribe app directories directly, with the SQLite directories now being exported instead.
- Emojis of singular nouns are now also linked to their plural counterparts if the plural isn't present in the emoji keyword outputs.
- The emoji process also now updates a column to the `data_table.txt` file for sharing on readmes with `update_data.py` maintaining it in the data update process.

### 🐞 Bug Fixes

- The statements in translation files have been fixed as they were improperly defined after a file was moved.

### ♻️ Code Refactoring

- The Jupyter notebooks for autosuggestions and emojis as well as `update_data.py` were moved to the `extract_transform` directory given that they're not used to load data anymore.
  - Their code was refactored to reflect their new locations.
- Massive amounts of refactoring happened to achieve the shift in the data export method:
  - `format_WORD_TYPE.py` files export to a `formatted_data` directory within `extract_transform`.
  - Copies of all data JSONs that were originally in Scribe apps are now in the `formatted_data` directories.
  - Functions in `update_utils.py` were switched given that data is no longer uploaded into a `Data` directory within the language keyboard directories within Scribe apps.
  - Lots of functions and variables were renamed to make them more understandable.
  - Code to derive appropriate export locations within `format_WORD_TYPE.py` files was removed in favor of a language `formatted_data` directory.
  - regex was added as a dependency.
  - pylint comments were removed.
- Verb SPARQL query scripts for Spanish and Italian were simplified to remove unneeded repeat conditions ([#7](https://github.com/scribe-org/Scribe-Data/issues/7)).

## Scribe-Data 2.2.2

### ✨ Features

- An option to remove the `is_base` and `rank` sub keys was added.

### ♻️ Code Refactoring

- The export filenames for emoji keywords were renamed to reflect their usage in autosuggestions and soon autocompletions as well.

## Scribe-Data 2.2.1

### ✨ Features

- The number of suggested emojis for words can now be limited.
- The total number of emojis that suggestions can be made for can now be limited.

## Scribe-Data 2.2.0

### ✨ Features

- Scribe-Data now allows the user to create JSONs of word-emoji key-value pairs ([#24](https://github.com/scribe-org/Scribe-Data/issues/24)).

## Scribe-Data 2.1.0

### ✨ Features

- Scribe-Data can now split Wikidata queries into multiple stages to break up those that were too large to run ([#21](https://github.com/scribe-org/Scribe-Data/issues/21)).

## Scribe-Data 2.0.0

### ✨ Features

- Scribe-Data now has the ability to download Wikipedia dumps of any language ([#15](https://github.com/scribe-org/Scribe-Data/issues/15)).
- Functions have been added to parse and clean the above dumps ([#15](https://github.com/scribe-org/Scribe-Data/issues/15)).
- Autosuggestions are generated from the cleaned texts by deriving most common words and those words that most commonly follow them ([#15](https://github.com/scribe-org/Scribe-Data/issues/15)).
- A query for profane words has been added and integrated into the autosuggest flow to make sure that inappropriate words are not included ([#16](https://github.com/scribe-org/Scribe-Data/issues/16)).
  - The adjectives column has been removed from Scribe data tables until support is offered.

### ♻️ Code Refactoring

- The error messages for incorrect args in update_data.py have been updated.

## Scribe-Data 1.0.1

### ✨ Features

- update_data.py now functions using SPARQLWrapper instead of wikidataintegrator.

### 🐞 Bug Fixes

- The data update process has been fixed to work for all queries.
- Hard coded strings for Spanish formatting files were fixed.
- The paths of update_data.py were changed to match the new package structure.

## Scribe-Data 1.0.0

### 🚀 Deployment

- Releasing a Python package so that codes are accessible and the structure is set for future project iterations.

### ✨ Features

- Data updates are done via a single file that loads new formatted data into each Scribe application.
- This will be expanded on in the future to create language packs that can be downloaded in app.

### 🗃️ Data

- Data extraction and formatting scripts for each of Scribe's current languages as well as those with significant data on Wikidata are included.

Languages include: French, German, Italian, Portuguese, Russian, Spanish, and Swedish.
Word types include: nouns, verbs, prepositions and translations.

### ♻️ Code Refactoring

- The data update process now updates files in Android and Desktop directories if they're present.
