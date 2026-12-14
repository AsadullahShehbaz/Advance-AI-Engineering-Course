import hashlib
import re
import uuid

from typing import Optional

from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

from langsmith import traceable


load_dotenv()


# ============================================================
# 1. Semantic Cache
# ============================================================

class SemanticCache:
    """Cache LLM responses using ChromaDB vector search."""

    def __init__(self, similarity_threshold: float = 0.85):

        self.threshold = similarity_threshold

        # Embedding model
        self.embedder = GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            output_dimensionality=768,
            task_type="SEMANTIC_SIMILARITY",
        )

        # Persistent ChromaDB vector store
        self.vector_store = Chroma(
            collection_name="semantic_cache",
            embedding_function=self.embedder,
            persist_directory="./chroma_semantic_cache",
            collection_configuration={
                "hnsw": {"space": "cosine"}
            }
        )

    # --------------------------------------------------------
    # Normalize query
    # --------------------------------------------------------

    def _normalize(self, query: str) -> str:

        query = query.lower().strip()
        query = re.sub(r"\s+", " ", query)

        return query

    # --------------------------------------------------------
    # Generate exact-match hash
    # --------------------------------------------------------

    def _hash_query(self, query: str) -> str:

        normalized = self._normalize(query)

        return hashlib.md5(
            normalized.encode("utf-8")
        ).hexdigest()

    # --------------------------------------------------------
    # Search cache
    # --------------------------------------------------------

    @traceable(name="semantic_cache_lookup")
    def get(self, query: str) -> Optional[dict]:

        query_hash = self._hash_query(query)

        # Layer 1: Exact-match search
        exact_results = self.vector_store.get(
            where={"query_hash": query_hash},
            include=["documents", "metadatas"]
        )
        

        if exact_results["ids"]:

            return {
                "response": exact_results["metadatas"][0]["response"],
                "cache_type": "exact",
                "similarity": 1.0
            }

        # Layer 2: Embedding-based semantic search
        results = self.vector_store.similarity_search_with_relevance_scores(
            query,
            k=1
        )

        # No cached documents
        if not results:

            return None

        document, similarity = results[0]

        print(f"Top match: '{document.page_content}' | sim={similarity:.4f}")
        # Check similarity threshold
        if similarity >= self.threshold:

            return {
                "response": document.metadata["response"],
                "cache_type": "semantic",
                "similarity": similarity
            }

        return None

    # --------------------------------------------------------
    # Store response in ChromaDB
    # --------------------------------------------------------

    @traceable(name="semantic_cache_store")
    def set(self, query: str, response: str):

        query_hash = self._hash_query(query)

        # Store query as document
        self.vector_store.add_texts(
            texts=[query],
            metadatas=[{
                "response": response,
                "query_hash": query_hash
            }],
            ids=[str(uuid.uuid4())]
        )

    # --------------------------------------------------------
    # Cache statistics
    # --------------------------------------------------------

    def stats(self) -> dict:

        return {
            "cached_queries": self.vector_store._collection.count(),
            "similarity_threshold": self.threshold
        }


# ============================================================
# 2. Cached LLM
# ============================================================

class CachedLLM:
    """LLM wrapper with ChromaDB semantic caching."""

    def __init__(self):

        self.llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0
        )

        self.cache = SemanticCache(
            similarity_threshold=0.85
        )

        self.cache_hits = 0
        self.cache_misses = 0

    # --------------------------------------------------------
    # Invoke with caching
    # --------------------------------------------------------

    @traceable(name="cached_invoke")
    def invoke(self, query: str) -> tuple[str, bool]:

        # Search cache
        cached = self.cache.get(query)

        # Cache hit
        if cached is not None:

            self.cache_hits += 1

            print(
                f"Cache Type: {cached['cache_type']} | "
                f"Similarity: {cached['similarity']:.4f}"
            )

            return cached["response"], True

        # Cache miss: call LLM
        self.cache_misses += 1

        response = self.llm.invoke(query)

        result = response.content

        # Store response and query in ChromaDB
        self.cache.set(query, result)

        return result, False

    # --------------------------------------------------------
    # Cache statistics
    # --------------------------------------------------------

    def get_stats(self) -> dict:

        total = self.cache_hits + self.cache_misses

        hit_rate = (
            self.cache_hits / total
            if total > 0
            else 0
        )

        return {
            "hits": self.cache_hits,
            "misses": self.cache_misses,
            "total_requests": total,
            "hit_rate": f"{hit_rate:.1%}",
            **self.cache.stats()
        }


# ============================================================
# 3. Demo
# ============================================================

def demo_caching():
    """Demonstrate exact and semantic caching."""

    llm = CachedLLM()

    queries = [
        "What is Python?",
        "What is JavaScript?",
        "What is Python?",

        # Exact match after normalization
        "What is python?",

        # Semantic similarity
        "Can you explain Python programming language?",

        "What is Rust?",
        "Explain the Rust programming language."
    ]

    print("\nChromaDB Semantic Caching Demo:\n")

    for query in queries:

        result, from_cache = llm.invoke(query)

        source = "CACHE" if from_cache else "LLM"

        print(f"\n[{source}] {query}")
        print(f"Response: {result[:100]}...")

    # Final statistics
    print("\n" + "=" * 50)
    print("CACHE STATISTICS")
    print("=" * 50)

    for key, value in llm.get_stats().items():

        print(f"{key}: {value}")


if __name__ == "__main__":
    demo_caching()
