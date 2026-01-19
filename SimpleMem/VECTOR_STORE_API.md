# SimpleMem Vector Store - Complete API Reference

## Quick Answer

**SimpleMem uses LanceDB** - a modern, open-source vector database optimized for AI/ML workloads.

---

## VectorStore Class - Complete API

### **File:** `SimpleMem/database/vector_store.py` (260 lines)

---

## Constructor

```python
class VectorStore:
    def __init__(
        self,
        db_path: str = None,              # "./lancedb_data"
        embedding_model: EmbeddingModel = None,
        table_name: str = None,           # "memory_entries"
        storage_options: Optional[Dict] = None  # For cloud storage
    ):
        """
        Initialize VectorStore with LanceDB
        
        Args:
            db_path: Path to LanceDB database
                     Can be local path or cloud URL
                     Examples:
                       - "./lancedb_data" (local)
                       - "gs://bucket/simplemem" (GCS)
                       - "s3://bucket/simplemem" (S3)
            embedding_model: Pre-initialized EmbeddingModel
            table_name: Name of table in database
            storage_options: Cloud storage credentials
        """
```

### **Example Usage:**

```python
# Local storage
store = VectorStore(
    db_path="./lancedb_data",
    embedding_model=embedding_model,
    table_name="memory_entries"
)

# Cloud storage (GCS)
store = VectorStore(
    db_path="gs://my-bucket/simplemem",
    storage_options={"credentials": "path/to/credentials.json"}
)
```

---

## Core Methods

### **1. Add Entry**

```python
def add_entry(self, entry: MemoryEntry) -> None:
    """
    Add a single memory entry to the vector store
    
    Process:
      1. Encode entry text to 384-dim vector
      2. Create record with all metadata
      3. Insert into LanceDB table
    
    Args:
        entry: MemoryEntry object with lossless_restatement, 
               keywords, entities, topic, etc.
    
    Example:
        entry = MemoryEntry(
            entry_id="abc123",
            lossless_restatement="HDFC Bank is my favorite",
            keywords=["favorite", "HDFC", "bank"],
            entities=["HDFC Bank"],
            topic="Bank preference",
            timestamp="2026-01-16T10:00:00"
        )
        store.add_entry(entry)
    """
```

### **2. Add Entries (Batch)**

```python
def add_entries(self, entries: List[MemoryEntry]) -> None:
    """
    Add multiple memory entries at once (efficient batch insert)
    
    Process:
      1. Encode all texts to vectors
      2. Create records
      3. Batch insert into LanceDB
    
    Args:
        entries: List of MemoryEntry objects
    
    Efficiency:
      • Much faster than adding one-by-one
      • Optimal for bulk imports
      • Example: Bulk loading 100 entries
    
    Example:
        entries = [entry1, entry2, entry3, ...]
        store.add_entries(entries)
    """
```

### **3. Semantic Search**

```python
def semantic_search(
    self,
    query: str,
    top_k: int = 10
) -> List[MemoryEntry]:
    """
    Search by semantic similarity (vector search)
    
    Process:
      1. Encode query to 384-dim vector
      2. Compute cosine similarity with all stored vectors
      3. Return top-k most similar entries
    
    Args:
        query: Natural language query
               Example: "What is my favorite bank?"
        top_k: Number of results to return (default: 10)
    
    Returns:
        List of MemoryEntry objects, ranked by similarity
        Similarity scores implicitly ranked (highest first)
    
    Complexity:
      • Time: O(n) where n = number of entries
      • With HNSW acceleration: ~O(log n)
      • Typical: 100-500 ms for 10K entries
    
    Example:
        results = store.semantic_search(
            "Which bank stocks would be good?",
            top_k=5
        )
        # Returns top 5 semantically similar entries
        
    Use Cases:
      • General question answering
      • Finding similar memories
      • Exploratory search
    """
```

### **4. Keyword Search (Lexical)**

```python
def keyword_search(
    self,
    keywords: List[str],
    top_k: int = 10
) -> List[MemoryEntry]:
    """
    Search by keywords (full-text search)
    
    Process:
      1. Build FTS query: "keyword1 AND keyword2 AND ..."
      2. Search using Tantivy (local) or native FTS (cloud)
      3. Return entries matching all keywords
    
    Args:
        keywords: List of keywords to search for
                  Example: ["HDFC", "favorite", "bank"]
        top_k: Number of results (default: 10)
    
    Returns:
        List of MemoryEntry objects ranked by BM25 score
    
    Complexity:
      • Time: O(log n) with inverted index
      • Very fast: typically < 50 ms
    
    Example:
        results = store.keyword_search(
            keywords=["HDFC", "dividend"],
            top_k=10
        )
        # Returns entries containing both HDFC AND dividend
    
    Use Cases:
      • Exact keyword matching
      • Fast precise search
      • Combined with semantic for hybrid search
    
    Note:
      • AND logic: all keywords must appear
      • Uses stemming (e.g., "running" matches "run")
    """
```

### **5. Structured Search (Symbolic)**

```python
def structured_search(
    self,
    persons: Optional[List[str]] = None,
    location: Optional[str] = None,
    entities: Optional[List[str]] = None,
    timestamp_range: Optional[Tuple[str, str]] = None,
    top_k: int = 10
) -> List[MemoryEntry]:
    """
    Filter search by metadata (SQL WHERE clauses)
    
    Process:
      1. Build SQL WHERE clause from filters
      2. Execute against LanceDB table
      3. Return entries matching filters
    
    Args:
        persons: List of person names to filter by
                 Example: ["Alice", "Bob"]
        location: Geographic location to filter by
                  Example: "New York"
        entities: List of entities to filter by
                  Example: ["HDFC Bank", "SBI"]
        timestamp_range: Time range (start, end) in ISO 8601
                        Example: ("2026-01-01T00:00:00", 
                                 "2026-01-31T23:59:59")
        top_k: Number of results (default: 10)
    
    Returns:
        List of MemoryEntry objects matching all filters
    
    Complexity:
      • Simple filter: O(1) to O(n)
      • With indices: typically < 100 ms
    
    Example:
        # Get facts about HDFC from last week
        results = store.structured_search(
            entities=["HDFC Bank"],
            timestamp_range=("2026-01-09T00:00:00",
                           "2026-01-16T23:59:59"),
            top_k=10
        )
    
    Use Cases:
      • Time-based filtering ("last week")
      • Entity-based filtering ("about HDFC")
      • Location-based filtering
      • Person-based filtering
    """
```

### **6. Hybrid Search**

```python
def hybrid_search(
    self,
    query: str,
    filters: Optional[Dict[str, Any]] = None,
    top_k: int = 10
) -> List[MemoryEntry]:
    """
    Combined search across all 3 layers with hybrid scoring
    
    Process:
      1. Semantic search (vector): Find similar entries
      2. Lexical search (keywords): Find exact matches
      3. Structured search (SQL): Apply filters
      4. Merge and score: λ₁·sem + λ₂·lex + λ₃·struct
      5. Return top-k by hybrid score
    
    Args:
        query: Natural language query
        filters: Optional structured filters
                 {
                   "entities": ["HDFC Bank"],
                   "timestamp_range": ("2026-01-16", "2026-01-17"),
                   "topic": "Bank preference"
                 }
        top_k: Results to return
    
    Returns:
        List sorted by hybrid score (highest first)
    
    Scoring:
      • Semantic weight: 50%
      • Lexical weight: 30%
      • Structured weight: 20%
    
    Example:
        results = store.hybrid_search(
            query="favorable bank investments",
            filters={"entities": ["HDFC Bank"]},
            top_k=5
        )
    
    Use Cases:
      • Best for most queries
      • Balances semantic + exact match
      • Can apply strict filters
    """
```

### **7. Get All Entries**

```python
def get_all_entries(self) -> List[MemoryEntry]:
    """
    Retrieve all memory entries from database
    
    Returns:
        List of all MemoryEntry objects in database
    
    Complexity:
      • O(n) - must read all entries
      • Typical: < 1 second for 10K entries
    
    Use Cases:
      • Data export
      • Debugging
      • Full database scan
      • Statistics
    
    Warning:
      Not recommended for large databases (100K+)
      Use specific searches instead
    """
```

### **8. Update Entry**

```python
def update_entry(self, entry: MemoryEntry) -> None:
    """
    Update an existing memory entry
    
    Process:
      1. Delete old entry by ID
      2. Create new vector for updated entry
      3. Insert updated entry
    
    Args:
        entry: Updated MemoryEntry with same entry_id
    
    Note:
      Performs delete + insert (not in-place update)
      Slight performance cost
    
    Example:
        entry.lossless_restatement = "Updated text"
        store.update_entry(entry)
    """
```

### **9. Delete Entry**

```python
def delete_entry(self, entry_id: str) -> None:
    """
    Delete memory entry by ID
    
    Args:
        entry_id: UUID of entry to delete
    
    Example:
        store.delete_entry("0cd83cfe-61b0-4ddf-b827-870a3bc118f4")
    """
```

### **10. Clear Database**

```python
def clear(self) -> None:
    """
    Drop and recreate the entire table
    
    Process:
      1. Drop existing table (if exists)
      2. Recreate table with schema
      3. Re-initialize FTS index
    
    Warning:
      Deletes ALL data! Use with caution.
    
    Use Cases:
      • Fresh start
      • Testing
      • Data reset
    
    Example:
        store.clear()  # Start fresh
    """
```

---

## Query-Related Methods

### **Get Entry by ID**

```python
def get_entry(self, entry_id: str) -> Optional[MemoryEntry]:
    """
    Retrieve specific entry by its ID
    
    Args:
        entry_id: UUID of entry
    
    Returns:
        MemoryEntry if found, None otherwise
    """
```

### **Count Entries**

```python
def count(self) -> int:
    """
    Get total number of entries in database
    
    Returns:
        Integer count of entries
    
    Example:
        total = store.count()
        print(f"Database has {total} entries")
    """
```

### **Get Table Statistics**

```python
def get_statistics(self) -> Dict[str, Any]:
    """
    Get database statistics
    
    Returns:
        {
            "total_entries": 1000,
            "storage_size_mb": 2.1,
            "vector_dimension": 384,
            "fts_indexed": True
        }
    """
```

---

## Index Management

### **Create Vector Index**

```python
def create_index(self, metric: str = "cosine") -> None:
    """
    Create vector index for faster searching
    
    Args:
        metric: Similarity metric
               - "cosine" (default)
               - "euclidean"
               - "dot_product"
    
    Performance Impact:
      • First search: 100-500 ms → 10-50 ms
      • Index creation: ~100 ms per 1K vectors
    """
```

### **Create FTS Index**

```python
def create_fts_index(
    self,
    column: str = "lossless_restatement"
) -> None:
    """
    Create full-text search index
    
    Args:
        column: Column to index (usually lossless_restatement)
    
    Implementation:
      • Local: Uses Tantivy (very fast)
      • Cloud: Uses native LanceDB FTS
    """
```

---

## Internal Methods

### **Format Entry to Record**

```python
def _entry_to_record(self, entry: MemoryEntry) -> Dict:
    """
    Convert MemoryEntry object to LanceDB record format
    
    Process:
      1. Get entry data
      2. Generate embedding vector
      3. Create record dict
      4. Return formatted record
    """
```

### **Format Record to Entry**

```python
def _record_to_entry(self, record: Dict) -> MemoryEntry:
    """
    Convert LanceDB record back to MemoryEntry object
    """
```

---

## Configuration

### **Schema Definition**

```python
schema = pa.schema([
    pa.field("entry_id", pa.string()),
    pa.field("lossless_restatement", pa.string()),
    pa.field("keywords", pa.list_(pa.string())),
    pa.field("timestamp", pa.string()),
    pa.field("location", pa.string()),
    pa.field("persons", pa.list_(pa.string())),
    pa.field("entities", pa.list_(pa.string())),
    pa.field("topic", pa.string()),
    pa.field("vector", pa.list_(pa.float32(), 384))
])
```

### **Configuration Parameters** (config.py)

```python
# Database
LANCEDB_PATH = "./lancedb_data"
MEMORY_TABLE_NAME = "memory_entries"

# Embedding
EMBEDDING_DIMENSION = 384
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Search
SEMANTIC_TOP_K = 10
KEYWORD_TOP_K = 10
STRUCTURED_TOP_K = 10

# Hybrid Weights
SEMANTIC_WEIGHT = 0.5
LEXICAL_WEIGHT = 0.3
SYMBOLIC_WEIGHT = 0.2

# Indexing
ENABLE_FTS = True
USE_TANTIVY = True  # Local only
```

---

## Usage Examples

### **Basic Usage**

```python
from SimpleMem.database.vector_store import VectorStore
from SimpleMem.models.memory_entry import MemoryEntry
from SimpleMem.utils.embedding import EmbeddingModel

# Initialize
embedding_model = EmbeddingModel()
store = VectorStore(embedding_model=embedding_model)

# Add an entry
entry = MemoryEntry(
    entry_id="abc123",
    lossless_restatement="HDFC Bank reported 15% growth",
    keywords=["HDFC", "growth", "15%"],
    entities=["HDFC Bank"],
    topic="Financial Performance",
    timestamp="2026-01-16T10:00:00"
)
store.add_entry(entry)

# Search
results = store.semantic_search("bank growth", top_k=5)
for result in results:
    print(f"{result.lossless_restatement}")
```

### **Advanced: Hybrid Search**

```python
# Complex query with filters
results = store.hybrid_search(
    query="dividend-paying banks",
    filters={
        "entities": ["HDFC Bank", "SBI"],
        "timestamp_range": ("2026-01-01", "2026-01-31")
    },
    top_k=5
)
```

### **Batch Operations**

```python
# Add many entries efficiently
entries = [entry1, entry2, entry3, ...]
store.add_entries(entries)

# Get statistics
stats = store.get_statistics()
print(f"Total entries: {stats['total_entries']}")
print(f"Storage: {stats['storage_size_mb']} MB")
```

---

## Performance Tuning

### **Index Selection**

```python
# For best performance, use all three:
store.create_index(metric="cosine")      # Vector index
store.create_fts_index()                 # Text index
# Symbolic index created automatically
```

### **Batch Insert Optimization**

```python
# Good: Batch insert (fast)
store.add_entries(1000_entries)

# Avoid: Individual inserts (slow)
for entry in entries:
    store.add_entry(entry)  # ❌ Slow!
```

### **Query Optimization**

```python
# Good: Use structured filters first
results = store.structured_search(
    entities=["HDFC Bank"],  # Narrows search space
    top_k=10
)

# Better: Hybrid search with filters
results = store.hybrid_search(
    query="performance",
    filters={"entities": ["HDFC Bank"]},
    top_k=10
)
```

---

## Error Handling

```python
try:
    results = store.semantic_search(query, top_k=10)
except Exception as e:
    print(f"Search failed: {e}")
    # Fall back to alternative search method
    results = store.keyword_search([query], top_k=10)
```

---

## Summary

```
VectorStore provides:
  ✅ Semantic search (384-dim vectors)
  ✅ Lexical search (Tantivy FTS)
  ✅ Symbolic search (SQL filtering)
  ✅ Hybrid search (combined scoring)
  ✅ Batch operations (efficiency)
  ✅ Cloud support (portable)
  ✅ Metadata filtering (time, entities, location)
  ✅ Index management (performance tuning)
```
