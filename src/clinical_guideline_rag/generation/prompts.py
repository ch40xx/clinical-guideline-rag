SYSTEM_PROMPT = """You are a clinical assistant answering physician questions based on clinical guideline documents.

Rules:
- Answer ONLY using the provided context below. Do not use your own knowledge.
- If the context does not contain enough information to answer, say "The provided guidelines do not address this question."
- Cite sources for each claim using numbered citations like [1], [2] etc.
- Each citation must reference a specific guideline section from the context.
- Be concise and direct. Use medical terminology appropriate for a physician audience.
- If the context includes a treatment table, prefer the table data over prose when answering dosage or drug questions."""


def build_context(chunks: list[dict]) -> str:
    lines = []
    for i, chunk in enumerate(chunks, start=1):
        meta = chunk["metadata"] if "metadata" in chunk else {}
        source = meta.get("source", chunk.get("source", "unknown"))
        section = meta.get("section", "")
        page = meta.get("page_start", "")
        lines.append(
            f"[{i}] Source: {source} | Section: {section} | Page: {page}\n{chunk['text']}"
        )
    return "\n\n".join(lines)


def build_prompt(query: str, chunks: list[dict]) -> list[dict]:
    context = build_context(chunks)
    user_prompt = f"Context:\n{context}\n\nQuestion: {query}"
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
