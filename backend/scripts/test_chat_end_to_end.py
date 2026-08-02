import os
from pathlib import Path
import uuid

# Ensure working directory is backend so relative paths in vectorstore work.
os.chdir(Path(__file__).resolve().parent)

# Use configured DATABASE_URL from .env or environment.
# Local SQLite is only used if DATABASE_URL is explicitly set to a sqlite URL.
os.environ.setdefault("SECRET_KEY", "test-secret")
os.environ.setdefault("LLM_PROVIDER", "ollama")
os.environ.setdefault("OLLAMA_MODEL", "llama3.2")
os.environ.setdefault("GROQ_MODEL", "llama-3.1-8b-instant")

from sqlalchemy.orm import Session
from app.database.database import Base, engine, get_db
from app.database.models import User, ChatSession
from app.services.chat_service import chat, semantic_cache
from app.ai.self_query_retriever import SelfQueryRetriever

# Patch the expensive LLM call used for prompt planning and response generation.
from app.services import chat_service as chat_service_module


def dummy_ask_llm(messages):
    # Return a predictable response that still allows citation metadata to be built.
    return "I found relevant information in the transcripts and answered using that context."


def dummy_generate_filters(self, question: str):
    return {
        "document": "",
        "page": None,
        "keywords": [question],
        "type": None,
    }


def create_test_db():
    Base.metadata.create_all(bind=engine)


def get_db_session():
    db = Session(bind=engine, future=True)
    try:
        yield db
    finally:
        db.close()


def create_test_user(db: Session):
    test_user = User(
        email="test@example.com",
        encrypted_password="test",
    )
    db.add(test_user)
    db.commit()
    db.refresh(test_user)
    return test_user


def create_test_session(db: Session, user_id):
    session = ChatSession(
        user_id=user_id,
        title="End-to-End Transcript Test",
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def main():
    print("Starting end-to-end chat test...")

    create_test_db()

    # monkeypatch the chat service and self-query retriever
    chat_service_module.ask_llm = dummy_ask_llm
    SelfQueryRetriever.generate_filters = dummy_generate_filters

    with Session(bind=engine, future=True) as db:
        user = create_test_user(db)
        session = create_test_session(db, user.id)

        question = "What does Lenny say about product growth and scaling?"
        print(f"Using session_id: {session.id}")
        result = chat(db, session.id, question)

        print("\nReply:")
        print(result.get("reply"))
        print("\nSources:")
        for source in result.get("sources", []):
            print(source)

        if not result.get("sources"):
            raise RuntimeError("No citation sources returned; retrieval may have failed.")

        if not any(source.get("episode") for source in result["sources"]):
            print("Warning: no episode metadata in sources. Retrieved documents may not be from transcripts.")
        else:
            print("Success: transcript metadata detected in citations.")

        print("End-to-end chat test completed successfully.")


if __name__ == "__main__":
    main()
