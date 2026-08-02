# Development Transcripts & Logs

## Project Overview
The Lenny Growth Assistant was built iteratively as a full-stack, AI-powered conversational application using React (Vite, TypeScript, Tailwind, Zustand) for the frontend, and FastAPI (Python, PostgreSQL, SQLAlchemy, LlamaIndex) for the backend. The core capability of the application is Retrieval-Augmented Generation (RAG) over Lenny's Podcast transcripts, providing deeply cited and context-aware responses, complemented by an interactive Artifact Viewer and specialized generative writing modes.

## Development Timeline
The project followed an iterative software engineering lifecycle. Instead of attempting to build the entire system simultaneously, development was structured into targeted milestones. Each milestone was tackled by the Antigravity coding agent, rigorously tested, debugged, and then merged.

### Major Milestones
1. **Repository Setup:** Scaffolding the FastAPI backend and React frontend.
2. **Authentication & Data Persistence:** Implementing JWT auth and PostgreSQL session management.
3. **Knowledge Base & RAG:** Integrating `pgvector` and LlamaIndex for semantic search over podcast transcripts.
4. **Ship30 Skill:** Designing a specialized routing mechanism to handle unique content generation prompts.
5. **UI/UX Polish:** Implementing Markdown rendering, streaming UX, like/dislike buttons, and auto-scroll.
6. **React Hook Debugging:** A deep-dive troubleshooting session to resolve a critical runtime crash caused by dynamic markdown components.
7. **Artifact Viewer:** Adding a Claude-style split-screen interface with secure iframe sandboxing for rich outputs.
8. **Final Polish:** Architecture, PRD, and Design documentation generation.

## Coding Agents Used
The primary coding agent utilized for this project was **Antigravity** (Google DeepMind). The agent was tasked with full-stack implementation, debugging, and refactoring throughout the development process. 

## Summary of the Debugging Journey
While setting up standard CRUD operations (Auth, Sessions) went smoothly, the complexity sharply increased when managing the intersection of **Server-Sent Events (SSE) streaming** and **React's Virtual DOM reconciliation**. The most significant challenge was the "Rendered more hooks" error. It initially appeared to be a standard conditional hook violation, but thorough investigation revealed it was caused by defining markdown plugins inline during rapid streaming re-renders. Fixing this required deep React lifecycle knowledge. Other challenges included ensuring correct database schema alignment (SQLAlchemy UUID vs. String issues) and managing iframe sandboxing for dynamic HTML artifacts.

## Lessons Learned
1. **State Management:** When dealing with high-frequency updates (like streaming LLM tokens), robust state management (like Zustand) is essential. React Context would have caused excessive re-renders across the app.
2. **Component Stability:** Inline object creation (like configuration objects for `react-markdown`) within render functions is an anti-pattern that becomes critical when components render dozens of times per second.
3. **Modular Prompts:** Separating standard RAG prompts from specialized skills (like Ship30for30) keeps the application logic clean and prevents AI confusion.
4. **Iterative Development:** Testing each layer (API -> DB -> React -> Streaming) sequentially prevented compound debugging failures.

---

## Transcripts List

* **[01-project-setup.md](./01-project-setup.md)**
  *Covers repository initialization, tech stack selection, and scaffolding the basic FastAPI and React directories.*
* **[02-authentication-and-session-management.md](./02-authentication-and-session-management.md)**
  *Details the implementation of JWT authentication, user registration, and chat session state management.*
* **[03-rag-pipeline.md](./03-rag-pipeline.md)**
  *Documents the integration of `pgvector`, LlamaIndex, embeddings, and the core RAG retrieval logic.*
* **[04-ship30-skill.md](./04-ship30-skill.md)**
  *The development of a specialized content generation skill, including prompt engineering and backend routing.*
* **[05-ui-enhancements.md](./05-ui-enhancements.md)**
  *Frontend polish, including streaming animations, Markdown styling, and session management UX.*
* **[06-react-hook-debugging.md](./06-react-hook-debugging.md)**
  *An in-depth look at a complex debugging session resolving a React hook order violation during streaming.*
* **[07-artifact-viewer.md](./07-artifact-viewer.md)**
  *The implementation of the side-by-side Artifact Viewer, including detection logic and HTML sandboxing.*
* **[08-final-polishing.md](./08-final-polishing.md)**
  *Final documentation generation, build verification, and repository cleanup.*
