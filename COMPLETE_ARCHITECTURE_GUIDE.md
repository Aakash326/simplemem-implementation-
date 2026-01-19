# SimpleMem: Complete Architecture Explained 🧠

## Executive Summary

**SimpleMem** is a **three-stage lifelong memory system** for LLM agents that uses **Semantic Lossless Compression** to efficiently store and retrieve conversational memories.

### The Problem It Solves
- Raw conversations waste tokens (include noise, redundancy)
- Simple memory systems lack semantic understanding
- Naive retrieval returns irrelevant results
- Token costs scale poorly with conversation length

### The Solution
```
Raw Dialogue (500 tokens) 
    ↓
Stage 1: Compress to Atomic Facts (150 tokens) - 70% reduction!
    ↓
Stage 2: Index Across 3 Layers (semantic + keyword + metadata)
    ↓
Stage 3: Smart Retrieval (planning + reflection + ranking)
    ↓
Final Answer (30% token savings vs. baseline)
```

### Key Results
- **F1 Score**: 43.24% (superior accuracy)
- **Token Cost**: ~550 (minimal)
- **Speed**: Real-time performance
- **Scalability**: Millions of memories

---

## The Three-Stage Pipeline Explained

### ⏱️ Timeline: How Data Flows Through System

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERACTION                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  MOMENT 1: CONVERSATION HAPPENS (Off-system)                    │
│  ─────────────────────────────────────────────                  │
│  Alice: "I'll bring the laptop tomorrow at 2pm"                │
│  Bob: "Great! At the coffee shop?"                             │
│  Alice: "Yes, let's meet at Starbucks"                         │
│                                                                 │
│  User calls: system.add_dialogue(speaker, content, timestamp)   │
│                                                                 │
│       ▼ (0ms)                                                  │
│                                                                 │
│  MOMENT 2: ADD TO MEMORY BUFFER (Instant)                      │
│  ──────────────────────────────────────────                    │
│  Dialogue added to MemoryBuilder.dialogue_buffer               │
│                                                                 │
│  Buffer: [dial_1, dial_2, dial_3, ...]                         │
│                                                                 │
│  Check: Is buffer >= window_size (10)?                         │
│         NO → Wait for more dialogues                           │
│         YES → Proceed to Stage 1                               │
│                                                                 │
│       ▼ (when buffer full)                                     │
│                                                                 │
│  STAGE 1: SEMANTIC STRUCTURED COMPRESSION (2-5 seconds)        │
│  ──────────────────────────────────────────────────────         │
│  MemoryBuilder processes 10 dialogues:                          │
│                                                                 │
│  Step 1: Call LLM with prompt                                  │
│  "Extract self-contained atomic facts from dialogue:           │
│   - Replace pronouns (he→name, she→name) [Φ_coref]            │
│   - Convert relative times to ISO 8601 [Φ_time]               │
│   - Include all context                                        │
│   - Extract keywords and metadata                              │
│   - Return JSON"                                               │
│                                                                 │
│  Step 2: LLM Response (JSON)                                   │
│  [                                                              │
│    {                                                            │
│      "lossless_restatement": "Alice will bring laptop to      │
│                               Bob at Starbucks tomorrow at      │
│                               2pm",                             │
│      "keywords": ["Alice", "laptop", "Starbucks", "2pm"],      │
│      "timestamp": "2025-01-17T14:00:00",                       │
│      "location": "Starbucks",                                  │
│      "persons": ["Alice", "Bob"],                              │
│      "entities": ["laptop"],                                   │
│      "topic": "Meeting arrangement"                            │
│    }                                                            │
│  ]                                                              │
│                                                                 │
│  Step 3: Generate embeddings (SentenceTransformers)            │
│  lossless_restatement → [0.234, 0.891, 0.156, ...] (384 dims) │
│                                                                 │
│  Result: 3 atomic entries created from 10 dialogues            │
│          (70% compression)                                      │
│                                                                 │
│       ▼ (after compression)                                    │
│                                                                 │
│  STAGE 2: STRUCTURED INDEXING (100ms)                          │
│  ─────────────────────────────────────                         │
│  VectorStore indexes the 3 entries:                            │
│                                                                 │
│  For each entry:                                               │
│  ├─ Semantic Index: Store embedding vector                    │
│  │   └─ Uses: ANN (Approximate Nearest Neighbors)            │
│  ├─ Lexical Index: Index keywords with BM25                   │
│  │   └─ Uses: Tantivy full-text search                        │
│  └─ Symbolic Index: Store metadata as SQL rows                │
│      └─ Uses: SQL WHERE clauses                               │
│                                                                 │
│  Stored in LanceDB (location/cloud storage):                  │
│  - Local: ./memory_db/                                        │
│  - Cloud: gs://bucket/, s3://bucket/, etc.                   │
│                                                                 │
│  Result: Memory ready for retrieval! ✓                         │
│                                                                 │
│                                                                 │
│  MOMENT 3: USER ASKS A QUESTION                                │
│  ────────────────────────────────                              │
│  User: "When is Alice bringing the laptop?"                    │
│                                                                 │
│  system.ask(question) called                                   │
│                                                                 │
│       ▼ (0ms)                                                  │
│                                                                 │
│  STAGE 3: ADAPTIVE QUERY-AWARE RETRIEVAL (2-5 seconds)         │
│  ──────────────────────────────────────────────────────        │
│                                                                 │
│  Step 1: Query Analysis (1 sec)                               │
│  ─────────────────────────                                    │
│  LLM analyzes query:                                           │
│  "Extract: keywords, persons, entities, time, location"       │
│                                                                 │
│  Result:                                                       │
│  {                                                              │
│    "keywords": ["Alice", "laptop", "bring"],                   │
│    "persons": ["Alice"],                                       │
│    "entities": ["laptop"],                                     │
│    "time_expression": null,                                    │
│    "location": null                                            │
│  }                                                              │
│                                                                 │
│  Step 2: Query Planning (0.5 sec)                             │
│  ────────────────────────                                     │
│  LLM generates sub-queries:                                    │
│  - "Alice laptop bring"                                        │
│  - "Alice laptop meeting"                                      │
│  - "Alice bring something"                                     │
│                                                                 │
│  Step 3: Parallel Hybrid Search (0.2 sec)                     │
│  ──────────────────────────────────────                        │
│  For each sub-query:                                           │
│  ├─ SEMANTIC: embed(query) → cosine_similarity → scores       │
│  ├─ LEXICAL: BM25(keywords) → relevance scores                │
│  └─ SYMBOLIC: Filter (persons="Alice") → matches              │
│                                                                 │
│  Hybrid Score: S = 0.6·sem + 0.3·lex + 0.1·sym                │
│                                                                 │
│  Result: Top-3 entries ranked by score                         │
│                                                                 │
│  Step 4: Merge & Deduplicate (10ms)                            │
│  ─────────────────────────────────                             │
│  Combine results from all sub-queries:                         │
│  - Entry 1: Score 0.92 ← Best match!                          │
│  - Entry 2: Score 0.78                                        │
│  - Entry 3: Score 0.65                                        │
│                                                                 │
│  Step 5: Reflection (Optional, 1 sec)                         │
│  ────────────────────────────────────                          │
│  LLM checks: "Is information sufficient?"                      │
│                                                                 │
│  Response: "sufficient"                                        │
│  (If insufficient, LLM generates additional queries             │
│   and we repeat search - max 2 rounds)                         │
│                                                                 │
│  Result: Final 3 entries ready for synthesis                   │
│                                                                 │
│       ▼ (after retrieval)                                     │
│                                                                 │
│  ANSWER GENERATION (0.5-1 sec)                                │
│  ──────────────────────                                        │
│  AnswerGenerator calls LLM:                                    │
│  "Answer based on facts:                                       │
│   Query: When is Alice bringing the laptop?                    │
│   Facts:                                                       │
│   1. Alice will bring laptop to Bob at Starbucks               │
│   2. Meeting is tomorrow at 2pm                                │
│   3. Location: Starbucks                                       │
│                                                                 │
│   Provide concise answer"                                      │
│                                                                 │
│  LLM Response:                                                 │
│  "Alice is bringing the laptop tomorrow at 2pm                 │
│   at Starbucks to meet Bob"                                    │
│                                                                 │
│       ▼                                                        │
│                                                                 │
│  FINAL ANSWER TO USER ✓                                        │
│  ────────────────────                                          │
│  "Alice is bringing the laptop tomorrow at 2pm                 │
│   at Starbucks to meet Bob"                                    │
│                                                                 │
│  Total Time: ~5-8 seconds from question to answer              │
│  Total Tokens: ~200 tokens (vs ~500 without compression)       │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## How Storage Works: Deep Dive

### Raw Input Example
```
5 Consecutive Dialogues:
─────────────────────────
1. Alice: "Tomorrow I'm meeting Bob"
2. Bob: "Cool! When and where?"
3. Alice: "Let's say 2pm at Starbucks in Shanghai"
4. Bob: "Perfect! We should discuss the product launch"
5. Alice: "Yes, let's finalize the timeline"

Total Raw Size: ~120 tokens
Includes: Greeting, ambiguity, repetition
```

### Storage Process Step-by-Step

```
Step 1: DIALOGUE BUFFERING
───────────────────────────
MemoryBuilder collects dialogues:
- buffer.append(Dialogue 1)
- buffer.append(Dialogue 2)
- buffer.append(Dialogue 3)
- buffer.append(Dialogue 4)
- buffer.append(Dialogue 5)

When buffer.size >= 10: trigger processing


Step 2: LLM EXTRACTION PROMPT
──────────────────────────────
System message: "You are an information extraction assistant..."

User message:
"Extract self-contained atomic facts from this dialogue window:

[Dialogue 1-5 as text]

For each fact:
1. Apply Φ_coref (coreference): Replace pronouns with names
2. Apply Φ_time (temporal): Convert relative to absolute times
3. Atomic: Each entry must be self-contained
4. Context: Include all necessary information
5. Structure: Extract keywords, persons, entities, locations

Previous window entries (for reference):
[...]

Return JSON array with entries containing:
- lossless_restatement
- keywords
- timestamp (ISO 8601)
- location
- persons
- entities
- topic"


Step 3: LLM RESPONSE (JSON)
────────────────────────────
[
  {
    "lossless_restatement": "Alice scheduled a meeting with Bob 
                              for 2025-01-17 at 14:00 at Starbucks 
                              in Shanghai",
    "keywords": ["Alice", "Bob", "meeting", "Starbucks", 
                 "Shanghai", "2025-01-17", "14:00"],
    "timestamp": "2025-01-17T14:00:00",
    "location": "Starbucks, Shanghai",
    "persons": ["Alice", "Bob"],
    "entities": [],
    "topic": "Meeting arrangement"
  },
  {
    "lossless_restatement": "Alice and Bob planned to discuss 
                              product launch timeline at their 
                              meeting on 2025-01-17",
    "keywords": ["Alice", "Bob", "product", "launch", "timeline",
                 "discussion"],
    "timestamp": "2025-01-17T14:00:00",
    "location": null,
    "persons": ["Alice", "Bob"],
    "entities": ["product"],
    "topic": "Product launch discussion"
  },
  {
    "lossless_restatement": "Alice and Bob committed to finalizing 
                              the product launch timeline",
    "keywords": ["finalize", "timeline", "product launch"],
    "timestamp": "2025-01-17T14:00:00",
    "location": null,
    "persons": ["Alice", "Bob"],
    "entities": ["product"],
    "topic": "Timeline finalization"
  }
]

Total Entries: 3 (vs 5 raw dialogues)
Compression: 5 → 3 = 40% reduction


Step 4: CREATE MemoryEntry OBJECTS
───────────────────────────────────
For each JSON object:

entry = MemoryEntry(
  entry_id="550e8400-e29b-41d4-a716-446655440001",
  lossless_restatement="Alice scheduled a meeting...",
  keywords=["Alice", "Bob", "meeting", ...],
  timestamp="2025-01-17T14:00:00",
  location="Starbucks, Shanghai",
  persons=["Alice", "Bob"],
  entities=[],
  topic="Meeting arrangement"
)


Step 5: GENERATE EMBEDDINGS
─────────────────────────────
For each entry:

embedding_model.encode(
  text="Alice scheduled a meeting with Bob for 2025-01-17...",
  is_query=False
)

Output: 384-dimensional vector
[0.234, 0.891, 0.156, -0.421, 0.089, ..., 0.445]
       └─ captures semantic meaning of the text


Step 6: CONVERT TO PYARROW RECORD
──────────────────────────────────
schema = {
  "entry_id": string,
  "lossless_restatement": string,
  "keywords": list<string>,
  "timestamp": string,
  "location": string,
  "persons": list<string>,
  "entities": list<string>,
  "topic": string,
  "vector": list<float32> (384 dimensions)
}

record = {
  entry_id: "550e8400-e29b-41d4-a716-446655440001",
  lossless_restatement: "Alice scheduled a meeting...",
  keywords: ["Alice", "Bob", "meeting", ...],
  timestamp: "2025-01-17T14:00:00",
  location: "Starbucks, Shanghai",
  persons: ["Alice", "Bob"],
  entities: [],
  topic: "Meeting arrangement",
  vector: [0.234, 0.891, 0.156, ..., 0.445]
}


Step 7: INSERT INTO LANCEDB
────────────────────────────
vector_store.add_entries([entry1, entry2, entry3])

For each entry:
  a) INSERT into LanceDB table
     CREATE TABLE IF NOT EXISTS memory_table (...)
     INSERT INTO memory_table VALUES (...)
  
  b) CREATE SEMANTIC INDEX (ANN)
     Index on "vector" column
     Uses: Approximate Nearest Neighbors
     For: Fast cosine similarity search
  
  c) CREATE LEXICAL INDEX (BM25)
     Index on "keywords" + "lossless_restatement"
     Uses: Tantivy full-text search engine
     For: Fast keyword matching
  
  d) CREATE SYMBOLIC INDEX (SQL)
     Columns: timestamp, location, persons, entities
     Uses: SQL WHERE clauses
     For: Fast metadata filtering


RESULT: MEMORY STORED ✓
───────────────────────
Data structure in database:
┌─────────────────────────────────────────────────────────┐
│ entry_id | lossless_restatement | keywords | timestamp  │
├─────────────────────────────────────────────────────────┤
│ uuid-001 | "Alice scheduled..." | ["Alice"..] | 2025-... │
│ uuid-002 | "Alice and Bob..." | ["product"..] | 2025-... │
│ uuid-003 | "Alice and Bob..." | ["timeline"..] | 2025-... │
└─────────────────────────────────────────────────────────┘

Indexed on:
- Semantic: vector (ANN index)
- Lexical: full-text search
- Symbolic: SQL metadata

Ready for retrieval! ✓
```

---

## How Retrieval Works: Deep Dive

### Query Example
```
User Question: "What did Alice and Bob plan?"

Expected Answer: "Alice and Bob planned to discuss and 
                  finalize the product launch timeline 
                  at a meeting in Starbucks on Jan 17 at 2pm"
```

### Retrieval Process

```
Step 1: QUERY ANALYSIS
───────────────────────
Input: "What did Alice and Bob plan?"

LLM prompt:
"Analyze query and extract:
- keywords (for lexical search)
- persons (for symbolic filtering)
- entities (for symbolic filtering)
- time_expression (for temporal filtering)
- location (for location filtering)

Query: 'What did Alice and Bob plan?'

Return JSON format"

LLM response:
{
  "keywords": ["Alice", "Bob", "plan"],
  "persons": ["Alice", "Bob"],
  "entities": [],
  "time_expression": null,
  "location": null
}


Step 2: QUERY PLANNING
──────────────────────
Input: Query + Analysis

LLM prompt:
"Based on this query analysis, generate 2-3 targeted search 
queries to comprehensively answer the original question:

Query: 'What did Alice and Bob plan?'
Analysis: keywords=['Alice','Bob','plan'], persons=['Alice','Bob']

Generate specific, varied search queries"

LLM response:
[
  "Alice Bob plan discuss",
  "Alice Bob meeting discussion",
  "Alice Bob timeline agreement"
]


Step 3: PARALLEL HYBRID SEARCH
───────────────────────────────
For Query 1: "Alice Bob plan discuss"

A) SEMANTIC LAYER SEARCH
─────────────────────────
embedding_model.encode("Alice Bob plan discuss")
→ [0.245, 0.903, 0.421, ..., 0.312] (384 dims)

Compare with stored vectors using cosine similarity:
For each entry in database:
  cos_sim = dot_product(query_vec, entry_vec) / (||query_vec|| × ||entry_vec||)

Results (top-5):
  Entry 1: cos_sim = 0.87 ← High! (semantic match)
  Entry 2: cos_sim = 0.92 ← Very high! 
  Entry 3: cos_sim = 0.65 ← Medium
  Entry 4: cos_sim = 0.58 ← Lower
  Entry 5: cos_sim = 0.42 ← Low


B) LEXICAL LAYER SEARCH
────────────────────────
BM25 scoring on keywords: "Alice", "Bob", "plan", "discuss"

For each entry:
  BM25_score = IDF(Alice) × tf(Alice) 
             + IDF(Bob) × tf(Bob)
             + IDF(plan) × tf(plan)
             + IDF(discuss) × tf(discuss)

Results (top-5):
  Entry 1: BM25 = 2.8 ← Exact match on persons!
  Entry 2: BM25 = 2.9 ← Very high!
  Entry 3: BM25 = 1.5 ← Some matches
  Entry 4: BM25 = 1.2
  Entry 5: BM25 = 0.8


C) SYMBOLIC LAYER SEARCH
─────────────────────────
SQL WHERE clause:
WHERE persons CONTAINS 'Alice' 
  AND persons CONTAINS 'Bob'

Results:
  Entry 1: ✓ Match (persons = ["Alice", "Bob"])
  Entry 2: ✓ Match (persons = ["Alice", "Bob"])
  Entry 3: ✓ Match (persons = ["Alice", "Bob"])
  Entry 4: ✗ No match (persons = ["Bob"])
  Entry 5: ✗ No match (persons = ["Alice"])


HYBRID SCORE CALCULATION
────────────────────────
S(query, entry) = λ₁·SEM + λ₂·LEX + λ₃·SYM
where:
  λ₁ = 0.6 (semantic weight)
  λ₂ = 0.3 (lexical weight)
  λ₃ = 0.1 (symbolic weight)

Entry 1:
  S = 0.6 × 0.87 + 0.3 × 2.8 + 0.1 × 1.0
    = 0.522 + 0.84 + 0.1
    = 1.462 ← HIGH SCORE!

Entry 2:
  S = 0.6 × 0.92 + 0.3 × 2.9 + 0.1 × 1.0
    = 0.552 + 0.87 + 0.1
    = 1.522 ← HIGHEST!

Entry 3:
  S = 0.6 × 0.65 + 0.3 × 1.5 + 0.1 × 1.0
    = 0.39 + 0.45 + 0.1
    = 0.94 ← MEDIUM

For Query 2 & 3: Similar process


Step 4: MERGE & DEDUPLICATE
────────────────────────────
Combine results from all queries:
- Remove duplicates (same entry_id)
- Keep highest score if duplicate
- Sort by score

Final merged results:
  Entry 2: Score 1.522 ← Best overall
  Entry 1: Score 1.462
  Entry 3: Score 0.94
  (Other entries below threshold...)

Top-3 entries selected for synthesis


Step 5: REFLECTION (Optional)
──────────────────────────────
LLM checks if information is sufficient:

"Query: 'What did Alice and Bob plan?'

Retrieved facts:
1. Alice scheduled meeting with Bob for Jan 17
2. Alice and Bob planned to discuss product launch timeline
3. Alice and Bob committed to finalizing the timeline

Is this information sufficient to answer the query?
Response: 'sufficient' / 'insufficient'"

LLM responds: "sufficient"

(If insufficient: Generate additional queries, 
 search again, merge results, max 2 rounds)


RESULT: FINAL RETRIEVAL SET
────────────────────────────
[
  MemoryEntry(
    entry_id="uuid-002",
    lossless_restatement="Alice and Bob planned to discuss 
                         product launch timeline",
    keywords=["Alice", "Bob", "product", "launch", "timeline"],
    persons=["Alice", "Bob"],
    score=1.522
  ),
  MemoryEntry(
    entry_id="uuid-001",
    lossless_restatement="Alice scheduled a meeting with Bob 
                         for 2025-01-17 at 14:00",
    keywords=["Alice", "Bob", "meeting", "Starbucks"],
    persons=["Alice", "Bob"],
    score=1.462
  ),
  MemoryEntry(
    entry_id="uuid-003",
    lossless_restatement="Alice and Bob committed to finalizing 
                         the product launch timeline",
    keywords=["finalize", "timeline", "product"],
    persons=["Alice", "Bob"],
    score=0.94
  )
]
```

---

## How Answer Generation Works

```
Step: SYNTHESIZE FINAL ANSWER
──────────────────────────────
Input: Query + Retrieved MemoryEntry list

LLM prompt:
"Answer the user's question based on the following facts:

Query: 'What did Alice and Bob plan?'

Facts:
1. Alice scheduled a meeting with Bob for 2025-01-17 at 14:00 
   at Starbucks in Shanghai
2. Alice and Bob planned to discuss product launch timeline
3. Alice and Bob committed to finalizing the product launch 
   timeline

Please provide a concise answer based only on these facts."


LLM response:
"Alice and Bob planned to discuss and finalize the product 
launch timeline. They scheduled a meeting for January 17 at 
2:00 PM at Starbucks in Shanghai to finalize the details."


Output: Final answer to user ✓
─────────────────────────────
"Alice and Bob planned to discuss and finalize the product 
launch timeline. They scheduled a meeting for January 17 at 
2:00 PM at Starbucks in Shanghai to finalize the details."

Token usage:
- Query: ~30 tokens
- Retrieved entries: 3 × ~50 = ~150 tokens
- Answer: ~50 tokens
Total: ~230 tokens

Without compression (raw storage):
- Query: ~30 tokens
- All dialogue context: ~500 tokens
- Answer: ~50 tokens
Total: ~580 tokens

Savings: 60% ✓
```

---

## Key Architectural Insights

### Why This Design?

1. **Atomic Entries**
   - Problem: Raw dialogue includes noise
   - Solution: Extract self-contained facts only
   - Benefit: ~70% compression, clearer semantics

2. **Three-Layer Indexing**
   - Problem: No single index fits all queries
   - Solution: Semantic + Lexical + Symbolic layers
   - Benefit: Covers semantic, keyword, and metadata queries

3. **Hybrid Scoring**
   - Problem: Layer conflicts (semantic says one thing, lexical says another)
   - Solution: Weighted combination (0.6 + 0.3 + 0.1)
   - Benefit: Balanced ranking

4. **Multi-Query Planning**
   - Problem: Single query might miss relevant entries
   - Solution: Decompose into 2-3 targeted queries
   - Benefit: Better coverage, comprehensive retrieval

5. **Reflection**
   - Problem: Initial retrieval might be incomplete
   - Solution: LLM checks sufficiency, fetches more if needed
   - Benefit: More accurate answers

6. **Parallel Processing**
   - Problem: LLM calls are slow
   - Solution: Process multiple items simultaneously
   - Benefit: 4x speedup for large batches

---

## Performance Characteristics

### Write Performance (Storing Memory)

```
Single dialogue: ~0.1 seconds
Window (10 dialogues): ~2-5 seconds (LLM call dominates)
  - Composition: 1s LLM, 0.5s embedding, 0.1s storage

Large batch (1000 dialogues):
  - Sequential: ~500 seconds (8+ minutes)
  - Parallel (4 workers): ~125 seconds (2 minutes)
  - Speedup: 4x
```

### Read Performance (Retrieving Memory)

```
Query: ~5-8 seconds typical
  - Query analysis: 1s
  - Planning: 1s
  - Search: 0.2s
  - Reflection: 1s (optional)
  - Synthesis: 2-3s

Parallel search: 2-3x speedup possible
```

### Token Efficiency

```
Baseline (raw storage): ~500 tokens per query
SimpleMem: ~230 tokens per query
Savings: 54%

With disabled reflection: ~180 tokens per query
Savings: 64%
```

---

**This is SimpleMem: Efficient, intelligent, production-ready memory for LLM agents!** 🚀
