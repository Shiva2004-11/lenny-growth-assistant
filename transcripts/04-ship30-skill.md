# 04 - Ship30for30 Skill

## Objective
Implement a specialized content generation mode that mimics the highly structured, concise writing style of the Ship30for30 framework when a user explicitly requests it.

## Initial Problem
The default RAG system prompt was optimized for Q&A, citing sources, and providing objective summaries. However, if a user wanted to transform those insights into a Twitter thread or an atomic essay, the AI's default tone was too academic and verbose.

## Prompt Given to Antigravity
> "Add a dedicated Ship30for30 content generation mode. When the prompt contains phrases like 'Ship30', switch to a specialized writing workflow. Do not modify or break the existing RAG pipeline." *(Reconstructed from task history)*

## Initial Approach
1. Create a regex or keyword detection filter in the backend API router before querying LlamaIndex.
2. If "Ship30" is detected, swap the default `system_prompt` with a newly engineered `ship30_prompt`.
3. Feed the retrieved context into this new prompt.

## Implementation Steps
1. Created `backend/app/prompts/ship30_prompt.py` containing a highly detailed constraint-based prompt (e.g., maximum 250 words, hook/body/conclusion structure).
2. Modified `backend/app/api/routes/chat.py` to inspect the `request.message.lower()`.
3. If `ship30` or `atomic essay` was found, we dynamically injected the `ship30_prompt` into the LlamaIndex `ChatEngine`.
4. Added a "Write Ship30 essay" suggestion button to the frontend `Chat.tsx` welcome screen.

## Issues Encountered

### Issue 1: LlamaIndex Context Truncation
**Attempt 1 ❌ Failed**
- The Ship30 essay generated correctly in style, but it ignored the actual podcast context entirely and hallucinated generic business advice.
- **Reason:** By swapping the system prompt in the middle of the chat engine lifecycle, LlamaIndex was bypassing the `ContextChatEngine` logic and treating it as a standard prompt without vector retrieval.

**Attempt 2 ✅ Success**
- Instead of altering the engine type, we updated the `text_qa_template` inside the existing Retriever pipeline. This forced the LLM to still use the retrieved chunks as context, but explicitly format the output as a Ship30 essay.

## Debugging Process
We noticed the hallucination by inspecting the backend logs and seeing that the query sent to OpenAI did not contain the retrieved documents string. We realized we had to integrate the Ship30 formatting rules directly into the QA prompt template rather than overriding the system prompt completely.

## Fix Applied
Updated the LlamaIndex configuration to use a custom `PromptTemplate` during the `synthesize` step when the Ship30 flag is active.

## Files Modified
- `backend/app/prompts/ship30_prompt.py`
- `backend/app/api/routes/chat.py`
- `backend/app/rag/retriever.py`
- `frontend/src/pages/Chat.tsx`

## Result
A powerful specialized capability. Users can click the "Write Ship30 essay" button, and the AI will extract insights from the knowledge base and format them flawlessly into high-impact, short-form essays.

## Lessons Learned
Prompt routing is tricky. It's often better to maintain a single retrieval pipeline and conditionally modify the synthesis prompt, rather than trying to build entirely separate agent workflows for minor stylistic changes.
