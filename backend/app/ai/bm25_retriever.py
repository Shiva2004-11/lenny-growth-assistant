from rank_bm25 import BM25Okapi


class BM25Retriever:

    def __init__(self):
        self.documents = []
        self.corpus = []
        self.bm25 = None

    def build(self, documents):
        """
        documents = [
            {
                "text": "...",
                "source": "...",
                "page": 1,
                "chunk": 2
            }
        ]
        """

        self.documents = documents

        self.corpus = [
            doc["text"].lower().split()
            for doc in documents
        ]

        self.bm25 = BM25Okapi(self.corpus)

    def search(self, query, top_k=5):

        if self.bm25 is None:
            return []

        tokens = query.lower().split()

        scores = self.bm25.get_scores(tokens)

        ranked = sorted(
            zip(scores, self.documents),
            reverse=True,
            key=lambda x: x[0]
        )

        return [
            doc
            for score, doc in ranked[:top_k]
        ]