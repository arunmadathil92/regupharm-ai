# 09 - AI Application

## 1. Objective

Provide a natural-language interface to structured FDA information
and retrieved regulatory document evidence.

## 2. Initial model provider

OpenAI API is the initial candidate provider.

Important: ChatGPT subscription access is separate from API billing.
API requests may incur additional charges. Do not assume API access
or credits are included with a ChatGPT plan.

## 3. Planned architecture

User question
→ intent and query interpretation
→ validated search plan
→ structured database tools and/or document retriever
→ evidence assembly
→ response generation
→ answer and source references

## 4. Safe database access

The language model must not execute arbitrary generated SQL.

Instead:
- Define approved query functions.
- Use parameterized SQL.
- Validate input values and filters.
- Restrict database permissions.
- Return only necessary data.
- Log query execution and failures.

## 5. LangChain and LangGraph

LangChain is a candidate for model, prompt, tool and retriever
integrations.

Begin with a simple controlled retrieval workflow. Introduce
LangGraph later if conditional, stateful, multi-step execution,
retries or validation workflows justify the added complexity.

## 6. User experience

Answers should adapt to the question. If the user asks for medicine
names only, do not return unnecessary long explanations.

When evidence is requested, show document identifiers and relevant
sections.

## 7. Interface

Streamlit is a candidate for the initial user interface.
The framework and deployment approach remain subject to review.

## 8. Failure handling

The application should handle:
- No matching records
- Missing documents
- Ambiguous product identity
- Conflicting evidence
- API failure
- Database failure
- Model timeout
- Invalid user filters

## 9. Status

No AI model integration, agent workflow or UI has been implemented.


## 10. Current local model setup (2026-12-12)

The local prototype uses Ollama:
- `embeddinggemma` creates query and document embeddings (768 dimensions).
- `qwen3:1.7b` generates answers from retrieved evidence.
- PostgreSQL with pgvector stores and searches document-chunk embeddings.
- The answer workflow cites retrieved DailyMed passages and abstains when supplied evidence does not answer the question.

This is a local learning prototype. A public API, user interface, hosted model provider and deployment are not implemented. Airflow is deferred until the manual ETL pipeline is ready.
