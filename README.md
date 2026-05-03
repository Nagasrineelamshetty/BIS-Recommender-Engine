

# 🏗️ BIS Standards Retrieval Engine

> A fast, accurate, and fully **offline hybrid Retrieval-Augmented system** that recommends relevant BIS standards for a given product description.


---

## 🎯 Overview

This system solves the problem of **identifying the correct BIS standard from a product description**.

Given a query like:

> *“We are setting up a plant to produce Portland pozzolana cement that is calcined clay based. What is the applicable standard?”*

The system:

* Retrieves the most relevant BIS standards
* Gives a Verdict for each standard
* Generates clean rationale for the most relevant standard


---

## 🚀 Key Features

* ✅ Hybrid Retrieval (**FAISS + BM25**)
* ✅ Custom Reranker for domain relevance
* ✅ Deterministic Verdict System
* ✅ Fully offline system (no LLM dependency)
* ✅ Zero Cost
* ✅ Grammar-aware explanation formatting
* ✅ Zero hallucination (strict corpus usage)
* ✅ Fast inference (< 0.03 secs)


---

## 📁 Project Structure

```

bis-rag/
│
├── app.py                     # FastAPI backend entry point
├── inference.py              # Runs retrieval + generates results
├── eval_script.py            # Evaluation script
├── build_dataset.py          # Dataset preprocessing (if used)
├── requirements.txt          # Python dependencies
├── run_eval.py               # Optional evaluation runner
├── PRESENTATION.pdf          # Project presentation
│
├── data/                     # Data files
│   ├── dataset.pdf
│   ├── processed.json
│   ├── public_test_set.json
│   └── results.json
│
├── src/                      # Core backend logic
│   ├── chunking.py
│   ├── data_loader.py
│   ├── embeddings.py
│   ├── reranker.py
│   └── retriever.py
│
├── bis-ui/                   # React frontend
│   ├── node_modules/
│   ├── public/
│   ├── src/
│   │   ├── App.js
│   │   ├── App.test.js
│   │   ├── index.js
│   │   ├── index.css
│   │   ├── reportWebVitals.js
│   │   └── setupTests.js
│   ├── package.json
│   ├── package-lock.json
│   └── .gitignore
│
├── venv/                     # Virtual environment (ignored)
├── **pycache**/              # Python cache (ignored)
├── .gitignore                # Root gitignore
└── README.md                 # Project documentation

```



---


## 🚀 4-Stage Pipeline

---

## **1. Document Parsing (`src/data_loader.py`, `src/chunking.py`)**

| Feature           | Implementation                                 |
| ----------------- | ---------------------------------------------- |
| Library           | `PyMuPDF (fitz)`                               |
| Extraction Method | Column-aware (left/right split)                |
| Header Detection  | Regex-based BIS standard matching              |
| Output Fields     | `{standard_id, title, content, scope}`         |
| Scope Extraction  | First sentence after **Scope** (noise removed) |
| Output Size       | ~550+ structured standards                     |

---

## **2. Hybrid Indexing (`src/retriever.py`)**

| Signal           | Library / Method                | Purpose             |
| ---------------- | ------------------------------- | ------------------- |
| BM25             | `rank_bm25`                     | Keyword precision   |
| Dense Embeddings | `sentence-transformers` + FAISS | Semantic similarity |

---

### **Final Scoring**

```text
score = 0.7 × Semantic + 0.3 × BM25
```

---

## **3. Retrieval & Reranking (`src/retriever.py`, `src/reranker.py`)**

| Stage               | Operation                             |
| ------------------- | ------------------------------------- |
| Candidate Retrieval | Top-k from FAISS + BM25               |
| Score Fusion        | Combine normalized scores             |
| Deduplication       | Remove duplicates using `standard_id` |
| Reranking           | Keyword + phrase + domain scoring     |
| Filtering           | Threshold-based pruning               |

---

## **4. Explanation Layer UI Only(`app.py`)**


Generates the top 5 most relevant BIS standards for a given product query, along with a deterministic relevance verdict and a clean rationale derived from the standard’s scope.

---

## ⚡ How to Run

### 1. Create & Activate Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
````

---

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 3. Run Inference (For Evaluation)

> **Note:** The first run may take ~30 seconds as embedding model weights are loaded.  
> Subsequent runs are faster(<0.1 seconds latency).

```bash
python inference.py --input data/public_test_set.json --output data/results.json

python eval_script.py --results data/results.json
```

---

### 4. Run Backend (FastAPI) - Optional

```bash
uvicorn app:app --reload
```

### 5. Run Frontend (React) - Optional

```bash
cd bis-ui
npm install
npm start
```


## 📦 Output Format

```json
{
  "id": "PUB-01",
  "retrieved_standards": [
    "IS 269: 1989",
    "IS 8112: 1989"
  ],
  "latency_seconds": 0.03
}
```


---



## 🧠 System Architecture

> ⚡ Designed for **deterministic, fast, and hallucination-free retrieval**

### 🔍 Flow Diagram for inference.py
```
User Query
   ↓
Hybrid Retrieval (FAISS + BM25)
   ↓
Score Fusion
   ↓
Custom Reranker
   ↓
Threshold Filtering
   ↓
Top-K Standards
   ↓
Final Output (Standard IDs)
```

### 🔍 Flow Diagram for UI

```
User Query
   ↓
Hybrid Retrieval (FAISS + BM25)
   ↓
Score Fusion
   ↓
Custom Reranker
   ↓
Threshold Filtering
   ↓
Top-K Standards
   ↓
Scope Extraction (processed dataset)
   ↓
Grammar Formatting
   ↓
Final Explanation (Offline, No LLM)
```


---

## 🔥 Major Optimizations


### 🧾 1. Offline Rationale Generation (No LLM)

Instead of using external APIs:

* Uses **official BIS scope text**
* Applies UI-level formatting and grammar correction

Example:

```text
"It covers the manufacture and chemical and physical requirements of white Portland cement."
```
✔ Fast
✔ No hallucination

---

### 🎯 2. Hybrid Retrieval System

* **FAISS (Dense embeddings)** → semantic similarity
* **BM25 (Sparse retrieval)** → keyword precision

👉 Combined scoring ensures high accuracy

---

### ⚙️ 3. Custom Reranker

Improves ranking using:

* Keyword overlap
* Phrase matching
* Domain consistency

---

### 🎯 4. Threshold Filtering

* Removes irrelevant results
* Prevents random matches
* Ensures clean output

---


### 🎨 5. Enhanced React UI Design

* Clean light-themed UI with consistent accent colors   
* Card-based results with verdict badges and scores  
* Smooth interactions with auto-refresh and hover effects  

---

## 📊 Performance

| Metric      | Achieved     |
| ----------- | ------------ |
| Hit Rate @3 | **100%**     |
| MRR @5      | **1.00+**    |
| Avg Latency | **~0.03 sec** |

---


## 👤 Author

Nagasri Neelamshetty

---

