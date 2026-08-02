from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class MemoryRetriever:
    """
    Retrieves the most relevant conversation history
    using semantic similarity.

    Input:
        Current user question
        Previous chat messages

    Output:
        Top-k relevant messages
    """

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    ):
        self.model = SentenceTransformer(model_name)

    def retrieve(
        self,
        question: str,
        messages: list,
        top_k: int = 5
    ):
        """
        Parameters
        ----------
        question : str

        messages : List[SQLAlchemy Message]

        top_k : int

        Returns
        -------
        List[Message]
        """

        if len(messages) == 0:
            return []

        # -------------------------------------
        # Extract message contents
        # -------------------------------------

        texts = [
            msg.content
            for msg in messages
        ]

        # -------------------------------------
        # Generate embeddings
        # -------------------------------------

        question_embedding = self.model.encode(
            question,
            convert_to_numpy=True
        )

        message_embeddings = self.model.encode(
            texts,
            convert_to_numpy=True
        )

        # -------------------------------------
        # Compute cosine similarity
        # -------------------------------------

        similarities = cosine_similarity(
            [question_embedding],
            message_embeddings
        )[0]

        # -------------------------------------
        # Rank messages
        # -------------------------------------

        ranked = sorted(
            zip(similarities, messages),
            key=lambda x: x[0],
            reverse=True
        )

        # -------------------------------------
        # Debug
        # -------------------------------------

        print("\n" + "=" * 60)
        print("MEMORY RETRIEVER")
        print("=" * 60)

        for score, msg in ranked[:top_k]:

            print(f"Score : {score:.4f}")
            print(f"Role  : {msg.role}")
            print(msg.content[:200])
            print("-" * 60)

        # -------------------------------------
        # Return Top K Messages
        # -------------------------------------

        return [
            msg
            for score, msg in ranked[:top_k]
        ]