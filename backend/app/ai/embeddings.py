from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


def generate_embeddings(text_chunks: list[str]):
    """
    Generate embeddings for text chunks.
    """

    embeddings = model.encode(
        text_chunks,
        convert_to_numpy=True
    )

    return embeddings