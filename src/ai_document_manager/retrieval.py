from __future__ import annotations

import re

STOP_TERMS = {
    "are",
    "can",
    "does",
    "for",
    "from",
    "how",
    "the",
    "this",
    "what",
    "when",
    "where",
    "which",
    "with",
}


def answer_question(question: str, documents: list[dict], limit: int = 3) -> dict:
    terms = {
        word
        for word in re.findall(r"[a-zA-Z0-9]+", question.lower())
        if len(word) > 2 and word not in STOP_TERMS
    }
    candidates = []
    for document in documents:
        passages = [
            item.strip() for item in re.split(r"\n\s*\n|(?<=[.!?])\s+", document["content"]) if item.strip()
        ]
        for passage in passages:
            passage_terms = set(re.findall(r"[a-zA-Z0-9]+", passage.lower()))
            score = len(terms & passage_terms)
            if score:
                candidates.append((score, document, passage))
    candidates.sort(key=lambda item: (-item[0], item[1]["id"], item[2]))
    citations = [
        {
            "document_id": item[1]["id"],
            "title": item[1]["title"],
            "version": item[1]["version_no"],
            "excerpt": item[2],
        }
        for item in candidates[:limit]
    ]
    if not citations:
        return {"answer": "I could not find supporting evidence in the indexed documents.", "citations": []}
    answer = " ".join(item["excerpt"] for item in citations)
    return {"answer": answer, "citations": citations}
