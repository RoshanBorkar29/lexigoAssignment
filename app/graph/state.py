from typing import Any, Dict, List, TypedDict


class GraphState(TypedDict, total=False):
    question: str
    search_query: str
    documents: List[Dict[str, Any]]
    relevant_documents: List[Dict[str, Any]]
    answer: str
    citations: List[Dict[str, Any]]
    evidence_sufficient: bool
    evidence_reason: str
    retrieval_attempts: int
    max_retries: int


