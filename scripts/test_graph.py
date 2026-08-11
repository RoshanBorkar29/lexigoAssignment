from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.graph.workflow import (
    build_graph,
    MAX_RETRIES,
)
##What is the notice period for termination of the employment agreement?
#What is the population of Mumbai?

def main():

    question = input(
        "Enter a question: "
    ).strip()

    graph = build_graph()

    initial_state = {
        "question": question,
        "search_query": question,
        "retrieval_attempts": 0,
        "max_retries": MAX_RETRIES,
        "documents": [],
        "citations": [],
        "answer": "",
        "evidence_sufficient": False,
    }

    result = graph.invoke(
        initial_state
    )

    print("\n")
    print("=" * 70)
    print("FINAL ANSWER")
    print("=" * 70)

    print(result["answer"])

    print("\n")
    print("=" * 70)
    print("CITATIONS")
    print("=" * 70)

    for citation in result["citations"]:
        print(citation)

    print("\n")
    print("=" * 70)
    print("TRACE")
    print("=" * 70)

    print(
        "Retrieval attempts:",
        result["retrieval_attempts"],
    )

    print(
        "Evidence sufficient:",
        result["evidence_sufficient"],
    )


if __name__ == "__main__":
    main()