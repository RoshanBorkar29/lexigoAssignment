from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="Question to ask about the document corpus",
    )


class Citation(BaseModel):
    source: str
    chunk_id: str
    score: float


class Trace(BaseModel):
    retrieval_attempts: int
    evidence_sufficient: bool


class AskResponse(BaseModel):
    question: str
    answer: str
    citations: list[Citation]
    trace: Trace