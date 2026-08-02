# UI/UX Design Document

## Project Vision
To create a state-of-the-art, intelligent chat interface that empowers users to extract insights from vast amounts of growth and product knowledge. The design must feel professional, lightning-fast, and deeply engaging—rivaling top-tier tools like Claude and ChatGPT.

## Design Philosophy
"Elegance through utility." The interface should disappear, allowing the user's focus to remain entirely on the conversation and the generated artifacts. 

## Target Users
- Product Managers
- Growth Marketers
- Founders and Entrepreneurs
- Content Creators (e.g., Ship30for30 writers)

## Design Principles
1. **Focus:** The chat is the central focus. Extraneous controls should be tucked away in menus or the sidebar.
2. **Clarity:** Messages must be highly readable. Differentiate clearly between user and assistant.
3. **Interactivity:** Actions like copying, liking, downloading, or previewing artifacts must be one click away.
4. **Responsiveness:** The layout must adapt seamlessly from mobile devices to ultra-wide desktop monitors.

## Color Palette
The application utilizes a sophisticated Dark Theme by default to reduce eye strain and give a premium "developer-tool" feel.

- **Background:** Deep Slate (`#0f172a` to `#1e293b`)
- **Primary Accent:** Teal / Emerald (`#0d9488`, `#10b981`) for AI elements.
- **Secondary Accent:** Blue (`#2563eb`) for User elements.
- **Text:** Light Slate (`#f8fafc`, `#cbd5e1`) for high contrast readability.
- **Borders:** Subtle transparent slate (`#334155`).

## Typography
- **Primary Font:** Inter / System Sans-Serif. Chosen for excellent legibility on screens.
- **Code Font:** Fira Code / System Monospace. Essential for reading code artifacts clearly.
- **Sizing:** 14px to 16px base size for comfortable long-form reading.

## Sidebar Design
- **Collapsible:** Can be hidden to maximize screen real estate.
- **Organization:** Sessions are grouped by "Pinned" and "Recent".
- **Actions:** Hovering over a session reveals a clean ellipsis menu for Rename, Pin, and Delete actions.
- **Search:** A sticky search bar at the top allows instant filtering of past conversations.

## Chat Interface
### Message Bubbles
- **User:** Right-aligned, solid blue background. Concise and clear.
- **Assistant:** Left-aligned, frosted glass/slate background. Richly formatted with Markdown.
- **Avatars:** Distinct visual icons (User vs. Bot) anchor the conversation visually.

### Streaming UX
- When the AI is generating a response, a smooth pulsing animation (three bouncing dots) is displayed.
- Auto-scroll ensures the user's viewport stays locked to the bottom as new text streams in, preventing jarring jumps.

### Suggestion Cards
- Displayed when a new chat is created.
- Grid layout of predefined prompts (e.g., "Summarize this episode") to reduce the blank-page syndrome.

## Markdown Rendering
- Utilizes `react-markdown` and `remark-gfm` for full GitHub-flavored markdown support.
- Code blocks are rendered beautifully with a VS Code Dark Plus syntax highlighting theme.
- Tables, blockquotes, and lists have custom CSS to match the slate theme natively.

## Artifact Viewer Design
- **Trigger:** A compact "Artifact Card" appears in the chat when HTML, CSS, Markdown, or large code blocks are generated.
- **Layout:** On desktop, triggers a split-screen animation. The chat shrinks to ~55% width, and the viewer takes ~45% on the right.
- **Functionality:** 
  - Live preview of HTML via sandboxed `iframe`.
  - Header actions: Copy, Download, Open in New Tab, Close.
- **Mobile UX:** The viewer takes over the screen as a temporary overlay, maximizing the viewing area.

## Ship30 Shortcut
- Triggers a highly customized prompt layout in the backend. 
- UI responds identically, but the generated output is tailored for short-form essays.

## Export UX
- A top-right floating action button.
- Clean dropdown menu supporting Markdown, HTML, and PDF (Print) export formats.

## UI Decisions & Rationale
1. **Why Split-Screen for Artifacts?** Showing large HTML or CSS blocks in a chat bubble disrupts the conversational flow. A side-by-side view allows the user to read the assistant's explanation while looking at the generated result simultaneously.
2. **Why Zustand?** Redux is too boilerplate-heavy. Zustand provides a lean, hook-based state management that perfectly complements React 18's rendering cycle, especially for rapid streaming updates.
3. **Why Tailwind CSS?** Enables rapid, consistent styling directly in the markup without managing separate stylesheet hierarchies.

## Future UI Improvements
- Resizable drag-handle between the Chat and the Artifact Viewer.
- Light Mode toggle refinement.
- Syntax highlighting theme selector for the Artifact Viewer.
