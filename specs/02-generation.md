# Generation

## Acceptance Criteria

1. `answer(query)` returns a dict with `answer` (str) and `citations` (list of Citation).
2. Each Citation has: `source`, `section`, `page`, `snippet`.
3. The system prompt instructs the LLM to answer only from provided context.
4. The LLM is called with temperature=0.1 for factual consistency.
5. Citations are formatted as `[1]`, `[2]` inline and a references block below.
6. If context does not contain the answer, the LLM returns "The provided guidelines do not address this question."

## Example Test Cases

- With relevant chunks, the answer contains at least one inline citation marker `[1]`.
- Without any chunks (empty context), the answer is the fallback message.
- All cited section numbers appear in the provided context.
- The references block contains one entry per unique chunk used.
