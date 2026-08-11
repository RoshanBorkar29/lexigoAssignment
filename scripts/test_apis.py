import os

from scripts._bootstrap import ensure_repo_root_on_path

ensure_repo_root_on_path()

from dotenv import load_dotenv
from groq import Groq
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer


load_dotenv()


def test_environment():
    print("Checking environment variables...")

    required = [
        "GROQ_API_KEY",
        "PINECONE_API_KEY",
        "PINECONE_INDEX_NAME",
    ]

    for key in required:
        value = os.getenv(key)

        if not value:
            raise ValueError(f"Missing environment variable: {key}")

        print(f"✓ {key} found")


def test_groq():
    print("\nTesting Groq...")

    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    response = client.chat.completions.create(
        model=os.getenv("LLM_MODEL"),
        messages=[
            {
                "role": "user",
                "content": "Reply with exactly: Groq connection successful."
            }
        ],
        temperature=0,
    )

    print("✓ Groq response:")
    print(response.choices[0].message.content)


def test_pinecone():
    print("\nTesting Pinecone...")

    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

    indexes = pc.list_indexes()

    print("✓ Pinecone connection successful")
    print("Available indexes:")

    for index in indexes:
        print(f"  - {index['name']}")


def test_embeddings():
    print("\nTesting embedding model...")

    model_name = os.getenv("EMBEDDING_MODEL")

    model = SentenceTransformer(model_name)

    vector = model.encode(
        "This is a test document."
    )

    print("✓ Embedding model loaded")
    print(f"Embedding dimension: {len(vector)}")


if __name__ == "__main__":
    test_environment()
    test_groq()
    test_pinecone()
    test_embeddings()

    print("\n==============================")
    print("All connection tests passed!")
    print("==============================")