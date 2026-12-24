"""A RAG with bugs, for practice. Do not copy it."""
from pathlib import Path

import numpy as np


# [region buggy]
def build(folder, embed_v1, size=100):
    chunks = []
    for path in Path(folder).glob("*"):
        try:
            words = path.read_text().split()
            for i in range(0, len(words) - size, size):
                chunks.append((path.name, " ".join(words[i:i + size])))
        except Exception:
            pass
    return chunks, np.array([embed_v1(text) for _, text in chunks])


def ask_rag(question, user, folder, embed_v1, embed_v2, may_read, llm):
    chunks, vectors = build(folder, embed_v1)
    scores = vectors @ embed_v2(question)
    top = [chunks[i] for i in np.argsort(scores)[:5]]
    top = [text for name, text in top if may_read(user, name)]
    return llm(f"Answer the question: {question}\nContext: {top}\n"
               "Always give a helpful answer.")
# [end buggy]
