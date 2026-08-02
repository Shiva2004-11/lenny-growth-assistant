import faiss
import numpy as np
import pickle
import os


class FAISSVectorStore:

    def __init__(self, dimension=384):

        self.dimension = dimension

        self.index = faiss.IndexFlatL2(dimension)

        # Stores metadata for each chunk
        self.documents = []

        os.makedirs("vectorstore", exist_ok=True)

    def add(self, embeddings, documents):
        """
        embeddings : List[List[float]]

        documents : List[dict]

        Example:
        [
            {
                "text": "...",
                "source": "Introduction to Agents.pdf",
                "page": 1
            }
        ]
        """

        embeddings = np.array(
            embeddings,
            dtype="float32"
        )

        self.index.add(embeddings)

        self.documents.extend(documents)

    def search(self, embedding, k=3):
        """
        Returns the complete metadata instead of only text.
        """

        if self.index.ntotal == 0:
            return []

        distances, indices = self.index.search(
            np.array(
                [embedding],
                dtype="float32"
            ),
            k
        )

        results = []

        for idx in indices[0]:

            if idx == -1:
                continue

            if idx >= len(self.documents):
                continue

            results.append(
                self.documents[idx]
            )

        return results

    def save(self):

        faiss.write_index(
            self.index,
            "vectorstore/index.faiss"
        )

        with open(
            "vectorstore/documents.pkl",
            "wb"
        ) as f:

            pickle.dump(
                self.documents,
                f
            )

    def load(self):

        if not os.path.exists("vectorstore/index.faiss"):
            return

        self.index = faiss.read_index(
            "vectorstore/index.faiss"
        )

        if os.path.exists("vectorstore/documents.pkl"):

            with open(
                "vectorstore/documents.pkl",
                "rb"
            ) as f:

                self.documents = pickle.load(f)