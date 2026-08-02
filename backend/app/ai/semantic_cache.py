import numpy as np

from app.ai.embeddings import generate_embeddings


class SemanticCache:
    """
    Semantic Cache

    Stores previous Question -> Answer pairs.

    If a new question is semantically similar to
    a previous question, return the cached answer
    instead of calling the LLM again.
    """

    def __init__(self, similarity_threshold=0.92):

        self.similarity_threshold = similarity_threshold

        self.cache = []

    # ---------------------------------------------------------
    # Cosine Similarity
    # ---------------------------------------------------------

    def cosine_similarity(self, a, b):

        a = np.array(a)
        b = np.array(b)

        denominator = (
            np.linalg.norm(a)
            * np.linalg.norm(b)
        )

        if denominator == 0:
            return 0.0

        return np.dot(a, b) / denominator

    # ---------------------------------------------------------
    # Search Cache
    # ---------------------------------------------------------

    def search(self, question):

        if not self.cache:
            return None

        query_embedding = generate_embeddings(
            [question]
        )[0]

        best_score = 0
        best_answer = None

        print("\n" + "=" * 60)
        print("SEMANTIC CACHE")
        print("=" * 60)

        for item in self.cache:

            score = self.cosine_similarity(
                query_embedding,
                item["embedding"]
            )

            print(
                f"Similarity : {score:.4f}"
            )

            if score > best_score:

                best_score = score
                best_answer = item["answer"]

        print(f"\nBest Score : {best_score:.4f}")

        if best_score >= self.similarity_threshold:

            print("Cache Hit")

            return best_answer

        print("Cache Miss")

        return None

    # ---------------------------------------------------------
    # Add Cache
    # ---------------------------------------------------------

    def add(
        self,
        question,
        answer
    ):

        embedding = generate_embeddings(
            [question]
        )[0]

        self.cache.append(
            {
                "question": question,
                "answer": answer,
                "embedding": embedding
            }
        )

        print(
            f"\nCached Questions : {len(self.cache)}"
        )

    # ---------------------------------------------------------
    # Clear Cache
    # ---------------------------------------------------------

    def clear(self):

        self.cache.clear()

        print("Semantic Cache Cleared")

    # ---------------------------------------------------------
    # Cache Statistics
    # ---------------------------------------------------------

    def stats(self):

        return {

            "cached_questions": len(self.cache),

            "similarity_threshold": self.similarity_threshold

        }