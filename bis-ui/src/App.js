import { useState, useEffect } from "react";

function App() {
  const [query, setQuery] = useState("");
  const [topK, setTopK] = useState(3);
  const [results, setResults] = useState([]);
  const [hasSearched, setHasSearched] = useState(false);

  const sampleQueries = [
    {
      short: "We are a small enterprise manufacturing...",
      full: "We are a small enterprise manufacturing 33 Grade Ordinary Portland Cement. Which BIS standard covers the chemical and physical requirements for our product?"
    },
    {
      short: "We are settig up a plant...",
      full: "We are setting up a plant to produce Portland pozzolana cement that is calcined clay based. What is the applicable standard?"
    },
    {
      short: "Which standard applies to masonry cement...",
      full: "Which standard applies to masonry cement used for general purposes where mortars for masonry are required, but not intended for structural concrete?"
    }
  ];

  const fetchResults = async (q, k) => {
    try {
      const res = await fetch("http://127.0.0.1:8000/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: q, top_k: Number(k) })
      });

      const data = await res.json();
      setResults(data.results || []);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSearch = () => {
    if (!query.trim()) return;
    setHasSearched(true);
    fetchResults(query, topK);
  };

  useEffect(() => {
    if (!hasSearched) return;

    const delay = setTimeout(() => {
      fetchResults(query, topK);
    }, 250);

    return () => clearTimeout(delay);
  }, [topK]);

  return (
    <div
      style={{
        background: "#f8fafc",
        minHeight: "100vh",
        color: "#0f172a",
        fontFamily: "Inter, sans-serif",
        display: "flex",
        justifyContent: "center",
        padding: "40px 20px"
      }}
    >
      <div style={{ width: "100%", maxWidth: "900px" }}>

        {/* HEADER */}
        <h1 style={{ fontSize: "32px", marginBottom: "6px" }}>
          BIS Compliance Assistant
        </h1>
        <p style={{ color: "#64748b", marginBottom: "25px" }}>
          Find relevant BIS standards for building materials instantly
        </p>

        {/* MAIN CARD */}
        <div
          style={{
            background: "#ffffff",
            border: "1px solid #e2e8f0",
            borderRadius: "16px",
            padding: "22px",
            boxShadow: "0 10px 25px rgba(0,0,0,0.05)"
          }}
        >
          {/* SEARCH */}
          <p style={{ marginBottom: "6px" }}>
            Enter product description
          </p>

          <div style={{ display: "flex", gap: "10px", marginBottom: "20px" }}>
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="e.g., masonry cement for construction"
              style={{
                flex: 1,
                padding: "14px",
                borderRadius: "10px",
                border: "1px solid #cbd5f5",
                background: "#ffffff",
                color: "#0f172a"
              }}
            />

            <button
              onClick={handleSearch}
              style={{
                padding: "0 20px",
                borderRadius: "10px",
                border: "none",
                background: "linear-gradient(135deg, #3b82f6, #6366f1)",
                color: "white",
                fontWeight: "600",
                cursor: "pointer"
              }}
            >
              Search
            </button>
          </div>

          {/* CONTROLS */}
          <div style={{ display: "flex", gap: "20px" }}>
            
            {/* DROPDOWN */}
            <div style={{ flex: 1 }}>
              <p style={{ marginBottom: "6px" }}>Sample queries</p>
              <select
                onChange={(e) => {
                  const selected = sampleQueries.find(
                    (q) => q.full === e.target.value
                  );
                  if (selected) setQuery(selected.full);
                }}
                style={{
                  width: "100%",
                  padding: "10px",
                  borderRadius: "8px",
                  border: "1px solid #cbd5f5",
                  background: "#ffffff",
                  color: "#0f172a"
                }}
              >
                <option value="">Select a sample query</option>
                {sampleQueries.map((q, i) => (
                  <option key={i} value={q.full}>
                    {q.short}
                  </option>
                ))}
              </select>
            </div>

            {/* SLIDER */}
            <div style={{ flex: 1 }}>
              <p style={{ marginBottom: "6px" }}>Number Of Standards: {topK}</p>
              <input
                type="range"
                min="1"
                max="5"
                value={topK}
                onChange={(e) => setTopK(e.target.value)}
                style={{ width: "100%" }}
              />
            </div>
          </div>
        </div>
        {/* RESULTS */}
        <div style={{ marginTop: "30px" }}>

          {/* Show heading only if results exist */}
          {results.length > 0 && (
            <h2 style={{ marginBottom: "15px" }}>
              Recommended Standards
            </h2>
          )}

          {/* Show "no results" message */}
          {hasSearched && results.length === 0 && (
            <div
              style={{
                border: "1px solid #e2e8f0",
                borderRadius: "14px",
                padding: "18px",
                background: "#ffffff",
                textAlign: "center",
                color: "#64748b"
              }}
            >
              No relevant standards available for this query.
            </div>
          )}

          {/* Existing results rendering */}
          {results.map((r, i) => (
            <div
              key={i}
              style={{
                border: "1px solid #e2e8f0",
                borderRadius: "14px",
                padding: "18px",
                marginBottom: "12px",
                background: "#ffffff",
                transition: "0.2s",
                boxShadow: "0 4px 12px rgba(0,0,0,0.04)"
              }}
              onMouseOver={(e) =>
                (e.currentTarget.style.boxShadow =
                  "0 6px 18px rgba(0,0,0,0.08)")
              }
              onMouseOut={(e) =>
                (e.currentTarget.style.boxShadow =
                  "0 4px 12px rgba(0,0,0,0.04)")
              }
            >
              <h3>{r.standard_id}</h3>
              <p style={{ color: "#64748b" }}>{r.title}</p>

              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  marginTop: "10px"
                }}
              >
                <span
                  style={{
                    background: r.verdict.color,
                    padding: "5px 10px",
                    borderRadius: "6px",
                    fontSize: "12px",
                    color: "white"
                  }}
                >
                  {r.verdict.label}
                </span>

                <span style={{ fontSize: "12px", color: "#64748b" }}>
                  Score: {r.score}
                </span>
              </div>

              {r.rationale && (
                <div
                  style={{
                    marginTop: "12px",
                    paddingTop: "10px",
                    borderTop: "1px solid #e2e8f0"
                  }}
                >
                  <b>Why this Standard?</b>
                  <p style={{ marginTop: "6px", lineHeight: "1.5" }}>
                    {r.rationale}
                  </p>
                </div>
              )}
            </div>
          ))}
        </div>

      </div>
    </div>
  );
}

export default App;