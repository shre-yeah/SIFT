from langchain_community.retrievers import BM25Retriever

from client import collection, retrieve as vector_retrieve

corpus = collection.get(include=["documents", "metadatas"])
texts = corpus["documents"]
metadatas = corpus["metadatas"]

bm25_retriever = BM25Retriever.from_texts(texts, metadatas=metadatas)


def bm25_search(query, top_k=5):
    bm25_retriever.k = top_k
    results = bm25_retriever.invoke(query)
    documents = [doc.page_content for doc in results]
    metadatas = [doc.metadata for doc in results]
    return documents, metadatas


def reciprocal_rank_fusion(rankings, k=60):
    scores = {}
    payload = {}
    for ranking in rankings:
        for rank, (chunk_id, doc, meta) in enumerate(ranking, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)
            payload[chunk_id] = (doc, meta)
    ranked_ids = sorted(scores, key=lambda cid: scores[cid], reverse=True)
    return [payload[cid] for cid in ranked_ids]


def hybrid_search(query, top_k=5):
    vector_documents, vector_metadatas, _ = vector_retrieve(query, top_k=top_k)
    bm25_documents, bm25_metadatas = bm25_search(query, top_k=top_k)

    vector_ranking = list(zip((m.get("chunk_id") for m in vector_metadatas), vector_documents, vector_metadatas))
    bm25_ranking = list(zip((m.get("chunk_id") for m in bm25_metadatas), bm25_documents, bm25_metadatas))

    fused = reciprocal_rank_fusion([vector_ranking, bm25_ranking])[:top_k]
    documents = [doc for doc, _ in fused]
    metadatas = [meta for _, meta in fused]
    return documents, metadatas


if __name__ == "__main__":
    query = "how many annual leave days do employees get?"
    print("--- vector only ---")
    docs, metas, _ = vector_retrieve(query, top_k=5)
    for m in metas:
        print(m.get("chunk_id"), m.get("source"), m.get("page_label"))
    

    print("\n--- bm25 only ---")
    docs, metas = bm25_search(query, top_k=5)
    for m in metas:
        print(m.get("chunk_id"), m.get("source"), m.get("page_label"))

    print("\n--- hybrid ---")
    docs, metas = hybrid_search(query, top_k=5)
    for m in metas:
        print(m.get("chunk_id"), m.get("source"), m.get("page_label"))
