# SimpleMem Architecture - Quick Reference Guide

## One-Page Summary

```
SIMPLEMEM = Efficient Lifelong Memory for LLM Agents

How it works:
─────────────

1. STORE (Write Path):
   Raw Dialogue → MemoryBuilder (Compression) 
   → VectorStore (Indexing)
   → 3 Atomic Entries (vs. 10 raw messages)

2. RETRIEVE (Read Path):
   User Query → HybridRetriever (Planning + Search)
   → Top-20 Entries (Semantic + Lexical + Symbolic)
   → AnswerGenerator (Synthesis)
   → Final Answer

3. KEY FEATURES:
   ✓ Coreference Resolution: "he" → "Bob"
   ✓ Temporal Anchoring: "tomorrow" → "2025-01-17T00:00"
   ✓ Atomic Facts: Self-contained, unambiguous entries
   ✓ 3-Layer Indexing: Semantic + Keyword + Metadata
   ✓ Smart Retrieval: Planning + Reflection + Ranking
   ✓ 50% Token Savings vs. naive approaches

Result: Superior accuracy (F1=43.24%) with minimal tokens (~550)
```

---

## Component Reference

### 1. MemoryBuilder (Stage 1: Compression)

**Purpose**: Convert raw dialogues to atomic facts

**Key Methods**:
```python
add_dialogue(speaker, content, timestamp)      # Add single dialogue
add_dialogues(list_of_dialogues)               # Batch add
process_window()                               # Process buffered dialogues
finalize()                                     # Process remaining
```

**Configuration**:
```python
window_size = 10                    # Process 10 dialogues at once
enable_parallel_processing = True   # Use 4 workers
max_parallel_workers = 4            # Number of workers
```

**Transformations Applied**:
```
Input:  Dialogue(speaker="Alice", content="He will meet her at Starbucks tomorrow")
        
Output: MemoryEntry(
  lossless_restatement="Alice will meet [coref] at Starbucks on 2025-01-17"
  keywords=["Alice", "Starbucks", "meeting"]
  timestamp="2025-01-17T00:00:00"
  location="Starbucks"
  persons=["Alice", "[coref]"]
)
```

**Parallel Processing Benefit**:
```
Without: 100 dialogues → ~100 seconds
With: 100 dialogues → ~25 seconds (4x speedup)
```

---

### 2. VectorStore (Stage 2: Indexing)

**Purpose**: Store and index atomic entries across 3 layers

**Three Indexing Layers**:

| Layer | Technology | Use Case | Query Type |
|-------|-----------|----------|-----------|
| **Semantic** | Dense Embeddings (384-dim) | Conceptual similarity | "Discuss product" → similar meanings |
| **Lexical** | BM25 Full-Text Search | Exact keywords | "Alice" → exact name match |
| **Symbolic** | SQL Metadata | Filtering | persons=["Alice"] → filter by person |

**Storage Backends**:
```python
# Local storage (default)
VectorStore(db_path="./memory_db")

# Cloud storage
VectorStore(db_path="gs://bucket/memory")      # Google Cloud
VectorStore(db_path="s3://bucket/memory")      # AWS S3
VectorStore(db_path="az://container/memory")   # Azure
```

**Key Methods**:
```python
add_entries(entries: List[MemoryEntry])                    # Store
semantic_search(query: str, top_k: int)                    # Vector search
keyword_search(keywords: List[str], top_k: int)            # BM25 search
structured_search(persons, location, entities, timestamp)  # Metadata filter
```

**Storage Statistics**:
```
Per Entry: ~500 bytes
1000 Entries: ~500 KB
Million Entries: ~500 MB (fits in memory)
10 Million: ~5 GB (cloud storage)
```

---

### 3. HybridRetriever (Stage 3: Retrieval)

**Purpose**: Intelligently retrieve relevant memories

**Retrieval Pipeline**:
```
Query → Analysis → Planning → Parallel Search → Reflection → Results

1. Analysis: Extract keywords, persons, entities, time
2. Planning: Generate 2-3 targeted sub-queries
3. Search: Execute Semantic + Lexical + Symbolic in parallel
4. Merge: Deduplicate and rank by hybrid score
5. Reflection: Check if sufficient, fetch more if needed
```

**Configuration**:
```python
enable_planning = True                  # Multi-query planning
enable_reflection = True                # Additional reflection rounds
max_reflection_rounds = 2               # Max reflection attempts
enable_parallel_retrieval = True        # Parallel search execution
max_retrieval_workers = 3               # Number of workers
```

**Retrieval Depth (Query Complexity)**:
```python
# Simple queries (e.g., "Who is Alice?")
k_base = 10
C_q = 0.3
k_dynamic = 10 * (1 + 0.5 * 0.3) = 11.5 ≈ 12 results

# Complex queries (e.g., "Compare Alice and Bob's perspectives...")
k_base = 10
C_q = 1.0
k_dynamic = 10 * (1 + 0.5 * 1.0) = 15 results

Higher complexity → More results fetched
```

**Hybrid Scoring**:
```python
S(query, entry) = 0.6 * semantic_score 
                + 0.3 * lexical_score 
                + 0.1 * symbolic_score

# Customize weights
S = λ1·SEM + λ2·LEX + λ3·SYM
where λ1 + λ2 + λ3 = 1.0
```

---

### 4. AnswerGenerator (Stage 3: Synthesis)

**Purpose**: Synthesize final answer from retrieved entries

**Key Method**:
```python
generate_answer(query: str, contexts: List[MemoryEntry]) -> str
```

**Process**:
```
1. Format contexts: Convert MemoryEntry list to readable text
2. Build prompt: "Answer query based on facts"
3. Call LLM: Generate response
4. Return: Concise answer
```

**Example**:
```python
contexts = [
    MemoryEntry(lossless_restatement="Alice met Bob at Starbucks"),
    MemoryEntry(lossless_restatement="They discussed product launch")
]

answer = answer_generator.generate_answer(
    query="What did Alice and Bob discuss?",
    contexts=contexts
)

# Output: "Alice and Bob discussed the product launch at Starbucks"
```

---

## LLM Integration Points

### Where LLM is Used (4 Points):

1. **Memory Compression** (MemoryBuilder)
   - Purpose: Extract atomic facts
   - Prompt: "Extract self-contained facts with coreference + temporal anchoring"
   - Input: Raw dialogue
   - Output: JSON array of MemoryEntry

2. **Query Analysis** (HybridRetriever)
   - Purpose: Extract query structure
   - Prompt: "Extract keywords, persons, entities, time_expression"
   - Input: User question
   - Output: Structured query analysis

3. **Query Planning** (HybridRetriever)
   - Purpose: Generate sub-queries
   - Prompt: "Generate targeted search queries"
   - Input: Query + analysis
   - Output: List of sub-queries

4. **Answer Synthesis** (AnswerGenerator)
   - Purpose: Generate final answer
   - Prompt: "Answer based on these facts"
   - Input: Query + retrieved entries
   - Output: Final answer

### LLM Configuration:

```python
llm_client = LLMClient(
    api_key="sk-proj-xxx",
    model="gpt-4-mini",                    # Model selection
    base_url="https://api.openai.com/v1",  # Custom endpoint
    enable_thinking=False,                 # For Qwen models
    use_streaming=False                    # Real-time response
)

# Retry mechanism: Exponential backoff (1s, 2s, 4s)
# JSON enforcing: Automatic JSON parsing with validation
```

---

## Common Usage Patterns

### Pattern 1: Single Query System

```python
from main import SimpleMemSystem

# Initialize
system = SimpleMemSystem(api_key="sk-proj-xxx")

# Add conversation
system.add_dialogue("Alice", "Let's discuss the project")
system.add_dialogue("Bob", "Sure! When?")
system.add_dialogue("Alice", "Tomorrow at 2pm")

# Ask question
answer = system.ask("When is the meeting scheduled?")
print(answer)  # "The meeting is scheduled for tomorrow at 2pm"
```

### Pattern 2: Batch Processing

```python
from main import SimpleMemSystem
from models.memory_entry import Dialogue

system = SimpleMemSystem(api_key="sk-proj-xxx", db_path="./batch_db")

# Load large conversation
dialogues = [
    Dialogue(dialogue_id=i, speaker=f"Speaker{i%2}", 
             content=f"Message {i}", timestamp="2025-01-16T10:00:00")
    for i in range(1000)
]

# Batch add with parallel processing
system.add_dialogues(dialogues)
system.finalize()

# Query
answer = system.ask("What was discussed?")
```

### Pattern 3: Direct Component Usage

```python
from database.vector_store import VectorStore
from core.hybrid_retriever import HybridRetriever
from core.answer_generator import AnswerGenerator
from utils.llm_client import LLMClient

# Initialize components
llm_client = LLMClient(api_key="sk-proj-xxx")
vector_store = VectorStore(db_path="./db")
retriever = HybridRetriever(llm_client, vector_store)
generator = AnswerGenerator(llm_client)

# Retrieve
entries = retriever.retrieve("What about Alice?")

# Generate answer
answer = generator.generate_answer("What about Alice?", entries)
```

---

## Performance Tuning

### For Fast Insertion (Write Optimization):

```python
system = SimpleMemSystem(
    # Larger windows = fewer LLM calls
    window_size=20,                    # Default: 10
    
    # More workers = more parallelization
    enable_parallel_processing=True,
    max_parallel_workers=8,            # Default: 4, max: CPU count
)
```

**Result**: 50-100% speedup for large batches

### For Fast Retrieval (Read Optimization):

```python
system = SimpleMemSystem(
    # Disable expensive features
    enable_reflection=False,           # Skip reflection checks
    enable_planning=True,              # But keep planning
    
    # Parallel search
    enable_parallel_retrieval=True,
    max_retrieval_workers=4,
    
    # Adjust depth
    enable_planning=True,              # Smarter query decomposition
)
```

**Result**: 2-3x faster retrieval

### For Best Accuracy (Quality Optimization):

```python
system = SimpleMemSystem(
    # Enable all features
    enable_planning=True,              # Multi-query planning
    enable_reflection=True,            # Verify sufficiency
    max_reflection_rounds=3,           # More rounds
    
    # Better model
    model="gpt-4-turbo",               # Better extraction quality
)
```

**Result**: F1 score 43%+ with comprehensive retrieval

---

## Troubleshooting

### Problem: Low Retrieval Quality

**Symptom**: Retrieved entries don't match the query

**Solutions**:
```python
# 1. Enable reflection (more comprehensive)
hybrid_retriever = HybridRetriever(
    llm_client, vector_store,
    enable_reflection=True,
    max_reflection_rounds=3
)

# 2. Increase retrieval depth
hybrid_retriever = HybridRetriever(
    llm_client, vector_store,
    semantic_top_k=20,      # Default: 10
    keyword_top_k=20,       # Default: 10
    structured_top_k=20     # Default: 10
)

# 3. Use better model
llm_client = LLMClient(model="gpt-4-turbo")
```

### Problem: Slow Insertion

**Symptom**: Adding dialogues takes too long

**Solutions**:
```python
# 1. Enable parallel processing
system = SimpleMemSystem(
    enable_parallel_processing=True,
    max_parallel_workers=8
)

# 2. Increase window size (fewer LLM calls)
memory_builder = MemoryBuilder(
    llm_client, vector_store,
    window_size=50  # Default: 10
)

# 3. Use faster model
llm_client = LLMClient(model="gpt-3.5-turbo")
```

### Problem: High Token Usage

**Symptom**: API costs are expensive

**Solutions**:
```python
# 1. Disable reflection
hybrid_retriever = HybridRetriever(
    llm_client, vector_store,
    enable_reflection=False  # Skip extra queries
)

# 2. Reduce retrieval depth
hybrid_retriever = HybridRetriever(
    llm_client, vector_store,
    semantic_top_k=5,        # Was: 10
    keyword_top_k=5,         # Was: 10
    structured_top_k=5       # Was: 10
)

# 3. Use cheaper model
llm_client = LLMClient(model="gpt-3.5-turbo")  # vs gpt-4
```

---

## API Reference Cheat Sheet

### SimpleMemSystem Methods

```python
# Initialization
system = SimpleMemSystem(
    api_key: str,
    model: str = "gpt-4-mini",
    db_path: str = "./memory_db",
    clear_db: bool = False,
    enable_thinking: bool = False,
    use_streaming: bool = False,
    enable_planning: bool = True,
    enable_reflection: bool = True,
    max_reflection_rounds: int = 2,
    enable_parallel_processing: bool = True,
    max_parallel_workers: int = 3,
    enable_parallel_retrieval: bool = True,
    max_retrieval_workers: int = 3
)

# Writing
system.add_dialogue(speaker: str, content: str, timestamp: str)
system.add_dialogues(dialogues: List[Dialogue])
system.finalize()

# Reading
answer = system.ask(question: str)

# Direct access to components
system.memory_builder         # MemoryBuilder instance
system.hybrid_retriever       # HybridRetriever instance
system.answer_generator       # AnswerGenerator instance
system.vector_store          # VectorStore instance
system.llm_client            # LLMClient instance
```

### MemoryEntry Structure

```python
@dataclass
class MemoryEntry:
    entry_id: str                   # UUID
    lossless_restatement: str       # Main content (semantic layer)
    keywords: List[str]             # Lexical layer keywords
    timestamp: str                  # ISO 8601 (symbolic layer)
    location: str                   # Location string (symbolic)
    persons: List[str]              # Names (symbolic)
    entities: List[str]             # Entities (symbolic)
    topic: str                      # Topic summary
    # Plus: vector: List[float]  (384 dimensions)
```

---

## Summary Table

| Component | Purpose | Input | Output | LLM Calls |
|-----------|---------|-------|--------|-----------|
| **MemoryBuilder** | Compress dialogues | Raw dialogue | Atomic entries | 1 per window |
| **VectorStore** | Index & store | Atomic entries | Indexed entries | 0 (embedding model) |
| **HybridRetriever** | Search intelligently | Query | Top-k entries | 2-3 (planning, reflection) |
| **AnswerGenerator** | Synthesize answer | Query + entries | Final answer | 1 |
| **Total** | Full pipeline | Dialogue + Query | Answer | 4-6 |

---

## Architecture Decision Rationale

| Decision | Why? | Benefit |
|----------|------|---------|
| **3-Layer Indexing** | Semantic alone misses keywords, keyword alone misses paraphrases | Hybrid: catches all cases |
| **Parallel Processing** | LLM calls are slow | 4x speedup for large batches |
| **Atomic Entries** | Raw storage includes noise | 50% token savings |
| **Reflection** | Initial retrieval might miss info | Comprehensive retrieval |
| **Planning** | Multiple queries needed | Better coverage |
| **Coreference** | Pronouns are ambiguous | Self-contained entries |
| **Temporal Anchoring** | Relative time changes daily | Reliable time-based search |

---

**For more details, see:**
- `ARCHITECTURE_EXPLAINED.md` - Comprehensive guide
- `ARCHITECTURE_DIAGRAMS.md` - Visual flows and examples
