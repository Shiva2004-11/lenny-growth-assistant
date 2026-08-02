# 03 - RAG Pipeline

## Objective
Implement Retrieval-Augmented Generation (RAG) so the AI can search through Lenny's Podcast transcripts and ground its answers in factual context rather than hallucinating.

## Initial Problem
LLMs have a knowledge cutoff and lack specific, niche details about the transcripts provided. We needed a way to embed these transcripts, store them in a vector database, and perform a similarity search whenever a user asked a question.

## Prompt Given to Antigravity
> "Integrate LlamaIndex into the backend. Configure PostgreSQL with the pgvector extension to store document embeddings. Build a retriever pipeline that takes the user's message, embeds it using OpenAI, queries the vector database, and feeds the context to the LLM to stream a response back to the frontend." *(Reconstructed from task history)*

## Initial Approach
1. Enable `pgvector` in the PostgreSQL database.
2. Use LlamaIndex to parse the markdown transcripts, chunk them into smaller nodes, and generate embeddings.
3. Configure `PGVectorStore` to persist these nodes in the database.
4. Set up an API route `/chat/stream` that accepts a query, runs it through the retriever, and returns Server-Sent Events (SSE) to the frontend.

## Implementation Steps
1. Configured LlamaIndex settings (`Settings.llm` and `Settings.embed_model`).
2. Created a script (or service logic) to load markdown files from the `knowledge_base` folder.
3. Defined the SQLAlchemy models for the vector store tables.
4. Built `backend/app/rag/retriever.py` to handle the `VectorStoreIndex` creation and querying.
5. Implemented the streaming endpoint in `chat.py` using `StreamingResponse`.

## Issues Encountered

### Issue 1: Streaming Fastapi Response Parsing in React
**Attempt 1 ❌ Failed**
- The backend successfully streamed Server-Sent Events (SSE), but the frontend chat UI displayed `[object Object]` or chunks of JSON strings instead of raw text.
- **Reason:** The frontend was attempting to use a standard `axios.post` which buffers the entire response. We switched to the native `fetch` API, but the manual text decoding was splitting JSON payloads abruptly in the middle of characters.

**Attempt 2 ✅ Success**
- Implemented a robust `TextDecoder` loop in `Chat.tsx` that splits chunks by `\n` and specifically looks for the `data: ` prefix to parse the JSON payloads correctly.

### Issue 2: pgvector Extension Missing
**Attempt 1 ❌ Failed**
- When LlamaIndex attempted to initialize the `PGVectorStore`, SQLAlchemy threw a `ProgrammingError` stating that type `vector` does not exist.
- **Reason:** The `pgvector` extension was not enabled on the PostgreSQL schema.

**Attempt 2 ✅ Success**
- Added an initialization script/command to execute `CREATE EXTENSION IF NOT EXISTS vector;` on database startup before creating tables.

## Debugging Process
The streaming parsing issue required careful console logging of the raw chunk byte arrays. We discovered that HTTP/2 streaming sometimes concatenates multiple `data: ` events into a single chunk, so a simple string replace was failing. We had to split by newline and process each line individually.

## Fix Applied
- Configured native `fetch` streaming with an `AbortController`.
- Used LlamaIndex's built-in `StreamingResponse` generators to yield formatted JSON strings.

## Files Modified
- `backend/app/rag/retriever.py`
- `backend/app/api/routes/chat.py`
- `backend/app/database/database.py`
- `frontend/src/pages/Chat.tsx`

## Result
A working RAG pipeline. The user can ask "What are Anton Osika's views on AI?" and the backend streams a response specifically citing the relevant podcast chunks.

## Lessons Learned
Streaming LLM tokens over HTTP is fundamentally different from standard REST APIs. Proper connection management, chunk buffering, and client-side abortion (Stop Generation) are critical to a stable UX.
