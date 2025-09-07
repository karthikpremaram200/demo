from langchain_huggingface import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
import asyncio
from sentence_transformers import SentenceTransformer

# Initialize embeddings
model_name = "sentence-transformers/all-mpnet-base-v2"
model_kwargs = {"device": "cpu"}
encode_kwargs = {"normalize_embeddings": False}

hf = HuggingFaceEmbeddings(
    model_name=model_name,
    model_kwargs=model_kwargs,
    encode_kwargs=encode_kwargs
)


class VectorDB:
    """Class to handle vector database operations."""

    def __init__(
        self, collection_name: str = "vector_database", persist_directory: str = "vectorDb/db"
    ):
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.db = Chroma(
            collection_name=self.collection_name,
            embedding_function=hf,
            persist_directory=self.persist_directory,
        )

    async def similarity_search(self, query: str, k: int = 2):
        """
        Perform a similarity search in the vector database asynchronously.

        Args:
            query (str): The query string to search for.
            k (int): Number of top similar documents to retrieve.

        Returns:
            list: A list of documents similar to the query.
        """
        documents = await asyncio.to_thread(self.db.similarity_search, query, k)
        return documents


