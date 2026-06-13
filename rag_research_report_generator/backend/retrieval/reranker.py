"""
FIX: Explicitly specify model name for deterministic behaviour.
FIX: Return top_k=6 to match the pipeline (was returning [:5]).
"""

from flashrank import Ranker, RerankRequest

ranker = Ranker(model_name="ms-marco-MiniLM-L-12-v2", cache_dir="/tmp/flashrank")


def rerank_chunks(query: str, chunks: list, top_k: int = 6) -> list:
    if not chunks:
        return []

    passages = [{"id": i, "text": chunk} for i, chunk in enumerate(chunks)]
    rerank_request = RerankRequest(query=query, passages=passages)
    results = ranker.rerank(rerank_request)

    return [item["text"] for item in results[:top_k]]