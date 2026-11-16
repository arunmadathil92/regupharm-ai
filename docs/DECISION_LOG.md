# Architecture Decision Log

Decisions are recorded with status. Proposed decisions must not be
treated as implemented functionality.

## DEC-001 - Independent project
Decision: Develop ReguPharm AI independently using public regulatory
sources and original implementation.
Status: Confirmed.

## DEC-002 - Project name
Decision: ReguPharm AI.
Repository directory: `regupharm-ai`.
Status: Confirmed; trademark/domain clearance not yet checked.

## DEC-003 - Initial regulatory scope
Decision: FDA first. EMA may be considered later.
Status: Confirmed.

## DEC-004 - Database isolation
Decision: Use a separate project database named `reg_intel_v2`.
Existing `reg_intel` must remain untouched.
Status: Planned; database not created.

## DEC-005 - Local document storage
Decision: Store downloaded XML and PDF files locally during
development; store metadata and paths in PostgreSQL.
Status: Planned.

## DEC-006 - Structured retrieval safety
Decision: Use approved parameterized database functions. Do not allow
the LLM to execute arbitrary SQL.
Status: Architectural decision.

## DEC-007 - RAG
Decision: Use PostgreSQL with pgvector as the initial vector-store
candidate.
Status: Pending compatibility verification.

## DEC-008 - AI provider
Decision: OpenAI API is the initial candidate.
API billing is separate from ChatGPT subscription access.
Status: Planned.

## DEC-009 - Orchestration
Decision: Start with simple LangChain integrations; introduce
LangGraph when multi-step stateful workflows are needed.
Status: Planned.

## DEC-010 - Deployment
Decision: Public GitHub and suitable free-tier hosting are targets,
subject to security and IP review.
Status: Planned.

## DEC-011 - Documentation
Decision: Document planned and completed folders, dependencies,
versions, commands, configurations, tests, issues and deployment.
Status: Confirmed.
