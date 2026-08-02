class MetadataFilter:
    """
    Filters retrieved documents using metadata.
    """

    def filter(
        self,
        documents,
        document_name=None,
        page=None,
        doc_type=None
    ):

        results = []

        for doc in documents:

            if document_name:

                if doc.get("source") != document_name:
                    continue

            if page is not None:

                if doc.get("page") != page:
                    continue

            if doc_type:

                # Normalize type comparisons
                doc_meta_type = doc.get("type") or doc.get("document_type")

                if doc_meta_type != doc_type:
                    continue

            results.append(doc)

        return results