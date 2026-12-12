"""Run the saved RAG evaluation cases sequentially."""

from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.search_dailymed import (
    deduplicate_chunks,
    focus_rows,
    generate_answer,
    retrieve_chunks,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVALUATION_FILE = PROJECT_ROOT / "data" / "evaluation" / "rag_cases.json"

CANDIDATE_LIMIT = 20
RESULT_LIMIT = 5

ABSTENTION_HINTS = (
    "not provided",
    "not available",
    "does not contain",
    "do not contain",
    "does not provide information",
    "does not provide any information",
    "not specified",
    "not in the sources",
    "cannot determine",
    "can't determine",
    "insufficient information",
)


def normalize(text: str) -> str:
    """Normalize text for simple, case-insensitive phrase checks."""
    return re.sub(r"\s+", " ", text).strip().casefold()


def phrase_alternatives(item: str | list[str]) -> list[str]:
    """Return one or more acceptable phrases for a checklist item."""
    if isinstance(item, str):
        return [item]

    if isinstance(item, list) and all(
        isinstance(value, str) for value in item
    ):
        return item

    raise ValueError(
        "Each checklist item must be a string or a list of strings."
    )


def check_phrases(
    answer: str,
    checklist: list[str | list[str]],
    label: str,
) -> None:
    """Print whether each checklist item has a matching phrase."""
    normalized_answer = normalize(answer)

    for item in checklist:
        alternatives = phrase_alternatives(item)
        found_phrases = [
            phrase
            for phrase in alternatives
            if normalize(phrase) in normalized_answer
        ]

        found = bool(found_phrases)
        display_phrases = " OR ".join(alternatives)

        if label == "must_not_claim":
            status = "FOUND (avoid)" if found else "NOT FOUND (avoid)"
        else:
            status = "FOUND" if found else "NOT FOUND"

        print(f"  {status}: {display_phrases}")


def load_cases() -> list[dict]:
    """Load evaluation cases from the JSON file."""
    if not EVALUATION_FILE.exists():
        raise FileNotFoundError(
            f"Evaluation file not found: {EVALUATION_FILE}"
        )

    with EVALUATION_FILE.open(encoding="utf-8") as file:
        cases = json.load(file)

    if not isinstance(cases, list):
        raise ValueError("The evaluation JSON must contain a list of cases.")

    return cases


def run_case(case: dict) -> None:
    """Run one case and print its results for human review."""
    case_id = case["id"]
    query = case["query"]
    expected_sections = set(case.get("expected_section_codes", []))

    print("\n" + "=" * 78)
    print(f"Case: {case_id}")
    print(f"Question: {query}")
    print(f"Expected answerable: {case.get('answerable')}")

    candidates = retrieve_chunks(query, CANDIDATE_LIMIT)
    rows = deduplicate_chunks(candidates, RESULT_LIMIT)
    rows = focus_rows(query, rows)
    rows = deduplicate_chunks(rows, RESULT_LIMIT)

    retrieved_sections = {row[3] for row in rows}
    section_hit = bool(expected_sections & retrieved_sections)

    print(f"Candidates returned: {len(candidates)}")
    print(f"Unique focused chunks passed to the LLM: {len(rows)}")
    print(f"Expected sections: {sorted(expected_sections)}")
    print(f"Retrieved sections: {sorted(retrieved_sections)}")
    print(f"Expected section retrieved: {'yes' if section_hit else 'no'}")

    if not rows:
        print("Answer: No matching focused source chunks were retrieved.")
        return

    print("\nFocused sources passed to the LLM:")
    for number, row in enumerate(rows, start=1):
        chunk_sk, spl_set_id, version, section_code, title, score, text = row
        print(
            f"[S{number}] {section_code} {title}; "
            f"SPL {spl_set_id}, version {version}, "
            f"chunk {chunk_sk}, vector similarity {score:.4f}"
        )
        print(f"  Focused text: {text}")

    answer = generate_answer(query, rows)
    normalized_answer = normalize(answer)

    print("\nGenerated answer:")
    print(answer)

    print("\nChecklist checks (a list of phrases means any may match):")
    check_phrases(
        answer,
        case.get("must_include", []),
        "must_include",
    )
    check_phrases(
        answer,
        case.get("must_not_claim", []),
        "must_not_claim",
    )

    cited_numbers = {
        int(number)
        for number in re.findall(r"\[S(\d+)\]", answer)
    }
    valid_citations = {
        number
        for number in cited_numbers
        if 1 <= number <= len(rows)
    }

    print(f"\nCitation labels found: {sorted(cited_numbers)}")
    print(f"Citations pointing to retrieved sources: {sorted(valid_citations)}")

    if case.get("answerable") is False:
        abstention_detected = any(
            normalize(hint) in normalized_answer
            for hint in ABSTENTION_HINTS
        )
        print(
            "Simple abstention phrase check: "
            f"{'detected' if abstention_detected else 'not detected'}"
        )


def main() -> None:
    cases = load_cases()
    print(f"Evaluation file: {EVALUATION_FILE}")
    print(f"Cases loaded: {len(cases)}")

    for case in cases:
        try:
            run_case(case)
        except Exception as error:
            print(f"\nCase {case.get('id', '<unknown>')} failed: {error}")

    print("\n" + "=" * 78)
    print(
        "Evaluation run finished. Review each answer and citation "
        "against its source."
    )


if __name__ == "__main__":
    main()