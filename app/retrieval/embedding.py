import os

from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer


load_dotenv()


class EmbeddingModel:
    def __init__(self):
        model_name = os.getenv(
            "EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2"
        )

        self.model = SentenceTransformer(model_name)

    def embed_documents(self, texts):
        """
        Convert multiple document chunks into embeddings.
        """
        return self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=True,
        )

    def embed_query(self, query):
        """
        Convert a user question into a single embedding.
        """
        return self.model.encode(
            query,
            normalize_embeddings=True,
        )