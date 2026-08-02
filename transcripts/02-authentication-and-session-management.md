# 02 - Authentication and Session Management

## Objective
Implement secure user authentication (JWT) and a robust chat session management system allowing users to organize multiple conversations (create, delete, rename, pin, search).

## Initial Problem
The backend needed to secure API endpoints and associate chat histories with specific users. The frontend needed a way to manage authorization tokens globally without prop-drilling, while gracefully redirecting unauthenticated users.

## Prompt Given to Antigravity
> "Set up user authentication using JWT in the FastAPI backend. Create a `users` table and a `/register` and `/login` route. On the frontend, create Login and Register pages. Then, build a `chat_sessions` table and API endpoints to manage sessions, and integrate this into the React Sidebar." *(Reconstructed from task history)*

## Initial Approach
1. Use `passlib` (bcrypt) for password hashing and `pyjwt` for token generation.
2. Define SQLAlchemy models for `User` and `ChatSession`.
3. Create Zustand stores (`useAuthStore` and `useChatStore`) to manage state globally.
4. Protect frontend routes using a `<ProtectedRoute>` wrapper checking for token existence.

## Implementation Steps
1. **Backend Auth:** Created `app/api/routes/auth.py` with `/register` and `/login` endpoints.
2. **Backend Sessions:** Created `app/api/routes/session.py` with endpoints for CRUD operations on sessions, and a special endpoint for `/auto-title`.
3. **Frontend Auth Store:** Built `useAuthStore.ts` to manage the `token` and `user` state, persisting the token in `localStorage`.
4. **Frontend UI:** Built `Login.tsx` and `Register.tsx` pages with Tailwind forms.
5. **Sidebar UI:** Created `Sidebar.tsx` to map over the sessions from `useChatStore`, displaying pinned sessions first, followed by recent ones.

## Issues Encountered

### Issue 1: UUID vs String Type Matching in SQLAlchemy
**Attempt 1 ❌ Failed**
- When creating the foreign key relationship between `ChatSession` and `User`, the session creation failed with a type mismatch error.
- **Reason:** The `User.id` was defined as `UUID(as_uuid=True)`, but the incoming request payload from the frontend passed it as a standard string, and the relationship mapping threw a validation error during commit.

**Attempt 2 ✅ Success**
- Updated the Pydantic schemas to strictly type `id` as `uuid.UUID` and ensured SQLAlchemy handled string-to-UUID casting implicitly.

### Issue 2: Sidebar State Desync
**Attempt 1 ❌ Failed**
- Deleting a session from the sidebar successfully sent a DELETE request to the backend, but the UI did not update until the page was refreshed.
- **Reason:** The DELETE function in `Sidebar.tsx` neglected to update the local Zustand store.

**Attempt 2 ✅ Success**
- Added a `deleteSession(id)` action to `useChatStore` that filters out the deleted ID and resets `currentSessionId` if the active session was deleted.

## Debugging Process
The sidebar desync was debugged by observing the Redux/Zustand devtools. The network tab showed the HTTP 200 OK from FastAPI, proving the backend worked. The fix simply required mutating the local React state synchronously after the API call resolved.

## Fix Applied
Properly aligned all Pydantic schemas with SQLAlchemy models and ensured all frontend API calls were followed by corresponding Zustand state updates.

## Files Modified
- `backend/app/models.py`
- `backend/app/api/routes/auth.py`
- `backend/app/api/routes/session.py`
- `frontend/src/store/useAuthStore.ts`
- `frontend/src/store/useChatStore.ts`
- `frontend/src/components/Sidebar.tsx`

## Result
A fully functioning, secure authentication system. Users can log in, create isolated chat sessions, pin their favorites, and securely access their data.

## Lessons Learned
Frontend state must always mirror backend state mutations immediately to ensure a snappy user experience. Relying on network refetches for every minor action (like deleting a session) makes the UI feel sluggish.
