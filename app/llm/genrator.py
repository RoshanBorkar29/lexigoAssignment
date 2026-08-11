import os

from dotenv import load_dotenv
from groq import Groq


load_dotenv()


class GroqGenerator:

    def __init__(self):

        api_key = os.getenv("GROQ_API_KEY")
        model = os.getenv("LLM_MODEL")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is missing from .env"
            )

        if not model:
            raise ValueError(
                "LLM_MODEL is missing from .env"
            )

        self.client = Groq(
            api_key=api_key
        )

        self.model = model

    def generate_answer(
        self,
        question: str,
        documents: list,
    ):

        context_parts = []

        for i, document in enumerate(documents):

            metadata = document["metadata"]

            context_parts.append(
                f"""
SOURCE: {metadata["source"]}
CHUNK_ID: {metadata["chunk_id"]}

CONTENT:
{metadata["text"]}
"""
            )

        context = "\n\n".join(context_parts)

        prompt = f"""
You are a grounded document question-answering assistant.

Answer the user's question using ONLY the provided
document excerpts.

QUESTION:
{question}

DOCUMENT EXCERPTS:
{context}

STRICT RULES:

1. Use only information explicitly stated in the
   provided document excerpts.

2. Answer every part of the user's question.

3. Include all directly relevant facts needed to
   completely answer the question.

4. Do not omit an important supporting fact merely
   to make the answer shorter.

5. Do not add outside knowledge or assumptions.

6. If the documents do not contain enough information
   to answer the question, say:
   "I cannot find this information in the provided documents."

7. Do not invent names, dates, amounts, penalties,
   outcomes, or other facts.

8. Keep the answer concise, but complete.

9. If the question asks "what happened", include the
   relevant event or dispute described in the documents.

10. If the question asks multiple things, answer each
    part explicitly.

Return ONLY the answer. Do not include citations,
source names, or commentary about the retrieval process.
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a grounded document "
                        "question-answering assistant."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0,
        )

        return response.choices[0].message.content.strip()

    def check_evidence(
    self,
    question: str,
    documents: list,
):
   
        context_parts = []

        for i, document in enumerate(documents):

            metadata = document["metadata"]

            context_parts.append(
                f"""
    DOCUMENT_INDEX: {i}
    SOURCE: {metadata["source"]}
    CHUNK_ID: {metadata["chunk_id"]}

    CONTENT:
    {metadata["text"]}
    """
            )

        context = "\n\n".join(context_parts)

        prompt = f"""
    You are an evidence evaluator for a document
    question-answering system.

    The system retrieved several candidate document chunks.

    Your job is to determine:

    1. Whether the retrieved chunks contain enough
    information to answer the question.
    2. Which specific chunks contain evidence relevant
    to answering the question.

    QUESTION:
    {question}

    RETRIEVED DOCUMENTS:

    {context}

    Rules:

    - Use ONLY the retrieved documents.
    - Do not use outside knowledge.
    - A chunk is relevant only if its content directly
    supports an answer to the question.
    - Do not select chunks merely because they are from
    the same document.
    - If multiple chunks contain different facts needed
    to answer the question, select all necessary chunks.
    - If the answer cannot be supported by the retrieved
    chunks, mark the evidence as insufficient.

    Return ONLY valid JSON in this exact structure:

    {{
        "sufficient": true,
        "relevant_indices": [0, 2]
    }}

    OR:

    {{
        "sufficient": false,
        "relevant_indices": []
    }}

    Do not include markdown.
    Do not include explanations outside the JSON.
    """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0,
        )

        raw_result = (
            response
            .choices[0]
            .message
            .content
            .strip()
        )

        import json

        try:

            result = json.loads(raw_result)

        except json.JSONDecodeError:

            return {
                "sufficient": False,
                "relevant_indices": [],
            }

        sufficient = bool(
            result.get("sufficient", False)
        )

        relevant_indices = result.get(
            "relevant_indices",
            [],
        )

        relevant_documents = []

        for index in relevant_indices:

            if (
                isinstance(index, int)
                and 0 <= index < len(documents)
            ):
                relevant_documents.append(
                    documents[index]
                )

        # Don't allow "sufficient" without evidence.
        if sufficient and not relevant_documents:

            sufficient = False

        return {
            "sufficient": sufficient,
            "relevant_documents": relevant_documents,
        }