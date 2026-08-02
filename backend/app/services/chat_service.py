from sqlalchemy.orm import Session

from app.ai.llm import ask_llm
from app.ai.retriever import retrieve_context
from app.ai.memory_retriever import MemoryRetriever
from app.ai.semantic_cache import SemanticCache
from app.ai.streaming_llm import stream_llm

from app.database.models import Message

from app.prompts.system_prompt import SYSTEM_PROMPT
from app.prompts.ship30_prompt import SHIP30_SYSTEM_PROMPT
from app.schemas.chat import ChatRequest

from app.services.summary_service import (
    get_summary,
    update_summary
)


memory_retriever = MemoryRetriever()

# Global semantic cache
semantic_cache = SemanticCache(similarity_threshold=0.92)


def _is_ship30_request(message: str) -> bool:
    msg_lower = message.lower()
    keywords = [
        "ship30", "ship30for30", "linkedin-style essay",
        "expand this into an article", "create a long-form post",
        "turn these insights into an essay", "/ship30"
    ]
    return any(k in msg_lower for k in keywords)


def _collect_context(db: Session, session_id, message):
    """Collect history, summary, memory, and retrieved document context."""
    history = (
        db.query(Message)
        .filter(Message.session_id == session_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    conversation_summary = get_summary(db, session_id)

    relevant_history = memory_retriever.retrieve(
        question=message,
        messages=history,
        top_k=6
    )

    context = ""
    retrieved_chunks = []

    try:
        retrieved_chunks = retrieve_context(
            question=message,
            top_k=3
        )

        if retrieved_chunks:
            context = "\n\n".join(
                chunk["text"]
                for chunk in retrieved_chunks
            )

    except Exception as e:
        print("\nRetrieval Error")
        print(e)
        retrieved_chunks = []
        context = ""

    return (
        history,
        conversation_summary,
        relevant_history,
        retrieved_chunks,
        context
    )


def _build_messages(
    message,
    conversation_summary,
    relevant_history,
    context
):
    """Build the LLM prompt messages using the current chat behavior."""
    is_ship30 = _is_ship30_request(message)
    
    messages = [
        {
            "role": "system",
            "content": SHIP30_SYSTEM_PROMPT if is_ship30 else SYSTEM_PROMPT
        }
    ]

    if conversation_summary:
        messages.append(
            {
                "role": "system",
                "content": f"""
Conversation Summary

{conversation_summary}
"""
            }
        )

    if context:
        messages.append(
            {
                "role": "system",
                "content": f"""
Use the following document context.

If the answer exists here,
answer only from this context.

If not available, say

"The retrieved documents do not contain this information."

Then continue using your own knowledge.

------------------------

{context}
"""
            }
        )

    if relevant_history:
        messages.append(
            {
                "role": "system",
                "content": "Relevant conversation history:"
            }
        )

        for msg in relevant_history:
            messages.append(
                {
                    "role": msg.role,
                    "content": msg.content
                }
            )

    messages.append(
        {
            "role": "user",
            "content": message
        }
    )

    return messages


def _build_citations(retrieved_chunks):
    """Build citation metadata from retrieved chunks."""
    citations = []
    seen = set()

    for chunk in retrieved_chunks:
        key = (
            chunk.get("source"),
            chunk.get("page"),
            chunk.get("chunk")
        )

        if key in seen:
            continue

        seen.add(key)

        citation = {
            "document": chunk.get("source"),
            "page": chunk.get("page"),
            "chunk": chunk.get("chunk"),
            "quote": _normalize_quote(chunk.get("text", "")),
            "type": chunk.get("document_type"),
            "episode": chunk.get("episode")
        }

        citations.append(citation)

    return citations


def _stream_cached_answer(cached_answer):
    """Stream a cached answer token-by-token."""
    tokens = cached_answer.split()

    for index, token in enumerate(tokens):
        if index:
            yield " "
        yield token


def _normalize_quote(text: str, max_length: int = 140) -> str:
    normalized = text.strip().replace("\n", " ")
    if len(normalized) <= max_length:
        return normalized
    return normalized[:max_length].rstrip() + "..."


def _format_citation_markdown(citation: dict) -> str:
    quote_text = citation.get("quote")
    page = citation.get("page")
    page_str = f"Page {page}" if page is not None else "Page N/A"
    metadata = []

    if citation.get("episode"):
        metadata.append(f"Episode: {citation['episode']}")
    if citation.get("title"):
        metadata.append(f"Title: {citation['title']}")
    if citation.get("type"):
        metadata.append(f"Type: {citation['type']}")

    metadata_str = " | ".join(metadata) if metadata else citation.get("document", "Unknown")

    result = f"- **{citation['document']}** ({page_str}, Chunk {citation['chunk']})"
    if metadata_str:
        result += f" — {metadata_str}"

    if quote_text:
        result += f"\n  - Quote: \"{quote_text}\""

    return result


def _markdown_to_html(markdown: str) -> str:
    import html

    html_lines = []
    for line in markdown.splitlines():
        line = html.escape(line)
        if line.startswith("# "):
            html_lines.append(f"<h1>{line[2:].strip()}</h1>")
        elif line.startswith("## "):
            html_lines.append(f"<h2>{line[3:].strip()}</h2>")
        elif line.startswith("### "):
            html_lines.append(f"<h3>{line[4:].strip()}</h3>")
        elif line.startswith("- "):
            if not html_lines or not html_lines[-1].startswith("<ul>"):
                html_lines.append("<ul>")
            html_lines.append(f"  <li>{line[2:].strip()}</li>")
        else:
            html_lines.append(f"<p>{line}</p>")

    # Close any open list
    if html_lines and html_lines[-1].startswith("  <li>"):
        html_lines.append("</ul>")

    return "\n".join(html_lines)


def _build_artifacts(reply, citations, fmt: str | None):
    if fmt is None:
        return None, None

    if fmt == "ship30for30":
        title = "Ship30for30 Summary"
        intro = "A short, practical summary with clear action points."
    elif fmt == "linkedin":
        title = "LinkedIn Post"
        intro = "A polished LinkedIn-style post with a strong hook and concise takeaway."
    elif fmt == "markdown":
        title = "Markdown Summary"
        intro = "A Markdown-formatted version of the assistant reply with citations."
    elif fmt == "executive_summary":
        title = "Executive Summary"
        intro = "A concise executive summary with the most important insights."
    elif fmt == "bullet_notes":
        title = "Bullet Notes"
        intro = "A short list of key points and citations."
    else:
        title = "Formatted Output"
        intro = "A formatted version of the assistant reply."

    citations_section = "\n".join(
        _format_citation_markdown(citation)
        for citation in citations
    )

    markdown = f"# {title}\n\n{intro}\n\n## Answer\n\n{reply}\n\n## Citations\n\n{citations_section}"

    if fmt == "linkedin":
        markdown = f"# LinkedIn Post\n\n**Key Insight:** {reply.split('.')[0].strip()}.\n\n{reply}\n\n## Sources\n\n{citations_section}"
    elif fmt == "executive_summary":
        markdown = f"# Executive Summary\n\n{reply}\n\n## Supporting Citations\n\n{citations_section}"
    elif fmt == "bullet_notes":
        bullets = reply.replace(". ", ".\n- ")
        markdown = f"# Bullet Notes\n\n- {bullets.strip()}\n\n## Sources\n\n{citations_section}"
    elif fmt == "ship30for30":
        markdown = f"# Ship30for30\n\n**TL;DR:** {reply.split('.')[0].strip()}.\n\n## What You Need to Know\n\n{reply}\n\n## Sources\n\n{citations_section}"

    html = _markdown_to_html(markdown)
    return markdown, html


def chat(db: Session, session_id, message, fmt: str | None = None):
    """
    Complete Production RAG Pipeline

    1. Save user message
    2. Check Semantic Cache
    3. Load conversation
    4. Load conversation summary
    5. Retrieve relevant memory
    6. Retrieve documents
    7. Build prompt
    8. Generate response
    9. Save assistant response
    10. Cache new answer
    11. Update summary
    """

    # ======================================================
    # Save User Message
    # ======================================================

    user_message = Message(
        session_id=session_id,
        role="user",
        content=message
    )

    db.add(user_message)
    db.commit()

    # ======================================================
    # Semantic Cache
    # ======================================================

    cached_answer = semantic_cache.search(message)

    if cached_answer:

        print("\n" + "=" * 60)
        print("SEMANTIC CACHE HIT")
        print("=" * 60)

        assistant_message = Message(
            session_id=session_id,
            role="assistant",
            content=cached_answer
        )

        db.add(assistant_message)
        db.commit()

        update_summary(db, session_id)

        artifact_markdown, artifact_html = _build_artifacts(
            cached_answer,
            [],
            fmt
        )

        return {
            "reply": cached_answer,
            "sources": [],
            "artifact_markdown": artifact_markdown,
            "artifact_html": artifact_html,
            "cache_hit": True
        }

    print("\nSemantic Cache Miss")

    (
        history,
        conversation_summary,
        relevant_history,
        retrieved_chunks,
        context
    ) = _collect_context(db, session_id, message)

    # ======================================================
    # Debug
    # ======================================================

    print("\n" + "=" * 60)

    print("QUESTION")
    print(message)

    print("\nSUMMARY")
    print(conversation_summary)

    print("\nMEMORY")

    for msg in relevant_history:

        print("-" * 40)
        print(msg.role)
        print(msg.content[:150])

    print("\nDOCUMENTS")

    for chunk in retrieved_chunks:

        print("-" * 40)
        print(chunk["source"])
        print(chunk.get("page"))
        print(chunk.get("chunk"))

    print("=" * 60)

    # ======================================================
    # Build Prompt
    # ======================================================

    messages = _build_messages(
        message,
        conversation_summary,
        relevant_history,
        context
    )

    # ======================================================
    # Generate AI Reply
    # ======================================================

    ai_reply = ask_llm(messages)

    # ======================================================
    # Store in Semantic Cache
    # ======================================================

    semantic_cache.add(
        question=message,
        answer=ai_reply
    )

    # ======================================================
    # Save Assistant Message
    # ======================================================

    assistant_message = Message(
        session_id=session_id,
        role="assistant",
        content=ai_reply
    )

    db.add(assistant_message)
    db.commit()

    # ======================================================
    # Update Summary
    # ======================================================

    update_summary(
        db,
        session_id
    )

    # ======================================================
    # Build Citations
    # ======================================================

    citations = _build_citations(retrieved_chunks)

    artifact_markdown, artifact_html = _build_artifacts(
        ai_reply,
        citations,
        fmt
    )

    # ======================================================
    # Return
    # ======================================================

    return {
        "reply": ai_reply,
        "sources": citations,
        "artifact_markdown": artifact_markdown,
        "artifact_html": artifact_html,
        "cache_hit": False
    }


def stream_chat(db: Session, session_id, message):
    """Stream a chat response while reusing the existing RAG pipeline."""
    # ======================================================
    # Save User Message
    # ======================================================

    user_message = Message(
        session_id=session_id,
        role="user",
        content=message
    )

    db.add(user_message)
    db.commit()

    # ======================================================
    # Semantic Cache
    # ======================================================

    cached_answer = semantic_cache.search(message)

    if cached_answer:
        assistant_message = Message(
            session_id=session_id,
            role="assistant",
            content=cached_answer
        )

        db.add(assistant_message)
        db.commit()

        update_summary(db, session_id)

        yield from _stream_cached_answer(cached_answer)
        return

    # ======================================================
    # Miss: collect context and build prompt
    # ======================================================

    (
        history,
        conversation_summary,
        relevant_history,
        retrieved_chunks,
        context
    ) = _collect_context(db, session_id, message)

    messages = _build_messages(
        message,
        conversation_summary,
        relevant_history,
        context
    )

    full_response = ""

    for token in stream_llm(messages):
        full_response += token
        yield token

    # ======================================================
    # Cache answer, save assistant message, and update summary
    # ======================================================

    semantic_cache.add(
        question=message,
        answer=full_response
    )

    assistant_message = Message(
        session_id=session_id,
        role="assistant",
        content=full_response
    )

    db.add(assistant_message)
    db.commit()

    update_summary(db, session_id)
