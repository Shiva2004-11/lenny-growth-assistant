# System Architecture

## High-Level Architecture Diagram

```mermaid
graph TD
    Client[React Frontend]
    FastAPI[FastAPI Backend]
    DB[(PostgreSQL + pgvector)]
    LLM[LLM Provider: OpenAI / Anthropic / Ollama]
    LlamaIndex[LlamaIndex RAG Engine]

    Client -- HTTP / REST --> FastAPI
    Client -- Server-Sent Events (SSE) --> FastAPI
    FastAPI -- SQLAlchemy --> DB
    FastAPI -- Queries --> LlamaIndex
    LlamaIndex -- Vector Search --> DB
    LlamaIndex -- Generate --> LLM
```

## Frontend Architecture
The frontend is a Single Page Application (SPA) built with React and TypeScript, bundled via Vite.
- **State Management:** Uses `Zustand` for global state (Auth state, Chat Sessions, Active Artifacts).
- **Routing:** React Router handles navigation (`/login`, `/register`, `/`).
- **Styling:** Tailwind CSS provides utility-first styling.
- **Streaming:** The chat utilizes standard `fetch` with the `ReadableStream` API to parse Server-Sent Events (SSE) incrementally.
- **Artifact Viewer:** A separate component tree (`ArtifactViewer.tsx`) that reacts to `activeArtifact` in the Zustand store, utilizing `srcDoc` for HTML sandboxing.

## Backend Architecture
Built on FastAPI, leveraging Python's `asyncio` for high concurrency.
- **Entry point:** `main.py` configures CORS, middlewares, and mounts routers.
- **Routers:** Modular endpoints inside `app/api/routes/` (e.g., `auth.py`, `chat.py`, `session.py`).
- **Dependency Injection:** Database sessions and current user verification are injected into routes.

## Database Architecture
Relational database utilizing PostgreSQL.
- **ORM:** SQLAlchemy maps Python classes to SQL tables.
- **Vector Extension:** Uses `pgvector` for storing and querying embedding arrays.

### Database Schema

1. **`users` table**
   - `id`: UUID (Primary Key)
   - `email`: String (Unique)
   - `hashed_password`: String (Bcrypt)
   - `created_at`: DateTime
   - *Purpose:* Manages authentication.

2. **`chat_sessions` table**
   - `id`: UUID (Primary Key)
   - `user_id`: UUID (Foreign Key)
   - `title`: String
   - `is_pinned`: Boolean
   - `created_at`: DateTime
   - *Purpose:* Groups messages into logical conversations.

3. **`messages` table**
   - `id`: UUID (Primary Key)
   - `session_id`: UUID (Foreign Key)
   - `role`: Enum ('user', 'assistant')
   - `content`: Text
   - `created_at`: DateTime
   - *Purpose:* Stores chat history for context retrieval and UI display.

## Authentication Flow
1. User submits credentials to `/auth/login`.
2. Backend verifies bcrypt hash against the `users` table.
3. Backend generates a JWT (JSON Web Token) with a specified expiration.
4. Frontend stores JWT in `localStorage` and attaches it to the `Authorization: Bearer` header for subsequent requests.

## RAG Pipeline & Retriever Flow
1. **Ingestion (Offline):** Transcripts are parsed, chunked, embedded using an Embedding Model (e.g., OpenAI `text-embedding-3-small`), and inserted into PostgreSQL (`pgvector`).
2. **Retrieval (Online):** 
   - User sends a message.
   - LlamaIndex computes the embedding of the user's query.
   - A cosine similarity search is performed against the database.
   - The top-K chunks are returned as context.

## LLM Routing
- Based on the `.env` configuration (`LLM_PROVIDER`), the backend instantiates the correct LlamaIndex LLM class.
- Supports `OpenAI`, `Anthropic`, or `Ollama` (for local, privacy-first execution).

## Ship30 Prompt Flow
1. Backend inspects incoming user queries.
2. If keywords like "Ship30", "essay", or "atomic essay" are detected, the system modifies the System Prompt.
3. The RAG context is injected into a specialized prompt template (`app/prompts/ship30_prompt.py`) that strictly enforces word limits, formatting, and high-impact writing structures.

## Artifact Detection and Viewer Flow
1. **Generation:** LLM generates a response containing large code blocks (```html) or markdown.
2. **Frontend Interception:** `ChatMessage.tsx` receives the stream. Once complete (or dynamically), `extractArtifact()` parses the raw string.
3. **Card Rendering:** The raw string is stripped of the artifact, and an `<ArtifactCard>` is displayed in the UI.
4. **Viewer Trigger:** User clicks "Preview". Zustand state `activeArtifact` is populated.
5. **Sandboxing:** `<ArtifactViewer>` mounts. If HTML, it is rendered in an `<iframe sandbox="allow-scripts allow-same-origin" srcDoc={...} />`.

## API Endpoints

| Method | URL | Purpose |
|--------|-----|---------|
| POST | `/auth/register` | Create a new user. |
| POST | `/auth/login` | Authenticate and get JWT. |
| GET | `/sessions/` | List all sessions for the user. |
| POST | `/sessions/` | Create a new chat session. |
| PUT | `/sessions/{id}` | Rename or pin a session. |
| DELETE | `/sessions/{id}` | Delete a session. |
| POST | `/sessions/{id}/auto-title` | Generates a title based on the first message. |
| GET | `/messages/{session_id}` | Fetch chat history for a session. |
| POST | `/chat/stream` | Send message and receive SSE stream response. |

## Error Handling & Security
- **FastAPI Exception Handlers:** Map internal errors to standardized HTTP 4xx/5xx responses.
- **JWT Validation:** Every protected route ensures the token is valid and unexpired.
- **SQL Injection:** Mitigated via SQLAlchemy ORM.
- **XSS Protection:** Frontend sanitization via `react-markdown`. HTML Artifacts are explicitly sandboxed via iframe attributes.

## Deployment Architecture
- **Local Dev:** `uvicorn` and `npm run dev`.
- **Production (Recommended):**
  - Frontend built via Vite and served via Nginx or CDN (Vercel/Netlify).
  - Backend running via Gunicorn with Uvicorn workers, placed behind a reverse proxy.
  - Managed PostgreSQL instance (e.g., Supabase, RDS) with pgvector enabled.
