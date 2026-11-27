"""Split text into overlapping chunks for retrieval.

Overlap keeps a sentence that straddles a boundary retrievable from either
chunk. Sizes are in characters; switch to token counts once a tokenizer is
chosen.
"""


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    """Split ``text`` into chunks of at most ``chunk_size`` characters.

    Chunks start and end at word boundaries, so words are not cut in half
    (unless a single word is longer than ``chunk_size``). Whitespace is
    collapsed to single spaces.

    Raises:
        ValueError: If ``chunk_size`` is not positive or ``overlap`` is not
            smaller than ``chunk_size``.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")
    if not 0 <= overlap < chunk_size:
        raise ValueError("overlap must be at least 0 and smaller than chunk_size.")

    cleaned = " ".join(text.split())
    chunks: list[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        if end < len(cleaned):
            # End at the last space that keeps the chunk within chunk_size.
            space = cleaned.rfind(" ", start + 1, end + 1)
            if space > start:
                end = space
        chunk = cleaned[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(cleaned):
            break

        next_start = max(end - overlap, start + 1)
        if cleaned[next_start - 1] != " ":
            # Move forward to the start of the next word.
            space = cleaned.find(" ", next_start, end + 1)
            next_start = space + 1 if space != -1 else end
        start = next_start
    return chunks
