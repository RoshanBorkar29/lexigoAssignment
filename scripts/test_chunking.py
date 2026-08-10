from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.ingestion.chunker import chunk_documents
from app.ingestion.loader import load_documents
from app.retrieval.embedding import EmbeddingModel
from app.retrieval.pinecone_store import PineconeStore
from app.llm.genrator import GroqGenerator

def main():
    print("Loading content")
    documents=load_documents()
    print(f"Length of documetns:{len(documents)}")

    

    print("Chunking documetns>>>")

    chunks=chunk_documents(documents)
    print(f"{len(chunks)}")

    print("Create embeddings")
    embedding_model=EmbeddingModel()

    print("Uploading vectors to Pinecone..")
    pinecone_store=PineconeStore()

    for start in range(0,len(chunks),32):
        batch=chunks[start:start+32]
        texts=[
            chunk["text"] for chunk in batch
        ]
        embeddings=embedding_model.embed_documents(
            texts
        )
        vectors=[]
        for chunk,embedding in zip(batch,embeddings):
            vectors.append(
                {
                    "id": chunk["chunk_id"],
                    "values": embedding.tolist(),
                    "metadata": {
                        "source": chunk["source"],
                        "chunk_id": chunk["chunk_id"],
                        "text": chunk["text"],
                    },
                }
            )
        pinecone_store.upsert(vectors)

        print(
            f"Uploaded {min(start + 32, len(chunks))}"
            f"/{len(chunks)} chunks"
        )

        
    print("\n" + "=" * 70)
    print("INGESTION COMPLETE")
    print("=" * 70)

    question=input("Enter a question:").strip()
    pinecone_store=PineconeStore()
    query_vector=embedding_model.embed_query(question)
    
    results=pinecone_store.search(vector=query_vector,top_k=5)
    matches=results["matches"]

    if not matches:
        print("NO result found.")
        return

    # for i, match in enumerate(matches, start=1):

    #     metadata = match["metadata"]

    #     print("=" * 70)

    #     print(f"Result #{i}")
    #     print(f"Score: {match['score']:.4f}")
    #     print(f"Source: {metadata['source']}")
    #     print(f"Chunk ID: {metadata['chunk_id']}")

    #     print("\nText:")
    #     print(metadata["text"])
    generator=GroqGenerator()
    answer=generator.generate_answer(
        question=question,
        documents=matches,
    )
    print(answer)
    for match in matches:

        metadata = match["metadata"]

        print(
            f"- {metadata['source']} "
            f"({metadata['chunk_id']}) "
            f"score={match['score']:.4f}"
        )



if __name__=="__main__":
    main()