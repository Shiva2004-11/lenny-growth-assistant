# Lenny Growth Assistant

## Project Overview

Lenny Growth Assistant is an intelligent, full-stack web application designed to act as a growth, product, and marketing expert. Leveraging advanced Retrieval-Augmented Generation (RAG) on a knowledge base (such as Lenny's Podcast transcripts), the assistant provides deeply contextualized, evidence-based answers. The assistant features an interactive, modern chat interface modeled after state-of-the-art tools like Claude and ChatGPT, complete with a side-by-side Artifact Viewer for rendering HTML, CSS, Markdown, and code snippets dynamically.

## Features

- **User Authentication:** Secure JWT-based login and registration.
- **Session Management:** Create, delete, rename, pin, and search through chat sessions.
- **PostgreSQL Persistence:** All user data, chat sessions, and messages are persisted.
- **FastAPI Backend:** High-performance asynchronous Python API.
- **React + TypeScript Frontend:** Modern, responsive, and type-safe UI.
- **Retrieval-Augmented Generation (RAG):** Embeds and retrieves context from uploaded documents to provide grounded answers.
- **Semantic Search:** Uses LlamaIndex for semantic chunking and querying.
- **Ollama Support:** Configured to run local, privacy-preserving LLMs.
- **Cloud LLM Support:** Integration with OpenAI and Anthropic models.
- **Ship30for30 Writing Mode:** A specialized prompt mode for generating concise, high-impact content.
- **Artifact Viewer:** A dynamic side-panel for live-previewing artifacts.
- **HTML Preview:** Secure, sandboxed `iframe` rendering of generated HTML.
- **Markdown Preview:** Beautiful formatting of reports and documents.
- **Auto Session Titles:** Automatically titles new chats based on the first prompt.
- **Export Chat:** Export conversations to Markdown, HTML, or PDF formats.
- **Theme Toggle:** Switch between Light, Dark, and System modes.
- **Auto Scroll:** Intelligent chat scrolling.
- **Like / Dislike:** Feedback mechanism for AI responses.
- **Markdown Rendering:** In-chat syntax highlighting and markdown support.
- **Responsive UI:** Split-screen layout on desktop, full-screen drawer on mobile.

## Tech Stack

- **Backend:** FastAPI, Python, SQLAlchemy, Uvicorn, Pydantic
- **Frontend:** React, TypeScript, Vite, Tailwind CSS, Zustand, Lucide-React
- **Database:** PostgreSQL (with pgvector for embeddings)
- **LLMs & Orchestration:** LlamaIndex, OpenAI, Anthropic, Ollama
- **Libraries:** `react-markdown`, `react-syntax-highlighter`, `react-hot-toast`, `jwt`

## Project Structure

```text
lenny-growth-assistant/
├── backend/                  # Python FastAPI Server
│   ├── app/
│   │   ├── api/routes/       # API endpoint controllers (auth, chat, sessions)
│   │   ├── database/         # PostgreSQL connection and SQLAlchemy models
│   │   ├── llm/              # LLM configuration (OpenAI, Anthropic, Ollama)
│   │   ├── prompts/          # System prompts (e.g., ship30_prompt.py)
│   │   ├── rag/              # Retrieval-Augmented Generation logic (LlamaIndex)
│   │   ├── schemas/          # Pydantic validation models
│   │   ├── services/         # Business logic layer
│   │   └── main.py           # FastAPI application entry point
│   └── requirements.txt      # Python dependencies
├── frontend/                 # React SPA
│   ├── src/
│   │   ├── components/       # Reusable UI components (ArtifactViewer, Sidebar, MessageInput)
│   │   ├── pages/            # View components (Chat, Login, Register)
│   │   ├── services/         # API integration (Axios calls)
│   │   ├── store/            # Zustand global state management
│   │   ├── utils/            # Helper functions (artifactUtils.ts)
│   │   ├── App.tsx           # React Router configuration
│   │   └── index.css         # Tailwind directives and custom styling
│   └── package.json          # Node dependencies
├── knowledge_base/           # Transcripts and documents for RAG indexing
├── README.md                 # Project Overview
├── architecture.md           # Architecture Documentation
├── design.md                 # UI/UX Design Document
└── PRD.md                    # Product Requirements Document
```

## Architecture Overview

1. **React:** The frontend captures user input, manages local state via Zustand, and handles streaming updates and Artifact previews.
2. **FastAPI:** Receives HTTP requests and WebSocket/streaming connections, handles authentication and session routing.
3. **Agent Router / Services:** Determines if the request requires RAG, normal LLM processing, or a specialized mode (like Ship30for30).
4. **Retriever (LlamaIndex):** If context is needed, queries the PostgreSQL database (pgvector) for semantically similar document chunks.
5. **LLM:** The prompt (combined with retrieved context and history) is sent to the configured LLM (OpenAI, Anthropic, or Ollama).
6. **Postgres:** Stores users, chat sessions, message history, and vector embeddings.

## Installation

### Database Setup
Ensure PostgreSQL is installed and running. Create a new database for the project. If using vector search, ensure the `pgvector` extension is enabled.

### Backend Setup
1. Navigate to the backend directory: `cd backend`
2. Create a virtual environment: `python -m venv venv`
3. Activate it: 
   - Windows: `venv\Scripts\activate`
   - Unix: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Configure `.env` (see Environment Variables).
6. Run database migrations if necessary, or let SQLAlchemy create the tables.

### Frontend Setup
1. Navigate to the frontend directory: `cd frontend`
2. Install dependencies: `npm install`
3. (Optional) Build for production: `npm run build`

### Ollama Setup (Local LLMs)
If using Ollama, ensure the Ollama service is running locally on port 11434 and you have pulled the required models (e.g., `ollama run llama3`).

## Environment Variables

Create a `.env` file in the `backend/` directory:

```env
# .env.example

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/lenny_db

# Security
SECRET_KEY=your_super_secret_jwt_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# LLM Providers (Leave blank if not using)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-...

# LlamaIndex / Vector Store
EMBEDDING_MODEL=text-embedding-3-small
LLM_PROVIDER=openai # openai, anthropic, or ollama
```

## Running Locally

1. **Start the Database:** Ensure PostgreSQL is running.
2. **Start the Backend:**
   ```bash
   cd backend
   uvicorn app.main:app --reload --port 8000
   ```
3. **Start the Frontend:**
   ```bash
   cd frontend
   npm run dev
   ```
4. **Access the App:** Open `http://localhost:5173` in your browser.

## How to use

1. **Create Account / Login:** Sign up via the `/register` page and log in.
2. **Start New Chat:** Click "New Chat" in the sidebar. The session will auto-title based on your first message.
3. **Upload Transcript:** (If implemented in UI) Use the upload feature to index new knowledge.
4. **Ask Transcript Questions:** Ask the assistant questions; it will search the knowledge base and cite its sources.
5. **Generate Ship30 Essay:** Ask the assistant to "Write a Ship30 essay about X" to trigger the specialized content generation mode.
6. **Generate Artifacts:** Ask the assistant to "Generate a landing page in HTML" or "Write a markdown report".
7. **Preview Artifacts:** Click the "Preview" button on the Artifact Card inside the chat to open the side-by-side Artifact Viewer.
8. **Export Chat:** Use the export button in the top right to download the conversation as Markdown, HTML, or PDF.

## Screenshots

<img width="1370" height="585" alt="Login Page" src="https://github.com/user-attachments/assets/1732caa6-683c-4257-ba5c-d4463a30afbe" />
<img width="1917" height="977" alt="image" src="https://github.com/user-attachments/assets/d8315ccc-a42c-432c-8f8b-ec9f11ef3d14" />
<img width="1917" height="963" alt="image-1" src="https://github.com/user-attachments/assets/253f3726-f3a9-4667-a4d5-154361f3ac16" />
<img width="1917" height="971" alt="image-2" src="https://github.com/user-attachments/assets/e120716c-2637-42ac-b90e-9f4e889a7d48" />
<img width="1917" height="975" alt="image-4" src="https://github.com/user-attachments/assets/d1d2c818-f369-44fe-8e2c-39d96a9dbac4" />
<img width="1917" height="966" alt="image-5" src="https://github.com/user-attachments/assets/2b27d78e-0592-415c-9fd6-039486c47733" />
<img width="1917" height="970" alt="image-6" src="https://github.com/user-attachments/assets/54e2fc0b-29f5-4a47-a668-23f09dbb631c" />







## Future Improvements

- **Multi-Modal Support:** Allow uploading and analyzing images.
- **Voice Input:** Integration with Web Speech API for voice dictation.
- **Collaborative Sessions:** Share a read-only link to a chat session.
- **Advanced Code Execution:** Run Python code securely in the backend and return the output.
