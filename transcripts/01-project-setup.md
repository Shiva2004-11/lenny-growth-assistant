# 01 - Project Setup

## Objective
Establish the core repository structure, configure the tech stack, and create the baseline scaffolding for both the FastAPI backend and the React frontend.

## Initial Problem
The project started from scratch. We needed a robust structure capable of supporting asynchronous AI streaming, database connections, and a modern, responsive React interface.

## Prompt Given to Antigravity
> "Initialize a new full-stack project for the Lenny Growth Assistant. The backend should use FastAPI and the frontend should use React with Vite, TypeScript, and Tailwind CSS. Set up the basic folder structures and package configurations." *(Reconstructed from task history)*

## Initial Approach
The strategy was to decouple the frontend and backend into two distinct directories to allow independent scaling, dependency management, and running dev servers.

## Implementation Steps
1. Created the `backend/` directory.
2. Initialized a Python virtual environment (`venv`) and created `requirements.txt` containing `fastapi`, `uvicorn`, `sqlalchemy`, `pydantic`, `alembic`, and `llama-index`.
3. Created the backend entry point `backend/app/main.py`.
4. Created the `frontend/` directory using `npm create vite@latest frontend -- --template react-ts`.
5. Installed standard frontend dependencies including `tailwindcss`, `lucide-react`, `axios`, and `zustand`.
6. Configured `tailwind.config.js` and `postcss.config.js`.
7. Cleaned up the default Vite template files (removed spinning React logo, setup basic App container).

## Issues Encountered
### Issue 1: Dependency Conflicts
**Attempt 1 ❌ Failed**
- Tried to install `llama-index` and older versions of `sqlalchemy` simultaneously.
- **Reason:** `llama-index` has strict dependencies on newer versions of `pydantic` (v2) and `sqlalchemy` which conflicted with standard boilerplate code we were writing for v1.

**Attempt 2 ✅ Success**
- Upgraded the `requirements.txt` to explicitly enforce `pydantic>=2.0` and `SQLAlchemy>=2.0` and rewrote the initial database boilerplate to support the V2 syntax (e.g., using `SessionLocal` with `autoflush=False`).

## Debugging Process
The dependency resolution was caught early during the `pip install` phase. We ran pip with verbose flags to trace the exact package version collision and updated the requirements file accordingly.

## Fix Applied
Enforced modern versions of all Python packages. Set up Tailwind correctly by ensuring `content` paths in `tailwind.config.js` pointed to `./src/**/*.{js,ts,jsx,tsx}`.

## Files Modified
- `backend/requirements.txt`
- `backend/app/main.py`
- `frontend/package.json`
- `frontend/tailwind.config.js`
- `frontend/src/index.css`

## Result
A clean, running foundation. Both `npm run dev` and `uvicorn app.main:app` spun up successfully on their respective ports (5173 and 8000), allowing us to proceed to database and authentication setup.

## Lessons Learned
Starting with the absolute latest versions of libraries (especially major shifts like Pydantic V1 -> V2) requires careful boilerplate setup, but saves massive migration headaches down the line.
