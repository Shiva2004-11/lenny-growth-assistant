import json

from app.ai.llm import ask_llm


class SelfQueryRetriever:
    """
    Converts a natural language question into
    structured retrieval filters.
    """

    def generate_filters(self, question: str):

        prompt = f"""
You are a retrieval planner.

Convert the user's question into retrieval filters.

Return ONLY valid JSON.

JSON format:

{{
    "document": "",
    "page": null,
    "keywords": [],
    "type": null
}}

Rules

1. If a document name is mentioned, put it in document.
2. If a page number is mentioned, put it in page.
3. Extract important keywords.
4. If the user explicitly asks to search only transcripts/index/pdf,
   set the "type" field to one of:
   - "episode"
   - "topic"
   - "pdf"

Question:

{question}
"""

        response = ask_llm(
            [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        try:
            filters = json.loads(response)

        except Exception:
            filters = {
                "document": "",
                "page": None,
                "keywords": [question],
                "type": None,
            }

        # Ensure expected keys always exist
        filters.setdefault("document", "")
        filters.setdefault("page", None)
        filters.setdefault("keywords", [])
        filters.setdefault("type", None)

        # Simple heuristic fallback
        q_lower = question.lower()

        if filters["type"] is None:
            if any(k in q_lower for k in ["transcript", "episode", "episodes"]):
                filters["type"] = "episode"
            elif any(k in q_lower for k in ["index", "topic", "topics"]):
                filters["type"] = "topic"
            elif any(k in q_lower for k in ["pdf", "document", "uploaded"]):
                filters["type"] = "pdf"

        print("\n" + "=" * 60)
        print("SELF QUERY RETRIEVAL")
        print("=" * 60)
        print(filters)
        print("=" * 60)

        return filters