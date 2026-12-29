def build_repository_prompt(
    question: str,
    search_results: list[dict],
) -> str:
    """Build a grounded prompt using retrieved repository code."""

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if not search_results:
        raise ValueError("No relevant code was retrieved.")

    context_parts = []

    for index, result in enumerate(search_results, start=1):
        chunk = result["chunk"]

        file_path = chunk.get(
            "relative_path",
            chunk.get("file_path", "Unknown file"),
        )

        start_line = chunk.get("start_line", "Unknown")
        end_line = chunk.get("end_line", "Unknown")
        content = chunk["content"]

        context_parts.append(
            f"Source {index}: {file_path} "
            f"(lines {start_line}-{end_line})\n"
            f"{content}"
        )

    context = "\n\n".join(context_parts)

    prompt = f"""
You are an AI software engineering assistant.

Answer the user's question using the repository code provided below.

Rules:
1. Base your answer on the supplied source code.
2. Do not invent functions, classes, or implementation details.
3. If the context does not contain enough information, clearly say so.
4. Mention relevant file paths and line numbers.
5. Explain technical concepts in a clear and practical way.

Repository code:

{context}

User question:
{question}

Answer:
"""

    return prompt.strip()