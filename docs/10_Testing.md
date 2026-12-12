# 10 - Testing

## 1. Objective

Validate correctness, reliability, security and reproducibility
before deployment.

## 2. Planned test levels

| Test type | Purpose |
|---|---|
| Unit | Test individual parsing and validation functions |
| Integration | Test API, database and document workflows |
| Data quality | Validate keys, counts and relationships |
| Regression | Detect previously fixed defects |
| Retrieval | Evaluate relevant document retrieval |
| Answer quality | Evaluate evidence-grounded answers |
| Security | Check secrets, permissions and input validation |
| Deployment | Verify startup, health and recovery |

## 3. FDA ingestion tests

- API response parsing
- Pagination
- HTTP errors and retry behavior
- Duplicate records
- Idempotent re-runs
- Null and malformed fields
- Source-to-target counts

## 4. Document tests

- SPL matching
- Incorrect or ambiguous matches
- XML parsing
- PDF extraction
- Missing documents
- Empty or corrupt files
- Section extraction
- Document version changes

## 5. Database tests

- Constraints and indexes
- Referential integrity
- Safe parameterized queries
- Permissions
- Batch audit
- Transaction rollback behavior

## 6. RAG and AI tests

- Relevant passage retrieval
- Correct product association
- Citation accuracy
- Unsupported-answer detection
- Conflicting evidence
- No-evidence responses
- Output relevance to the question

## 7. Test records

For each test, record:
- Test ID and objective
- Input and setup
- Expected result
- Actual result
- Pass/fail
- Defect reference
- Resolution and retest

## 8. Status

No automated tests have been implemented or executed yet.


## 9. Current evaluation status (2026-12-12)

The project has a saved RAG evaluation runner and JSON cases at `data/evaluation/rag_cases.json`. The latest recorded run covered 8 cases. Required phrase checks, expected-section checks where applicable, citations, and the patient-specific no-evidence abstention were reviewed and passed.

The runner reports checks for human review; this result is not a comprehensive quality or safety guarantee. Broader cases for other drugs and question types are deferred.
