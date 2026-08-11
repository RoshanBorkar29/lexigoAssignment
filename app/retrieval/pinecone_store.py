import os

from dotenv import load_dotenv
from pinecone import Pinecone


load_dotenv()


class PineconeStore:

    def __init__(self):
        api_key = os.getenv("PINECONE_API_KEY")
        index_name = os.getenv("PINECONE_INDEX_NAME")

        if not api_key:
            raise ValueError("PINECONE_API_KEY is missing")

        if not index_name:
            raise ValueError("PINECONE_INDEX_NAME is missing")

        self.pc = Pinecone(api_key=api_key)
        self.index = self.pc.Index(index_name)

        self.namespace = "legal-docs"

    def upsert(self, vectors):
        """
        Insert or update vectors in Pinecone.
        """

        self.index.upsert(
            vectors=vectors,
            namespace=self.namespace,
        )

    def search(self, vector, top_k=5):
        """
        Search Pinecone for the most similar chunks.
        """

        return self.index.query(
            vector=vector.tolist(),
            top_k=top_k,
            include_metadata=True,
            namespace=self.namespace,
        )
    def delete_all(self):

        self.index.delete(
            delete_all=True,
            namespace=self.namespace,
        )
        
    def get_stats(self):
        return self.index.describe_index_stats(
            namespace=self.namespace
        )