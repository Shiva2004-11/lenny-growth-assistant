import os
import sys
import glob
from dotenv import load_dotenv
load_dotenv()

# Add backend to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.knowledge_base_service import ingest_lenny_transcripts
from app.services.document_service import process_document
from app.ai.retriever import retrieve_context

def main():
    print("Ingesting transcripts...")
    transcripts_path = "../knowledge_base/lennys-podcast-transcripts/episodes"
    index_path = "../knowledge_base/lennys-podcast-transcripts/index"
    if os.path.exists(transcripts_path):
        ingest_lenny_transcripts(transcripts_path, index_path)
    else:
        print(f"Path not found: {transcripts_path}")
    
    print("Ingesting PDFs...")
    uploads_dir = "uploads"
    for pdf in glob.glob(os.path.join(uploads_dir, "*.pdf")):
        process_document(pdf)
        
    print("Testing retrieval...")
    queries = [
        "What is Agent Quality?",
        "Summarize the Lenny podcast about product management.",
        "What does the podcast say about hiring?",
        "Which episode discusses startups?"
    ]
    for q in queries:
        print(f"\n==========================================")
        print(f"QUERY: {q}")
        chunks = retrieve_context(q)
        for i, chunk in enumerate(chunks):
            print(f"--- Chunk {i+1} ---")
            print(f"Metadata: {chunk}")

if __name__ == "__main__":
    main()
