
import faiss
import numpy as np
import json
import re
from rank_bm25 import BM25Okapi
from src.embeddings import Embedder
from src.reranker import Reranker


class Retriever:
    def __init__(self, model):
        self.model = model
        self.index = None
        self.documents = []
        self.bm25 = None
        self.tokenized_corpus = []

        self.reranker = Reranker()

    def build_index(self, data_path):
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.documents = data

        # 🔥 CHANGE 1: Strong title weighting + trimmed content
        # WHY:
        # - Title carries domain signal (cement, steel, etc.)
        # - Content has noise (tables, water, etc.)
        texts = [
            ((d["title"] + " ") * 4 + d["content"][:200]).lower()
            for d in data
        ]

        print("🔄 Generating embeddings...")
        embeddings = self.model.encode(texts)

        dim = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dim)
        self.index.add(embeddings)

        print(f"✅ FAISS index built with {len(texts)} documents")

        print("🔄 Building BM25 index...")
        self.tokenized_corpus = [t.split() for t in texts]
        self.bm25 = BM25Okapi(self.tokenized_corpus)

        print("✅ BM25 ready")

    # 🔹 Clean tokenizer
    def tokenize(self, text):
        return set(re.findall(r"\b\w+\b", text.lower()))

    def search(self, query, top_k=5, return_docs=False):
        query_lower = query.lower()

        # 🔹 Semantic search (FAISS)
        query_vec = self.model.encode([query])
        distances, indices = self.index.search(query_vec, top_k * 8)
        semantic_indices = list(indices[0])

        # 🔹 BM25 search
        tokenized_query = query_lower.split()
        bm25_scores = self.bm25.get_scores(tokenized_query)

        bm25_indices = sorted(
            range(len(bm25_scores)),
            key=lambda i: bm25_scores[i],
            reverse=True
        )[:top_k * 8]

        # ==================================================
        # 🔥 CHANGE 2: HYBRID SCORING (MOST IMPORTANT FIX)
        # ==================================================
        # Instead of UNION → we compute combined score

        candidate_scores = {}

        # 🔹 FAISS contribution (semantic similarity)
        for rank, idx in enumerate(semantic_indices):
            # convert L2 distance → similarity
            sim_score = 1 / (1 + distances[0][rank])
            candidate_scores[idx] = candidate_scores.get(idx, 0) + (0.7 * sim_score)

        # 🔹 BM25 contribution (keyword match)
        max_bm25 = bm25_scores.max() if len(bm25_scores) > 0 else 1

        for idx in bm25_indices:
            val = bm25_scores[idx]
            norm_score = (val / max_bm25) if (max_bm25 != 0 and val == val) else 0
            candidate_scores[idx] = candidate_scores.get(idx, 0) + (0.3 * norm_score)

        # 🔹 Sort by combined score
        sorted_indices = sorted(
            candidate_scores.keys(),
            key=lambda x: candidate_scores[x],
            reverse=True
        )

        # Take top candidates
        top_candidates = sorted_indices[:top_k * 5]

        candidates = [self.documents[i] for i in top_candidates]

        # 🔹 Deduplicate
        seen = set()
        unique_candidates = []
        for doc in candidates:
            if doc["standard_id"] not in seen:
                seen.add(doc["standard_id"])
                unique_candidates.append(doc)

        # 🔹 Final reranking (fine tuning)
        ranked = self.reranker.rerank(query, unique_candidates)

        final = ranked[:top_k]

        if return_docs:
            return final
        else:
            return [doc["standard_id"] for doc in final]