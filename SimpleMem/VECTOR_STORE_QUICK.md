# SimpleMem Vector Store - Quick Answer

## What Vector Store?

### **LanceDB** ✅

```
LanceDB - Modern Vector Database for AI
  ├─ Open Source
  ├─ Self-hosted (local files)
  ├─ Cloud-capable (GCS, S3, Azure)
  ├─ Python-first API
  └─ Multi-layer indexing support
```

---

## The 3-Layer Indexing System

```
                   LANCEDB TABLE
                   (memory_entries)
                       ↓
        ┌──────────────┬──────────────┬──────────────┐
        ↓              ↓              ↓              ↓
    ┌───────────┐ ┌──────────┐ ┌──────────┐  ┌─────────┐
    │ VECTOR    │ │ KEYWORDS │ │ METADATA │  │ STORAGE │
    │ (384-dim) │ │ (Tantivy)│ │ (SQL)    │  │ (Arrow) │
    └───────────┘ └──────────┘ └──────────┘  └─────────┘
         ↓              ↓            ↓
    Semantic        Lexical      Symbolic
    Search          Search       Search
```

---

## Quick Comparison

| Aspect | LanceDB | Why Chosen |
|--------|---------|-----------|
| **Type** | Vector DB | Built for embeddings |
| **Setup** | Local files (single db.connect()) | No server needed |
| **Scaling** | 100K+ entries easily | Efficient for lifelong memory |
| **Cost** | Open source, free | No licensing |
| **FTS** | Built-in (Tantivy) | Keyword search included |
| **SQL** | DataFusion backend | Metadata filtering |
| **Cloud** | GCS, S3, Azure supported | Deploy anywhere |

---

## File Locations

```
SimpleMem/
├── database/
│   └── vector_store.py ................ Main vector store (260 lines)
│
├── utils/
│   └── embedding.py .................. Embedding model (SentenceTransformer)
│
└── config.py ......................... LanceDB settings
```

---

## Architecture in One Picture

```
USER ADDS DIALOGUE:
  "HDFC is my favorite bank"
           ↓
  [LLM extracts atomic fact]
           ↓
  Entry: {
    text: "HDFC Bank is my favorite",
    keywords: ["favorite", "HDFC", "bank"],
    entities: ["HDFC Bank"],
    timestamp: "2026-01-16T10:00:00",
    vector: [0.234, -0.156, 0.789, ...] ← 384-dim
  }
           ↓
  [Insert into LanceDB]
           ↓
  LANCEDB TABLE:
  ┌─────────┬──────────┬──────────┬──────────┬────────┐
  │ text    │ keywords │ entities │ timestamp│ vector │
  ├─────────┼──────────┼──────────┼──────────┼────────┤
  │ HDFC is │ [...]    │ [HDFC]   │ 10:00:00 │ [384]  │
  │ my...   │          │          │          │ floats │
  └─────────┴──────────┴──────────┴──────────┴────────┘
           ↓
  [Indexed in 3 layers]
  ├─ Semantic: Vector search capable
  ├─ Lexical: Keyword search capable
  └─ Symbolic: SQL filtering capable

USER ASKS QUESTION:
  "What is my favorite bank?"
           ↓
  [LanceDB searches all 3 layers]
           ↓
  Layer 1: Vector similarity → Find HDFC entry (0.94 match)
  Layer 2: Keyword search → Find entries with "favorite" + "bank"
  Layer 3: SQL filter → Find by entity "HDFC Bank"
           ↓
  [Hybrid score + merge]
           ↓
  Returns: Top results with HDFC fact
           ↓
  [LLM generates answer from retrieved facts]
           ↓
  Output: "HDFC Bank is your favorite..."
```

---

## Configuration

```python
# config.py
LANCEDB_PATH = "./lancedb_data"        # Where to store
MEMORY_TABLE_NAME = "memory_entries"   # Table name
EMBEDDING_DIMENSION = 384              # Vector size

# Search
SEMANTIC_TOP_K = 10
KEYWORD_TOP_K = 10
STRUCTURED_TOP_K = 10

# Weights for hybrid scoring
SEMANTIC_WEIGHT = 0.5    # 50% - vector similarity
LEXICAL_WEIGHT = 0.3     # 30% - keyword match
SYMBOLIC_WEIGHT = 0.2    # 20% - metadata filtering
```

---

## Three Layers Explained

### **Layer 1: Semantic (Vector Search)**

```python
# Query: "What is my favorite bank?"
# → Encode to 384-dim vector
# → Find similar vectors in database
# → Score by cosine similarity (0 to 1)

Results:
  "HDFC is my favorite bank" (0.94) ✅ HIGH
  "SBI is becoming favorite" (0.92) ✅ HIGH
  "Discuss ICICI bank" (0.41) ❌ LOW
```

### **Layer 2: Lexical (Full-Text Search)**

```python
# Keywords: ["favorite", "bank"]
# → Search for entries containing both
# → Use inverted index (Tantivy)
# → Fast keyword matching

Results:
  "favorite bank" entries ✅
  "bank that is favorite" ✅
  "Random bank facts" ❌
```

### **Layer 3: Symbolic (SQL Filtering)**

```python
# Filter: timestamp > 2026-01-16T10:00:00
#         entities contains "HDFC Bank"
#         topic = "Bank preference"

SQL Query:
  SELECT * FROM memory_entries
  WHERE timestamp >= '2026-01-16T10:00:00'
    AND array_contains(entities, 'HDFC Bank')
    AND topic = 'Bank preference'
```

---

## Embedding Model

```
Model: sentence-transformers/all-MiniLM-L6-v2
├─ Dimension: 384 (balanced)
├─ Speed: 2-5 ms per sentence
├─ Quality: Excellent semantic understanding
├─ Size: 33 MB
└─ Training: Multi-task trained on diverse texts

Example:
  "HDFC is my favorite bank"
  → [0.234, -0.156, 0.789, ..., 0.445]  (384 values)
  
  "SBI is my favorite bank"
  → [0.215, -0.142, 0.834, ..., 0.512]  (384 values)
  
  Similarity: cosine(vec1, vec2) = 0.94 ✅ HIGH
```

---

## Data Flow

```
┌─────────────────────────────────────────────────────┐
│ MEMORY BUILDER (Stage 1)                            │
│ • Extract atomic facts from dialogues               │
│ • Create MemoryEntry objects                        │
└──────────────────┬──────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────────┐
│ EMBEDDING MODEL (utils/embedding.py)                │
│ • Convert text to 384-dim vectors                   │
│ • SentenceTransformer all-MiniLM-L6-v2              │
└──────────────────┬──────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────────┐
│ LANCEDB VECTOR STORE (database/vector_store.py)     │
│ • Store vectors in table                            │
│ • Index 3 layers (semantic, lexical, symbolic)      │
│ • Persist to disk/cloud                             │
└──────────────────┬──────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────────┐
│ HYBRID RETRIEVER (Stage 3)                          │
│ • Search all 3 layers                               │
│ • Hybrid scoring (50/30/20 weights)                 │
│ • Return ranked results                             │
└──────────────────┬──────────────────────────────────┘
                   ↓
┌─────────────────────────────────────────────────────┐
│ ANSWER GENERATOR (Stage 3)                          │
│ • Synthesize answer from retrieved facts            │
│ • Return to user                                    │
└─────────────────────────────────────────────────────┘
```

---

## Storage Example

```
Database: ./lancedb_data/

After storing 6 memory entries:
  Entry size: ~2 KB per entry
  6 entries × 2 KB = ~12 KB on disk
  (Highly efficient!)

After 36 messages:
  36 entries × 2 KB = ~72 KB total
  
After 1000 messages:
  ~2 MB total storage
  
After 100,000 messages:
  ~200 MB total storage
  (All queryable in < 500 ms)
```

---

## Why LanceDB?

```
✅ Open source + Free
✅ Single-file database (no server)
✅ Built-in vector search (optimized)
✅ Full-text search (Tantivy)
✅ SQL filtering (DataFusion)
✅ Cloud-portable (GCS, S3, Azure)
✅ Python-native API
✅ Perfect for AI/ML workloads
✅ Scales to millions of entries
✅ No licensing costs
```

---

## Performance Metrics

```
Vector Search (1000 entries):        < 100 ms
Keyword Search (1000 entries):       < 50 ms
Metadata Filter (simple):             < 10 ms
Combined Hybrid Query:                < 200 ms

Vector Search (100K entries):        < 500 ms
Keyword Search (100K entries):       < 200 ms
Combined Hybrid Query:                < 1000 ms
```

---

## Key Features

| Feature | Description |
|---------|-------------|
| **Dense Vectors** | 384-dimensional embeddings |
| **FTS** | Full-text search via Tantivy |
| **Metadata** | SQL filtering on structured fields |
| **Hybrid** | Combines all three layers |
| **Cloud** | GCS, S3, Azure support |
| **Local** | Single file storage |
| **Scalable** | 100K+ entries efficiently |
| **Fast** | Vector search < 500 ms |

---

## Summary

```
SimpleMem uses LanceDB because:

1. SEMANTIC SEARCH
   Store 384-dim embeddings from text
   Fast vector similarity matching

2. LEXICAL SEARCH
   Built-in full-text search (Tantivy)
   Keyword-based retrieval

3. SYMBOLIC SEARCH
   SQL backend for metadata filtering
   Time ranges, entities, topics

4. EFFICIENCY
   ~2 KB per memory entry
   Scales to millions efficiently

5. FLEXIBILITY
   Works locally or in cloud
   Easy to deploy anywhere
```

---

## Quick Links

- **Main Reference:** `VECTOR_STORE_REFERENCE.md`
- **Source Code:** `SimpleMem/database/vector_store.py`
- **Embedding Model:** `SimpleMem/utils/embedding.py`
- **Configuration:** `SimpleMem/config.py`
- **Hybrid Retriever:** `SimpleMem/core/hybrid_retriever.py`
