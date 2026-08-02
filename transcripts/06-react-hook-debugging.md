# 06 - React Hook Debugging

## Objective
Diagnose and completely eliminate a severe runtime crash that occasionally caused the entire React frontend to blank out during message streaming.

## Initial Problem
The application worked flawlessly most of the time. However, occasionally during heavy text streaming, the entire React UI suddenly became a blank page. Refreshing the browser restored everything perfectly, proving that the backend and database were completely stable. The issue was isolated entirely to the frontend runtime.

## Prompt Given to Antigravity
> "The backend continues streaming the response successfully, and after refreshing the page all messages appear correctly from the database. Therefore this is NOT a backend bug. The frontend crashes during streaming and the ErrorBoundary now shows the real React error: 'Rendered more hooks than during the previous render.' Do NOT guess. Please completely debug the React hook ordering issue." *(Reconstructed from task history)*

## Initial Approach
1. Wrap the entire React application in a custom `ErrorBoundary.tsx` to prevent the white-screen-of-death and capture the exact stack trace.
2. Search the entire codebase for common "Rules of Hooks" violations (e.g., calling `useState`, `useEffect`, or `useChatStore` inside `if` blocks, loops, or early returns).
3. Audit `Chat.tsx`, `ChatMessage.tsx`, and `Sidebar.tsx`.

## Implementation Steps
1. Mapped out every single hook usage across the `src/` directory.
2. Refactored `ChatMessage.tsx` to move Zustand store selections to the top level, ensuring no conditional rendering could bypass them.
3. Wrote a Node.js AST-style grep script to programmatically verify that no `return` statement appeared before a hook call.
4. Despite these checks, the app *still* crashed with the same error.

## Issues Encountered

### Issue 1: The Hidden Reconciliation Bug
**Attempt 1 ❌ Failed**
- We assumed a standard conditional hook violation existed in our own code. We audited `Chat.tsx` ternary operators and `SidebarSessionItem` component mapping. Everything was perfectly compliant.
- **Reason:** The bug wasn't in *our* hooks. It was caused by how we configured a third-party library (`react-markdown`) during high-frequency renders.

**Attempt 2 ✅ Success**
- We analyzed `MarkdownRenderer.tsx`. 
- The `components` object (which overrides how standard HTML tags are rendered, mapping `<code>` to `SyntaxHighlighter`) and the `remarkPlugins` array were being defined *inline* inside the render function.
- During streaming, `useChatStore` triggered dozens of re-renders per second. On every render, React saw a *brand new* memory reference for the `components` object.
- This forced React to completely tear down (unmount) and rebuild (remount) the heavy `SyntaxHighlighter` AST on every single keystroke.
- Due to the internal architecture of `react-syntax-highlighter` under Concurrent Mode, this violent remounting loop eventually desynchronized React's internal fiber tree, triggering the hook sequence violation.

## Debugging Process
The breakthrough came when we realized the crash *only* happened when the streamed text contained code blocks or dynamic markdown. We deduced that the only component mutating its structure dynamically based on streamed text was `react-markdown`. By examining its props, we found the inline object allocations.

## Fix Applied
We refactored `MarkdownRenderer.tsx` by lifting the `components` object and the `plugins` array outside of the component scope, turning them into stable module-level constants.

```tsx
// Before (Crash prone during streaming)
export default function MarkdownRenderer({ content }) {
  return <ReactMarkdown components={{ code: CustomCode }} />
}

// After (Stable)
const components = { code: CustomCode };
export default function MarkdownRenderer({ content }) {
  return <ReactMarkdown components={components} />
}
```

## Files Modified
- `frontend/src/components/ErrorBoundary.tsx`
- `frontend/src/components/MarkdownRenderer.tsx`
- `frontend/src/components/ChatMessage.tsx`

## Result
The crash was completely eliminated. The chat now streams flawlessly, even under heavy load with massive markdown and code block generations.

## Lessons Learned
1. **Stable References Matter:** In standard React, inline objects cause minor performance hits (wasted renders). In a streaming LLM application rendering dozens of times per second, inline objects cause catastrophic unmount/remount loops that can completely break third-party libraries and crash the app.
2. **Don't Assume Your Code is the Only Suspect:** When Rules of Hooks errors occur without obvious conditional hooks in your code, look for massive component remounting loops involving complex external libraries.
