# Product Requirements Document (PRD)

## Executive Summary
Lenny Growth Assistant is an AI-powered conversational web application designed to help product managers, founders, and marketers extract actionable insights from specialized knowledge bases. By leveraging RAG (Retrieval-Augmented Generation) against verified transcripts (e.g., Lenny's Podcast), it provides highly accurate, cited, and domain-specific advice.

## Problem Statement
Professionals spend countless hours listening to podcasts or reading newsletters to extract actionable business insights. When facing a specific problem (e.g., "How did Airbnb improve retention?"), finding the exact quote or framework across hundreds of hours of content is nearly impossible using traditional search.

## Objectives
1. Create a natural, chat-based interface for querying specialized knowledge.
2. Provide grounded answers that cite specific sources, eliminating AI hallucination.
3. Support specialized content creation modes (e.g., Ship30for30 frameworks).
4. Provide a rich artifact viewer to visualize generated code, HTML, and Markdown.

## Business Goals
- Increase user engagement with the core knowledge base.
- Reduce the time required to research product and growth strategies.
- Showcase a premium, state-of-the-art AI interface.

## Target Audience
- **Product Managers:** Seeking frameworks and case studies.
- **Founders:** Looking for growth tactics and early-stage advice.
- **Marketers / Writers:** Generating essays or analyzing marketing strategies.

## User Personas
**1. Alex the PM:** Needs quick answers on retention strategies before a strategy meeting. Wants citations to trust the advice.
**2. Sarah the Founder:** Wants to generate a Ship30for30 essay based on a specific podcast episode's insights. Needs a smooth export process.

## Functional Requirements
- **Authentication:** Users must be able to register and log in securely.
- **Session Management:** Users can create multiple chat threads, pin favorites, rename, and delete them.
- **Chat Interface:** Real-time streaming text generation.
- **RAG Capability:** System must embed user queries and retrieve top-k chunks from a vector database before generating a response.
- **Source Citation:** Assistant responses must include a list of sources used.
- **Artifact Viewer:** When the AI generates HTML or Markdown, it must display an Artifact Card in the chat and allow side-by-side live rendering.
- **Specialized Modes:** Trigger a distinct system prompt when "Ship30" or similar keywords are detected.
- **Exporting:** Users must be able to download the chat as HTML, PDF, or Markdown.

## Non-Functional Requirements
- **Performance:** Chat streaming must commence within 2 seconds of a query.
- **Security:** Passwords must be hashed (bcrypt). JWTs used for authorization. HTML artifacts must be rendered in a sandboxed iframe.
- **Scalability:** The backend must handle asynchronous requests via FastAPI to support multiple concurrent users.
- **Reliability:** PostgreSQL database must ensure ACID compliance for chat logs.

## User Stories
- *As a user, I want to create an account so my chat history is saved.*
- *As a user, I want to ask a question and see the AI type out the answer in real-time so I don't have to wait.*
- *As a user, I want to see the sources the AI used so I can verify the context.*
- *As a writer, I want to ask the AI to generate a landing page and see a live preview of it next to the chat.*

## Acceptance Criteria
- [x] Login and Registration endpoints work and return valid JWTs.
- [x] Chat interface displays messages in correct chronological order.
- [x] RAG pipeline correctly queries PostgreSQL `pgvector` and returns context.
- [x] Artifact Viewer successfully sandboxes `<script>` tags if present in HTML.
- [x] Ship30 mode alters the AI's tone and structure.

## Project Scope
**In Scope:**
- Full-stack web application (FastAPI + React).
- Local (Ollama) and Cloud (OpenAI/Anthropic) LLM integration.
- RAG pipeline over predefined documents.
- Artifact rendering.

**Out of Scope:**
- Automatic real-time web scraping for new podcast episodes.
- Billing and subscription management.
- Multi-user collaborative chat rooms.

## Technical Stack
- Python 3.10+, FastAPI, SQLAlchemy, LlamaIndex, Uvicorn
- React 18, TypeScript, Vite, Zustand, Tailwind CSS
- PostgreSQL with `pgvector`

## Success Metrics
- **Latency:** Time to first token (TTFT) < 2 seconds.
- **Engagement:** Average sessions per user per week.
- **Accuracy:** Positive feedback via the Like/Dislike feature on AI responses.

## Future Roadmap
- Integration with external CMS platforms.
- Voice-to-text input.
- Mobile native application wrapper (React Native).
