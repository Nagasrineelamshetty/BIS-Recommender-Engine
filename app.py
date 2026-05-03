from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from src.retriever import Retriever
from src.embeddings import Embedder

import re

# ===============================
# 🚀 INIT APP
# ===============================
app = FastAPI(title="BIS RAG API")

# ===============================
# 🌐 CORS (IMPORTANT for React)
# ===============================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change later for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===============================
# ⚙️ CONFIG
# ===============================
THRESHOLD = 15

# ===============================
# 📦 REQUEST MODEL
# ===============================
class QueryRequest(BaseModel):
    query: str
    top_k: int = 3

# ===============================
# 🔧 HELPERS (same logic as Streamlit)
# ===============================
def clean_standard_id(std):
    match = re.search(r"IS\s*\d+(?:\s*\(.*?\))?\s*:\s*\d{4}", std, re.IGNORECASE)
    return match.group(0).upper().replace(" :", ":") if match else std


def get_verdict(score):
    if score >= 22:
        return {"label": "Highly Relevant", "color": "#16a34a"}
    elif score >= 15:
        return {"label": "Relevant", "color": "#ca8a04"}
    else:
        return {"label": "Less Relevant", "color": "#dc2626"}


def format_scope(scope):
    if not scope:
        return ""

    scope = scope.strip()
    scope = scope[0].upper() + scope[1:]

    if scope.lower().startswith("manufacture"):
        scope = "It covers the " + scope.lower()
    elif scope.lower().startswith("requirements"):
        scope = "It specifies " + scope.lower()
    elif not scope.lower().startswith(("it ", "this ")):
        scope = "It covers " + scope.lower()

    return scope


def generate_rationale(query, doc):
    scope = format_scope(doc.get("scope", ""))

    if not scope:
        return "Relevant standard based on retrieved content."

    return (
        f"For the given product description, the standard '{doc['title']}' is applicable as "
        f"{scope[0].lower() + scope[1:]}"
    )

# ===============================
# 🧠 LOAD MODEL ON STARTUP
# ===============================
print("🔄 Loading retriever...")

embedder = Embedder()
retriever = Retriever(embedder)
retriever.build_index("data/processed.json")

print("✅ Retriever ready!")

# ===============================
# 🔍 SEARCH API
# ===============================
@app.post("/search")
def search(req: QueryRequest):
    query = req.query.strip()

    if not query:
        return {"results": []}

    try:
        retrieved_raw = retriever.search(query, top_k=req.top_k, return_docs=True)

        if not retrieved_raw:
            return {"results": []}

        top_score = retrieved_raw[0]["score"]

        # Threshold filtering
        if top_score < THRESHOLD:
            return {"results": []}

        results = []

        for i, doc in enumerate(retrieved_raw):
            result_item = {
                "standard_id": clean_standard_id(doc["standard_id"]),
                "title": doc["title"],
                "score": round(doc["score"], 2),
                "verdict": get_verdict(doc["score"]),
            }

            # Add rationale ONLY for top result
            if i == 0:
                result_item["rationale"] = generate_rationale(query, doc)

            results.append(result_item)

        return {
            "query": query,
            "count": len(results),
            "results": results
        }

    except Exception as e:
        return {
            "error": str(e),
            "results": []
        }

# ===============================
# ❤️ HEALTH CHECK
# ===============================
@app.get("/")
def root():
    return {"message": "BIS RAG API is running 🚀"}