# SimpleMem Architecture - Complete Deep Dive 🧠

## Table of Contents
1. [Overview](#overview)
2. [Three-Stage Pipeline](#three-stage-pipeline)
3. [Stage 1: Memory Storage (Semantic Structured Compression)](#stage-1-memory-storage)
4. [Stage 2: Indexing (Structured Multi-View Indexing)](#stage-2-indexing)
5. [Stage 3: Memory Retrieval (Adaptive Query-Aware Retrieval)](#stage-3-retrieval)
6. [Integration with LLM](#integration-with-llm)
7. [Complete Flow Example](#complete-flow-example)
8. [Key Design Decisions](#key-design-decisions)

---

## Overview

SimpleMem is a **three-stage lifelong memory system** that transforms raw dialogues into efficient, queryable atomic facts. It uses **Semantic Lossless Compression** to minimize token usage while maximizing retrieval accuracy.

```
┌─────────────────────────────────────────────────────────────────┐
│                    SIMPLEMEM SYSTEM                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   WRITE PATH (Store Memory)        READ PATH (Retrieve)          │
│   ─────────────────────────────    ─────────────────────        │
│                                                                  │
│   Raw Dialogues                    User Question                 │
│        │                                 │                       │
│        ▼                                 ▼                       │
│   ┌──────────────────────────┐   ┌────────────────────┐        │
│   │ Stage 1: Compression     │   │ Stage 3: Retrieval │        │
│   │ (MemoryBuilder)          │   │ (HybridRetriever)  │        │
│   │ • Coreference resolution │   │ • Planning         │        │
│   │ • Temporal anchoring     │   │ • Multi-query      │        │
│   │ • Extract atomic facts   │   │ • Reflection       │        │
│   └──────────────────────────┘   │ • Hybrid scoring   │        │
│        │                         └────────────────────┘        │
│        ▼                                 │                      │
│   ┌──────────────────────────┐          │                      │
│   │ Stage 2: Indexing        │          ▼                      │
│   │ (VectorStore)            │   ┌────────────────────┐        │
│   │ • Semantic Layer         │◄──┤ LanceDB Vector DB  │        │
│   │   (embeddings)           │   │ (3-layer search)   │        │
│   │ • Lexical Layer (BM25)   │   └────────────────────┘        │
│   │ • Symbolic Layer (SQL)   │          │                      │
│   └──────────────────────────┘          ▼                      │
│        │                         ┌────────────────────┐        │
│        ▼                         │ Answer Generator   │        │
│   ┌──────────────────────────┐   │ • Synthesize       │        │
│   │ Atomic Entries in DB     │   │ • Format response  │        │
│   │ {m_1, m_2, ..., m_k}     │   └────────────────────┘        │
│   └──────────────────────────┘          │                      │
│                                         ▼                      │
│                                   Final Answer                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Three-Stage Pipeline

### **Stage 1: Semantic Structured Compression** 📝
**Purpose**: Convert raw dialogues into compact, self-contained atomic facts

**Key Operations**:
- Coreference Resolution: "he" → actual names
- Temporal Anchoring: "tomorrow" → ISO 8601 timestamp
- Entropy-based Filtering: Remove low-information content
- De-linearization: Extract multiple facts from one conversation

### **Stage 2: Structured Multi-View Indexing** 🗂️
**Purpose**: Index atomic entries across three orthogonal layers for rich retrieval

**Three Layers**:
- **Semantic Layer**: Dense embeddings for semantic similarity
- **Lexical Layer**: BM25 keywords for exact matching
- **Symbolic Layer**: Metadata (persons, locations, timestamps) for filtering

### **Stage 3: Adaptive Query-Aware Retrieval** 🔍
**Purpose**: Intelligently retrieve relevant memories based on query complexity

**Smart Retrieval Components**:
- Query Planning: Decompose complex queries into sub-queries
- Hybrid Scoring: Combine semantic + lexical + symbolic signals
- Complexity-Aware Pruning: Adjust depth based on query type
- Reflection: Verify if results are sufficient, fetch more if needed

---

## Stage 1: Memory Storage

### **Data Structure: MemoryEntry (Atomic Entry)**

Each memory is stored as a self-contained unit:

```python
class MemoryEntry(BaseModel):
    # Unique identifier
    entry_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    
    # [Semantic Layer] - Dense embedding base
    lossless_restatement: str
    # Example: "Alice discussed the marketing strategy for XYZ with Bob 
    #           at Starbucks in Shanghai on 2025-11-15 at 14:30"
    
    # [Lexical Layer] - Keywords for BM25 search
    keywords: List[str]
    # Example: ["Alice", "Bob", "product XYZ", "marketing", "strategy"]
    
    # [Symbolic Layer] - Metadata for filtering
    timestamp: Optional[str]           # ISO 8601: "2025-11-15T14:30:00"
    location: Optional[str]            # "Starbucks, Shanghai"
    persons: List[str]                 # ["Alice", "Bob"]
    entities: List[str]                # ["product XYZ"]
    topic: Optional[str]               # "Product marketing discussion"
```

### **How Writing Works: The Compression Pipeline** 🔄

```
Input Dialogue:
─────────────────
Alice: "Tomorrow I'm meeting Bob about our new product"
Bob: "Yeah, let's discuss the marketing strategy"
Alice: "Great! We'll meet at Starbucks in Shanghai"

            ▼

Step 1: LLM Analyzes & Extracts
─────────────────────────────────
The MemoryBuilder sends this prompt to LLM:

"Extract self-contained atomic facts from this dialogue.
For each fact:
1. Replace pronouns (he/she/it) with actual names [Φ_coref]
2. Convert relative times to absolute timestamps [Φ_time]
3. Include all necessary context
4. Extract keywords and metadata

Return JSON with list of entries"

            ▼

Step 2: LLM Response (JSON Format)
──────────────────────────────────
[
  {
    "lossless_restatement": "Alice scheduled a meeting with Bob about 
                              the new product marketing strategy at 
                              Starbucks in Shanghai on 2025-11-16",
    "keywords": ["Alice", "Bob", "marketing", "new product", "Starbucks"],
    "timestamp": "2025-11-16T00:00:00",
    "location": "Starbucks, Shanghai",
    "persons": ["Alice", "Bob"],
    "entities": ["new product"],
    "topic": "Product marketing meeting"
  }
]

            ▼

Step 3: Generate Embeddings
────────────────────────────
EmbeddingModel.encode(lossless_restatement)
↓
[0.234, 0.891, 0.156, ..., 0.445]  (384-dimensional vector)

            ▼

Step 4: Store in VectorStore
──────────────────────────────
INSERT INTO memory_table {
  entry_id: "550e8400-e29b-41d4-a716-446655440000",
  lossless_restatement: "Alice scheduled a meeting with Bob...",
  keywords: [...],
  timestamp: "2025-11-16T00:00:00",
  location: "Starbucks, Shanghai",
  persons: ["Alice", "Bob"],
  entities: ["new product"],
  topic: "Product marketing meeting",
  vector: [0.234, 0.891, 0.156, ..., 0.445]
}

            ▼

Memory Stored! ✓
```

### **Code Example: Writing to Memory**

```python
from main import SimpleMemSystem

# Initialize system
system = SimpleMemSystem(
    api_key="your-api-key",
    model="gpt-4-mini",  # or any OpenAI-compatible model
    db_path="./memory_db"
)

# Add dialogues one by one
system.add_dialogue(
    speaker="Alice",
    content="Tomorrow I'm meeting Bob about our new product",
    timestamp="2025-11-15T10:00:00"
)

system.add_dialogue(
    speaker="Bob", 
    content="Yeah, let's discuss the marketing strategy",
    timestamp="2025-11-15T10:05:00"
)

# OR batch add for efficiency
from models.memory_entry import Dialogue

dialogues = [
    Dialogue(dialogue_id=1, speaker="Alice", 
             content="Let's discuss marketing", 
             timestamp="2025-11-15T10:00:00"),
    Dialogue(dialogue_id=2, speaker="Bob", 
             content="Great idea!", 
             timestamp="2025-11-15T10:05:00"),
]

system.add_dialogues(dialogues)

# When done, finalize (processes remaining buffer)
system.finalize()
```

### **Key Features of Stage 1**:

| Feature | Purpose | Example |
|---------|---------|---------|
| **Window Processing** | Process dialogues in batches | Batch size = 10 dialogues |
| **Parallel Processing** | Speed up compression | 4 workers processing 4 windows simultaneously |
| **Coreference Resolution** | Eliminate ambiguity | "He said..." → "Bob said..." |
| **Temporal Anchoring** | Fix time references | "next week" → "2025-11-23T00:00:00" |
| **Entropy Filtering** | Skip redundant info | Removes duplicates/low-value content |

---

## Stage 2: Indexing

### **VectorStore: Three-Layer Indexing System** 🗄️

```
Memory Entry {m_k}
      │
      ├─────────────────────────────────────────┬─────────────────┐
      │                                         │                 │
      ▼                                         ▼                 ▼

┌──────────────────────┐   ┌──────────────────┐   ┌─────────────────┐
│  SEMANTIC LAYER      │   │ LEXICAL LAYER    │   │ SYMBOLIC LAYER  │
│  (Dense Search)      │   │ (Keyword Search) │   │ (Metadata)      │
├──────────────────────┤   ├──────────────────┤   ├─────────────────┤
│ Input:               │   │ Input:           │   │ Input:          │
│ - lossless_restmt    │   │ - keywords[]     │   │ - persons[]     │
│                      │   │                  │   │ - location      │
│ Process:             │   │ Process:         │   │ - timestamp     │
│ 1. Embed text with   │   │ 1. Index with    │   │ - entities[]    │
│    SentenceTransf.   │   │    BM25 scoring  │   │ - topic         │
│ 2. 384-dim vector    │   │ 2. Full-text     │   │                 │
│                      │   │    search (FTS)  │   │ Process:        │
│ Index:               │   │                  │   │ 1. Store as     │
│ - Vector Index       │   │ Index:           │   │    SQL columns  │
│ - Similarity search  │   │ - Tantivy FTS    │   │ 2. Range queries│
│ - Cosine distance    │   │ - BM25 scoring   │   │ 3. Exact match  │
│                      │   │                  │   │                 │
│ Retrieval:           │   │ Retrieval:       │   │ Retrieval:      │
│ cos(query_emb, v_k)  │   │ BM25(q, keywords)│   │ WHERE persons   │
│                      │   │                  │   │ AND timestamp   │
└──────────────────────┘   └──────────────────┘   └─────────────────┘
      │                            │                      │
      └────────────────┬───────────┴──────────────────────┘
                       │
                       ▼
              Hybrid Scoring Function
              S(q, m_k) = λ₁·sem + λ₂·lex + λ₃·sym
              
              Final Ranked Results
```

### **How Indexing Works**

```python
# VectorStore._init_table() - Schema Creation
schema = {
    "entry_id": STRING,           # Unique ID
    "lossless_restatement": STRING,  # Main content (embedded)
    "keywords": LIST[STRING],     # For BM25
    "timestamp": STRING,          # For time filtering
    "location": STRING,           # For location filtering
    "persons": LIST[STRING],      # For person filtering
    "entities": LIST[STRING],     # For entity filtering
    "topic": STRING,              # For topic grouping
    "vector": LIST[FLOAT32]       # 384-dimensional embedding
}

# Stored in LanceDB (built on PyArrow)
# This allows:
# 1. Vector similarity search (ANN - Approximate Nearest Neighbors)
# 2. Full-text search (Tantivy)
# 3. SQL-like metadata filtering
```

### **Storage Technology Stack**

```
Application Layer: MemoryEntry (Python Objects)
         │
         ▼
Schema Layer: PyArrow Schema (Columnar Format)
         │
         ├─────────┬─────────┬─────────┬──────────┐
         │         │         │         │          │
         ▼         ▼         ▼         ▼          ▼
LanceDB: Vector | Keyword | Metadata | Timestamp | Location
         │         │         │         │          │
         ├─────────┴─────────┴─────────┴──────────┘
         │
         ▼
Storage:
  - Local: ./memory_db/data/*.lance
  - Cloud: gs://bucket/path (Google Cloud Storage)
           s3://bucket/path (AWS S3)
           az://container/path (Azure Blob Storage)
```

### **Code Example: Indexing**

```python
from database.vector_store import VectorStore
from utils.embedding import EmbeddingModel

# Initialize embedding model (SentenceTransformers)
embedding_model = EmbeddingModel(model_name="all-MiniLM-L6-v2")

# Initialize vector store
vector_store = VectorStore(
    db_path="./memory_db",
    embedding_model=embedding_model,
    table_name="memories"
)

# When entries are added:
# 1. Embeddings are generated
# 2. Entries are converted to PyArrow records
# 3. Stored in LanceDB with three indices
# 4. Automatically indexed for fast retrieval

memory_entry = MemoryEntry(
    lossless_restatement="Alice met Bob at Starbucks...",
    keywords=["Alice", "Bob", "Starbucks"],
    timestamp="2025-11-15T14:30:00",
    location="Starbucks, Shanghai",
    persons=["Alice", "Bob"],
    entities=[],
    topic="Meeting"
)

vector_store.add_entries([memory_entry])
# Under the hood:
# 1. Embedding generated: embedding_model.encode(lossless_restatement)
# 2. PyArrow record created with all fields
# 3. Inserted into LanceDB table
# 4. Indexed for semantic, lexical, and symbolic search
```

---

## Stage 3: Retrieval

### **Smart Retrieval Pipeline** 🔎

The HybridRetriever executes a sophisticated retrieval process:

```
User Question: "What did Alice and Bob discuss about marketing?"
      │
      ▼
┌─────────────────────────────────────────────────────────────────┐
│ STAGE 3: ADAPTIVE QUERY-AWARE RETRIEVAL                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Step 1: Query Planning                                          │
│  ──────────────────────────                                      │
│  LLM analyzes: "What information is needed?"                     │
│  Output:                                                         │
│  {                                                              │
│    "required_info": [                                            │
│      "Who participated (Alice, Bob)",                            │
│      "What topic (marketing)",                                   │
│      "When it happened"                                          │
│    ]                                                             │
│  }                                                               │
│                                                                  │
│       ▼                                                          │
│  Step 2: Generate Targeted Sub-Queries                          │
│  ──────────────────────────────────────                         │
│  From the plan, create minimal queries:                          │
│  - "Alice and Bob marketing discussion"                          │
│  - "Alice Bob meeting marketing strategy"                        │
│  - "Bob Alice product discussion"                                │
│                                                                  │
│       ▼                                                          │
│  Step 3: Parallel/Sequential Search                             │
│  ──────────────────────────────────────                         │
│  Execute searches in parallel:                                   │
│                                                                  │
│  Query 1: "Alice Bob marketing"                                  │
│      │                                                           │
│      ├─► Semantic Search (cosine similarity)                     │
│      │   → Find entries with similar embeddings                  │
│      │   → Top 10 results: [m_1, m_3, m_7, ...]                │
│      │                                                           │
│      ├─► Lexical Search (BM25)                                   │
│      │   → Match keywords: "Alice", "Bob", "marketing"           │
│      │   → Top 10 results: [m_2, m_4, m_8, ...]                │
│      │                                                           │
│      └─► Symbolic Search (Metadata)                             │
│          → Filter: persons=['Alice','Bob']                      │
│          → Top 10 results: [m_1, m_5, m_6, ...]                │
│                                                                  │
│  Query 2: "Alice Bob strategy"                                   │
│      └─► Similar process...                                     │
│                                                                  │
│       ▼                                                          │
│  Step 4: Merge & Deduplicate                                    │
│  ──────────────────────────                                     │
│  Combine results from all queries:                               │
│  - Remove duplicates                                             │
│  - Keep highest ranked entries                                   │
│  - Total: ~20 unique entries                                     │
│                                                                  │
│       ▼                                                          │
│  Step 5: Reflection (Optional)                                   │
│  ──────────────────────                                         │
│  LLM checks: "Is the information sufficient?"                    │
│                                                                  │
│  If "insufficient":                                              │
│    - Identify what's missing                                     │
│    - Generate additional queries                                 │
│    - Fetch more results                                          │
│    - Merge with existing results                                 │
│    - Repeat (max 2 rounds by default)                            │
│                                                                  │
│  If "sufficient":                                                │
│    - Proceed to answer generation                                │
│                                                                  │
│       ▼                                                          │
│  Final Results: [m_1, m_3, m_5, m_7, m_8, ...]                 │
│  (Pruned to ~20 entries, ~400 tokens)                           │
└─────────────────────────────────────────────────────────────────┘
```

### **Hybrid Scoring Function** 📊

The system combines three retrieval signals:

```
Scoring Function: S(q, m_k) = λ₁·SEM(q, m_k) + λ₂·LEX(q, m_k) + λ₃·SYM(q, m_k)

Where:
─────
λ₁ = 0.6 (60% weight)    - Semantic importance
λ₂ = 0.3 (30% weight)    - Lexical exactness
λ₃ = 0.1 (10% weight)    - Symbolic metadata

Example Calculation:
────────────────────
Query: "What did Alice discuss?"
Memory: "Alice met Bob at Starbucks"

SEM(q, m_k) = cos(embed("What did Alice discuss?"), 
                   embed("Alice met Bob at Starbucks"))
            = 0.78  (high similarity on "Alice" and "discussion")

LEX(q, m_k) = BM25("Alice discuss", keywords["Alice", "Bob", "Starbucks"])
            = 0.65  (matches "Alice" exactly, not "discuss")

SYM(q, m_k) = 1.0 if persons includes "Alice" else 0.0
            = 1.0  (persons = ["Alice", "Bob"])

S(q, m_k) = 0.6 × 0.78 + 0.3 × 0.65 + 0.1 × 1.0
          = 0.468 + 0.195 + 0.1
          = 0.763  ← FINAL SCORE

Entries sorted by score, top-k returned.
```

### **Query Complexity & Adaptive Depth** 🎯

```python
# Complexity-aware pruning adjusts retrieval depth

Query Complexity Levels:
─────────────────────

1. SIMPLE (low complexity)
   Examples: "Tell me about Alice", "What is Bob doing?"
   C_q ≈ 0.3
   
   k_dyn = k_base · (1 + δ · C_q)
         = 10 · (1 + 0.5 × 0.3)
         = 10 · 1.15
         = 11.5 ≈ 12 results
   
   Token cost: ~200

2. MEDIUM (medium complexity)
   Examples: "What did Alice and Bob discuss about marketing?"
   C_q ≈ 0.6
   
   k_dyn = 10 · (1 + 0.5 × 0.6)
         = 10 · 1.3
         = 13 results
   
   Token cost: ~350

3. COMPLEX (high complexity)
   Examples: "Compare Alice's and Bob's perspectives on marketing 
                strategy considering their previous meetings"
   C_q ≈ 1.0
   
   k_dyn = 10 · (1 + 0.5 × 1.0)
         = 10 · 1.5
         = 15 results
   
   Token cost: ~550

Where:
k_base = base retrieval depth (usually 10)
δ = scaling factor (usually 0.5)
C_q = query complexity (0 to 1)
```

### **Code Example: Retrieval**

```python
# Retrieve memories
query = "What did Alice and Bob discuss about marketing?"

results = system.hybrid_retriever.retrieve(query)

# Under the hood:
# 1. Query Planning: Analyze what info is needed
# 2. Sub-query Generation: Create search queries
# 3. Parallel Search:
#    - Semantic: embed(query) → similarity search
#    - Lexical: BM25 on keywords
#    - Symbolic: Filter on metadata
# 4. Merge & Deduplicate: Combine results
# 5. Reflection: Check if sufficient, fetch more if needed
# 6. Return: Top-k ranked entries

# Result format
[
  MemoryEntry(
    entry_id="550e8400-e29b-41d4-a716-446655440001",
    lossless_restatement="Alice discussed marketing strategy for 
                          product XYZ with Bob at Starbucks",
    keywords=["Alice", "Bob", "marketing", "product XYZ"],
    timestamp="2025-11-15T14:30:00",
    location="Starbucks, Shanghai",
    persons=["Alice", "Bob"],
    entities=["product XYZ"],
    topic="Marketing strategy discussion"
  ),
  # ... more entries
]
```

---

## Integration with LLM

### **Complete LLM Interaction Flow** 🤖

SimpleMem uses LLM at three critical points:

```
┌─────────────────────────────────────────────────────────────────┐
│                    LLM INTEGRATION POINTS                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  WRITE PATH                                                      │
│  ──────────────────────────────────────────────────────────────  │
│                                                                  │
│  Stage 1: Memory Compression (MemoryBuilder)                    │
│  ───────────────────────────────────────────                    │
│                                                                  │
│  Input: Raw dialogues                                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ PROMPT:                                                     │ │
│  │ Extract self-contained atomic facts:                        │ │
│  │ 1. Replace pronouns (he→name, she→name)                    │ │
│  │ 2. Convert relative times to ISO 8601                      │ │
│  │ 3. Include all context                                     │ │
│  │ 4. Generate keywords and metadata                          │ │
│  │                                                             │ │
│  │ Input dialogue:                                             │ │
│  │ Alice: "Let's discuss the new product"                     │ │
│  │ Bob: "Sure! I'll meet you tomorrow at 2pm"                 │ │
│  │                                                             │ │
│  │ Return JSON format                                          │ │
│  └────────────────────────────────────────────────────────────┘ │
│            │                                                     │
│            ▼                                                     │
│  Output: [MemoryEntry, MemoryEntry, ...]                       │
│            │                                                     │
│            ▼                                                     │
│  Store in VectorStore                                           │
│                                                                  │
│                                                                  │
│  READ PATH                                                       │
│  ───────────────────────────────────────────────────────────────  │
│                                                                  │
│  Stage 3a: Query Analysis (HybridRetriever)                     │
│  ────────────────────────────────────────────                   │
│                                                                  │
│  Input: User question                                            │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ PROMPT:                                                     │ │
│  │ Analyze query intent and extract structured info:           │ │
│  │ - keywords (for BM25)                                      │ │
│  │ - persons (names)                                          │ │
│  │ - locations                                                │ │
│  │ - time expressions                                         │ │
│  │ - entities                                                 │ │
│  │                                                             │ │
│  │ Query: "What did Alice and Bob discuss?"                   │ │
│  │                                                             │ │
│  │ Return JSON format                                          │ │
│  └────────────────────────────────────────────────────────────┘ │
│            │                                                     │
│            ▼                                                     │
│  Output: {                                                       │
│    keywords: ["Alice", "Bob", "discuss"],                       │
│    persons: ["Alice", "Bob"],                                   │
│    time_expression: null,                                       │
│    location: null,                                              │
│    entities: []                                                 │
│  }                                                              │
│            │                                                     │
│            ▼                                                     │
│  Perform multi-layer search                                    │
│                                                                  │
│                                                                  │
│  Stage 3b: Planning (HybridRetriever)                           │
│  ────────────────────────────────────────                       │
│                                                                  │
│  Input: Query + Analysis                                        │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ PROMPT:                                                     │ │
│  │ Plan what information is needed:                            │ │
│  │ Generate targeted sub-queries:                              │ │
│  │ 1. For semantic search                                     │ │
│  │ 2. For keyword search                                      │ │
│  │ 3. For metadata filtering                                  │ │
│  │                                                             │ │
│  │ Query: "What did Alice and Bob discuss?"                   │ │
│  │                                                             │ │
│  │ Generate sub-queries:                                       │ │
│  │ - "Alice Bob discussion"                                   │ │
│  │ - "Alice Bob meeting"                                      │ │
│  │ - "Alice Bob conversation"                                 │ │
│  └────────────────────────────────────────────────────────────┘ │
│            │                                                     │
│            ▼                                                     │
│  Output: ["Alice Bob discussion", ...]                          │
│            │                                                     │
│            ▼                                                     │
│  Execute all sub-queries in parallel                            │
│                                                                  │
│                                                                  │
│  Stage 3c: Reflection (HybridRetriever - Optional)              │
│  ────────────────────────────────────────────────────────────   │
│                                                                  │
│  Input: Query + Retrieved Results                               │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ PROMPT:                                                     │ │
│  │ Check if retrieved information is sufficient               │ │
│  │ for answering the query:                                   │ │
│  │                                                             │ │
│  │ Query: "What did Alice and Bob discuss?"                   │ │
│  │ Retrieved facts: [fact1, fact2, fact3, ...]                │ │
│  │                                                             │ │
│  │ Response: "sufficient" / "insufficient"                    │ │
│  │                                                             │ │
│  │ If insufficient:                                            │ │
│  │ - Identify missing information                              │ │
│  │ - Generate additional queries                               │ │
│  └────────────────────────────────────────────────────────────┘ │
│            │                                                     │
│            ▼                                                     │
│  Output: "sufficient" / additional queries                      │
│            │                                                     │
│            └─► If insufficient: Fetch more, retry               │
│                                                                  │
│                                                                  │
│  Stage 3d: Answer Generation (AnswerGenerator)                  │
│  ──────────────────────────────────────────────                 │
│                                                                  │
│  Input: Query + Final Retrieved Results                         │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │ PROMPT:                                                     │ │
│  │ Answer the question based on provided facts:               │ │
│  │                                                             │ │
│  │ Query: "What did Alice and Bob discuss?"                   │ │
│  │                                                             │ │
│  │ Facts:                                                      │ │
│  │ 1. Alice met Bob at Starbucks on Nov 15                    │ │
│  │ 2. They discussed product marketing strategy               │ │
│  │ 3. They agreed on launch timeline                          │ │
│  │                                                             │ │
│  │ Synthesize a concise answer.                                │ │
│  └────────────────────────────────────────────────────────────┘ │
│            │                                                     │
│            ▼                                                     │
│  Output: "Alice and Bob discussed product marketing              │
│           strategy and launch timeline at Starbucks              │
│           on November 15."                                       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### **LLMClient Configuration** ⚙️

```python
from utils.llm_client import LLMClient

# Initialize with custom settings
llm_client = LLMClient(
    api_key="your-openai-key",
    model="gpt-4-mini",          # or gpt-3.5-turbo, claude-3, etc
    base_url="https://api.openai.com/v1",  # or custom compatible endpoint
    enable_thinking=False,        # Enable for Qwen models
    use_streaming=False           # Enable for real-time responses
)

# Make a call
response = llm_client.chat_completion(
    messages=[
        {"role": "system", "content": "Extract information"},
        {"role": "user", "content": "User prompt"}
    ],
    temperature=0.2,              # Low for factual extraction
    response_format={"type": "json_object"}  # Force JSON output
)

# Features:
# - Automatic retry with exponential backoff
# - JSON format enforcement
# - Streaming support
# - Multiple model support (OpenAI-compatible APIs)
```

---

## Complete Flow Example

### **Full Walkthrough: Memory Storage and Retrieval** 📚

```
SCENARIO: Customer service chatbot learning from conversations
──────────────────────────────────────────────────────────────

1. SYSTEM INITIALIZATION
──────────────────────

from main import SimpleMemSystem

system = SimpleMemSystem(
    api_key="sk-proj-xxx",
    model="gpt-4-mini",
    db_path="./customer_service_db",
    clear_db=False
)

Components initialized:
  ✓ LLMClient (talks to GPT-4)
  ✓ EmbeddingModel (generates embeddings)
  ✓ VectorStore (LanceDB database)
  ✓ MemoryBuilder (compresses dialogues)
  ✓ HybridRetriever (searches memories)
  ✓ AnswerGenerator (synthesizes answers)


2. MEMORY STORAGE: Customer Service Conversation
─────────────────────────────────────────────────

Raw Dialogue Sequence:
├─ Customer: "Hi, I want to return my laptop"
├─ Agent: "Sure! What's the issue?"
├─ Customer: "The screen is broken"
└─ Agent: "No problem, we'll send you a replacement"

↓ system.add_dialogues([...])

Stage 1: Semantic Structured Compression
──────────────────────────────────────────
MemoryBuilder calls LLM:

PROMPT:
"""
Extract self-contained facts from customer service conversation.
Apply transformations:
- Φ_coref: Replace pronouns with actual names
- Φ_time: Convert relative times to ISO 8601
- Φ_extract: Extract atomic facts

Dialogue:
Customer: "Hi, I want to return my laptop"
Agent: "Sure! What's the issue?"
Customer: "The screen is broken"
Agent: "No problem, we'll send you a replacement"

Return JSON array of entries.
"""

LLM Response:
[
  {
    "lossless_restatement": "Customer initiated laptop return 
                              request with Agent on chat session",
    "keywords": ["laptop", "return", "customer", "agent"],
    "timestamp": "2025-01-16T10:00:00",
    "location": null,
    "persons": ["Customer", "Agent"],
    "entities": ["laptop"],
    "topic": "Product return"
  },
  {
    "lossless_restatement": "Customer reported screen damage 
                              as reason for laptop return",
    "keywords": ["screen", "broken", "laptop", "damage"],
    "timestamp": "2025-01-16T10:01:00",
    "location": null,
    "persons": ["Customer"],
    "entities": ["laptop"],
    "topic": "Return reason"
  },
  {
    "lossless_restatement": "Agent approved laptop return 
                              and offered replacement",
    "keywords": ["approved", "replacement", "return"],
    "timestamp": "2025-01-16T10:02:00",
    "location": null,
    "persons": ["Agent"],
    "entities": ["laptop"],
    "topic": "Return approval"
  }
]

↓ 3 Atomic Entries Created

Stage 2: Structured Multi-View Indexing
────────────────────────────────────────
For each entry:

Entry 1:
  a) Generate Embedding:
     EmbeddingModel.encode("Customer initiated laptop return...")
     → [0.234, 0.891, 0.156, ..., 0.445]  (384 dims)
  
  b) Index three layers:
     ├─ Semantic: Store embedding vector
     ├─ Lexical: Create BM25 index on keywords
     └─ Symbolic: SQL row with metadata
  
  c) Store in LanceDB:
     INSERT INTO customer_service_memories
     VALUES (
       entry_id: "uuid-1",
       lossless_restatement: "Customer initiated...",
       keywords: ["laptop", "return", ...],
       timestamp: "2025-01-16T10:00:00",
       persons: ["Customer", "Agent"],
       entities: ["laptop"],
       vector: [0.234, 0.891, ...]
     )

Entry 2 & 3: Similar process

↓ All 3 entries indexed and stored


3. MEMORY RETRIEVAL: Answer Customer Question
──────────────────────────────────────────────

User Query: "What happened with the customer's laptop?"

↓ system.ask(query)

Stage 3a: Query Planning & Analysis
────────────────────────────────────
HybridRetriever calls LLM:

PROMPT:
"""
Analyze query and extract info:
Query: "What happened with the customer's laptop?"

Extract:
- keywords
- persons  
- entities
- time range
"""

LLM Response:
{
  "keywords": ["customer", "laptop", "happened"],
  "persons": ["customer"],
  "entities": ["laptop"],
  "time_expression": null,
  "location": null
}

HybridRetriever generates sub-queries:
- "customer laptop issue"
- "customer laptop return"
- "customer laptop problem"


Stage 3b: Parallel Hybrid Search
─────────────────────────────────

Query 1: "customer laptop issue"

├─ SEMANTIC SEARCH:
│  Embed query: [0.245, 0.903, ...]
│  Compare with all memory vectors:
│  - Entry 1: cos_similarity = 0.82 ✓ (high)
│  - Entry 2: cos_similarity = 0.91 ✓✓ (highest!)
│  - Entry 3: cos_similarity = 0.65 ✓
│  Results: [Entry 2, Entry 1, Entry 3]
│
├─ LEXICAL SEARCH:
│  BM25 on keywords ["customer", "laptop", "issue"]:
│  - Entry 1: BM25_score = 2.3 ✓
│  - Entry 2: BM25_score = 2.8 ✓✓ (exact keyword match!)
│  - Entry 3: BM25_score = 1.1 ✓
│  Results: [Entry 2, Entry 1, Entry 3]
│
└─ SYMBOLIC SEARCH:
   Filter: persons contains "customer" AND entities="laptop"
   Results: [Entry 1, Entry 2]

Query 2 & 3: Similar process


Stage 3c: Merge & Deduplicate Results
──────────────────────────────────────
Combine all results:
- Entry 2 appears in all 3 searches (highest rank)
- Entry 1 appears in 2/3 searches
- Entry 3 appears in all 3 searches

Deduped & Ranked Results:
1. Entry 2 (score: 0.92)
2. Entry 1 (score: 0.78)
3. Entry 3 (score: 0.65)


Stage 3d: Reflection Check (Optional)
──────────────────────────────────────
LLM checks: "Is information sufficient?"

PROMPT:
"""
Query: "What happened with the customer's laptop?"
Facts:
1. Customer initiated laptop return request
2. Customer reported screen damage as return reason
3. Agent approved return and offered replacement

Is this sufficient to answer the query?
Respond: sufficient / insufficient
"""

LLM Response: "sufficient"


Stage 3e: Answer Generation
────────────────────────────
AnswerGenerator calls LLM:

PROMPT:
"""
Answer the question based on facts:

Query: "What happened with the customer's laptop?"

Facts:
1. Customer initiated laptop return on Jan 16 10:00
2. Reason: Screen damage
3. Agent approved replacement

Provide concise answer.
"""

LLM Response:
"The customer's laptop had a broken screen, which prompted 
a return request. The agent approved the return and offered 
a replacement unit."

↓ FINAL ANSWER TO USER ✓


TOKEN ANALYSIS
──────────────
Query embedding: ~30 tokens
Retrieved entries: 3 × ~50 tokens = ~150 tokens
Answer synthesis: ~50 tokens
──────────────────────
Total: ~230 tokens

Compare to baseline:
- No compression: ~500+ tokens (storing raw dialogue)
- With compression: ~230 tokens
- Savings: ~54% ✓
```

---

## Key Design Decisions

### **1. Why Three Layers of Indexing?**

```
Problem: Single indexing approach has trade-offs
─────────────────────────────────────────────────

Semantic Only:
  ✓ Catches conceptual similarity
  ✗ Misses exact keyword matches
  ✗ No metadata filtering
  Example: Miss results because "screen issue" ≠ "broken screen"

Keyword Only:
  ✓ Exact matching
  ✗ Misses paraphrases
  ✗ No semantic understanding
  Example: Query "monitor damage" misses "screen broken"

Metadata Only:
  ✓ Fast filtering
  ✗ No content understanding
  ✗ Limited without keywords/semantics
  Example: Filter persons=["customer"] but no content match

Solution: Hybrid Scoring (Semantic + Lexical + Symbolic)
─────────────────────────────────────────────────────────
S(q, m_k) = 0.6·SEM + 0.3·LEX + 0.1·SYM

Combines strengths:
✓ Semantic catches paraphrases
✓ Lexical ensures exact keywords
✓ Symbolic filters by metadata
✓ Weighted combination balances all signals
```

### **2. Why Parallel Processing?**

```
Without Parallelization:
└─ Process dialogue 1 ─► compression (1s)
   └─ Process dialogue 2 ─► compression (1s)
      └─ Process dialogue 3 ─► compression (1s)
         └─ Process dialogue 4 ─► compression (1s)
            Total: 4 seconds for 4 dialogues

With 4 Parallel Workers:
├─ Worker 1: Process dialogue 1 ─► compression (1s) ──┐
├─ Worker 2: Process dialogue 2 ─► compression (1s) ──┤
├─ Worker 3: Process dialogue 3 ─► compression (1s) ──├─ 1 second total!
└─ Worker 4: Process dialogue 4 ─► compression (1s) ──┘

Speedup: 4x (linear with worker count)

Real-world scenario:
- 1000 dialogues
- Sequential: ~1000 seconds (16+ minutes)
- Parallel (4 workers): ~250 seconds (4 minutes)
- Speedup: 4x ✓
```

### **3. Why Reflection?**

```
Without Reflection:
User: "Compare Alice's and Bob's perspectives on marketing strategy"

Simple retrieval returns:
1. Alice discussed marketing at Starbucks
2. Bob attended meeting

Answer: "Alice and Bob discussed marketing" ← INCOMPLETE!

Missing:
- What were their specific perspectives?
- Did they agree or disagree?
- What strategy details were discussed?

With Reflection:
LLM checks: "Is information sufficient?"
Response: "Insufficient - missing specific perspectives"

Additional queries generated:
- "Alice perspective marketing strategy"
- "Bob opinion product marketing"
- "Alice Bob disagreement marketing"

Additional retrieval returns:
3. Alice emphasized cost-efficiency
4. Bob focused on market penetration
5. Alice and Bob debated budget allocation

Enhanced Answer: "Alice emphasized cost-efficiency while Bob 
                 focused on market penetration. They debated 
                 the budget allocation strategy." ← COMPLETE!
```

### **4. Why Atomic Entries?**

```
Without Atomization (Raw Dialogue Storage):
──────────────────────────────────────────
Store entire conversation:
"Alice: Let's discuss marketing. Bob: Sure! What about product X?
Alice: We should target millennials. Bob: Good idea. When?
Alice: Next Monday. Bob: I'll be there."

Query: "What products were discussed?"
Result: Entire conversation (~100 tokens)
Problem: Includes irrelevant information (timeline, greeting)

With Atomization (Atomic Entries):
───────────────────────────────────
Entry 1: "Alice and Bob discussed marketing strategy for product X"
Entry 2: "Target audience decided: millennials"
Entry 3: "Meeting scheduled for next Monday"

Query: "What products were discussed?"
Retrieved: Entry 1 (~20 tokens)
Benefit: Only relevant information, ~80% token savings

Why this matters:
- Every query gets only necessary context
- Reduces token usage 50-70%
- Improves answer quality (no noise)
- Scales better with long conversations
```

### **5. Why Coreference Resolution?**

```
Without Coreference:
─────────────────────
Raw dialogue:
"Alice: I'll bring the laptop. Bob: Great! Can you fix it?
Alice: Of course, I'm an expert. He agreed to help."

Query: "Who will fix the laptop?"
Confusion: "He" refers to Bob or Alice?
Answer: Ambiguous!

With Coreference:
─────────────────
Atomic entries:
Entry 1: "Alice agreed to bring the laptop and fix it"
Entry 2: "Bob approved Alice fixing the laptop"

Query: "Who will fix the laptop?"
Answer: "Alice will fix the laptop" ← CLEAR!

Why this matters:
- Eliminates pronoun ambiguity
- Each entry is self-contained
- Reduces interpretation errors
- Better for multi-turn conversations
```

### **6. Why Temporal Anchoring?**

```
Without Temporal Anchoring:
────────────────────────────
Entry: "Alice will meet Bob next Tuesday"
Problem: "next Tuesday" is relative - changes daily!
Query on Wednesday: "Will Alice meet Bob next Tuesday?"
Database timestamp is wrong/ambiguous

With Temporal Anchoring:
────────────────────────
Entry: "Alice will meet Bob on 2025-01-21T14:00:00"
Benefit: Absolute timestamp, always correct
Query on any date: Can reliably filter by date range
Metadata filtering works: WHERE timestamp BETWEEN X AND Y

Why this matters:
- Enables reliable time-based searches
- Supports date range queries
- Works across time zones
- Future-proof: accurate regardless of query date
```

---

## Summary: The Complete Picture

```
┌────────────────────────────────────────────────────────────────────┐
│                     SIMPLEMEM COMPLETE FLOW                        │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│  INPUT: Raw Conversations                                          │
│  ────────────────────────                                          │
│  Alice: "Tomorrow I'm meeting Bob"                                 │
│  Bob: "Yeah, let's discuss the new product"                        │
│  Alice: "Great! We'll meet at Starbucks"                           │
│                                                                    │
│         │                                                          │
│         ▼                                                          │
│  ┌─────────────────────────────────────────────────────┐          │
│  │ STAGE 1: COMPRESSION (MemoryBuilder)                │          │
│  │ ─────────────────────────────────────────────────── │          │
│  │ LLM extracts atomic facts:                          │          │
│  │ • Coreference: "he" → Bob                           │          │
│  │ • Temporal: "tomorrow" → 2025-01-17T00:00:00        │          │
│  │ • Atomic: Split into self-contained entries         │          │
│  │                                                      │          │
│  │ Output:                                              │          │
│  │ Entry 1: Alice scheduled meeting with Bob           │          │
│  │ Entry 2: Location: Starbucks                        │          │
│  │ Entry 3: Topic: New product discussion              │          │
│  └─────────────────────────────────────────────────────┘          │
│         │                                                          │
│         ▼                                                          │
│  ┌─────────────────────────────────────────────────────┐          │
│  │ STAGE 2: INDEXING (VectorStore)                     │          │
│  │ ─────────────────────────────────────────────────── │          │
│  │ Index across 3 layers:                              │          │
│  │                                                      │          │
│  │ Semantic:  Embed entries → vectors                  │          │
│  │ Lexical:   Extract keywords → BM25 index            │          │
│  │ Symbolic:  Metadata → SQL table                     │          │
│  │                                                      │          │
│  │ Storage: LanceDB (local/cloud)                       │          │
│  └─────────────────────────────────────────────────────┘          │
│         │                                                          │
│         ▼                                                          │
│  MEMORY DATABASE: Stored & Searchable ✓                           │
│                                                                    │
│                                                                    │
│  QUERY: "What did Alice and Bob plan?"                            │
│  ──────────────────────────────────────                           │
│         │                                                          │
│         ▼                                                          │
│  ┌─────────────────────────────────────────────────────┐          │
│  │ STAGE 3: RETRIEVAL (HybridRetriever)                │          │
│  │ ─────────────────────────────────────────────────── │          │
│  │                                                      │          │
│  │ Step 1: Planning                                    │          │
│  │   LLM analyzes: What info needed?                   │          │
│  │   Generate sub-queries                              │          │
│  │                                                      │          │
│  │ Step 2: Multi-layer Search                          │          │
│  │   ├─ Semantic: Embed query → similarity search      │          │
│  │   ├─ Lexical:  BM25 on keywords                     │          │
│  │   └─ Symbolic: Filter metadata                      │          │
│  │                                                      │          │
│  │ Step 3: Hybrid Scoring                              │          │
│  │   S = 0.6·semantic + 0.3·lexical + 0.1·symbolic    │          │
│  │                                                      │          │
│  │ Step 4: Merge & Deduplicate                         │          │
│  │   Combine results, rank by score                    │          │
│  │                                                      │          │
│  │ Step 5: Reflection (Optional)                       │          │
│  │   Check if results sufficient                       │          │
│  │   Fetch more if needed                              │          │
│  │                                                      │          │
│  │ Output: Top-k entries (~20 entries, ~400 tokens)    │          │
│  └─────────────────────────────────────────────────────┘          │
│         │                                                          │
│         ▼                                                          │
│  ┌─────────────────────────────────────────────────────┐          │
│  │ ANSWER GENERATION (AnswerGenerator)                 │          │
│  │ ─────────────────────────────────────────────────── │          │
│  │ LLM synthesizes final answer from retrieved facts   │          │
│  │                                                      │          │
│  │ Input: Query + Retrieved Entries                    │          │
│  │ Output: "Alice and Bob planned to meet at           │          │
│  │          Starbucks tomorrow to discuss the          │          │
│  │          new product."                              │          │
│  └─────────────────────────────────────────────────────┘          │
│         │                                                          │
│         ▼                                                          │
│  OUTPUT: Final Answer to User ✓                                   │
│  ──────────────────────────────                                   │
│  "Alice and Bob planned to meet at Starbucks tomorrow             │
│   to discuss the new product."                                    │
│                                                                    │
│  Token Efficiency:                                                │
│  ✓ Input: ~30 tokens                                              │
│  ✓ Retrieval: ~150 tokens                                         │
│  ✓ Answer: ~50 tokens                                             │
│  ✓ Total: ~230 tokens                                             │
│  ✓ Savings vs. raw dialogue: 54% ✓                                │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘
```

---

## Key Takeaways 🎯

1. **Three-Stage Pipeline**: Compression → Indexing → Intelligent Retrieval
2. **Atomic Entries**: Self-contained facts reduce redundancy and token usage
3. **Multi-Layer Indexing**: Semantic + Lexical + Symbolic for comprehensive retrieval
4. **Smart Retrieval**: Planning, multi-query, reflection, and hybrid scoring
5. **LLM Integration**: Used at compression, analysis, planning, and synthesis stages
6. **Efficiency**: ~54% token reduction vs. naive approaches
7. **Scalability**: Parallel processing for both storage and retrieval
8. **Production-Ready**: MCP server with multi-tenant support

---

For questions or deep dives into specific components, feel free to ask! 🚀
