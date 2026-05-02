import streamlit as st
from src.retriever import Retriever
from src.embeddings import Embedder
import re

THRESHOLD = 15


# ===============================
# 🔧 Helpers
# ===============================
def clean_standard_id(std):
    match = re.search(r"IS\s*\d+(?:\s*\(.*?\))?\s*:\s*\d{4}", std, re.IGNORECASE)
    return match.group(0).upper().replace(" :", ":") if match else std


def get_verdict(score):
    if score >= 22:
        return "Highly Relevant", "#16a34a"  # green
    elif score >= 15:
        return "Relevant", "#ca8a04"  # yellow
    else:
        return "Less Relevant", "#dc2626"  # red

def format_scope(scope):
    if not scope:
        return ""

    scope = scope.strip()

    # Capitalize first letter
    scope = scope[0].upper() + scope[1:]

    # 🔹 Fix common awkward starts
    if scope.lower().startswith("manufacture"):
        scope = "It covers the " + scope.lower()

    elif scope.lower().startswith("requirements"):
        scope = "It specifies " + scope.lower()

    elif scope.lower().startswith("covers"):
        scope = "It " + scope.lower()

    elif not scope.lower().startswith(("it ", "this ")):
        scope = "It covers " + scope.lower()

    return scope
# 🔥 Scope-based rationale 
def generate_rationale(query, doc):
    scope = format_scope(doc.get("scope", ""))

    if not scope:
        return "Relevant standard based on retrieved content."

    return (
        f"For the given product description, the standard '{doc['title']}' is applicable as "
        f"{scope[0].lower() + scope[1:]}"
    )


# ===============================
# 🚀 UI
# ===============================
st.set_page_config(page_title="BIS Standards Search", layout="wide")

st.markdown("# 🏗️ BIS Standards Retrieval System")
st.markdown(
    "<p style='color:gray;'>Find relevant BIS standards with intelligent reasoning</p>",
    unsafe_allow_html=True
)

query = st.text_input("🔍 Enter your product description")


# ===============================
# 🔥 Load retriever
# ===============================
@st.cache_resource
def load_retriever():
    embedder = Embedder()
    retriever = Retriever(embedder)
    retriever.build_index("data/processed.json")
    return retriever


retriever = load_retriever()


# ===============================
# 🔍 Search Logic
# ===============================
if query:
    with st.spinner("🔎 Searching BIS standards..."):
        retrieved_raw = retriever.search(query, top_k=5, return_docs=True)

        if not retrieved_raw:
            results = []
        else:
            top_score = retrieved_raw[0]["score"]
            results = retrieved_raw if top_score >= THRESHOLD else []

    st.markdown("---")
    st.subheader("📄 Recommended Standards")

    if not results:
        st.warning("No relevant BIS standards found for this query.")
    else:
        st.caption(f"Top {len(results)} results based on relevance")

        for i, doc in enumerate(results):
            std_id = clean_standard_id(doc["standard_id"])
            title = doc["title"]
            score = doc["score"]

            verdict, color = get_verdict(score)

            # 🔥 Card layout
            st.markdown(
                f"""
                <div style="
                    padding:15px;
                    border-radius:12px;
                    border:1px solid #2e2e2e;
                    margin-bottom:15px;
                    background-color:#0f172a;
                ">
                    <div style="font-size:20px; font-weight:600;">
                        {std_id}
                    </div>
                    <div style="font-size:15px; color:#94a3b8; margin-bottom:10px;">
                        {title}
                    </div>
                    <span style="
                        background-color:{color};
                        color:white;
                        padding:4px 10px;
                        border-radius:8px;
                        font-size:12px;
                        font-weight:600;
                    ">
                        {verdict}
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )

            # 🔥Scope-based explanation (top 2 only)
            if i < 1:
                rationale = generate_rationale(query, doc)

                st.markdown(
                    f"""
                    <div style="
                        padding:12px;
                        border-radius:10px;
                        background-color:#020617;
                        border:1px solid #1e293b;
                        margin-bottom:10px;
                    ">
                        💡 <b>Why this standard?</b><br><br>
                        {rationale}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.markdown("---")