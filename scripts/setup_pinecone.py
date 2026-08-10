import os
from dotenv import load_dotenv
from pinecone import Pinecone,ServerlessSpec

load_dotenv()

PINECONE_API_KEY=os.getenv("PINECONE_API_KEY")
INDEX_NAME=os.getenv("PINECONE_INDEX_NAME")

EMBEDDING_DIMENSION=384

def create_index():
    if not PINECONE_API_KEY:
        raise ValueError("PINECONE_API_KEY is missing from .env")
    if not INDEX_NAME:
        raise ValueError("PINECONE_INDEX_NAME is missing from .env")

    pc=Pinecone(PINECONE_API_KEY)
    existing_indexes=pc.list_indexes().names()
    if INDEX_NAME in existing_indexes:
        print(f"Index '{INDEX_NAME}' already exists.")
        return
    print(f"Creating pinecone index:{INDEX_NAME}")
    pc.create_index(name=INDEX_NAME,dimension=EMBEDDING_DIMENSION,metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region="us-east-1",
                    ),)
    print(f"Index '{INDEX_NAME} created successfully.")


if __name__=="__main__":
    create_index()