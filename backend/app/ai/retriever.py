from app.ai.embeddings import generate_embeddings
from app.ai.bm25_retriever import BM25Retriever
from app.ai.reranker import CrossEncoderReranker
from app.ai.query_expander import expand_query
from app.ai.context_compressor import ContextCompressor
from app.ai.parent_child_retriever import ParentChildRetriever
from app.ai.self_query_retriever import SelfQueryRetriever
from app.ai.metadata_filter import MetadataFilter
from vectorstore.faiss_store import FAISSVectorStore


bm25 = BM25Retriever()
reranker = CrossEncoderReranker()
compressor = ContextCompressor()
parent_child = ParentChildRetriever(window_size=1)

self_query = SelfQueryRetriever()
metadata_filter = MetadataFilter()


def retrieve_context(question: str, top_k: int = 3):
    """
    Production Retrieval Pipeline

    1. Self Query Retrieval
    2. Query Expansion
    3. FAISS Retrieval
    4. BM25 Retrieval
    5. Merge Results
    6. Metadata Filtering
    7. Cross Encoder Re-ranking
    8. Parent-Child Expansion
    9. Context Compression
    10. Return Top-K
    """

    # -------------------------------------------------
    # Load Vector Database
    # -------------------------------------------------

    vector_db = FAISSVectorStore()
    vector_db.load()

    # -------------------------------------------------
    # Build BM25 Index
    # -------------------------------------------------

    bm25.build(vector_db.documents)

    # -------------------------------------------------
    # Self Query Retrieval
    # -------------------------------------------------

    filters = self_query.generate_filters(question)

    document_name = filters.get("document") or None
    page = filters.get("page")
    doc_type = filters.get("type") or None

    # -------------------------------------------------
    # Query Expansion
    # -------------------------------------------------

    expanded_queries = expand_query(question)

    # Add extracted keywords as additional queries

    keywords = filters.get("keywords", [])

    for keyword in keywords:
        if keyword not in expanded_queries:
            expanded_queries.append(keyword)

    all_faiss_results = []
    all_bm25_results = []

    # -------------------------------------------------
    # Search Every Expanded Query
    # -------------------------------------------------

    for query in expanded_queries:

        embedding = generate_embeddings([query])[0]

        faiss_results = vector_db.search(
            embedding,
            k=top_k
        )

        all_faiss_results.extend(faiss_results)

        bm25_results = bm25.search(
            query,
            top_k=top_k
        )

        all_bm25_results.extend(bm25_results)

    # -------------------------------------------------
    # Merge Results
    # -------------------------------------------------

    merged = []

    seen = set()

    for doc in all_faiss_results + all_bm25_results:

        key = (
            doc.get("source"),
            doc.get("page"),
            doc.get("chunk")
        )

        if key in seen:
            continue

        seen.add(key)
        merged.append(doc)

    # -------------------------------------------------
    # Metadata Filtering
    # -------------------------------------------------

    filtered = metadata_filter.filter(
        documents=merged,
        document_name=document_name,
        page=page,
        doc_type=doc_type
    )

    # If no documents match the filter,
    # fall back to the merged results.

    if not filtered:
        filtered = merged

    # -------------------------------------------------
    # Cross Encoder Re-ranking
    # -------------------------------------------------

    ranked = reranker.rerank(
        question=question,
        documents=filtered,
        top_k=top_k * 2
    )

    # -------------------------------------------------
    # Parent-Child Expansion
    # -------------------------------------------------

    expanded_context = parent_child.expand(
        retrieved_documents=ranked,
        all_documents=vector_db.documents
    )

    # -------------------------------------------------
    # Context Compression
    # -------------------------------------------------

    compressed = compressor.compress(
        expanded_context,
        similarity_threshold=0.90
    )

    # -------------------------------------------------
    # Final Top-K
    # -------------------------------------------------

    final_results = compressed[:top_k]

    # -------------------------------------------------
    # Debug Information
    # -------------------------------------------------

    print("\n" + "=" * 70)
    print("PRODUCTION RAG RETRIEVAL PIPELINE")
    print("=" * 70)

    print(f"Original Question : {question}")

    print("\nSelf Query Filters")

    print(filters)

    print("\nExpanded Queries")

    for i, query in enumerate(expanded_queries, start=1):
        print(f"{i}. {query}")

    print("\nStatistics")

    print(f"Expanded Queries      : {len(expanded_queries)}")
    print(f"FAISS Results         : {len(all_faiss_results)}")
    print(f"BM25 Results          : {len(all_bm25_results)}")
    print(f"Merged Results        : {len(merged)}")
    print(f"Filtered Results      : {len(filtered)}")
    print(f"Reranked Results      : {len(ranked)}")
    print(f"Parent-Child Results  : {len(expanded_context)}")
    print(f"Compressed Results    : {len(compressed)}")
    print(f"Final Results         : {len(final_results)}")

    print("=" * 70)

    return final_results