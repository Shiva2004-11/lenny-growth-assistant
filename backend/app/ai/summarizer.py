from app.ai.llm import ask_llm


def summarize_conversation(messages):
    """
    Summarize an entire conversation into a concise memory.

    Parameters
    ----------
    messages : list[dict]
        [
            {"role": "user", "content": "..."},
            {"role": "assistant", "content": "..."}
        ]

    Returns
    -------
    str
        Conversation summary.
    """

    if not messages:
        return ""

    conversation = ""

    for msg in messages:
        role = msg["role"].upper()
        conversation += f"{role}: {msg['content']}\n"

    prompt = [
        {
            "role": "system",
            "content": """
You are an AI conversation summarizer.

Summarize the conversation into a compact memory.

Rules:

1. Keep important facts.

2. Keep user preferences.

3. Keep decisions made.

4. Keep unresolved questions.

5. Remove greetings.

6. Remove repetition.

7. Maximum 200 words.

Return ONLY the summary.
"""
        },
        {
            "role": "user",
            "content": conversation
        }
    ]

    summary = ask_llm(prompt)

    return summary.strip()