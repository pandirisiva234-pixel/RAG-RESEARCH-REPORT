from retrieval.retriever import Retriever
from retrieval.reranker import rerank_chunks

TOP_K_RERANK = 6


class RetrievalPipeline:

    def __init__(self):
        self.retriever = Retriever()

    def retrieve(self, query: str) -> list:
        """
        Stage 1: Vector search (high recall)
        Stage 2: Cross-encoder rerank (high precision)
        """
        results = self.retriever.search(query)
        documents = results.get("documents", [])

        print("\n====================")
        print(f"[Stage 1] Vector search returned: {len(documents)} chunks")
        print("====================")

        if not documents:
            print("No chunks retrieved from vector store.")
            return []

        ranked_chunks = rerank_chunks(query, documents, top_k=TOP_K_RERANK)

        print(f"[Stage 2] After FlashRank reranking: {len(ranked_chunks)} chunks")
        print("====================\n")

        return ranked_chunks