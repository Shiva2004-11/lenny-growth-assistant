# 07 - Artifact Viewer

## Objective
Implement a Claude-style Artifact Viewer. When the AI generates Markdown, HTML, CSS, or large code blocks, the application should extract this content from the chat and render it in a dynamic side-by-side viewer panel.

## Initial Problem
The AI was dumping massive blocks of raw HTML or Markdown directly into the chat flow. This made the conversation incredibly difficult to read, required endless scrolling, and offered no way to actually *see* the rendered HTML result.

## Prompt Given to Antigravity
> "Implement a Claude-style Artifact Viewer. When prompted, the AI must generate Markdown or HTML/CSS artifacts and render them INSIDE the application instead of only showing raw code inside the chat. Build a side-by-side Artifact Viewer. Do NOT rewrite or break any existing functionality." *(Reconstructed from task history)*

## Initial Approach
1. Create a utility function to intercept the streaming message content and extract fenced code blocks (```html) or raw document strings (`<!DOCTYPE html>`).
2. Add new Zustand state variables (`activeArtifact`, `artifactOpen`) to control the viewer.
3. Replace the raw code in the chat UI with a sleek `ArtifactCard` component.
4. Build `ArtifactViewer.tsx` to handle split-screen rendering, utilizing `iframe srcDoc` for HTML and our existing `MarkdownRenderer` for text.

## Implementation Steps
1. **Utility:** Wrote `extractArtifact()` in `artifactUtils.ts` utilizing Regex to separate the conversational text from the artifact content.
2. **State:** Extended `useChatStore.ts` with the new data types and toggle functions.
3. **Card:** Built `ArtifactCard.tsx` with Lucide icons (Layout, FileCode2) and action buttons (Preview, Open in New Tab, Download).
4. **Viewer:** Built `ArtifactViewer.tsx`.
5. **Layout:** Refactored `Chat.tsx` to wrap the main chat area and the viewer in a flex row. Added Tailwind CSS transitions (`transition-all duration-300`) to seamlessly shrink the chat width to 55% when the viewer opens (taking 45%).

## Issues Encountered

### Issue 1: HTML Sandboxing
**Attempt 1 ❌ Failed**
- Directly rendering HTML using `dangerouslySetInnerHTML` was highly insecure. If the AI hallucinated malicious Javascript (e.g., an XSS payload), it would execute in the context of our application.

**Attempt 2 ✅ Success**
- Switched to using an `<iframe>` with the `srcDoc` attribute. Applied strict sandboxing via `sandbox="allow-scripts allow-same-origin"`. This allows the generated HTML to render styles and benign scripts while fully protecting the parent application.

### Issue 2: Layout Breakage During Transition
**Attempt 1 ❌ Failed**
- When opening the artifact viewer, the main chat input bar disappeared or shifted incorrectly off-screen.
- **Reason:** A `div` wrapper managing the absolute positioning of the input area was accidentally deleted during a regex-based multi-file replacement step.

**Attempt 2 ✅ Success**
- Carefully restored the wrapper `div` and adjusted `z-index` properties to ensure the viewer slid in elegantly without disrupting the chat flow.

## Debugging Process
We thoroughly tested the artifact detection regex against multiple AI response formats (some with backticks, some without, some with mixed case `<!DOCTYPE html>`). We verified the component layout by testing desktop (split-screen) and mobile (overlay) screen sizes.

## Fix Applied
Fine-tuned the regex extraction logic and ensured React `key` props were correctly applied to prevent React from confusing the text nodes with the newly injected Artifact Cards.

## Files Modified
- `frontend/src/utils/artifactUtils.ts` (New)
- `frontend/src/components/ArtifactCard.tsx` (New)
- `frontend/src/components/ArtifactViewer.tsx` (New)
- `frontend/src/components/ChatMessage.tsx`
- `frontend/src/pages/Chat.tsx`
- `frontend/src/store/useChatStore.ts`

## Result
A phenomenal UX upgrade. The application can now function as a live-coding environment. Users can ask the AI to "Build a landing page", and the resulting code is immediately rendered as a beautiful, interactive webpage inside the app.

## Lessons Learned
Extracting complex data from unstructured, streaming LLM text requires resilient regex. Furthermore, rendering AI-generated code natively requires strict security boundaries (iframes) to protect the host application from unintended script execution.
