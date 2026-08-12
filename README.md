# 1. Project Overview
A grounded document Q&A HTTP API over the provided fictional legal-style corpus. Answers are produced only from the indexed corpus; when the corpus lacks necessary information the API refuses (does not hallucinate). Responses include source/chunk citations.

# 2. Tech Stack
- Python
- FastAPI
- LangGraph
- Pinecone
- Groq
- HuggingFace / sentence-transformers embeddings

# 3. Architecture
Documents → Chunking → Embeddings → Pinecone

Question → FastAPI `POST /ask` → LangGraph → Pinecone retrieval → Evidence check →
- Good → Generate answer + citations
- Bad → Reformulate → Retrieve again
→ Max retry (loop limit) → Refuse

Maximum retry/loop limit: 2 (see `app/graph/workflow.py` `MAX_RETRIES`).

# 4. Setup
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

# 5. Environment Variables
Required variables (create a local `.env`; do NOT commit it):
- `PINECONE_API_KEY`
- `PINECONE_INDEX_NAME`
- `GROQ_API_KEY`
- `LLM_MODEL`
Optional:
- `EMBEDDING_MODEL` (default: `sentence-transformers/all-MiniLM-L6-v2`)

Create a local `.env` with the variables above; never commit secrets.

# 6. Pinecone Setup
- Required index dimension: 384
- Metric: `cosine`
- Index name env var: `PINECONE_INDEX_NAME`
- Namespace: `legal-docs` (used by the app)
- Re-running ingestion: vectors are upserted (will overwrite/update entries with the same `chunk_id`).

See `scripts/setup_pinecone.py` for index creation logic.

# 7. Ingest
Exact command (from this repository):
```bash
python scripts/test_chunking.py
```
This pipeline: documents → chunks → embeddings → upsert into Pinecone with chunk metadata.

# 8. Run API
Start the API:
```bash
uvicorn app.main:app --reload
```
Swagger UI: http://127.0.0.1:8000/docs

# Quickstart (easy steps)
1. Create & activate virtual env and install:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
2. Create a local `.env` with `PINECONE_API_KEY`, `PINECONE_INDEX_NAME`, `GROQ_API_KEY`, `LLM_MODEL`.
3. (Optional) Create the Pinecone index if you haven't: `python scripts/setup_pinecone.py`
4. Ingest the corpus:
```bash
python scripts/test_chunking.py
```
5. Start the API:
```bash
uvicorn app.main:app --reload
```
6. Query via curl or open `http://127.0.0.1:8000/docs` and use the `/ask` endpoint.

# 9. Ask Example
curl example:
```bash
curl -s -X POST "http://127.0.0.1:8000/ask" -H "Content-Type: application/json" \
	-d '{"question":"What notice period applies when Bluecrest or Priya Nambiar ends the employment agreement?"}'
```

Example JSON response (short):
```json
{
	"question": "What notice period applies when Bluecrest or Priya Nambiar ends the employment agreement?",
	"answer": "A 60 days written notice period applies; during the notice the employee must hand over laptops, badges, and source code access.",
	"citations": [
		{ "source": "02_employment_agreement_excerpt.md", "chunk_id": "02_employment_agreement_excerpt_000", "score": 0.7586 }
	],
	"trace": { "retrieval_attempts": 1, "evidence_sufficient": true }
}
```
You can use the Swagger UI at `/docs` instead of `curl`.

# 10. Evaluation
- Uses `eval/sample_test.json` (Legixo sample test cases).
- 19 test cases are evaluated.
- Current reported result: 17/19 (89.47%).
- Results are written to `eval/evaluation_results.json` (the repository contains this file).

Run the evaluator:
```bash
python scripts/evaluate.py
```

# 11. LangGraph
Very short: see `docs/langgraph.md`.
Nodes and flows:
- `retrieve` → `check_evidence` → `generate`
- `check_evidence` → `reformulate` → `retrieve` (retry loop)
Refusal after the retry limit.

# 12. Repository Structure
- app/
- corpus/
- eval/
- scripts/
- docs/
- .env (local; do not commit)
- requirements.txt
- README.md

# 13. Demo
Demo video: https://drive.google.com/file/d/1zVonFvt7k25daNfny29ekKNhMO12qbKd/view?usp=drive_link

The video should demonstrate:
- ingest
- start API
- POST `/ask`
- good answers with citations
- one out-of-corpus question (refusal)
- LangGraph flow

# 14. Assignment Checklist
- [x] Python
- [x] LangGraph StateGraph workflow
- [x] Pinecone vector index
- [x] Document ingestion/chunking/embeddings
- [x] Source + chunk metadata
- [x] Evidence-check branch
- [x] Bounded retry
- [x] Grounded answer + citations
- [x] FastAPI POST /ask
- [x] Out-of-corpus refusal
- [x] Evaluation/self-test
- [x] LangGraph documentation
- [X] 5–10 minute demo video
- [X] GitHub repository link

# 15.Retrieval Retry Behavior
-In our current testing, the provided test questions were answered successfully on the first retrieval attempt in most/all cases, because the initial Pinecone results contained sufficient evidence.
-If the first retrieval does not provide sufficient evidence, the LangGraph automatically follows the retry branch: it reformulates the query and performs retrieval again.
-The retry is bounded. If sufficient evidence still cannot be found after the allowed attempts, the system returns a grounded refusal instead of generating an unsupported answer.