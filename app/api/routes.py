from fastapi import APIRouter,HTTPException

from app.graph.workflow import(
    build_graph,MAX_RETRIES,
)

from app.schemas import(
    AskRequest,
    AskResponse,
    Citation,
    Trace,
)
router=APIRouter()
graph=build_graph()

@router.post("/ask",response_model=AskResponse)
def ask_question(request:AskRequest):
    question=request.question.strip()
    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    initial_state={
         "question": question,
        "search_query": question,
        "retrieval_attempts": 0,
        "max_retries": MAX_RETRIES,
        "documents": [],
        "citations": [],
        "answer": "",
        "evidence_sufficient": False,
    }

    try:
        result=graph.invoke(initial_state)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Failed to process the question!!",
        )from exc

    citations=[
        Citation(
            source=citation["source"],
            chunk_id=citation["chunk_id"],
            score=citation["score"],

        )for citation in result.get("citations",[])
    ]
    trace=Trace(
        retrieval_attempts=result.get("retrieval_attempts",0),
        evidence_sufficient=result.get("evidence_sufficient",False),

    )
    return AskResponse(
        question=question,
        answer=result.get("answer",""),
        citations=citations,
        trace=trace,
    )
    
