from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class ContextCompressor:
    """
    Removes highly similar document chunks before
    sending them to the LLM.
    """

    def __init__(self):

        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

    def compress(
        self,
        documents,
        similarity_threshold=0.90
    ):
        """
        Remove duplicate / highly similar chunks.
        """

        if len(documents) <= 1:
            return documents

        texts = [
            doc["text"]
            for doc in documents
        ]

        embeddings = self.model.encode(texts)

        keep = []

        for i, emb in enumerate(embeddings):

            duplicate = False

            for kept in keep:

                score = cosine_similarity(
                    [emb],
                    [embeddings[kept]]
                )[0][0]

                if score >= similarity_threshold:
                    duplicate = True
                    break

            if not duplicate:
                keep.append(i)

        compressed = [
            documents[i]
            for i in keep
        ]

        print("\n" + "=" * 60)
        print("CONTEXT COMPRESSION")
        print("=" * 60)

        print(
            f"Before : {len(documents)} chunks"
        )

        print(
            f"After  : {len(compressed)} chunks"
        )

        print("=" * 60)

        return compressed