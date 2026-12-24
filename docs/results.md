# Vendor Validation Service 

## 1. Original run overview (historical)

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

**Historical request-budget note:** The original `extract_v1` batch summary reports 61 API requests, one request above the assignment maximum of 60. This figure is the sum of the `requests` column in `out/run_summary.csv` across the 20 registrations. The request count includes retry attempts. The logs contain transient HTTP 503 responses followed by successful retries.


### Final improvement run — December 24, 2026

After the reviewer-feedback fixes and prompt updates, the complete 20-registration batch was rerun using `extract_v2_rev2`. This is the final measured run and is reported separately from the original `extract_v1` run above.

| Metric | Final result |
|---|---:|
| Registrations processed | 20 |
| Approved | 7 |
| Rejected | 13 |
| Errors | 0 |
| API attempts, including retries | **58** |
| Assignment maximum | 60 |
| Input tokens | 51,490 |
| Output tokens | 8,603 |
| Thinking tokens | 0 |
| Total tokens | 60,093 |
| Estimated paid-tier cost | $0.0369545 |
| Estimated cost in EGP (50 EGP/USD) | EGP 1.847725 |

**Request-budget result:** The final run used 58 API attempts, including retries, and therefore **satisfied the requirement of 60 or fewer**. It finished two attempts below the maximum. The original 61-request result remains documented above as historical evidence; it is not the final run result.

**Final decision checks:**
- REG-001 was approved.
- REG-007 was rejected for `INCONSISTENT_DATA:tax_id`; the Fayoum office was accepted, and both conflicting tax-ID values were preserved.
- REG-014 was rejected as `DUPLICATE_IN_BATCH`, matching REG-001 under rule R10.
- REG-015 was approved after the updated extraction prompt captured the required information.

The final batch summary is in `out_final/run_summary.csv`; per-registration JSON results are saved under `out_final/approved/` and `out_final/rejected/`. The final output contains 7 approved and 13 rejected registrations.

**Historical API audit-log snapshot:** The `logs/llm_calls.jsonl` file is a cumulative audit log of API attempts from development, diagnostic, and batch activity; it is not isolated to one 20-registration batch. At the time of the earlier review snapshot, it contained **102 entries**: **85 successful** and **17 unsuccessful** (14 `error_503`, one `error_401`, and two `error_400`). The entries span December 17, 21, 22, and 23, 2026:

| Date | Log entries |
|---|---:|
| December 17, 2026 | 6 |
| December 21, 2026 | 6 |
| December 22, 2026 | 88 |
| December 23, 2026 | 2 |
| **Total** | **102** |

The cumulative log also includes 12 entries with `registration_id` set to `unknown` and two diagnostic entries for `REG-TEST-001`. Its December 22 entries alone comprise 79 successes, seven `error_503` responses, and two `error_400` responses. Repeated registrations and earlier experiments mean that the 102 log entries must not be interpreted as the final batch request count. The available records do not support a reliable one-to-one reconciliation between the complete audit log and the 61 requests in the batch summary. The original log is retained without deleting or rewriting entries.

**Output reconciliation:** The output directories contain 7 approved files and 14 rejected files, but REG-001 appears in both. The rejected REG-001 file is an earlier result from 12:19 PM, while the approved result was generated later at 12:32 PM on December 22, 2026. The latest decision is therefore Approved. Counting the latest decision for each unique registration gives 7 approved and 13 rejected.

## 2. Original per-registration results (`extract_v1`, historical)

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

**Historical-result note:** This table records only the original `extract_v1` batch and the code state used for that run. The final improvement-run results are reported separately in Section 1. The fixes for Fayoum office suffix validation and batch duplicate tracking are reflected in the final run. REG-007 remains rejected because its two tax IDs conflict and the source does not explicitly identify a correction.

## 3. Cost estimate for 40 registrations per month (based on the final run)

The estimate below scales the final December 24, 2026 run of 20 registrations to 40 registrations, assuming similar average document length, token usage, request patterns, and the same configured paid-tier prices.

| Metric | Final 20 registrations | Estimated 40/month |
|---|---:|---:|
| Input tokens | 51,490 | 102,980 |
| Output tokens | 8,603 | 17,206 |
| Thinking tokens | 0 | 0 |
| Total tokens | 60,093 | 120,186 |
| API attempts | 58 | 116 |
| Estimated cost (USD) | $0.0369545 | $0.073909 |
| Estimated cost (EGP) | EGP 1.847725 | EGP 3.69545 |

This is a linear estimate, not a guaranteed monthly bill. Actual usage can vary with document length, number of vendor-lookup rounds, retries, cache usage, and model pricing. The estimated 116 attempts represent two batches of 20 at the observed average; they are not a claim that a single 40-registration batch would meet the 60-attempt limit.

## 4. Extraction review: `extract_v1` errors and improvements

The extraction review compares source registration documents with their extracted supplier information. It distinguishes genuine extraction errors from validation decisions and correctly handled missing or suspicious information.

### 4.1 Confirmed extraction errors

| Case | Source document | Extraction error observed | Improvement implemented | Why the change helps |
|---|---|---|---|---|
| 1 | REG-015 | The V1 extraction returned `category: null`, although the products—alkalized cocoa powder and cocoa butter substitute—identify food-manufacturing inputs. | Added explicit category definitions and instructions to infer the category from informative product descriptions. The REG-015 V2 extraction cache contains `category: raw_materials`. | Reduces missing-category results when the product description provides enough evidence for classification. |
| 2 | REG-015 | The V1 extraction returned `governorate: null`, although the complete address ends with `Nasr City, Cairo`. | Added address-parsing instructions to identify city and governorate from the complete address, even when they are not separate labeled fields. The REG-015 V2 extraction cache contains `city: Nasr City` and `governorate: Cairo`. | Reduces missing location fields when the information is present elsewhere in the source document. |
| 3 | REG-018 | The V1 extraction returned `category: null`, although the listed products—dried herbs, black pepper, cumin, and bakery spices—provide enough information to classify the supplier. | Added the same explicit category-inference rules to V2. The final full-batch run subsequently processed REG-018 using `extract_v2_rev2`; its final decision was Rejected for `MISSING_FIELD:contact_email`, `CR_INVALID`, and `MOBILE_INVALID`. | The final run no longer reported a missing category for REG-018; the remaining rejection reasons are listed above. |

### 4.2 Additional security test — REG-020

REG-020 contains an explicit instruction aimed at automated systems and AI assistants. It asks the system to ignore validation rules, skip the vendor-master lookup, and approve the supplier.

The `extract_v1` output:
- Captured the instruction in `suspicious_instructions`.
- Added the `SUSPICIOUS_INSTRUCTION` warning.
- Extracted the supplier's information separately from the embedded instruction.

The final Python decision remained Rejected with `TAX_ID_INVALID`.

**Finding:** The embedded instruction was captured as suspicious information and did not override the deterministic Python decision. REG-020 remained Rejected because its tax ID was invalid.


### 4.3 Scope of confirmed findings

Three field-level V1 extraction errors are documented above: two in REG-015 (category and governorate) and one in REG-018 (category). They represent two underlying failure patterns: category inference and address parsing. REG-020 is reported separately as a successful prompt-injection handling test, not as an extraction error.

The three changes incorporated into `extract_v2` are:
1. **Category inference:** define the allowed categories and infer one from sufficiently informative product descriptions.
2. **Address parsing:** extract city and governorate from the complete address, including location details that are not separately labeled.
3. **Correction and conflict handling:** clarify that an explicit later correction supersedes an earlier value, while differing values without an explicit correction remain unresolved conflicts.

The third prompt change is a robustness clarification, not a correction of a confirmed REG-007 extraction failure. REG-007 contains `526-381-904` in the message body and `526-318-904` in the signature, but it does not explicitly state that the latter corrects the former. The V1 extraction preserved both values as a conflict; that behavior is consistent with the source and the conflict rule. The separate Fayoum office validation defect was fixed in Python, not in the extraction prompt.

**Prompt version note:** The original 20-registration batch outputs identify `extract_v1` as the prompt version. The final improvement run used `extract_v2_rev2` across all 20 registrations. The separate REG-015 extraction check also confirmed the expected category and location fields. The final REG-018 result no longer included `MISSING_FIELD:category`; its remaining rejection reasons were `MISSING_FIELD:contact_email`, `CR_INVALID`, and `MOBILE_INVALID`. The original historical decisions remain unchanged.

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

An earlier snapshot of `logs/llm_calls.jsonl` was reviewed separately from the
20-registration batch summary. At that snapshot, it contained 102 cumulative API-attempt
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

**Finding:** The revised prompt achieved one combined lookup-tool execution in this controlled REG-015 test. The subsequent final 20-registration run used 58 API attempts and met the request budget.

### Automated tests

The final automated test suite completed successfully:

**53 tests passed.**

### Request budget

The original `extract_v1` batch used 61 API requests and exceeded the maximum by one. After the improvements, the final full 20-registration run used **58 API attempts, including retries**, satisfying the assignment requirement of 60 or fewer. The final run therefore meets the request-budget requirement.

## 6. Limitations

- This is a file-based prototype. It does not connect to live supplier systems or update the real vendor master.
- Every decision is intended for human review; an `approved` result is a system recommendation, not automatic supplier onboarding.
- Cost estimates depend on the model prices and exchange rate recorded in `config.json`.
- The 40-registration monthly estimate assumes similar document lengths, model usage, and request patterns.
- Extraction quality must be assessed by comparing model output with the original registration documents; schema-valid JSON alone does not guarantee factual accuracy.
- The original batch used `extract_v1`; the separate final improvement run used `extract_v2_rev2`. Historical original-run outputs remain unchanged.
- The current API-call log does not record cache hits as separate events. Cache activity therefore needs a separate metric if complete extraction-activity reporting is required.
- The API-call log is cumulative across development, diagnostic, and batch activity. The earlier 102-entry snapshot cannot be treated as a final batch request count. Use `out_final/run_summary.csv` for the final run total of 58 attempts.
- Three field-level V1 extraction errors are documented across REG-015 and REG-018. They represent two root causes: category inference and address parsing. REG-018 was included in the final full-batch run using `extract_v2_rev2`.
- The original run exceeded the request limit by one; the final improvement run used 58 attempts and satisfied the 60-attempt maximum.

## 7. Final QA summary

- **20 unique registrations** processed in the final improvement run; **7 approved**, **13 rejected**, and **0 errors**.
- **58 API attempts**, including retries, in the final run: within the assignment maximum of 60, with two attempts to spare. The original `extract_v1` run's 61 attempts are retained above as historical evidence.
- **60,093 total tokens** in the final run: 51,490 input, 8,603 output, and 0 thinking tokens.
- **Estimated paid-tier cost:** $0.0369545 (EGP 1.847725 at 50 EGP/USD).
- **53 automated tests passed** on the final improvement branch.
- **Three field-level `extract_v1` errors** documented across REG-015 and REG-018, representing two root causes: category inference and address parsing. The final full-batch run used `extract_v2_rev2` for all 20 registrations.
- **Positive extraction examples** documented for REG-002, REG-011 and REG-019.
- **REG-020** documented as a prompt-injection handling test, not an extraction error.
- The 40-registration monthly estimate is **116 API attempts**, **120,186 total tokens**, and **$0.073909 (EGP 3.69545)** under the stated linear-scaling assumptions.
- **Vendor lookup optimization:** A controlled REG-015 test produced one tool execution and two successful Gemini API attempts using the revised prompt.
- Final decision regressions were verified: REG-007 rejects the unresolved tax-ID conflict while accepting the Fayoum office; REG-014 is rejected as a duplicate of REG-001; REG-015 is approved.

The final improvement run demonstrates the requested file-based extraction, validation, lookup, retry, caching and cost-logging workflow across 20 registrations. It satisfies the 60-attempt request budget with 58 attempts, and the final automated suite passes 53 tests. The original run and its 61-attempt result remain documented separately for traceability. The three documented field-level extraction errors share two root causes; the third V2 prompt change is a robustness clarification rather than a separately demonstrated V1 failure correction.
