import json
import time

from src.retriever import Retriever
from src.embeddings import Embedder
import re

def clean_standard_id(std):
    # Normalize spaces
    std = re.sub(r"\s+", " ", std)

    # Fix colon spacing
    std = re.sub(r"\s*:\s*", ": ", std)

    # Normalize PART formatting → "Part X"
    std = re.sub(r"\(\s*PART\s*(\d+)\s*\)", r"(Part \1)", std, flags=re.IGNORECASE)

    # Normalize IS casing only
    std = re.sub(r"\bIS\b", "IS", std, flags=re.IGNORECASE)

    return std.strip()
def main():
    # 🔹 Load public test set
    with open("data/public_test_set.json", "r") as f:
        test_data = json.load(f)

    # 🔹 Initialize retriever
    model = Embedder()
    retriever = Retriever(model)

    # 🔹 Build index from your processed dataset
    retriever.build_index("data/processed.json")

    results = []

    print("🚀 Running evaluation queries...\n")

    for item in test_data:
        query = item["query"]

        start = time.time()

        # 🔥 This returns standard IDs (we fixed earlier)
        retrieved_raw = retriever.search(query, top_k=5,return_docs=True)
        top_score = retrieved_raw[0]["score"]

        if top_score < 15:
            retrieved = []
        else:
            retrieved = [clean_standard_id(doc["standard_id"]) for doc in retrieved_raw]

        latency = round(time.time() - start, 2)

        results.append({
            "id": item["id"],
            "query": query,
            "expected_standards": item["expected_standards"],
            "retrieved_standards": retrieved,
            "latency_seconds": latency
        })

        print(f"✅ {item['id']} processed")

    # 🔹 Save results inside /data (as required)
    with open("data/results.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\n🎉 results.json generated at data/results.json")


if __name__ == "__main__":
    main()