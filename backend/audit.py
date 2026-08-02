import os
import sys
import json
import logging

# Add backend to path so we can import app modules
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.database.database import SessionLocal, engine
from app.database.models import Base
from vectorstore.faiss_store import FAISSVectorStore
from app.ai.retriever import retrieve_context
from app.services.chat_service import _build_citations, _build_artifacts, chat
from app.database.models import User, ChatSession

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_audit():
    results = {}
    
    # -----------------------------------------------------------------
    # 1 & 2. FAISS Index & Knowledge Base Ingestion
    # -----------------------------------------------------------------
    print("=================== 1 & 2. FAISS Index ===================")
    try:
        vector_db = FAISSVectorStore()
        vector_db.load()
        num_docs = len(vector_db.documents)
        print(f"Total documents (chunks) in index: {num_docs}")
        results['faiss_count'] = num_docs
        
        if num_docs > 0:
            sample_metadata = vector_db.documents[0]
            print(f"Sample Metadata: {json.dumps(sample_metadata, indent=2)}")
            results['sample_metadata'] = sample_metadata
        else:
            print("No documents found in FAISS index.")
    except Exception as e:
        print(f"FAISS Index error: {e}")
        
    # -----------------------------------------------------------------
    # 3. Transcript Retrieval
    # -----------------------------------------------------------------
    print("\n=================== 3. Transcript Retrieval ===================")
    queries = [
        "What did Lenny say about AI product development?",
        "Summarize Episode 1.",
        "What are the main ideas from the podcast transcripts?"
    ]
    results['retrieval'] = {}
    
    for q in queries:
        print(f"\nQuery: {q}")
        try:
            # retrieve_context returns final results
            res = retrieve_context(q, top_k=3)
            print(f"Retrieved {len(res)} chunks.")
            results['retrieval'][q] = []
            for i, chunk in enumerate(res):
                print(f"Chunk {i+1}:")
                print(f"  Source: {chunk.get('source')}")
                print(f"  Score: {chunk.get('score')} or similarity if provided") # Note: score might not be in dict
                print(f"  Keys: {list(chunk.keys())}")
                results['retrieval'][q].append(chunk)
        except Exception as e:
            print(f"Retrieval error for '{q}': {e}")
            
    # -----------------------------------------------------------------
    # 4. Citations
    # -----------------------------------------------------------------
    print("\n=================== 4. Citations ===================")
    if results['retrieval'].get(queries[0]):
        try:
            chunks = results['retrieval'][queries[0]]
            citations = _build_citations(chunks)
            print("Citations output:")
            print(json.dumps(citations, indent=2))
            results['citations'] = citations
        except Exception as e:
            print(f"Citations error: {e}")
            
    # -----------------------------------------------------------------
    # 5. Artifact Generation
    # -----------------------------------------------------------------
    print("\n=================== 5. Artifact Generation ===================")
    formats = ["markdown", "html", "ship30for30", "linkedin", "executive_summary", "bullet_notes"]
    mock_reply = "This is a mock reply about AI product development. It is very interesting."
    mock_citations = results.get('citations', [])
    results['artifacts'] = {}
    for fmt in formats:
        try:
            md, html = _build_artifacts(mock_reply, mock_citations, fmt)
            print(f"\nFormat: {fmt}")
            print(f"Markdown preview (first 100 chars): {md[:100].replace(chr(10), ' ')}...")
            results['artifacts'][fmt] = md
        except Exception as e:
            print(f"Artifact generation error for {fmt}: {e}")

    # -----------------------------------------------------------------
    # 6. Chat Pipeline End-to-End
    # -----------------------------------------------------------------
    print("\n=================== 6. Chat Pipeline E2E ===================")
    try:
        # Create tables if not exist
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        
        # Ensure dummy user & session exist
        user = db.query(User).filter_by(email="audit@example.com").first()
        if not user:
            user = User(username="audit", email="audit@example.com", password_hash="hash")
            db.add(user)
            db.commit()
            
        chat_session = db.query(ChatSession).filter_by(user_id=user.id).first()
        if not chat_session:
            chat_session = ChatSession(id="test-session-id", user_id=user.id, title="Audit Session")
            db.add(chat_session)
            db.commit()
            
        print("Running chat pipeline for: 'Hello, what can you do?'")
        response = chat(db, chat_session.id, "Hello, what can you do?", fmt="markdown")
        print(f"Chat pipeline completed.")
        print(f"Reply: {response.get('reply')[:100]}...")
        print(f"Cache Hit: {response.get('cache_hit')}")
        results['chat_pipeline'] = True
    except Exception as e:
        print(f"Chat pipeline error: {e}")
        
    print("\nAudit Script Finished.")
    
if __name__ == '__main__':
    run_audit()
