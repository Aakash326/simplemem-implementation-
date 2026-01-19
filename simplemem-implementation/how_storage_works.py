"""
Demonstration: How SimpleMem Uses LLM for Storage
This shows the internal process of converting dialogues to atomic facts.
"""

print("=" * 80)
print("HOW SIMPLEMEM STORES MEMORIES USING LLM")
print("=" * 80)

print("""
┌─────────────────────────────────────────────────────────────────────────┐
│                    STORAGE PROCESS (3 STEPS)                             │
└─────────────────────────────────────────────────────────────────────────┘

STEP 1: USER ADDS DIALOGUES (Raw Input)
────────────────────────────────────────────────────────────
Input Example:
  User: "I'm interested in HDFC Bank stock"
  AI:   "HDFC Bank is trading at ₹1,650 with 12% gain"

↓ SimpleMem stores in buffer, waits for batch...


STEP 2: LLM EXTRACTION (The Magic Happens Here!)
────────────────────────────────────────────────────────────
When buffer is full or finalize() is called:

SimpleMem sends this PROMPT to LLM (Groq/Llama in our case):
┌─────────────────────────────────────────────────────────┐
│ PROMPT TO LLM:                                          │
│                                                         │
│ Extract self-contained atomic facts from dialogues:    │
│                                                         │
│ Requirements:                                           │
│ 1. Force disambiguation - NO pronouns (he/she/it)      │
│ 2. Temporal anchoring - Convert relative to absolute   │
│ 3. Extract ALL information as separate facts           │
│ 4. For each fact, extract:                             │
│    - lossless_restatement (complete sentence)          │
│    - keywords (core terms)                             │
│    - timestamp (ISO 8601 format)                       │
│    - location (if mentioned)                           │
│    - persons (names)                                   │
│    - entities (companies, products)                    │
│    - topic (category)                                  │
│                                                         │
│ Dialogue:                                              │
│ User: "I'm interested in HDFC Bank stock"             │
│ AI: "HDFC Bank is trading at ₹1,650 with 12% gain"    │
│                                                         │
│ Return JSON array of facts.                            │
└─────────────────────────────────────────────────────────┘

↓ LLM (Llama 3.3 70B) processes and returns:

┌─────────────────────────────────────────────────────────┐
│ LLM RESPONSE (JSON):                                    │
│                                                         │
│ [                                                       │
│   {                                                     │
│     "lossless_restatement": "The user expressed        │
│         interest in HDFC Bank stock at 2026-01-16",    │
│     "keywords": ["User", "interest", "HDFC Bank",      │
│                  "stock"],                             │
│     "timestamp": "2026-01-16T10:00:00",                │
│     "location": null,                                  │
│     "persons": ["User"],                               │
│     "entities": ["HDFC Bank"],                         │
│     "topic": "Stock interest"                          │
│   },                                                    │
│   {                                                     │
│     "lossless_restatement": "HDFC Bank was trading     │
│         at ₹1,650 with 12% gain at 2026-01-16",        │
│     "keywords": ["HDFC Bank", "trading", "₹1,650",     │
│                  "12% gain"],                          │
│     "timestamp": "2026-01-16T10:01:00",                │
│     "location": null,                                  │
│     "persons": [],                                     │
│     "entities": ["HDFC Bank"],                         │
│     "topic": "Stock performance"                       │
│   }                                                     │
│ ]                                                       │
└─────────────────────────────────────────────────────────┘

↓ SimpleMem parses JSON into MemoryEntry objects


STEP 3: VECTOR STORAGE (Multi-Layer Indexing)
────────────────────────────────────────────────────────────
For EACH fact extracted by LLM:

┌─────────────────────────────────────────────────────────┐
│ FACT: "HDFC Bank was trading at ₹1,650..."             │
│                                                         │
│ SimpleMem creates 3 indexes:                            │
│                                                         │
│ 1️⃣  SEMANTIC LAYER (Vector Embeddings)                 │
│     • Input: "HDFC Bank was trading at ₹1,650..."      │
│     • Embedding Model: sentence-transformers           │
│     • Output: [0.234, 0.891, ..., 0.445]  (384-dim)    │
│     • Stored in: LanceDB vector index                  │
│     • Purpose: Semantic similarity search              │
│                                                         │
│ 2️⃣  LEXICAL LAYER (Keywords/BM25)                      │
│     • Input: ["HDFC Bank", "trading", "₹1,650"]        │
│     • Stored in: Full-text search index (Tantivy)      │
│     • Purpose: Exact keyword matching                  │
│                                                         │
│ 3️⃣  SYMBOLIC LAYER (Metadata/SQL)                      │
│     • timestamp: "2026-01-16T10:01:00"                 │
│     • entities: ["HDFC Bank"]                          │
│     • persons: []                                      │
│     • location: null                                   │
│     • topic: "Stock performance"                       │
│     • Stored in: LanceDB columns (queryable via SQL)   │
│     • Purpose: Structured filtering                    │
└─────────────────────────────────────────────────────────┘

↓ All 3 layers stored in LanceDB database


FINAL RESULT: ATOMIC FACTS IN DATABASE
────────────────────────────────────────────────────────────
Database now contains:
  ✅ Fact 1: User's interest in HDFC (with metadata)
  ✅ Fact 2: HDFC stock price and performance (with metadata)

Each fact is:
  • Self-contained (no pronouns, absolute timestamps)
  • Triple-indexed (semantic, lexical, symbolic)
  • Queryable from multiple angles


KEY POINTS ABOUT LLM USAGE:
────────────────────────────────────────────────────────────
✅ YES - LLM is used for EXTRACTION:
   • Extracts facts from conversations
   • Resolves pronouns (he/she → actual names)
   • Anchors time (tomorrow → 2026-01-17T00:00:00)
   • Identifies entities (HDFC Bank, SBI, etc.)
   • Extracts keywords
   • Categorizes topic

✅ YES - LLM extracts ALL metadata:
   • persons: Who is involved
   • entities: Companies, products mentioned
   • location: Where events happen
   • timestamp: When events occur
   • keywords: Core search terms
   • topic: Categorization

❌ NO - LLM does NOT create embeddings:
   • Embeddings created by: sentence-transformers model
   • This is a separate AI model (local, fast)
   • Not the same as Groq LLM

❌ NO - LLM does NOT directly store in database:
   • LLM only returns JSON
   • SimpleMem code stores in LanceDB
   • Storage happens after LLM extraction


EFFICIENCY BENEFITS:
────────────────────────────────────────────────────────────
1. Disambiguation at WRITE time (not read time)
   → Faster retrieval, no runtime inference needed

2. Atomic facts are smaller than full conversations
   → 50-70% token reduction

3. Multi-layer indexing enables smart retrieval
   → Different query types use different indexes

4. Self-contained facts need no additional context
   → Each fact is independently useful

""")

print("=" * 80)
print("\nWant to see this in action? Run:")
print("  python test_extended_conversation.py")
print("\nIt will show you the LLM extraction process live!")
print("=" * 80)
