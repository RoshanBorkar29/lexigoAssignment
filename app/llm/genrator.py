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
You are a document question-answering assistant.

Answer the user's question ONLY using the provided
document excerpts.

STRICT RULES:

1. Do not use outside knowledge.
2. Do not invent facts.
3. Do not make assumptions that are not supported by
   the documents.
4. If the answer cannot be found in the provided
   documents, say exactly:

"I cannot find this information in the provided documents."

5. Keep the answer concise and factual.
6. Do not create or invent citation IDs.
7. The source and chunk IDs provided in the context
   are the only valid evidence.

DOCUMENT EXCERPTS:

{context}

USER QUESTION:

{question}

ANSWER:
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

        for document in documents:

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
You are an evidence evaluator for a document
question-answering system.

Determine whether the provided document excerpts
contain enough information to answer the user's
question.

QUESTION:
{question}

DOCUMENT EXCERPTS:
{context}

Return ONLY one of these two values:

SUFFICIENT

or

INSUFFICIENT

Return SUFFICIENT only when the documents contain
direct factual evidence needed to answer the question.

Return INSUFFICIENT when:
- the documents are unrelated,
- the requested fact is missing,
- the documents only contain partial information,
- or the answer would require outside knowledge.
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

        result = (
            response
            .choices[0]
            .message
            .content
            .strip()
            .upper()
        )

        return result == "SUFFICIENT"