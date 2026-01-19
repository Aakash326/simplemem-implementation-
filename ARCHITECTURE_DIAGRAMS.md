# SimpleMem Architecture - Visual Diagrams & Code Flow

## Quick Reference Diagrams

### System Architecture Overview

```
                        ┌─────────────────────────────────────┐
                        │      SIMPLEMEM SYSTEM               │
                        │  (Three-Stage Lifelong Memory)       │
                        └─────────────────────────────────────┘
                                        │
                ┌───────────────────────┼───────────────────────┐
                │                       │                       │
                ▼                       ▼                       ▼
        ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
        │ STAGE 1:         │  │ STAGE 2:         │  │ STAGE 3:         │
        │ COMPRESSION      │  │ INDEXING         │  │ RETRIEVAL        │
        ├──────────────────┤  ├──────────────────┤  ├──────────────────┤
        │                  │  │                  │  │                  │
        │ • Coreference    │  │ • Semantic Layer │  │ • Query Analysis │
        │ • Temporal       │  │ • Lexical Layer  │  │ • Multi-query    │
        │ • Atomic Facts   │  │ • Symbolic Layer │  │ • Hybrid Scoring │
        │                  │  │                  │  │ • Reflection     │
        │ Input:           │  │ Input:           │  │ • Ranking        │
        │ Raw Dialogue     │  │ Memory Entries   │  │ • Synthesis      │
        │                  │  │                  │  │                  │
        │ Output:          │  │ Output:          │  │ Input:           │
        │ Atomic Entries   │  │ Indexed Entries  │  │ User Query       │
        │                  │  │ in LanceDB       │  │                  │
        │                  │  │                  │  │ Output:          │
        │                  │  │                  │  │ Final Answer     │
        └──────────────────┘  └──────────────────┘  └──────────────────┘
                │                       │                       │
                │        LLM Calls      │      LLM Calls        │
                │      (LLMClient)      │    (LLMClient)        │
                │                       │                       │
                └───────────────────────┼───────────────────────┘
                                        │
                                        ▼
                            ┌─────────────────────────┐
                            │ Vector Store (LanceDB)  │
                            │ • Local: ./memory_db    │
                            │ • Cloud: GCS/S3/Azure   │
                            └─────────────────────────┘
```

---

### Data Flow: Write Path (Storing Memory)

```
RAW DIALOGUE INPUT
──────────────────
User1: "Let's discuss the project timeline"
User2: "Sure, I think 3 months is reasonable"
User1: "Yes, let's plan it for March then"

                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  1. ADD TO BUFFER                     │
        │  (MemoryBuilder.add_dialogue)         │
        │                                       │
        │  Dialogue {                           │
        │    dialogue_id: 1,                    │
        │    speaker: "User1",                  │
        │    content: "Let's discuss...",      │
        │    timestamp: "2025-01-16T10:00:00"  │
        │  }                                    │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  2. CHECK WINDOW SIZE                 │
        │                                       │
        │  if buffer.size >= 10:                │
        │      process_window()                 │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  3. EXTRACTION PROMPT TO LLM          │
        │                                       │
        │  "Extract atomic facts:              │
        │  1. Replace pronouns with names      │
        │  2. Temporal: relative→absolute      │
        │  3. Atomic self-contained facts      │
        │  4. Extract keywords & metadata      │
        │                                       │
        │  Dialogue window:                     │
        │  [dialogue1, dialogue2, ...]         │
        │                                       │
        │  Output JSON format"                  │
        └───────────────────────────────────────┘
                            │
                            ▼ LLM RESPONSE
        ┌───────────────────────────────────────┐
        │  4. PARSED JSON RESPONSE              │
        │                                       │
        │  [                                    │
        │    {                                  │
        │      "lossless_restatement":          │
        │        "User1 and User2 discussed    │
        │         project timeline of 3 months │
        │         starting in March",           │
        │      "keywords": ["project",          │
        │                   "timeline", ...],  │
        │      "timestamp": "2025-03-01T00:...",│
        │      "persons": ["User1", "User2"],  │
        │      "entities": ["project"],        │
        │      "topic": "Project planning"      │
        │    },                                 │
        │    ...                                │
        │  ]                                    │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  5. EMBEDDING GENERATION              │
        │                                       │
        │  for each entry:                      │
        │    embedding_model.encode(            │
        │      lossless_restatement             │
        │    )                                  │
        │    → 384-dimensional vector           │
        │    → [0.234, 0.891, 0.156, ...]     │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  6. STORE IN LANCEDB                  │
        │                                       │
        │  INSERT INTO memory_table {           │
        │    entry_id: "uuid-...",              │
        │    lossless_restatement: "User1...", │
        │    keywords: [...],                   │
        │    timestamp: "2025-03-01T...",       │
        │    location: null,                    │
        │    persons: ["User1", "User2"],       │
        │    entities: ["project"],             │
        │    topic: "Project planning",         │
        │    vector: [0.234, 0.891, ...]      │
        │  }                                    │
        │                                       │
        │  Index created on:                    │
        │  - vector (ANN index)                 │
        │  - keywords (BM25 FTS)                │
        │  - timestamp (SQL range)              │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  MEMORY STORED ✓                      │
        │  Ready for retrieval                  │
        └───────────────────────────────────────┘
```

---

### Data Flow: Read Path (Retrieving Memory)

```
USER QUERY INPUT
────────────────
"What was decided about the project timeline?"

                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  1. QUERY ANALYSIS PROMPT             │
        │  (HybridRetriever._analyze_query)     │
        │                                       │
        │  "Analyze query:                     │
        │  Extract keywords, persons,          │
        │  entities, time_expression,          │
        │  location"                            │
        │                                       │
        │  Query: "What was decided about      │
        │          the project timeline?"       │
        └───────────────────────────────────────┘
                            │
                            ▼ LLM RESPONSE
        ┌───────────────────────────────────────┐
        │  2. QUERY ANALYSIS RESULT             │
        │                                       │
        │  {                                    │
        │    "keywords": ["decided",            │
        │                 "project",            │
        │                 "timeline"],          │
        │    "persons": [],                     │
        │    "time_expression": null,           │
        │    "location": null,                  │
        │    "entities": ["project"]            │
        │  }                                    │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  3. PLANNING PROMPT                   │
        │  (HybridRetriever._analyze_info_req)  │
        │                                       │
        │  "What info is needed?                │
        │  Generate sub-queries"                │
        │                                       │
        │  Analysis: keywords, entities, etc.   │
        └───────────────────────────────────────┘
                            │
                            ▼ LLM RESPONSE
        ┌───────────────────────────────────────┐
        │  4. GENERATED SUB-QUERIES             │
        │                                       │
        │  [                                    │
        │    "project timeline decision",      │
        │    "project planning timeline",      │
        │    "timeline discussion 3 months"    │
        │  ]                                    │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  5. PARALLEL HYBRID SEARCH            │
        │                                       │
        │  For each sub-query:                  │
        │                                       │
        │  A) SEMANTIC SEARCH                   │
        │     embed(query) → cosine similarity  │
        │     Top-10 entries by vector distance │
        │                                       │
        │  B) LEXICAL SEARCH                    │
        │     BM25(query_keywords)              │
        │     Top-10 entries by keyword match   │
        │                                       │
        │  C) SYMBOLIC SEARCH                   │
        │     Filter: entities="project"        │
        │     Top-10 entries                    │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  6. MERGE & DEDUPLICATE               │
        │  (HybridRetriever._merge_results)     │
        │                                       │
        │  Combine from all searches:           │
        │  ├─ Remove duplicates                 │
        │  ├─ Rank by score:                    │
        │  │  S = 0.6·sem + 0.3·lex + 0.1·sym   │
        │  └─ Keep top-20                       │
        │                                       │
        │  Result: [Entry1, Entry2, Entry3]    │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  7. REFLECTION CHECK (Optional)       │
        │                                       │
        │  LLM checks: "Sufficient info?"       │
        │                                       │
        │  If "insufficient":                   │
        │    → Generate additional queries      │
        │    → Fetch more results               │
        │    → Merge again                      │
        │    → Repeat (max 2 rounds)            │
        │                                       │
        │  If "sufficient":                     │
        │    → Continue to synthesis            │
        └───────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────────┐
        │  8. ANSWER SYNTHESIS PROMPT           │
        │  (AnswerGenerator.generate_answer)    │
        │                                       │
        │  "Answer based on facts:             │
        │  Query: [user query]                 │
        │  Facts: [retrieved entries]           │
        │                                       │
        │  Provide concise answer"              │
        │                                       │
        │  Query: "What was decided about      │
        │          the project timeline?"       │
        │                                       │
        │  Facts:                               │
        │  1. User1 and User2 discussed        │
        │     timeline of 3 months              │
        │  2. Timeline starts in March          │
        │  3. User2 thinks 3 months is         │
        │     reasonable                       │
        └───────────────────────────────────────┘
                            │
                            ▼ LLM RESPONSE
        ┌───────────────────────────────────────┐
        │  FINAL ANSWER                         │
        │                                       │
        │  "A 3-month project timeline was     │
        │   decided, starting in March. User2  │
        │   believed this timeframe is         │
        │   reasonable."                        │
        └───────────────────────────────────────┘
```

---

### Three-Layer Indexing Search

```
Memory Entry in Database:
┌────────────────────────────────────────┐
│ entry_id: "uuid-123"                   │
│ lossless_restatement:                  │
│   "Alice met Bob at Starbucks to       │
│    discuss marketing strategy for      │
│    product XYZ on Nov 15 at 2:30pm"    │
│                                        │
│ keywords: ["Alice", "Bob", "marketing",│
│            "Starbucks", "product"]     │
│                                        │
│ timestamp: "2025-11-15T14:30:00"       │
│ location: "Starbucks, Shanghai"        │
│ persons: ["Alice", "Bob"]              │
│ entities: ["product XYZ"]              │
│ topic: "Product marketing"              │
│                                        │
│ vector: [0.234, 0.891, 0.156, ...]   │
│         (384 dimensions)               │
└────────────────────────────────────────┘

                            │
                            │ Query: "Alice Bob marketing"
                            │
                ┌───────────┼───────────┬──────────────┐
                │           │           │              │
                ▼           ▼           ▼              ▼

        ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
        │ SEMANTIC     │ │ LEXICAL      │ │ SYMBOLIC     │
        │ SEARCH       │ │ SEARCH       │ │ SEARCH       │
        │ Layer        │ │ Layer        │ │ Layer        │
        ├──────────────┤ ├──────────────┤ ├──────────────┤
        │              │ │              │ │              │
        │ Embed query: │ │ Extract KW:  │ │ Filter:      │
        │ embed("Alice │ │ "Alice"      │ │ persons IN   │
        │ Bob mark")   │ │ "Bob"        │ │ ["Alice",    │
        │ → [0.245,..] │ │ "marketing"  │ │ "Bob"]       │
        │              │ │              │ │              │
        │ Compare with │ │ BM25 score:  │ │ AND entities │
        │ stored vec:  │ │              │ │ =            │
        │ cos_sim(...) │ │ (Alice/bob): │ │ "product"    │
        │ = 0.82       │ │  0.9 (exact) │ │              │
        │              │ │              │ │ Match:       │
        │ Ranking:     │ │ (marketing): │ │ persons=YES  │
        │ Score 0.82   │ │  0.8 (match) │ │ entities=NO  │
        │              │ │              │ │              │
        │              │ │ Final BM25:  │ │ Score: 0.5   │
        │              │ │ 0.75         │ │              │
        │              │ │              │ │              │
        └──────────────┘ └──────────────┘ └──────────────┘
                │              │              │
                └──────────────┬──────────────┘
                              │
                              ▼
                    HYBRID SCORING
                    ──────────────
                    S = λ₁·sem + λ₂·lex + λ₃·sym
                      = 0.6·0.82 + 0.3·0.75 + 0.1·0.5
                      = 0.492 + 0.225 + 0.05
                      = 0.767  ← FINAL SCORE
                      
                    Ranked in results
```

---

### Compression Pipeline Detail

```
INPUT DIALOGUE WINDOW (10 dialogues)
────────────────────────────────────
[
  Dialogue(1, "Alice", "Tomorrow I'm meeting Bob", "2025-01-16T10:00"),
  Dialogue(2, "Bob", "Cool! When and where?", "2025-01-16T10:02"),
  Dialogue(3, "Alice", "Let's say 2pm at Starbucks", "2025-01-16T10:03"),
  Dialogue(4, "Bob", "Perfect! We can discuss the new product", "2025-01-16T10:04"),
  ...
]

                            │
                            ▼

        ┌────────────────────────────────────┐
        │ STEP 1: BUILD DIALOGUE TEXT        │
        │                                    │
        │ dialogue_text = """                │
        │ Alice: Tomorrow I'm meeting Bob    │
        │ Bob: Cool! When and where?         │
        │ Alice: Let's say 2pm at Starbucks  │
        │ Bob: Perfect! We can discuss...   │
        │ ...                                │
        │ """                                │
        └────────────────────────────────────┘
                            │
                            ▼

        ┌────────────────────────────────────┐
        │ STEP 2: BUILD LLM PROMPT           │
        │                                    │
        │ system: "You are an extraction     │
        │           assistant. Output JSON"  │
        │                                    │
        │ user: "Extract atomic facts:       │
        │        1. Φ_coref: Replace pronouns│
        │        2. Φ_time: Rel → absolute   │
        │        3. Self-contained facts     │
        │        4. Keywords, metadata       │
        │        5. Include context"         │
        │                                    │
        │ dialogue_text: [full text]         │
        │ previous_entries: [for reference]  │
        │ context: [to avoid duplication]    │
        └────────────────────────────────────┘
                            │
                            ▼ LLM API CALL
                       (OpenAI/OpenRouter)
                            │
                            ▼

        ┌────────────────────────────────────┐
        │ STEP 3: LLM RESPONSE (JSON)        │
        │                                    │
        │ [                                  │
        │   {                                │
        │     "lossless_restatement":        │
        │       "Alice scheduled a meeting  │
        │        with Bob for 2025-01-17    │
        │        at 2pm at Starbucks",       │
        │     "keywords": ["Alice", "Bob",   │
        │                  "meeting", ...],  │
        │     "timestamp": "2025-01-17T....", │
        │     "location": "Starbucks",        │
        │     "persons": ["Alice", "Bob"],    │
        │     "entities": [],                │
        │     "topic": "Meeting"             │
        │   },                               │
        │   {                                │
        │     "lossless_restatement":        │
        │       "Alice and Bob planned to    │
        │        discuss new product at      │
        │        their meeting",             │
        │     ...                            │
        │   }                                │
        │ ]                                  │
        └────────────────────────────────────┘
                            │
                            ▼

        ┌────────────────────────────────────┐
        │ STEP 4: PARSE JSON RESPONSE        │
        │                                    │
        │ entries = json.loads(response)     │
        │ entries_count = len(entries)       │
        │ → 3 atomic entries extracted       │
        └────────────────────────────────────┘
                            │
                            ▼

        ┌────────────────────────────────────┐
        │ STEP 5: FOR EACH ENTRY:            │
        │                                    │
        │ A) CREATE MemoryEntry OBJECT       │
        │    ├─ entry_id: uuid4()            │
        │    ├─ lossless_restatement: ...    │
        │    ├─ keywords: [...]             │
        │    ├─ timestamp: "2025-01-17..."   │
        │    ├─ persons: ["Alice", "Bob"]    │
        │    └─ entities: [...]             │
        │                                    │
        │ B) GENERATE EMBEDDING              │
        │    embedding = encoder(            │
        │      lossless_restatement          │
        │    )                               │
        │    → 384-dimensional vector        │
        │                                    │
        │ C) CREATE PYARROW RECORD           │
        │    record = {                      │
        │      entry_id: "uuid",             │
        │      lossless_restatement: "...",  │
        │      keywords: [...],              │
        │      timestamp: "...",             │
        │      location: "...",              │
        │      persons: [...],               │
        │      entities: [...],              │
        │      topic: "...",                 │
        │      vector: [0.234, 0.891, ...]  │
        │    }                               │
        └────────────────────────────────────┘
                            │
                            ▼

        ┌────────────────────────────────────┐
        │ STEP 6: BULK INSERT INTO LANCEDB   │
        │                                    │
        │ vector_store.add_entries(          │
        │   [entry1, entry2, entry3]         │
        │ )                                  │
        │                                    │
        │ For each entry:                    │
        │   - Insert into table              │
        │   - Update semantic index (ANN)    │
        │   - Update lexical index (BM25)    │
        │   - Update symbolic index (SQL)    │
        └────────────────────────────────────┘
                            │
                            ▼

        ┌────────────────────────────────────┐
        │ COMPRESSED MEMORY STORED ✓         │
        │                                    │
        │ 10 dialogues → 3 atomic entries    │
        │ ~500 tokens → ~150 tokens          │
        │ 70% reduction in storage           │
        └────────────────────────────────────┘
```

---

### Code Usage Examples

#### Example 1: Writing Memory

```python
from main import SimpleMemSystem
from models.memory_entry import Dialogue

# Initialize system
system = SimpleMemSystem(
    api_key="sk-proj-xxx",
    model="gpt-4-mini",
    db_path="./memory_db"
)

# Method 1: Add single dialogue
system.add_dialogue(
    speaker="Alice",
    content="Let's discuss the project timeline",
    timestamp="2025-01-16T10:00:00"
)

system.add_dialogue(
    speaker="Bob",
    content="Sure! I think 3 months is reasonable",
    timestamp="2025-01-16T10:05:00"
)

# Method 2: Batch add for efficiency
dialogues = [
    Dialogue(
        dialogue_id=1,
        speaker="Alice",
        content="Let's discuss the project timeline",
        timestamp="2025-01-16T10:00:00"
    ),
    Dialogue(
        dialogue_id=2,
        speaker="Bob",
        content="Sure! I think 3 months is reasonable",
        timestamp="2025-01-16T10:05:00"
    ),
]

system.add_dialogues(dialogues)

# When done with input
system.finalize()  # Process remaining dialogues
```

#### Example 2: Retrieving Memory

```python
# Ask question
question = "What was decided about the project timeline?"

answer = system.ask(question)

print(f"Q: {question}")
print(f"A: {answer}")

# Output:
# Q: What was decided about the project timeline?
# A: Alice and Bob decided on a 3-month project 
#    timeline. Bob believed this timeframe is reasonable,
#    and the plan was set to begin in March.
```

#### Example 3: Direct Retrieval

```python
# Retrieve relevant memories without answer generation
query = "What was discussed about the project?"

retrieved_entries = system.hybrid_retriever.retrieve(query)

# Results: List of MemoryEntry objects
for entry in retrieved_entries:
    print(f"Entry: {entry.lossless_restatement}")
    print(f"Topic: {entry.topic}")
    print(f"Persons: {entry.persons}")
    print(f"Time: {entry.timestamp}")
    print()
```

#### Example 4: Configure Advanced Features

```python
# Initialize with advanced features
system = SimpleMemSystem(
    api_key="sk-proj-xxx",
    model="gpt-4-mini",
    db_path="./memory_db",
    
    # Memory building
    enable_parallel_processing=True,      # Parallel compression
    max_parallel_workers=4,               # 4 workers
    
    # Retrieval
    enable_planning=True,                 # Multi-query planning
    enable_reflection=True,               # Reflection-based fetch
    max_reflection_rounds=2,              # Max 2 reflection rounds
    enable_parallel_retrieval=True,       # Parallel search
    max_retrieval_workers=3,              # 3 workers
    
    # LLM
    enable_thinking=False,                # Disable thinking mode
    use_streaming=False                   # Disable streaming
)
```

---

## Token Cost Analysis

### Baseline Approach (Raw Storage)

```
Storing entire conversation:
"Alice: Tomorrow I'm meeting Bob
 Bob: Cool! What's the agenda?
 Alice: Discuss the new product
 Bob: Perfect!"

Storage: All ~120 tokens
Retrieval: All ~120 tokens when any query comes
─────────────────────────────────
Total per query: ~120 tokens
100 queries: 12,000 tokens
```

### SimpleMem Approach (Compressed)

```
Compress to 3 atomic entries:
- "Alice scheduled meeting with Bob"
- "Meeting purpose: product discussion"
- "Meeting date: next day"

Storage: ~40 tokens total
Retrieval: Top-3 entries ~60 tokens

─────────────────────────────────
Total per query: ~60 tokens (~50% savings)
100 queries: 6,000 tokens (~50% savings)

Calculation:
────────────
Query analysis: ~30 tokens
Retrieved entries: 3 × ~15 tokens = ~45 tokens
Answer synthesis: ~20 tokens
─────────────────────────────────
Total: ~95 tokens per query

vs. Baseline: ~120 tokens per query
Savings: ~20% per query
```

---

## System Characteristics

### Write Operations (Storage)

```
Operation: system.add_dialogue() or system.add_dialogues()

Latency:
├─ Sequential (small batch):
│  ├─ Add to buffer: O(1)
│  ├─ Process window (10 dialogues):
│  │  ├─ LLM call: ~2-5 seconds (network dependent)
│  │  ├─ Embed entries: ~0.5 seconds
│  │  └─ Store in DB: ~0.1 seconds
│  └─ Total: ~3-6 seconds per window
│
└─ Parallel (large batch):
   ├─ 4 workers processing in parallel
   ├─ 4 windows of 10 dialogues each
   ├─ All in parallel: ~3-6 seconds (same as sequential!)
   └─ Speedup: 4x

Throughput:
├─ Sequential: ~120 dialogues/minute (2 seconds per dialogue)
└─ Parallel: ~480 dialogues/minute (8x speedup!)

Storage:
├─ Per memory entry: ~500 bytes
├─ Per 100 conversations: ~50 KB
└─ Scalable to millions (cloud storage)
```

### Read Operations (Retrieval)

```
Operation: system.ask(question)

Latency:
├─ Query Analysis: ~1 second
├─ Planning: ~1 second
├─ Semantic Search: ~0.1 seconds
├─ Lexical Search: ~0.05 seconds
├─ Symbolic Search: ~0.05 seconds
├─ Merge: ~0.01 seconds
├─ Reflection (if needed): ~1 second
└─ Answer Generation: ~2-3 seconds
─────────────────────────────────
Total: ~5-8 seconds per query

Parallel execution speedup:
├─ Sequential: ~5-8 seconds
├─ Parallel (3 workers): ~2-3 seconds
└─ Speedup: 2-3x

Quality:
├─ F1 Score: 43.24%
├─ Accuracy: High (LLM-based extraction)
└─ Recall: Comprehensive (multi-query retrieval)
```

---

That's the complete architecture! 🎉
