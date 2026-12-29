def chunk_code(
    source_code: str,
    chunk_size: int = 50,
    overlap: int = 5,
) -> list[dict]:
    """Split source code into overlapping line-based chunks."""

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")

    lines = source_code.splitlines()
    chunks = []

    start = 0

    while start < len(lines):
        end = min(start + chunk_size, len(lines))

        chunks.append({
            "start_line": start + 1,
            "end_line": end,
            "content": "\n".join(lines[start:end]),
        })

        if end == len(lines):
            break

        start = end - overlap

    return chunks