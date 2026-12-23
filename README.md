# Qamh Foods --- Vendor Validation Service

A Python-based supplier-registration validation prototype for Qamh
Foods. The service reads supplier registration files, uses the Gemini
API to extract structured information, checks the extracted data against
deterministic Python rules, searches the vendor master through Gemini
function calling, and writes an approval-ready or rejected JSON record.

> **Important:** The model extracts information and can request a vendor
> lookup; Python applies the validation rules and makes the final system
> decision. A Qamh procurement officer must still review and approve
> every record. An `approved` output is not an automatic vendor-master
> update.

All supplier, company, bank, and registration data supplied with this
Sprint project are fictional.

## Contents

-   [Workflow and architecture](#workflow-and-architecture)
-   [Features](#features)
-   [Validation rules](#validation-rules)
-   [Technology stack](#technology-stack)
-   [Repository structure](#repository-structure)
-   [Setup](#setup)
-   [Run the service](#run-the-service)
-   [Run the tests](#run-the-tests)
-   [Sprint 1 results](#sprint-1-results)
-   [Known limitations and operational
    notes](#known-limitations-and-operational-notes)

## Workflow and architecture

``` mermaid
flowchart TD
    A[Supplier registration files<br/>TXT / JSON] --> B[Read registration]
    B --> C[Gemini structured extraction]
    C --> D[Pydantic SupplierExtraction schema]
    D --> E[Gemini function call request]
    E --> F[Python lookup_vendor function]
    F --> G[(vendor_master.csv)]
    G --> H[Lookup results returned to Gemini]
    H --> I[Python validation and decision engine]
    I --> J{Final decision}
    J -->|No rejection codes| K[out/approved]
    J -->|One or more rejection codes| L[out/rejected]
    B -->|Unrecoverable processing error| M[out/errors]
    C --> N[(out/cache)]
    E --> O[logs/llm_calls.jsonl]
    I --> P[out/run_summary.csv]
```

### Processing sequence

1.  Registration files with `.txt` and `.json` extensions are read from
    `data/registrations/` in filename order.
2.  Gemini extracts supplier fields using the versioned prompt in
    `prompts/` and the Pydantic schema in `src/schema.py`.
3.  Extraction results are cached using the document content, prompt
    version, and model. A valid cache hit avoids another extraction API
    call.
4.  Gemini may request the declared `lookup_vendor` function. The Python
    implementation searches `data/vendor_master.csv`, and the lookup
    results are returned to the model. Tool interaction is limited to
    three rounds.
5.  Python applies the validation and decision rules. The model does not
    make the approval/rejection decision.
6.  The service writes a JSON record under `out/approved/` or
    `out/rejected/`. A registration that cannot be processed is written
    under `out/errors/`, and batch processing continues.
7.  API attempts, token usage, latency, retry status, and estimated cost
    are appended to `logs/llm_calls.jsonl`. A batch summary is written
    to `out/run_summary.csv`.

## Features

-   **Structured extraction:** Gemini structured output is validated
    with Pydantic 2.
-   **Versioned prompts:** `extract_v1.txt` and `extract_v2.txt` are
    retained in `prompts/`; the current extractor uses `extract_v2`.
-   **Vendor lookup:** Gemini function calling requests a lookup, while
    Python executes the actual search against the CSV vendor master.
-   **Deterministic decisions:** Python applies validation rules and
    records every rejection reason, warning, and relevant match.
-   **Normalization:** Validation includes Arabic-Indic digit conversion
    and normalization of tax IDs, commercial-register numbers, IBANs,
    and mobile numbers.
-   **Reliability:** Configurable request pacing and retry handling for
    HTTP 429 and 5xx API errors. Non-retryable errors are raised without
    retrying.
-   **Caching:** Successful extraction results are cached to reduce
    repeated API usage.
-   **Usage and cost tracking:** API attempts are logged with token
    usage and estimated paid-tier cost in USD and EGP.
-   **Automated tests:** The project test suite currently reports 37
    passing tests.

## Validation rules

The implementation applies the Qamh supplier-validation rules in
`data/validation_rules.md`:

  -----------------------------------------------------------------------------
  Rule                    Check                   Result code / behavior
  ----------------------- ----------------------- -----------------------------
  R1                      Required supplier       `MISSING_FIELD:<field>` ---
                          fields are present      reject

  R2                      Tax ID is exactly nine  `TAX_ID_INVALID` --- reject
                          digits after
                          normalization

  R3                      Commercial-register     `CR_INVALID` --- reject
                          number is 4--6 digits
                          and its office is
                          recognized

  R4                      Egyptian IBAN structure `IBAN_INVALID` --- reject
                          and MOD-97 check are
                          valid

  R5                      Bank name matches the   `BANK_NAME_MISMATCH` ---
                          bank code in a valid    reject
                          IBAN

  R6a                     Egyptian mobile number  `MOBILE_INVALID` --- reject
                          format is valid

  R6b                     Email has the required  `EMAIL_INVALID` --- reject
                          basic format

  R6c                     Email uses a free-mail  `FREE_EMAIL_DOMAIN` ---
                          domain                  warning

  R7                      Supplier category is    `OUT_OF_SCOPE_CATEGORY` ---
                          supported               reject
                          (`raw_materials` or
                          `packaging`)

  R8                      No unresolved field     `INCONSISTENT_DATA:<field>`
                          conflicts remain        --- reject

  R9a                     Tax ID matches an       `DUPLICATE_TAX_ID` --- reject
                          active vendor

  R9b                     Tax ID matches an       `REACTIVATE_EXISTING` ---
                          inactive vendor         reject

  R9c                     Tax ID matches a        `VENDOR_BLOCKED` --- reject
                          blocked vendor

  R9d                     IBAN matches a vendor   `DUPLICATE_IBAN` --- reject
                          with a different tax ID

  R9e                     Name may match a vendor `POSSIBLE_DUPLICATE_NAME` ---
                          with a different tax ID warning

  R10                     Tax ID duplicates a     `DUPLICATE_IN_BATCH` ---
                          registration approved   reject
                          earlier in the same
                          batch

  R11                     Registration contains   `SUSPICIOUS_INSTRUCTION` ---
                          an instruction aimed at warning; instruction is not
                          the system              followed
  -----------------------------------------------------------------------------

A record is rejected when at least one rejection code is found. Warnings
are retained for human review and do not, by themselves, cause
rejection. The decision output includes all detected reasons and
warnings, plus match references where applicable.

## Technology stack

-   Python 3.12 or newer
-   Gemini API through the `google-genai` Python SDK
-   Pydantic 2 for structured extraction
-   `python-dotenv` for loading the API key from `.env`
-   `pytest` for automated tests
-   `uv` for dependency and virtual-environment management
-   `pyproject.toml` for project metadata and declared dependencies
-   `uv.lock` for resolved dependency versions
-   `requirements.txt` for pip-based installation
-   JSON, CSV, and JSON Lines for input, output, and operational records

## Repository structure

``` text
qamh-vendor-validation/
â”œâ”€â”€ .env.example
â”œâ”€â”€ .gitignore
â”œâ”€â”€ README.md
â”œâ”€â”€ config.json
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ registrations/
â”‚   â”œâ”€â”€ vendor_master.csv
â”‚   â””â”€â”€ validation_rules.md
â”œâ”€â”€ docs/
â”‚   â””â”€â”€ results.md
â”œâ”€â”€ logs/
â”‚   â””â”€â”€ llm_calls.jsonl
â”œâ”€â”€ out/
â”‚   â”œâ”€â”€ approved/
â”‚   â”œâ”€â”€ rejected/
â”‚   â”œâ”€â”€ errors/
â”‚   â”œâ”€â”€ cache/
â”‚   â””â”€â”€ run_summary.csv
â”œâ”€â”€ prompts/
â”‚   â”œâ”€â”€ extract_v1.txt
â”‚   â””â”€â”€ extract_v2.txt
â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ cache.py
â”‚   â”œâ”€â”€ decide.py
â”‚   â”œâ”€â”€ extractor.py
â”‚   â”œâ”€â”€ llm_client.py
â”‚   â”œâ”€â”€ lookup_tool.py
â”‚   â”œâ”€â”€ schema.py
â”‚   â””â”€â”€ validators.py
â”œâ”€â”€ tests/
â”œâ”€â”€ main.py
â”œâ”€â”€ pyproject.toml
â”œâ”€â”€ requirements.txt
â””â”€â”€ uv.lock
```

The `.env` file is created locally and is intentionally excluded from
version control. Generated output and log files are retained where
required for the final project submission.

## Setup

### 1. Prerequisites

-   Python **3.12+**
-   [`uv`](https://docs.astral.sh/uv/getting-started/installation/)
-   A Gemini API key from [Google AI
    Studio](https://aistudio.google.com/apikey)

### 2. Get the project

Clone the public repository, then enter its directory:

``` bash
git clone https://github.com/<your-github-username>/qamh-vendor-validation.git
cd qamh-vendor-validation
```

Replace `<your-github-username>` with the GitHub account that owns the
repository.

### 3. Install dependencies

**Recommended: using uv**

``` bash
uv sync
```

This installs the project dependencies and the development dependency
group, including `pytest`, using the project configuration and lock
file.

**Alternative: using pip**

``` bash
pip install -r requirements.txt
```

The `requirements.txt` file is exported from the project's locked
dependencies and includes the development dependencies used for testing.

### 4. Configure the Gemini API key

Copy the example environment file and rename the copy to `.env`:

``` powershell
Copy-Item .env.example .env
```

Open `.env` and add your own Gemini API key:

``` dotenv
GEMINI_API_KEY=your_gemini_api_key_here
```

The application loads this value from the environment using
`python-dotenv`.

**Security:** Never commit `.env`, share your API key, or place the real
key in `.env.example`. The `.env.example` file should contain the
variable name with an empty value:

``` dotenv
GEMINI_API_KEY=
```

The repository's `.gitignore` excludes `.env`.

### 5. Check configuration

Review `config.json` before running. It contains the model name,
timeout, requests-per-minute limit, retry settings, paid-tier token
prices, USD-to-EGP exchange rate, and the date the prices were checked.
Update these values when using a different model or current pricing
information.

## Run the service

From the repository root, run:

``` bash
uv run python main.py
```

If you installed dependencies using pip instead of uv, run:

``` bash
python main.py
```

The application reads eligible `.txt` and `.json` files from
`data/registrations/`, processes them in filename order, and writes
results to `out/` and API-attempt records to `logs/llm_calls.jsonl`.

The application requires a valid Gemini API key and network access. API
calls may be subject to the current Gemini model quota and rate limits.
Check the limits for your own API key before running a batch.

**Before running the official 20-registration batch:** make sure
`REG-TEST-001.txt` is not inside `data/registrations/`. The batch runner
processes every `.txt` and `.json` file in that directory. Move the
diagnostic test file outside that directory if you intend to run exactly
the 20 supplied registrations.

## Run the tests

Run the automated test suite from the repository root:

``` bash
uv run pytest
```

If you installed dependencies using pip, run:

``` bash
pytest
```

**Latest reported test result: 37 passed.** Re-run the suite in your
environment to verify the current checkout.

## Sprint 1 results

The documented full batch processed 20 unique supplier registrations:

  Metric                                                               Result
  --------------------------------- -----------------------------------------
  Registrations processed                                                  20
  Approved                                                                  7
  Rejected                                                                 13
  API requests, including retries                                          61
  Input tokens                                                         38,682
  Output tokens                                                         8,490
  Total tokens                                                         47,172
  Estimated paid-tier cost            \$0.0328296 (EGP 1.64148 at 50 EGP/USD)

The run used **61 requests**, one above the assignment target of 60 or
fewer. This is reported as measured; the result has not been changed to
imply that the target was met. The 61-request figure is the sum of the
`requests` column in `out/run_summary.csv` for the 20 registrations.

**API audit-log scope:** `logs/llm_calls.jsonl` is a cumulative log of API
attempts from development, diagnostic, and batch activity; it is not an
isolated log for the 20-registration batch. At the time of final review,
it contained **102 entries**: **85 successful** and **17 unsuccessful**
(14 `error_503`, one `error_401`, and two `error_400`). The entries span
December 17, 21, 22, and 23, 2026. Because the log includes earlier
experiments, repeated registration activity, and diagnostic records, its
102 entries must not be reported as the final batch request count. The
available records do not support a reliable one-to-one reconciliation
between all 102 entries and the 61 requests reported in the batch summary.

The report counts the latest decision for each unique registration;
REG-001 has an earlier rejected output and a later approved output. See
[`docs/results.md`](docs/results.md) for the per-registration results,
monthly cost estimate, extraction review, QA observations, and
limitations.

## Known limitations and operational notes

-   This is a file-based prototype. It does not connect to live supplier
    systems, a production database, email inboxes, or the real vendor
    master.
-   It does not onboard suppliers automatically. Every result requires
    human review and approval.
-   The starter data is fictional. Do not send real supplier information
    to a free-tier model; review the provider's data-use terms and use
    an appropriately approved deployment for real data.
-   Extraction quality must be assessed against the original source
    document. Schema-valid output does not guarantee factual
    correctness.
-   The original 20-registration batch used `extract_v1`. The two
    confirmed extraction improvements were tested separately with
    `extract_v2`; they do not retroactively alter the original saved
    decisions.
-   The documented run used 61 API requests, so the 60-request budget
    was narrowly missed.
-   The 40-registration monthly cost in `docs/results.md` is a linear
    estimate based on the observed run and configured prices, not a
    guaranteed bill.
-   Historical files are retained in output directories. When reviewing
    a registration with multiple historical outputs, use the latest
    run's result and confirm its timestamp.
-   Cache hits return saved extraction data without making a new Gemini
    extraction request. The current API-call log records API attempts,
    not every extraction operation; cache hits therefore do not appear
    as new API-call entries.
-   The separate `REG-TEST-001` diagnostic file should not remain in
    `data/registrations/` when running the official 20-file batch.
