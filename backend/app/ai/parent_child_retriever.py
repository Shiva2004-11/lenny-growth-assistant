from collections import defaultdict


class ParentChildRetriever:
    """
    Parent-Child Retriever

    Expands retrieved chunks by including neighboring chunks
    from the same document.

    Example

    Retrieved:
        Chunk 120

    Returned:
        Chunk 119
        Chunk 120
        Chunk 121
    """

    def __init__(self, window_size: int = 1):
        """
        window_size = 1

        Previous chunk
        Current chunk
        Next chunk

        window_size = 2

        Previous 2
        Current
        Next 2
        """

        self.window_size = window_size

    def expand(self, retrieved_documents, all_documents):
        """
        Parameters
        ----------
        retrieved_documents

        [
            {
                "source": "...",
                "chunk": 120,
                "page": 25,
                "text": "..."
            }
        ]

        all_documents

        Entire vector database documents

        Returns
        -------
        Expanded document list
        """

        if not retrieved_documents:
            return []

        # ---------------------------------------------------
        # Group all chunks by document
        # ---------------------------------------------------

        grouped_documents = defaultdict(list)

        for doc in all_documents:

            grouped_documents[doc["source"]].append(doc)

        # ---------------------------------------------------
        # Sort chunks
        # ---------------------------------------------------

        for source in grouped_documents:

            grouped_documents[source].sort(
                key=lambda x: x["chunk"]
            )

        # ---------------------------------------------------
        # Expand retrieved chunks
        # ---------------------------------------------------

        expanded = []

        visited = set()

        for retrieved in retrieved_documents:

            source = retrieved["source"]
            chunk_number = retrieved["chunk"]

            document_chunks = grouped_documents[source]

            # Find chunk index

            index = None

            for i, doc in enumerate(document_chunks):

                if doc["chunk"] == chunk_number:
                    index = i
                    break

            if index is None:
                continue

            start = max(
                0,
                index - self.window_size
            )

            end = min(
                len(document_chunks),
                index + self.window_size + 1
            )

            for doc in document_chunks[start:end]:

                key = (
                    doc["source"],
                    doc["chunk"]
                )

                if key in visited:
                    continue

                visited.add(key)

                expanded.append(doc)

        # ---------------------------------------------------
        # Sort final context
        # ---------------------------------------------------

        expanded.sort(
            key=lambda x: (
                x["source"],
                x["chunk"]
            )
        )

        # ---------------------------------------------------
        # Debug
        # ---------------------------------------------------

        print("\n" + "=" * 60)
        print("PARENT CHILD RETRIEVAL")
        print("=" * 60)

        print(f"Input Chunks  : {len(retrieved_documents)}")
        print(f"Output Chunks : {len(expanded)}")

        print()

        for doc in expanded:

            print(
                f"{doc['source']} | "
                f"Page {doc.get('page')} | "
                f"Chunk {doc.get('chunk')}"
            )

        print("=" * 60)

        return expanded