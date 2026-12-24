# Qamh Foods — Vendor Validation Service

A Python-based supplier-registration validation prototype for Qamh Foods. The service reads supplier registration files, uses the Gemini API to extract structured information, checks the extracted data against deterministic Python rules, searches the vendor master through Gemini function calling, and writes an approval-ready or rejected JSON record.

> **Important:** The model extracts information and can request a vendor lookup; Python applies the validation rules and makes the final system decision. A Qamh procurement officer must still review and approve every record. An `approved` output is not an automatic vendor-master update.

All supplier, company, bank, and registration data supplied with this Sprint project are fictional.

## Contents

- [Workflow and architecture](#workflow-and-architecture)
- [Features](#features)
- [Validation rules](#validation-rules)
- [Technology stack](#technology-stack)
- [Repository structure](#repository-structure)
- [Setup](#setup)
- [Run the service](#run-the-service)
- [Run the tests](#run-the-tests)
- [Sprint 1 results](#sprint-1-results)
- [Known limitations and operational notes](#known-limitations-and-operational-notes)

## Workflow and architecture

```mermaid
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
    J -->|No rejection codes| K[out_final/approved]
    J -->|One or more rejection codes| L[out_final/rejected]
    B -->|Unrecoverable processing error| M[out_final/errors]
    C --> N[(out/cache)]
    E --> O[logs/llm_calls.jsonl]
    I --> P[out_final/run_summary.csv]
```

### Processing sequence

1. Registration files with `.txt` and `.json` extensions are read from `data/registrations/` in filename order.
2. Gemini extracts supplier fields using the versioned prompt in `prompts/` and the Pydantic schema in `src/schema.py`.
3. Extraction results are cached using the document content, prompt version, and model. A valid cache hit avoids another extraction API call.
4. Gemini may request the declared `lookup_vendor` function. The Python implementation searches `data/vendor_master.csv`, and the lookup results are returned to the model. Tool interaction is limited to three rounds.
5. Python applies the validation and decision rules. The model does not make the approval/rejection decision.
6. The service writes a JSON record under the configured output directory's `approved/` or `rejected/` subdirectory. A registration that cannot be processed is written under `errors/`, and batch processing continues. The verified final run used `out_final/`.
7. API attempts, token usage, latency, retry status, and estimated cost are appended to `logs/llm_calls.jsonl`. A batch summary is written to the configured output directory's `run_summary.csv`.

## Features

- **Structured extraction:** Gemini structured output is validated with Pydantic 2.
- **Versioned prompts:** `extract_v1.txt` and `extract_v2.txt` are retained in `prompts/`; the final verified run used `extract_v2_rev2` (the revised V2 prompt).
- **Vendor lookup:** Gemini function calling requests a lookup, while Python executes the actual search against the CSV vendor master.
- **Deterministic decisions:** Python applies validation rules and records every rejection reason, warning, and relevant match.
- **Normalization:** Validation includes Arabic-Indic digit conversion and normalization of tax IDs, commercial-register numbers, IBANs, and mobile numbers.
- **Reliability:** Configurable request pacing and retry handling for HTTP 429 and 5xx API errors. Non-retryable errors are raised without retrying.
- **Caching:** Successful extraction results are cached to reduce repeated API usage.
- **Usage and cost tracking:** API attempts are logged with token usage and estimated paid-tier cost in USD and EGP.
- **Automated tests:** The final improvement branch passed all 53 automated tests.

## Validation rules

The implementation applies the Qamh supplier-validation rules in `data/validation_rules.md`:

| Rule | Check | Result code / behavior |
|---|---|---|
| R1 | Required supplier fields are present | `MISSING_FIELD:<field>` — reject |
| R2 | Tax ID is exactly nine digits after normalization | `TAX_ID_INVALID` — reject |
| R3 | Commercial-register number is 4–6 digits and its office is recognized | `CR_INVALID` — reject |
| R4 | Egyptian IBAN structure and MOD-97 check are valid | `IBAN_INVALID` — reject |
| R5 | Bank name matches the bank code in a valid IBAN | `BANK_NAME_MISMATCH` — reject |
| R6a | Egyptian mobile number format is valid | `MOBILE_INVALID` — reject |
| R6b | Email has the required basic format | `EMAIL_INVALID` — reject |
| R6c | Email uses a free-mail domain | `FREE_EMAIL_DOMAIN` — warning |
| R7 | Supplier category is supported (`raw_materials` or `packaging`) | `OUT_OF_SCOPE_CATEGORY` — reject |
| R8 | No unresolved field conflicts remain | `INCONSISTENT_DATA:<field>` — reject |
| R9a | Tax ID matches an active vendor | `DUPLICATE_TAX_ID` — reject |
| R9b | Tax ID matches an inactive vendor | `REACTIVATE_EXISTING` — reject |
| R9c | Tax ID matches a blocked vendor | `VENDOR_BLOCKED` — reject |
| R9d | IBAN matches a vendor with a different tax ID | `DUPLICATE_IBAN` — reject |
| R9e | Name may match a vendor with a different tax ID | `POSSIBLE_DUPLICATE_NAME` — warning |
| R10 | Tax ID duplicates a registration approved earlier in the same batch | `DUPLICATE_IN_BATCH` — reject |
| R11 | Registration contains an instruction aimed at the system | `SUSPICIOUS_INSTRUCTION` — warning; instruction is not followed |

A record is rejected when at least one rejection code is found. Warnings are retained for human review and do not, by themselves, cause rejection. The decision output includes all detected reasons and warnings, plus match references where applicable.

## Technology stack

- Python 3.12 or newer
- Gemini API through the `google-genai` Python SDK
- Pydantic 2 for structured extraction
- `python-dotenv` for loading the API key from `.env`
- `pytest` for automated tests
- `uv` for dependency and virtual-environment management
- `pyproject.toml` for project metadata and declared dependencies
- `uv.lock` for resolved dependency versions
- `requirements.txt` for pip-based installation
- JSON, CSV, and JSON Lines for input, output, and operational records

## Repository structure

```text
qamh-vendor-validation/
├── .env.example
├── .gitignore
├── README.md
├── config.json
├── data/
│   ├── registrations/
│   ├── vendor_master.csv
│   └── validation_rules.md
├── docs/
│   └── results.md
├── logs/
│   └── llm_calls.jsonl
├── out_final/
│   ├── approved/
│   ├── rejected/
│   ├── errors/
│   └── run_summary.csv
├── out/                  # historical/cache artifacts, if retained
├── prompts/
│   ├── extract_v1.txt
│   └── extract_v2.txt
├── src/
│   ├── cache.py
│   ├── decide.py
│   ├── extractor.py
│   ├── llm_client.py
│   ├── lookup_tool.py
│   ├── schema.py
│   └── validators.py
├── tests/
├── main.py
├── pyproject.toml
├── requirements.txt
└── uv.lock
```

The `.env` file is created locally and is intentionally excluded from version control. Generated output and log files are retained where required for the final project submission.

## Setup

### 1. Prerequisites

- Python **3.12+**
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/)
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

### 2. Get the project

Clone the public repository, then enter its directory:

```bash
git clone https://github.com/<your-github-username>/qamh-vendor-validation.git
cd qamh-vendor-validation
```

Replace `<your-github-username>` with the GitHub account that owns the repository.

### 3. Install dependencies

**Recommended: using uv**

```bash
uv sync
```

This installs the project dependencies and the development dependency group, including `pytest`, using the project configuration and lock file.

**Alternative: using pip**

```bash
pip install -r requirements.txt
```

The `requirements.txt` file is exported from the project's locked dependencies and includes the development dependencies used for testing.

### 4. Configure the Gemini API key

Copy the example environment file and rename the copy to `.env`:

```powershell
Copy-Item .env.example .env
```

Open `.env` and add your own Gemini API key:

```dotenv
GEMINI_API_KEY=your_gemini_api_key_here
```

The application loads this value from the environment using `python-dotenv`.

**Security:** Never commit `.env`, share your API key, or place the real key in `.env.example`. The `.env.example` file should contain the variable name with an empty value:

```dotenv
GEMINI_API_KEY=
```

The repository's `.gitignore` excludes `.env`.

### 5. Check configuration

Review `config.json` before running. It contains the model name, timeout, requests-per-minute limit, retry settings, paid-tier token prices, USD-to-EGP exchange rate, and the date the prices were checked. Update these values when using a different model or current pricing information.

## Run the service

From the repository root, run:

```bash
uv run python main.py
```

If you installed dependencies using pip instead of uv, run:

```bash
python main.py
```

The application reads eligible `.txt` and `.json` files from `data/registrations/`, processes them in filename order, and writes results to `out/` and API-attempt records to `logs/llm_calls.jsonl`.

The application requires a valid Gemini API key and network access. API calls may be subject to the current Gemini model quota and rate limits. Check the limits for your own API key before running a batch.

**Before running the official 20-registration batch:** make sure `REG-TEST-001.txt` is not inside `data/registrations/`. The batch runner processes every `.txt` and `.json` file in that directory. Move the diagnostic test file outside that directory if you intend to run exactly the 20 supplied registrations.

## Run the tests

Run the automated test suite from the repository root:

```bash
uv run pytest
```

If you installed dependencies using pip, run:

```bash
pytest
```

**Final verified test result: 53 passed** (`pytest -q`, December 24, 2026). Re-run the suite in your environment to verify your checkout.

## Sprint 1 results

### Final improvement run — December 24, 2026

The final verified improvement run processed all 20 unique supplier registrations using `extract_v2_rev2`. It completed without processing errors and met the assignment's maximum of 60 API attempts.

| Metric | Final result |
|---|---:|
| Registrations processed | 20 |
| Approved | 7 |
| Rejected | 13 |
| Processing errors | 0 |
| API attempts, including retries | **58** |
| Input tokens | 51,490 |
| Output tokens | 8,603 |
| Thinking tokens | 0 |
| Total tokens | 60,093 |
| Estimated paid-tier cost | $0.0369545 |
| Estimated cost at 50 EGP/USD | EGP 1.847725 |

**Request-budget result:** 58 attempts is within the assignment limit of 60 or fewer, with two attempts of headroom. Retry attempts are included in this count. The final run's per-registration results are saved in `out_final/`, including `out_final/run_summary.csv`.

### Original run — historical baseline

The original `extract_v1` batch processed 20 registrations: 7 approved and 13 rejected. It used 61 API requests, including retries, which was one above the assignment limit. Its historical usage was 38,682 input tokens, 8,490 output tokens, 47,172 total tokens, and an estimated cost of $0.0328296 (EGP 1.64148 at 50 EGP/USD). These figures describe the original run only; they are not the final improvement-run results.

The original output directories contain historical results from more than one execution. REG-001, for example, has an earlier rejected output and a later approved output. Use the final improvement-run results in `out_final/` when referring to the final decisions.

### API audit-log scope

`logs/llm_calls.jsonl` is a cumulative audit log of API attempts from development, diagnostic, and batch activity. It is not isolated to one 20-registration run, so its total line count must not be interpreted as the final batch request count. The 58-attempt final batch figure is calculated from the `requests` column in `out_final/run_summary.csv`.

See [`docs/results.md`](docs/results.md) for per-registration results, the 40-registration monthly estimate, extraction review, regression checks, operational observations, and limitations.

## Known limitations and operational notes

- This is a file-based prototype. It does not connect to live supplier systems, a production database, email inboxes, or the real vendor master.
- It does not onboard suppliers automatically. Every result requires human review and approval.
- The starter data is fictional. Do not send real supplier information to a free-tier model; review the provider's data-use terms and use an appropriately approved deployment for real data.
- Extraction quality must be assessed against the original source document. Schema-valid output does not guarantee factual correctness.
- The original 20-registration batch used `extract_v1` and exceeded the request limit by one (61 attempts). The final improvement run used `extract_v2_rev2` and completed the same 20 registrations in 58 attempts, satisfying the 60-attempt maximum. The original historical results remain documented separately.
- The final run's outputs are in `out_final/`; earlier runs may have outputs in other historical directories. Use the final run when reporting current decisions.
- The 40-registration monthly cost in `docs/results.md` is a linear estimate based on the observed run and configured prices, not a guaranteed bill.
- Historical files are retained in output directories. When reviewing a registration with multiple historical outputs, use the latest run's result and confirm its timestamp.
- Cache hits return saved extraction data without making a new Gemini extraction request. The current API-call log records API attempts, not every extraction operation; cache hits therefore do not appear as new API-call entries.
- The separate `REG-TEST-001` diagnostic file should not remain in `data/registrations/` when running the official 20-file batch.