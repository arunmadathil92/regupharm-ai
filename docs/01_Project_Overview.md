# 01 - Project Overview

## 1. Vision

ReguPharm AI is an independently developed pharmaceutical regulatory
intelligence assistant. It will use public regulatory information,
structured database retrieval and document-based evidence to answer
natural-language questions.

## 2. Example questions

- Give me available medicines for fever and identify any restrictions
  found in the available regulatory information.
- Give me the names of medicines that have restrictions.
- Find the relevant warnings and precautions for a selected medicine.
- Show the regulatory document and section supporting an answer.

These are intended use cases. They are not claims of existing
application functionality.

## 3. Initial scope

FDA is the first regulatory source.

The initial implementation will focus on:
- Drug-label data available through openFDA.
- Related Structured Product Label (SPL) documents where discoverable.
- Product and document identity matching.
- Structured extraction of warnings, contraindications and other
  relevant regulatory information.
- Evidence-based natural-language retrieval.

EMA may be considered after the FDA workflow is validated.

## 4. Functional principles

- Search structured records using validated database functions.
- Retrieve document evidence using controlled retrieval tools.
- Return only the information requested.
- Distinguish source facts from generated explanations.
- Include document identifiers and relevant source sections.
- Clearly report when evidence is missing or ambiguous.

## 5. Safety and limitations

This is a research and information-retrieval project, not a diagnostic
or prescribing system. It must not replace professional medical
judgment or official regulatory sources.

The application must not invent regulatory restrictions or infer
that a medicine is safe merely because no restriction was retrieved.

## 6. Independent development

The project must use independently written code, original schemas,
publicly accessible sources and independently designed workflows.
No former-employer confidential material, source code, internal
documents or proprietary data may be used.

## 7. Out of scope initially

- Complete EMA ingestion.
- Clinical diagnosis or treatment recommendations.
- Autonomous arbitrary SQL execution by an LLM.
- Unverified claims of regulatory completeness.
- Production deployment before testing and security review.
