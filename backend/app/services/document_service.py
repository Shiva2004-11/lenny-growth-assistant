from pathlib import Path
import os

from pypdf import PdfReader

from app.services.chunker import chunk_text
from app.ai.embeddings import generate_embeddings
from vectorstore.faiss_store import FAISSVectorStore


def process_document(file_path: str):
    """
    Process a PDF

    1. Read PDF page by page
    2. Chunk each page
    3. Generate embeddings
    4. Append to existing FAISS database
    5. Store page number and chunk number
    """

    reader = PdfReader(file_path)

    filename = Path(file_path).name

    # ---------------------------------
    # Load existing FAISS
    # ---------------------------------

    vector_db = FAISSVectorStore()

    if os.path.exists("vectorstore/index.faiss"):
        print("\nLoading existing FAISS index...")
        vector_db.load()
    else:
        print("\nCreating new FAISS index...")

    all_embeddings = []
    all_documents = []

    chunk_counter = len(vector_db.documents) + 1

    # ---------------------------------
    # Read PDF page by page
    # ---------------------------------

    for page_number, page in enumerate(reader.pages, start=1):

        page_text = page.extract_text()

        if not page_text:
            continue

        chunks = chunk_text(page_text)

        if not chunks:
            continue

        embeddings = generate_embeddings(chunks)

        for chunk, embedding in zip(chunks, embeddings):

            all_embeddings.append(embedding)

            all_documents.append(
                {
                    "text": chunk,
                    "source": filename,
                    "page": page_number,
                    "chunk": chunk_counter,
                    "document_type": "pdf",
                    "episode": None
                }
            )

            chunk_counter += 1

    # ---------------------------------
    # Add vectors to FAISS
    # ---------------------------------

    vector_db.add(
        all_embeddings,
        all_documents
    )

    # ---------------------------------
    # Save updated FAISS
    # ---------------------------------

    vector_db.save()

    print(f"\nAdded {len(all_documents)} chunks from {filename}")
    print(f"Total vectors in FAISS: {vector_db.index.ntotal}")

    return len(all_documents)