# 08 - RAG Implementation

## 1. Objective

Build retrieval-augmented generation over processed regulatory
documents, with source-grounded evidence.

## 2. Planned flow

Document
→ extraction
→ section-aware cleaning
→ chunking
→ embeddings
→ vector storage
→ similarity retrieval
→ evidence validation
→ answer generation

## 3. Embeddings

`text-embedding-3-small` is a candidate embedding model.
The final model, dimensions, cost and compatibility must be reviewed
and recorded before implementation.

## 4. Vector storage

PostgreSQL with pgvector is the planned initial vector store.
Extension availability, index strategy and performance must be
tested on the selected server.

## 5. Chunk metadata

Each chunk should retain enough information to identify:
- Source document
- SPL set identifier, where available
- Product mapping
- Document version/date
- Section name
- Page or source location where available
- Chunk sequence
- Extraction version

## 6. Structured retrieval and RAG

Structured product and regulatory queries should use validated
database functions and parameterized SQL.

RAG should retrieve relevant document passages. The application
should combine structured facts and document evidence where
appropriate.

## 7. Restriction extraction

A planned enhancement is to identify regulatory restriction-related
content during document processing and store normalized findings
with document and section references.

Candidate categories include contraindications, warnings,
precautions and other explicitly supported restrictions.

Do not treat a generated classification as authoritative without
source evidence and validation.

## 8. Grounding and evaluation

- Provide source document references.
- Preserve relevant section context.
- Avoid unsupported conclusions.
- Report missing evidence.
- Evaluate retrieval precision and recall.
- Test ambiguous and contradictory source cases.

## 9. Status

No embeddings, vector tables, retrieval pipeline or RAG workflow
have been implemented yet.


## 10. Current implementation status (2026-12-12)

The initial RAG workflow is implemented locally:
- DailyMed XML sections are stored in the document schema and split into chunks.
- Chunk embeddings use local Ollama `embeddinggemma` (768 dimensions), stored in PostgreSQL with pgvector.
- Search combines vector similarity and keyword retrieval, removes duplicate passages, and focuses the evidence before generation.
- Local Ollama `qwen3:1.7b` generates concise answers from supplied evidence.
- Answers cite retrieved DailyMed sources. Structured product/NDC lookup is also available through database-backed search.

The latest recorded evaluation covered 8 cases and passed its required phrase and citation checks, including a no-evidence abstention case. This is an early, manually reviewed set, not a production-readiness claim. Additional drugs and question types are deferred. Airflow remains deferred until the manual ETL steps are ready.
