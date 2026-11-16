# 07 - Document Processing

## 1. Objective

Discover, download, identify and extract regulatory document content
associated with FDA drug-label records.

## 2. Candidate document source

DailyMed provides Structured Product Label (SPL) information.
Its current API and download behavior must be verified against
official DailyMed documentation during implementation.

## 3. Candidate API patterns

SPL search:

`https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json?drug_name=acetaminophen&pagesize=5`

SPL XML:

`https://dailymed.nlm.nih.gov/dailymed/services/v2/spls/{SET_ID}.xml`

PDF download:

`https://dailymed.nlm.nih.gov/dailymed/downloadpdffile.cfm?setId={SET_ID}`

These are implementation references, not proof that a document
exists for every FDA record. Verify current API behavior before use.

## 4. Product-document matching

- Use available SPL set identifiers where present.
- Do not blindly select the first search result.
- Validate product name, labeler, strength, dosage form and other
  available identifying attributes.
- Preserve one-to-many product/document relationships.
- Record match method and confidence.
- Send ambiguous matches for review.

## 5. Local storage

| Directory | Intended content |
|---|---|
| `data/fda/xml/` | Retrieved SPL XML |
| `data/fda/pdf/` | Retrieved PDF documents |
| `data/fda/logs/` | Download and extraction logs |

PostgreSQL should retain document metadata, identifiers, processing
status and local paths rather than unnecessarily duplicating files.

## 6. Extraction requirements

- XML parsing
- PDF text extraction
- Section identification
- Text normalization
- Language detection where needed
- Extraction error handling
- Source-page or section references
- Document version and update tracking

## 7. Relevant regulatory sections

Potential sections include:
- Boxed warning
- Indications and usage
- Contraindications
- Warnings and precautions
- Adverse reactions
- Drug interactions
- Use in specific populations

Section names and availability vary by document.

## 8. Missing documents

Not every FDA record will have a matching SPL identifier or
downloadable document. Record unavailable, missing and ambiguous
cases explicitly. Do not silently discard them.

## 9. Status

No document discovery, download or extraction implementation has
been created yet.
