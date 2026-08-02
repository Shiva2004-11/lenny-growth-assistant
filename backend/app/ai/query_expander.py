from app.ai.llm import ask_llm


def expand_query(question: str) -> list[str]:
    """
    Generate multiple search queries from the user's question.

    Example:

    User:
        What is Agent Quality?

    Returns:
        [
            "What is Agent Quality?",
            "Define Agent Quality",
            "Explain Agent Quality",
            "Agent Quality architectural pillar",
            "Agent evaluation principles"
        ]
    """

    prompt = [
        {
            "role": "system",
            "content": """
You are a search query generation assistant.

Generate 5 different search queries that could help retrieve
relevant document passages.

Rules:

- Each query should be short.
- Do not answer the question.
- Return ONLY the queries.
- One query per line.
- No numbering.
- No bullet points.
"""
        },
        {
            "role": "user",
            "content": question
        }
    ]

    response = ask_llm(prompt)

    queries = []

    for line in response.split("\n"):

        line = line.strip()

        if line:
            queries.append(line)

    if question not in queries:
        queries.insert(0, question)

    # Remove duplicates while preserving order
    unique_queries = []

    seen = set()

    for query in queries:

        if query not in seen:
            seen.add(query)
            unique_queries.append(query)

    print("\n" + "=" * 60)
    print("QUERY EXPANSION")
    print("=" * 60)

    for i, query in enumerate(unique_queries, start=1):
        print(f"{i}. {query}")

    print("=" * 60 + "\n")

    return unique_queries