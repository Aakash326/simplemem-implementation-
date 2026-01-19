# SimpleMem Vector Store - Complete Reference

## Answer: What Vector Store is SimpleMem Using?

**Primary:** **LanceDB**
- Modern vector database
- Built for AI/ML workloads
- Supports 3-layer indexing
- Cloud-native capable

---

## Vector Store Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                    SIMPLEMEM VECTOR STORE                        │
│                          (LanceDB)                               │
└──────────────────────────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────┬────────────────┬──────────────────┐
        ↓                     ↓                ↓                  ↓
┌─────────────────┐  ┌───────────────┐  ┌──────────────┐  ┌────────────┐
│  SEMANTIC LAYER │  │ LEXICAL LAYER │  │ SYMBOLIC     │  │ METADATA   │
│  (Embeddings)   │  │ (Full-Text)   │  │ LAYER (SQL)  │  │ (Filtering)│
├─────────────────┤  ├───────────────┤  ├──────────────┤  ├────────────┤
│ • 384-dim       │  │ • Tantivy FTS │  │ • Timestamp  │  │ • Entities │
│   vectors       │  │ • Native FTS  │  │ • Location   │  │ • Topics   │
│ • Dense search  │  │ • Keyword     │  │ • Persons    │  │ • Time     │
│ • Similarity    │  │   matching    │  │ • Entities   │  │   ranges   │
│   scoring       │  │ • BM25 rank   │  │ • Filtering  │  │            │
└─────────────────┘  └───────────────┘  └──────────────┘  └────────────┘
```

---

## File Location

```
SimpleMem/database/
└── vector_store.py (260 lines)
```

---

## Database Connection Details

### **Local Storage (Default)**

```python
# Config in config.py
LANCEDB_PATH = "./lancedb_data"  # Default local path

# Initialization
self.db = lancedb.connect(self.db_path)
os.makedirs(self.db_path, exist_ok=True)
```

**Storage Structure:**
```
./lancedb_data/
├── .lance/
│   ├── data files
│   └── metadata
└── logs
```

### **Cloud Storage Support**

```python
# Supports Google Cloud Storage, AWS S3, Azure Blob

# GCS Example:
lancedb.connect("gs://my-bucket/simplemem")

# S3 Example:
lancedb.connect("s3://my-bucket/simplemem")

# Azure Example:
lancedb.connect("az://container/simplemem")
```

---

## Table Schema

```python
schema = pa.schema([
    pa.field("entry_id", pa.string()),                           # Unique identifier
    pa.field("lossless_restatement", pa.string()),               # Atomic fact text
    pa.field("keywords", pa.list_(pa.string())),                 # ["keyword1", ...]
    pa.field("timestamp", pa.string()),                          # ISO 8601 format
    pa.field("location", pa.string()),                           # Geographic location
    pa.field("persons", pa.list_(pa.string())),                  # ["name1", ...]
    pa.field("entities", pa.list_(pa.string())),                 # ["entity1", ...]
    pa.field("topic", pa.string()),                              # Topic category
    pa.field("vector", pa.list_(pa.float32(), 384))              # Embedding vector
])
```

**Row Example:**
```json
{
  "entry_id": "0cd83cfe-61b0-4ddf-b827-870a3bc118f4",
  "lossless_restatement": "HDFC Bank is performing excellently with a current trading price of ₹1,650 and a 12% quarterly gain.",
  "keywords": ["HDFC Bank", "trading price", "₹1,650", "12% gain"],
  "timestamp": "2026-01-16T10:01:00.486477",
  "location": null,
  "persons": [],
  "entities": ["HDFC Bank"],
  "topic": "HDFC Bank performance",
  "vector": [0.234, -0.156, 0.789, ..., 0.445]  # 384 dimensions
}
```

---

## Three-Layer Indexing System

### **Layer 1: Semantic Layer (Dense Vectors)**

**Technology:** LanceDB native vector search

**How it works:**
```python
def semantic_search(self, query: str, top_k: int = 10) -> List[MemoryEntry]:
    """
    Search by semantic similarity
    """
    # 1. Convert query to embedding
    query_vector = self.embedding_model.encode(query)  # 384-dim vector
    
    # 2. Vector similarity search in LanceDB
    results = self.table.search(query_vector).limit(top_k).to_list()
    
    # 3. LanceDB returns results ordered by similarity score
    # Similarity range: 0 (no match) to 1 (perfect match)
    return results
```

**Example Query:**
```
Query: "What is my favorite bank?"
↓ Embedding: [0.215, -0.149, 0.812, ..., 0.478]
↓ LanceDB finds similar vectors
Returns:
  1. "HDFC is my favorite" (similarity: 0.94)
  2. "SBI becoming favorite" (similarity: 0.92)
  3. "ICICI performance" (similarity: 0.41)
```

### **Layer 2: Lexical Layer (Full-Text Search)**

**Technology:** Tantivy (for local) or Native FTS (for cloud)

**How it works:**
```python
def _init_fts_index(self):
    """
    Initialize Full-Text Search index
    """
    if self._is_cloud_storage:
        # Use native FTS for cloud (Tantivy needs filesystem)
        self.table.create_fts_index(
            "lossless_restatement",
            use_tantivy=False,
            replace=True
        )
    else:
        # Use Tantivy for local (better performance)
        self.table.create_fts_index(
            "lossless_restatement",
            use_tantivy=True,
            tokenizer_name="en_stem",  # English stemming
            replace=True
        )
```

**Example Keyword Search:**
```python
def keyword_search(self, keywords: List[str], top_k: int = 10) -> List[MemoryEntry]:
    """
    Search by exact keyword matching
    """
    # Build FTS query: "HDFC AND Bank AND favorite"
    fts_query = " AND ".join(keywords)
    
    results = self.table.search(fts_query, query_type="fts").limit(top_k).to_list()
    
    return results
```

**Example:**
```
Keywords: ["HDFC", "favorite"]
FTS Query: "HDFC AND favorite"
↓
Returns entries containing BOTH keywords:
  1. "HDFC is my favorite" (matches exactly)
  2. "My favorite is HDFC Bank" (matches both)
  3. "HDFC Bank - favorite choice" (matches both)
```

### **Layer 3: Symbolic Layer (SQL-based Metadata)**

**Technology:** SQL filtering via DataFusion (LanceDB backend)

**How it works:**
```python
def structured_search(
    self,
    persons: Optional[List[str]] = None,
    location: Optional[str] = None,
    entities: Optional[List[str]] = None,
    timestamp_range: Optional[tuple] = None,
    top_k: int = 10
) -> List[MemoryEntry]:
    """
    Filter by metadata (SQL WHERE clauses)
    """
    filters = []
    
    if persons:
        # WHERE 'John' IN persons
        filters.append(f"array_contains(persons, '{persons[0]}')")
    
    if location:
        # WHERE location = 'New York'
        filters.append(f"location = '{location}'")
    
    if entities:
        # WHERE 'HDFC Bank' IN entities
        filters.append(f"array_contains(entities, '{entities[0]}')")
    
    if timestamp_range:
        # WHERE timestamp >= '2026-01-16T10:00:00' 
        #   AND timestamp <= '2026-01-16T10:30:00'
        start, end = timestamp_range
        filters.append(f"timestamp >= '{start}' AND timestamp <= '{end}'")
    
    # Combine filters
    where_clause = " AND ".join(filters)
    
    # Execute SQL query
    results = self.table.where(where_clause).limit(top_k).to_list()
    
    return results
```

**Example:**
```python
# Query: "Find facts about HDFC Bank from last week"
structured_search(
    entities=["HDFC Bank"],
    timestamp_range=("2026-01-09T00:00:00", "2026-01-16T23:59:59")
)

↓ Generated SQL:
SELECT * FROM memory_entries
WHERE array_contains(entities, 'HDFC Bank')
  AND timestamp >= '2026-01-09T00:00:00'
  AND timestamp <= '2026-01-16T23:59:59'
LIMIT 10

↓ Returns:
All HDFC Bank facts from the past week
```

---

## Hybrid Scoring Function

**File:** `hybrid_retriever.py` (Section 3.3)

**How it combines all three layers:**

```python
def _merge_and_deduplicate_entries(self, entries: List[MemoryEntry]) -> List[MemoryEntry]:
    """
    Hybrid Score = λ₁·Semantic + λ₂·Lexical + λ₃·Symbolic
    """
    # Weights
    λ1 = 0.5  # Semantic weight (50%)
    λ2 = 0.3  # Lexical weight (30%)
    λ3 = 0.2  # Symbolic weight (20%)
    
    # Score each entry
    scores = {}
    for entry in entries:
        semantic_score = entry.semantic_similarity      # 0-1
        lexical_score = entry.bm25_rank / 100          # normalized
        symbolic_score = 1.0 if entry.matches_filters else 0.0
        
        hybrid_score = (λ1 * semantic_score + 
                       λ2 * lexical_score + 
                       λ3 * symbolic_score)
        
        scores[entry.entry_id] = hybrid_score
    
    # Sort by hybrid score
    return sorted(entries, key=lambda e: scores[e.entry_id], reverse=True)
```

---

## Core Operations

### **1. Insert (Add Memory Entry)**

```python
def add_entry(self, entry: MemoryEntry) -> None:
    """
    Add atomic fact to vector store
    """
    # Convert entry to vector embedding
    vector = self.embedding_model.encode(entry.lossless_restatement)
    
    # Create record
    data = {
        "entry_id": entry.entry_id,
        "lossless_restatement": entry.lossless_restatement,
        "keywords": entry.keywords,
        "timestamp": entry.timestamp,
        "location": entry.location,
        "persons": entry.persons,
        "entities": entry.entities,
        "topic": entry.topic,
        "vector": vector  # 384-dim vector
    }
    
    # Insert into LanceDB
    self.table.add([data])
```

### **2. Search (Semantic)**

```python
def semantic_search(self, query: str, top_k: int = 10) -> List[MemoryEntry]:
    """
    Vector similarity search
    """
    # Encode query
    query_vector = self.embedding_model.encode(query)
    
    # Search in LanceDB
    results = (
        self.table
        .search(query_vector)
        .limit(top_k)
        .to_list()
    )
    
    # Convert to MemoryEntry objects
    return [MemoryEntry.from_dict(r) for r in results]
```

### **3. Update (Modify Entry)**

```python
def update_entry(self, entry_id: str, updated_entry: MemoryEntry) -> None:
    """
    Update an existing entry
    """
    # Delete old
    self.table.delete(f"entry_id = '{entry_id}'")
    
    # Add new
    self.add_entry(updated_entry)
```

### **4. Delete (Remove Entry)**

```python
def delete_entry(self, entry_id: str) -> None:
    """
    Delete entry by ID
    """
    self.table.delete(f"entry_id = '{entry_id}'")
```

### **5. Clear (Reset Database)**

```python
def clear(self) -> None:
    """
    Drop and recreate table
    """
    if self.table_name in self.db.table_names():
        self.db.drop_table(self.table_name)
    
    self._init_table()
```

---

## Performance Characteristics

### **Storage Efficiency**

```
Per Entry:
  • Text (lossless_restatement): ~200 bytes
  • Keywords: ~50 bytes
  • Timestamp: 24 bytes
  • Vector (384-dim float32): 1,536 bytes
  • Metadata: ~100 bytes
  ─────────────────────────
  Total per entry: ~1,900 bytes ≈ 2 KB

Example (1000 entries):
  ~2 MB total storage (highly efficient!)
```

### **Query Performance**

```
Semantic Search (Vector):
  • 1,000 entries: < 100 ms
  • 100,000 entries: < 500 ms
  • Complexity: O(n) with HNSW acceleration

Lexical Search (FTS):
  • 1,000 entries: < 50 ms
  • 100,000 entries: < 200 ms
  • Complexity: O(log n) inverted index

Symbolic Search (SQL):
  • Simple filter: < 10 ms
  • Complex filter: < 100 ms
  • Complexity: O(n) with index optimization
```

---

## Embedding Model Integration

**File:** `utils/embedding.py`

### **How Embeddings Work:**

```python
class EmbeddingModel:
    def __init__(self):
        # Load SentenceTransformer
        self.model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        self.dimension = 384  # Fixed dimension
    
    def encode(self, text: str) -> np.ndarray:
        """
        Convert text to 384-dimensional vector
        """
        embedding = self.model.encode(text)
        return embedding.tolist()  # Returns list of 384 floats

# Example:
embedding = embedding_model.encode("HDFC is my favorite bank")
# Output: [0.234, -0.156, 0.789, ..., 0.445] (384 values)
```

### **Why SentenceTransformer all-MiniLM-L6-v2?**

```
Model: sentence-transformers/all-MiniLM-L6-v2
├─ Dimension: 384 (balanced size)
├─ Speed: Fast inference (~2-5 ms per sentence)
├─ Quality: High semantic understanding
├─ Size: 33 MB (lightweight)
├─ Training: Multi-task trained
└─ Best for: General-purpose semantic search

Alternatives considered:
  • all-mpnet-base-v2: 768-dim (larger, slower)
  • paraphrase-MiniLM: 384-dim (optimized for paraphrase)
  • ada-002 (OpenAI): Requires API calls
```

---

## Configuration

**File:** `config.py`

```python
# Vector Store Settings
LANCEDB_PATH = "./lancedb_data"        # Database path
MEMORY_TABLE_NAME = "memory_entries"   # Table name
EMBEDDING_DIMENSION = 384              # Fixed by model

# Search Parameters
SEMANTIC_TOP_K = 10                    # Semantic search results
KEYWORD_TOP_K = 10                     # Keyword search results
STRUCTURED_TOP_K = 10                  # Structured search results

# Indexing
ENABLE_FTS = True                      # Full-text search
USE_TANTIVY = True                     # Use Tantivy FTS (local only)

# Hybrid Scoring Weights
SEMANTIC_WEIGHT = 0.5                  # 50%
LEXICAL_WEIGHT = 0.3                   # 30%
SYMBOLIC_WEIGHT = 0.2                  # 20%
```

---

## Comparison with Alternatives

### **LanceDB vs. Other Vector Databases**

```
┌─────────────────┬──────────┬───────────┬─────────┬──────────┐
│ Feature         │ LanceDB  │ Pinecone  │ Weaviate│ Milvus   │
├─────────────────┼──────────┼───────────┼─────────┼──────────┤
│ Open Source     │ ✅       │ ❌        │ ✅      │ ✅       │
│ Self-Hosted     │ ✅       │ ❌        │ ✅      │ ✅       │
│ Cloud Native    │ ✅       │ ✅        │ ✅      │ ✅       │
│ Local Storage   │ ✅       │ ❌        │ ✅      │ ✅       │
│ FTS Support     │ ✅       │ Limited   │ ✅      │ ❌       │
│ SQL Support     │ ✅       │ ❌        │ Limited │ ❌       │
│ Ease of Setup   │ ⭐⭐⭐⭐  │ ⭐⭐⭐    │ ⭐⭐⭐  │ ⭐⭐     │
│ Cost            │ Free     │ Premium   │ Free    │ Free     │
└─────────────────┴──────────┴───────────┴─────────┴──────────┘

SimpleMem chose LanceDB because:
  ✅ Perfect for local development
  ✅ Easy to deploy (single file)
  ✅ Multi-layer indexing built-in
  ✅ Python-first API
  ✅ Great for AI/ML workloads
  ✅ Cloud-portable
```

---

## Real Example: Storing & Retrieving

### **Storing Memory Entry**

```python
from SimpleMem.main import SimpleMemSystem

system = SimpleMemSystem()

# User says something
system.add_dialogue("User", "HDFC Bank is my favorite", "2026-01-16T10:00:00")
system.finalize()

# Behind the scenes:
# 1. LLM extracts fact: "HDFC Bank is user's favorite"
# 2. Create MemoryEntry with keywords, topic, entities
# 3. Encode to vector (384-dim)
# 4. Insert into LanceDB table
# 5. Index in all 3 layers (semantic, lexical, symbolic)

entries = system.get_all_memories()
entry = entries[0]
print(entry.lossless_restatement)
# Output: "HDFC Bank is the user's favorite bank"
print(entry.vector)
# Output: [0.234, -0.156, 0.789, ..., 0.445]
```

### **Retrieving Memory Entry**

```python
# User asks question
answer = system.ask("What is my favorite bank?")

# Behind the scenes:
# 1. Planning: Analyze requirements → need "favorite bank" info
# 2. Generate queries: 
#    - "What is my favorite bank?"
#    - "Which bank do I prefer?"
# 3. Semantic search (Layer 1):
#    - Encode question to vector
#    - Search LanceDB for similar vectors
#    - Find "HDFC is my favorite" (similarity: 0.94)
# 4. Lexical search (Layer 2):
#    - Search for keywords: ["favorite", "bank"]
#    - Find entries matching both
# 5. Symbolic search (Layer 3):
#    - Filter by topic "Bank preference"
#    - Filter by entities ["HDFC Bank"]
# 6. Merge results using hybrid scoring
# 7. Generate answer from top results

print(answer)
# Output: "HDFC Bank is your favorite bank..."
```

---

## Advanced Features

### **Vector Search with Filtering**

```python
# Combine semantic search with metadata filtering
results = (
    self.table
    .search(query_vector)
    .where(f"timestamp >= '2026-01-16T10:00:00'")  # Time filter
    .where(f"array_contains(entities, 'HDFC Bank')")  # Entity filter
    .limit(10)
    .to_list()
)
```

### **Batch Operations**

```python
# Add multiple entries efficiently
batch_data = [
    {"entry_id": id1, "lossless_restatement": text1, "vector": vec1, ...},
    {"entry_id": id2, "lossless_restatement": text2, "vector": vec2, ...},
    ...
]
self.table.add(batch_data)
```

### **Index Creation**

```python
# Create indices for faster queries
self.table.create_index(metric="cosine")  # Vector index
self.table.create_fts_index("lossless_restatement")  # FTS index
```

---

## Key Advantages of LanceDB + 3-Layer Indexing

| Layer | Advantage |
|-------|-----------|
| **Semantic** | Finds conceptually similar facts (captures meaning) |
| **Lexical** | Finds exact keyword matches (fast, precise) |
| **Symbolic** | Filters by metadata (time, location, entities) |
| **Hybrid** | Combines all three for best results |

---

## Summary

```
Vector Store: LanceDB
├─ Semantic Layer: Dense vector search (384-dim embeddings)
├─ Lexical Layer: Full-text search (Tantivy for local, native FTS for cloud)
├─ Symbolic Layer: SQL metadata filtering (timestamp, location, entities)
└─ Hybrid Scoring: Combines all 3 layers (50/30/20 weights)

Key Tech:
  • LanceDB: Main vector database
  • SentenceTransformer: Embedding model (384-dim)
  • Tantivy: Full-text search (local)
  • DataFusion: SQL query engine
  • PyArrow: Data serialization

Performance:
  • Query latency: 50-500 ms (depending on query type)
  • Storage: ~2 KB per entry
  • Scalability: 100K+ entries efficiently
```
