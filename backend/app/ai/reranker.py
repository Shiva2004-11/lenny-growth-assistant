from sentence_transformers import CrossEncoder


class CrossEncoderReranker:
    """
    Re-ranks retrieved document chunks using a CrossEncoder.

    Input:
        question
        retrieved_chunks

    Output:
        Best ranked chunks
    """

    def __init__(
        self,
        model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    ):
        self.model = CrossEncoder(model_name)

    def rerank(
        self,
        question: str,
        documents: list,
        top_k: int = 3
    ):
        """
        Parameters
        ----------
        question : str

        documents : List[dict]

        Example:
        [
            {
                "text": "...",
                "source": "...",
                "page": 1,
                "chunk": 5
            }
        ]

        Returns
        -------
        List[dict]
        """

        if not documents:
            return []

        # -----------------------------------------
        # Build Question-Document pairs
        # -----------------------------------------

        sentence_pairs = [
            (
                question,
                doc["text"]
            )
            for doc in documents
        ]

        # -----------------------------------------
        # Predict relevance score
        # -----------------------------------------

        scores = self.model.predict(sentence_pairs)

        # -----------------------------------------
        # Attach score to document
        # -----------------------------------------

        ranked_documents = []

        for score, doc in zip(scores, documents):

            new_doc = doc.copy()

            new_doc["score"] = float(score)

            ranked_documents.append(new_doc)

        # -----------------------------------------
        # Sort descending
        # -----------------------------------------

        ranked_documents.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        # -----------------------------------------
        # Debug
        # -----------------------------------------

        print("\n" + "=" * 60)
        print("CROSS ENCODER RERANKING")
        print("=" * 60)

        for doc in ranked_documents[:top_k]:

            print(f"Score  : {doc['score']:.4f}")
            print(f"Source : {doc['source']}")
            print(f"Page   : {doc.get('page', '-')}")
            print(f"Chunk  : {doc.get('chunk', '-')}")
            print(doc["text"][:250])
            print("-" * 60)

        # -----------------------------------------
        # Return Top K
        # -----------------------------------------

        return ranked_documents[:top_k]