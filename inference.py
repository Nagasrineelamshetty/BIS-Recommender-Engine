import json
import time
import argparse
import re
import os

from src.retriever import Retriever
from src.embeddings import Embedder


# ===============================
# 🔧 Helper
# ===============================
def clean_standard_id(std):
    std = std.upper()
    std = re.sub(r"\s+", " ", std)
    std = re.sub(r"\s*:\s*", ": ", std)
    std = re.sub(r"\(\s*PART\s*(\d+)\s*\)", r"(Part \1)", std, flags=re.IGNORECASE)
    return std.strip()


# ===============================
# 🚀 Main
# ===============================
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    # 🔹 Load input
    with open(args.input, "r") as f:
        data = json.load(f)

    # 🔹 Initialize retriever
    embedder = Embedder()
    retriever = Retriever(embedder)

    retriever.build_index("data/processed.json")
       

    THRESHOLD = 15

    results = []

    for item in data:
        query = item["query"]
        expected = item.get("expected_standards", [])

        start = time.time()

        retrieved_raw = retriever.search(query, top_k=5, return_docs=True)

        # 🔥 Apply threshold logic
        if not retrieved_raw:
            retrieved = []
        else:
            top_score = retrieved_raw[0]["score"]

            if top_score < THRESHOLD:
                retrieved = []
            else:
                retrieved = [
                    clean_standard_id(doc["standard_id"])
                    for doc in retrieved_raw
                ]

        latency = round(time.time() - start, 2)

        # ✅ FINAL OUTPUT FORMAT (MATCHES SAMPLE)
        results.append({
            "id": item["id"],
            "query": query,
            "expected_standards": expected,
            "retrieved_standards": retrieved,
            "latency_seconds": latency
        })

    # 🔹 Save output
    with open(args.output, "w") as f:
        json.dump(results, f, indent=2)


# ===============================
# ▶ Run
# ===============================
if __name__ == "__main__":
    main()