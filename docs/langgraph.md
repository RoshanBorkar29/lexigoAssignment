# LangGraph Map

## Purpose

LangGraph controls the Q&A execution flow. It makes retrieval, evidence checking, query reformulation, answer generation, and refusal explicit as separate graph nodes.

## State

The graph state carries:

- `question`
- `search_query`
- `documents`
- `relevant_documents`
- `answer`
- `citations`
- `evidence_sufficient`
- `evidence_reason`
- `retrieval_attempts`
- `max_retries`

## Nodes

### 1. retrieve

Embeds the current search query and searches Pinecone.

Output:

```text
documents
retrieval_attempts
```

### 2. check_evidence

Uses Groq to determine whether the retrieved chunks contain enough evidence and identifies the chunks that directly support the answer.

Output:

```text
evidence_sufficient
relevant_documents
```

### 3. reformulate

If evidence is insufficient and retries remain, Groq rewrites the search query using the original question and previously retrieved context.

### 4. generate

Uses only the relevant evidence chunks to generate the final grounded answer and create citations.

### 5. refuse

If evidence remains insufficient after the retry limit, returns a not-found response and no citations.

## Graph

```text
START
  |
  v
retrieve
  |
  v
check_evidence
  |
  +----------------------+
  |                      |
  | sufficient           | insufficient
  v                      v
generate              route decision
  |                      |
  v                 +----+----+
 END                 |         |
                     | retries |
                     | remain  | limit reached
                     v         v
                reformulate   refuse
                     |         |
                     v         v
                  retrieve    END
```

## Retry Limit

The graph uses:

```python
MAX_RETRIES = 2
```

Therefore the workflow cannot loop indefinitely.

## Citation Flow

Pinecone may return multiple candidate chunks, but the system does not automatically cite all retrieved chunks.

```text
Pinecone candidates
        |
        v
Evidence check
        |
        v
Relevant chunks
        |
        +------> Answer generation
        |
        +------> Citations
```

This keeps citations tied to the evidence used for the answer.
