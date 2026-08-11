import os

from app.retrieval.embedding import EmbeddingModel
from app.retrieval.pinecone_store import PineconeStore
from app.llm.genrator import GroqGenerator


embedding_model = EmbeddingModel()
pinecone_store = PineconeStore()
generator = GroqGenerator()


def retrieve_node(state):
    question=state["question"]
    search_query=state.get("search_query",question,)
    attempts=state.get("retrieval_attempts",0,)
    print(
        f"\n[RETRIEVE] Query: {search_query}"
    )
    query_vector=embedding_model.embed_query(search_query)
    top_k=5
    results=pinecone_store.search(vector=query_vector,top_k=top_k)
    documents=results["matches"]
    print(
        f"[RETRIEVE] Found {len(documents)} chunks"
    )
    return{
        "documents":documents,
        "retrieval_attempts":attempts+1,

    }

def check_evidence_node(state):
    question=state["question"]
    documents=state["documents"]
    print(
        "[CHECK] Evaluating retrieved evidence..."
    )
    sufficient=generator.check_evidence(
        question=question,
        documents=documents,
    )
    print(
        f"[CHECK] Evidence sufficient: {sufficient}"
    )

    return {
        "evidence_sufficient": sufficient,
    }


def reformulate_query_node(state):
    question = state["question"]
    documents = state["documents"]

    print(
        "[REFORMULATE] Creating improved search query..."
    )

    context = "\n\n".join(
        document["metadata"]["text"]
        for document in documents
    )

    prompt = f"""
Rewrite the user's question into a better search
query for a document retrieval system.

Original question:
{question}

Previously retrieved context:
{context}

Return ONLY the improved search query.
Do not answer the question.
"""

    response = generator.client.chat.completions.create(
        model=generator.model,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        temperature=0,
    )

    improved_query = (
        response
        .choices[0]
        .message
        .content
        .strip()
    )

    print(
        f"[REFORMULATE] New query: {improved_query}"
    )

    return {
        "search_query": improved_query,
    }


def generate_answer_node(state):

    question = state["question"]
    documents = state["documents"]

    print(
        "[GENERATE] Generating grounded answer..."
    )

    answer = generator.generate_answer(
        question=question,
        documents=documents,
    )

    citations = []

    for document in documents:

        metadata = document["metadata"]

        citations.append(
            {
                "source": metadata["source"],
                "chunk_id": metadata["chunk_id"],
                "score": document["score"],
            }
        )

    return {
        "answer": answer,
        "citations": citations,
    }


def generate_refusal_node(state):

    print(
        "[REFUSAL] Evidence remained insufficient."
    )

    return {
        "answer": (
            "I cannot find this information "
            "in the provided documents."
        ),
        "citations": [],
    }   

def route_after_evidence_check(state):

    if state["evidence_sufficient"]:
        return "generate"

    attempts = state["retrieval_attempts"]
    max_retries = state["max_retries"]

    if attempts >= max_retries:
        return "refuse"

    return "retry"