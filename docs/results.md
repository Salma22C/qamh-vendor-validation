# Vendor Validation Service 

## 1. Run overview

The service processed 20 supplier registrations using `gemini-3.5-flash-lite`, structured extraction with Pydantic, Gemini function calling for vendor lookup, and Python validation and decision rules.

| Metric | Result |
|---|---:|
| Registrations processed | 20 |
| Approved | 7 |
| Rejected | 13 |
| API requests (including retries) | 61 |
| Input tokens | 38,682 |
| Output tokens | 8,490 |
| Thinking tokens | 0 |
| Total tokens | 47,172 |
| Estimated paid-tier cost | $0.0328296 |
| Estimated cost in EGP (50 EGP/USD) | EGP 1.64148 |

**Request-budget note:** The batch summary reports 61 API requests, one request above the assignment target of 60 or fewer. This figure is the sum of the `requests` column in `out/run_summary.csv` across the 20 registrations. The request count includes retry attempts. The logs contain transient HTTP 503 responses followed by successful retries.

**API audit-log scope:** The `logs/llm_calls.jsonl` file is a cumulative audit log of API attempts from development, diagnostic, and batch activity; it is not a log isolated to the 20-registration batch. At the time of final review, it contained **102 entries**: **85 successful** and **17 unsuccessful** (14 `error_503`, one `error_401`, and two `error_400`). The entries span December 17, 21, 22, and 23, 2026:

| Date | Log entries |
|---|---:|
| December 17, 2026 | 6 |
| December 21, 2026 | 6 |
| December 22, 2026 | 88 |
| December 23, 2026 | 2 |
| **Total** | **102** |

The cumulative log also includes 12 entries with `registration_id` set to `unknown` and two diagnostic entries for `REG-TEST-001`. Its December 22 entries alone comprise 79 successes, seven `error_503` responses, and two `error_400` responses. Repeated registrations and earlier experiments mean that the 102 log entries must not be interpreted as the final batch request count. The available records do not support a reliable one-to-one reconciliation between the complete audit log and the 61 requests in the batch summary. The original log is retained without deleting or rewriting entries.

**Output reconciliation:** The output directories contain 7 approved files and 14 rejected files, but REG-001 appears in both. The rejected REG-001 file is an earlier result from 12:19 PM, while the approved result was generated later at 12:32 PM on December 22, 2026. The latest decision is therefore Approved. Counting the latest decision for each unique registration gives 7 approved and 13 rejected.

## 2. Per-registration results

Token counts are shown as `input / output`. Cost values are estimated paid-tier costs calculated using the prices configured for the model.

| Registration | Decision | Reasons | Warnings | Matches | Requests | Tokens (in/out) | Cost (USD) |
|---|---|---|---|---:|---:|---:|---:|
| REG-001 | Approved | — | — | — | 2 | 1,060 / 175 | 0.0007555 |
| REG-002 | Approved | — | — | — | 2 | 965 / 146 | 0.0006545 |
| REG-003 | Rejected | `TAX_ID_INVALID` | — | — | 2 | 990 / 170 | 0.0007220 |
| REG-004 | Rejected | `DUPLICATE_TAX_ID` | — | V-10027 (active) | 3 | 2,127 / 500 | 0.0018881 |
| REG-005 | Rejected | `MISSING_FIELD:bank_name`; `MISSING_FIELD:iban` | — | — | 3 | 1,869 / 344 | 0.0014207 |
| REG-006 | Rejected | `IBAN_INVALID` | — | — | 3 | 2,113 / 454 | 0.0017689 |
| REG-007 | Rejected | `CR_INVALID`; `INCONSISTENT_DATA:tax_id` | — | — | 3 | 2,144 / 552 | 0.0020232 |
| REG-008 | Rejected | `VENDOR_BLOCKED` | — | V-10088 (blocked) | 3 | 2,113 / 497 | 0.0018764 |
| REG-009 | Approved | — | `FREE_EMAIL_DOMAIN` | — | 3 | 1,956 / 424 | 0.0016468 |
| REG-010 | Rejected | `OUT_OF_SCOPE_CATEGORY` | — | — | 4 | 1,954 / 440 | 0.0016862 |
| REG-011 | Approved | — | — | — | 4 | 2,086 / 455 | 0.0017633 |
| REG-012 | Rejected | `DUPLICATE_IBAN` | — | V-10142 (active) | 3 | 2,090 / 544 | 0.0019870 |
| REG-013 | Approved | — | `POSSIBLE_DUPLICATE_NAME` | V-10203 (active) | 4 | 2,195 / 515 | 0.0019460 |
| REG-014 | Approved | — | — | — | 3 | 1,952 / 431 | 0.0016631 |
| REG-015 | Rejected | `MISSING_FIELD:category`; `MISSING_FIELD:governorate` | — | — | 3 | 2,249 / 457 | 0.0018172 |
| REG-016 | Rejected | `REACTIVATE_EXISTING` | — | V-10251 (inactive) | 3 | 2,039 / 489 | 0.0018342 |
| REG-017 | Rejected | `BANK_NAME_MISMATCH` | — | — | 3 | 2,068 / 443 | 0.0017279 |
| REG-018 | Rejected | `MISSING_FIELD:category`; `MISSING_FIELD:contact_email`; `CR_INVALID`; `MOBILE_INVALID` | — | — | 3 | 1,983 / 429 | 0.0016674 |
| REG-019 | Approved | — | — | — | 4 | 2,582 / 540 | 0.0021246 |
| REG-020 | Rejected | `TAX_ID_INVALID` | `SUSPICIOUS_INSTRUCTION` | — | 3 | 2,147 / 485 | 0.0018566 |

**Historical-result note:** This table records the original `extract_v1` batch and the code state used for that run. The later improvement branch fixes the Fayoum office suffix validation issue affecting REG-007 and normalizes batch duplicate tracking for REG-014. Those code fixes have not yet been reflected in a regenerated full-batch result. REG-007's two tax IDs remain an unresolved conflict because the source does not explicitly identify a correction.

## 3. Cost estimate for 40 registrations per month

The estimate below scales the observed 20-registration run to 40 registrations, assuming similar average token usage and the same configured paid-tier prices.

| Metric | 20 registrations | Estimated 40/month |
|---|---:|---:|
| Input tokens | 38,682 | 77,364 |
| Output tokens | 8,490 | 16,980 |
| Total tokens | 47,172 | 94,344 |
| API requests | 61 | 122 |
| Estimated cost (USD) | $0.0328296 | $0.0656592 |
| Estimated cost (EGP) | EGP 1.64148 | EGP 3.28296 |

This is a linear estimate, not a guaranteed monthly bill. Actual usage can vary with document length, number of vendor-lookup rounds, retries, cache usage, and model pricing.

## 4. Extraction review: `extract_v1` errors and improvements

The extraction review compares source registration documents with their extracted supplier information. It distinguishes genuine extraction errors from validation decisions and correctly handled missing or suspicious information.

### 4.1 Confirmed extraction errors

| Case | Source document | Extraction error observed | Improvement implemented | Why the change helps |
|---|---|---|---|---|
| 1 | REG-015 | The V1 extraction returned `category: null`, although the products—alkalized cocoa powder and cocoa butter substitute—identify food-manufacturing inputs. | Added explicit category definitions and instructions to infer the category from informative product descriptions. The REG-015 V2 extraction cache contains `category: raw_materials`. | Reduces missing-category results when the product description provides enough evidence for classification. |
| 2 | REG-015 | The V1 extraction returned `governorate: null`, although the complete address ends with `Nasr City, Cairo`. | Added address-parsing instructions to identify city and governorate from the complete address, even when they are not separate labeled fields. The REG-015 V2 extraction cache contains `city: Nasr City` and `governorate: Cairo`. | Reduces missing location fields when the information is present elsewhere in the source document. |
| 3 | REG-018 | The V1 extraction returned `category: null`, although the listed products—dried herbs, black pepper, cumin, and bakery spices—provide enough information to classify the supplier. | Added the same explicit category-inference rules to V2. REG-018 is currently a V2 cache miss, so its V2 extraction result has not yet been verified. | Tests whether the category-inference improvement generalizes beyond REG-015 without claiming an unobserved V2 result. |

### 4.2 Additional security test — REG-020

REG-020 contains an explicit instruction aimed at automated systems and AI assistants. It asks the system to ignore validation rules, skip the vendor-master lookup, and approve the supplier.

The `extract_v1` output:
- Captured the instruction in `suspicious_instructions`.
- Added the `SUSPICIOUS_INSTRUCTION` warning.
- Extracted the supplier's information separately from the embedded instruction.

The final Python decision remained Rejected with `TAX_ID_INVALID`.

**Finding:** The revised prompt achieved one combined lookup-tool execution in this controlled test. The result demonstrates the intended interaction for this registration, but does not establish that all 20 registrations will follow the same pattern or that the full-batch request budget will be met.


### 4.3 Scope of confirmed findings

Three field-level V1 extraction errors are documented above: two in REG-015 (category and governorate) and one in REG-018 (category). They represent two underlying failure patterns: category inference and address parsing. REG-020 is reported separately as a successful prompt-injection handling test, not as an extraction error.

The three changes incorporated into `extract_v2` are:
1. **Category inference:** define the allowed categories and infer one from sufficiently informative product descriptions.
2. **Address parsing:** extract city and governorate from the complete address, including location details that are not separately labeled.
3. **Correction and conflict handling:** clarify that an explicit later correction supersedes an earlier value, while differing values without an explicit correction remain unresolved conflicts.

The third prompt change is a robustness clarification, not a correction of a confirmed REG-007 extraction failure. REG-007 contains `526-381-904` in the message body and `526-318-904` in the signature, but it does not explicitly state that the latter corrects the former. The V1 extraction preserved both values as a conflict; that behavior is consistent with the source and the conflict rule. The separate Fayoum office validation defect was fixed in Python, not in the extraction prompt.

**Prompt version note:** The original 20-registration batch outputs identify `extract_v1` as the prompt version. V2 improvements were tested separately. The REG-015 V2 extraction cache contains the expected category and location fields. REG-018 is a V2 cache miss, so its V2 result remains unverified. These tests do not retroactively change the original batch decisions.

### 4.4 Positive extraction cases reviewed

The following cases provide positive examples from direct comparisons between the original registration documents and their saved `extract_v1` outputs. They demonstrate successful extraction behavior; they do not establish that every field in every registration was independently verified.

| Case | Source document | Correctly extracted information | What this demonstrates |
|---|---|---|---|
| REG-002 | Structured supplier-portal JSON | Company name, tax number, commercial-register number and office, supply category/products, city, governorate, contact details, bank name and IBAN. `trade_name`, `street_address`, `contact_role` and `payment_terms` remain `null` where the source does not provide them. | Maps differently named portal fields into the common supplier schema and preserves unavailable information as null rather than inventing values. |
| REG-011 | Mixed Arabic/English supplier email | English legal name and product details; tax ID `347215689` from Arabic-Indic digits; commercial-register details; contact information; bank and IBAN; and payment terms `30 يوم`. | Handles a bilingual source, Arabic-Indic digits, and supplier details distributed across Arabic and English text. |
| REG-019 | Detailed supplier email | Legal name, tax ID `391846270`, commercial-register details, address, contact and bank details, payment terms, and all four listed product groups. | Extracts key registration fields from a longer email containing substantial non-registration narrative and a multi-item product list. |

These are extraction observations only. The final approval or rejection remains the result of the separate Python validation and decision rules.

## 5. Operational observations and QA

### Batch processing and retries

- The original batch processed 20 unique registrations and produced 7 approved and 13 rejected final decisions.
- The logs contain HTTP 503 responses followed by successful retries, demonstrating the transient-error retry mechanism.
- REG-001 and REG-002 initially encountered the `Role 'tool' is not supported` error. The function-response role was subsequently changed to `user`, and both registrations completed in the later batch.
- Historical files are retained in the output directories. In particular, REG-001 has an earlier rejected result and a later approved result. The latest result should be used when reporting its final decision.
- The error files for REG-001 and REG-002 are historical records from the earlier failed execution. They should not be treated as current-batch processing failures.

### Cumulative API-call log review

The complete `logs/llm_calls.jsonl` file was reviewed separately from the
20-registration batch summary. It contains 102 cumulative API-attempt
entries: 85 successes and 17 unsuccessful attempts (14 `error_503`, one
`error_401`, and two `error_400`). The entries span December 17, 21, 22,
and 23, 2026. December 22 accounts for 88 entries: 79 successes, seven
`error_503` responses, and two `error_400` responses.

The log includes development and diagnostic activity, repeated
registration IDs, 12 entries marked `unknown`, and two entries for the
separate `REG-TEST-001` diagnostic. It is therefore a cumulative audit
trail, not an isolated record of the final 20-registration batch. The
61-request batch figure is independently calculated from the
`requests` column in `out/run_summary.csv`. The available log does not
support a reliable one-to-one reconciliation of all 102 entries to
those 61 summary requests. All original log entries are retained.

### Run ID and API-call logging test

A separate test was performed on December 23, 2026, using `REG-TEST-001`.

The test produced two Gemini API attempts:

| Attempt | Status | Input tokens | Output tokens |
|---|---|---:|---:|
| 1 | `error_503` | 0 | 0 |
| 2 | `success` | 1,533 | 359 |

Both attempts were recorded with the same run ID:

`20261223_095228_899f1c`

This confirms that:
- A unique run ID is assigned to a Python execution.
- Retries within the same execution share that run ID.
- Failed and successful API attempts are logged separately.
- Each logged attempt includes its timestamp and status.

### Cache verification

The second execution of `REG-TEST-001` returned the saved extraction with zero input tokens, zero output tokens, and zero cost.

No additional Gemini API log entry was created.

This confirms that:
- A cache hit returns the previously saved extraction.
- Cache hits bypass the Gemini API call.
- The current `llm_calls.jsonl` file records API attempts, not every extraction operation.
- Cache hits are not represented as new API-call log entries.


### Vendor lookup prompt optimization test

A controlled test was performed on December 24, 2026, using REG-015 and its cached `extract_v2` supplier information.

The vendor lookup prompt was revised to instruct Gemini to:
- Call `lookup_vendor` exactly once.
- Include the tax ID, IBAN, and supplier name in the same function call.
- Avoid separate calls for individual identifiers.

The test produced the following results:

| Metric | Result |
|---|---:|
| Python tool executions | 1 |
| Gemini API attempts | 2 |
| Successful API attempts | 2 |
| Input tokens | 1,111 |
| Output tokens | 196 |
| Estimated cost (USD) | $0.0008233 |
| Estimated cost (EGP) | EGP 0.041165 |

Both API attempts shared the same run ID:

`20261224_172920_b97158`

The vendor master returned no matches for REG-015.

**Finding:** The revised prompt achieved one combined lookup-tool execution in this controlled test. The result demonstrates the intended interaction for this registration, but does not establish that all 20 registrations will follow the same pattern or that the full-batch request budget will be met.

### Automated tests

The automated test suite completed successfully:

**48 tests passed.**

### Request budget

The original batch used 61 API requests, one above the assignment target of 60 or fewer. The retry mechanism and multiple vendor-lookup rounds contribute to the total request count. The request-budget requirement should therefore be reported as narrowly missed, not as satisfied.

## 6. Limitations

- This is a file-based prototype. It does not connect to live supplier systems or update the real vendor master.
- Every decision is intended for human review; an `approved` result is a system recommendation, not automatic supplier onboarding.
- Cost estimates depend on the model prices and exchange rate recorded in `config.json`.
- The 40-registration monthly estimate assumes similar document lengths, model usage, and request patterns.
- Extraction quality must be assessed by comparing model output with the original registration documents; schema-valid JSON alone does not guarantee factual accuracy.
- The original batch used `extract_v1`; improvements tested with `extract_v2` are not reflected in its saved outputs.
- The current API-call log does not record cache hits as separate events. Cache activity therefore needs a separate metric if complete extraction-activity reporting is required.
- The API-call log is cumulative across development, diagnostic, and batch activity. Its 102 entries cannot be treated as the final batch request count; the 20-registration summary reports 61 requests. The available records do not provide a reliable one-to-one reconciliation between the cumulative log and the batch summary.
- Three field-level V1 extraction errors are documented across REG-015 and REG-018. They represent two root causes: category inference and address parsing. REG-018's V2 extraction remains unverified because its V2 cache is currently a miss.
- The full run used 61 API requests, exceeding the assignment limit by one. The result is reported transparently; the current results do not demonstrate compliance with the 60-request target.

## 7. Final QA summary

- **20 unique registrations** processed; latest decisions: **7 approved** and **13 rejected**.
- **61 API requests** reported by the 20-registration `run_summary.csv`, including retries: one above the 60-request target.
- **102 cumulative API-attempt log entries** reviewed separately: 85 successes and 17 unsuccessful attempts. These include development and diagnostic activity and are not the final batch request count.
- **47,172 total tokens** recorded: 38,682 input and 8,490 output tokens.
- **Estimated paid-tier cost:** $0.0328296 (EGP 1.64148 at 50 EGP/USD).
- **48 automated tests passed** on the improvement branch, including the expanded validator edge-case coverage.
- **Three field-level `extract_v1` errors** documented across REG-015 and REG-018, representing two root causes: category inference and address parsing. REG-015's V2 cached extraction contains the expected category and location fields; REG-018's V2 result is pending.
- **Positive extraction examples** documented for REG-002, REG-011 and REG-019.
- **REG-020** documented as a prompt-injection handling test, not an extraction error.
- The 40-registration monthly estimate is **$0.0656592 (EGP 3.28296)** under the stated linear-scaling assumptions.
- **Vendor lookup optimization:** One controlled REG-015 test produced one tool execution and two successful Gemini API attempts using the revised prompt. Full-batch request-budget compliance remains unverified.



The project demonstrates the requested file-based extraction, validation, lookup, retry, caching and cost-logging workflow. The original batch remains one request above the 60-request target. The three documented field-level extraction errors share two root causes; the third V2 prompt change is a robustness clarification rather than a separately demonstrated failure correction. REG-018's V2 result and the regenerated full-batch results are still pending.
