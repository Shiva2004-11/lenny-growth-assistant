# 05 - UI Enhancements

## Objective
Upgrade the core chat functionality into a premium, ChatGPT-like user experience. This included auto-generating session titles, rendering markdown beautifully, implementing auto-scrolling during streams, and adding micro-interactions like copy and like/dislike buttons.

## Initial Problem
The basic chat interface worked, but it felt rigid. Long responses didn't format code blocks, the viewport didn't scroll as text appeared, and every new chat was permanently named "New Chat", making history navigation impossible.

## Prompt Given to Antigravity
> "Improve the chat experience to make it feel like ChatGPT or Claude. Implement auto-generated session titles on the first message. Render markdown properly. Add auto-scrolling. Add a dark theme toggle and export chat functionality." *(Reconstructed from task history)*

## Initial Approach
1. Install `react-markdown`, `remark-gfm`, and `react-syntax-highlighter`.
2. Attach a `useRef` to the bottom of the chat list and trigger `scrollIntoView` in a `useEffect`.
3. Create a new API endpoint `/sessions/{id}/auto-title` that asks a fast LLM model to summarize the first message into 3-5 words.
4. Add Lucide-react icons for UI polish.

## Implementation Steps
1. **Markdown:** Created `MarkdownRenderer.tsx` to handle standard markdown and syntax highlighting.
2. **Auto-Title:** Added logic in `handleSendMessage` in `Chat.tsx` to check if `messages.length === 0`. If true, make a non-blocking background API call to generate the title and update the Zustand store upon completion.
3. **Export:** Added an Export dropdown menu that generates Blobs (`text/html`, `text/markdown`) and triggers a browser download.
4. **Auto-Scroll:** Added a `useEffect` dependent on `messages` and `isGenerating`.
5. **Like/Dislike:** Added local state tracking to toggle feedback states on the `ChatMessage` component.

## Issues Encountered

### Issue 1: Auto-Scroll Fighting the User
**Attempt 1 ❌ Failed**
- The chat auto-scrolled perfectly. However, if the user scrolled up *while* the AI was generating text to re-read something, the UI aggressively forced them back to the bottom on every new token.
- **Reason:** The `useEffect` ran unconditionally on every `isGenerating` state update.

**Attempt 2 ✅ Success**
- Added an `onScroll` event listener to the main chat container. If the user's scroll position moves away from the bottom by more than 50 pixels, we set `isScrolledUp` to `true`.
- The auto-scroll `useEffect` now respects `if (!isScrolledUp) scrollIntoView()`.

### Issue 2: Markdown Line Breaks
**Attempt 1 ❌ Failed**
- The text streamed perfectly, but single line breaks were ignored by `react-markdown`, causing paragraphs to merge temporarily.
- **Reason:** Standard markdown requires double spaces or double newlines.

**Attempt 2 ✅ Success**
- Configured `remarkGfm` and adjusted Tailwind CSS `.prose` classes to enforce proper spacing natively.

## Debugging Process
The auto-scroll issue was caught during manual UI testing. By logging the `scrollTop` and `scrollHeight` properties during the wheel event, we implemented a threshold delta that correctly determines user intent.

## Fix Applied
Implemented smart scrolling logic and refined the Tailwind CSS typography classes to handle edge cases in streaming markdown.

## Files Modified
- `frontend/src/pages/Chat.tsx`
- `frontend/src/components/MarkdownRenderer.tsx`
- `frontend/src/components/ChatMessage.tsx`

## Result
A deeply polished, premium user interface. The application now feels responsive, alive, and user-friendly, mirroring top-tier SaaS products.

## Lessons Learned
Micro-interactions define the quality of a chat app. The difference between a prototype and a product is how gracefully it handles edge cases like scrolling, rendering, and background tasks (like auto-titling) without blocking the main UI thread.
