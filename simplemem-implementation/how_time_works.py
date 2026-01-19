
"""
How SimpleMem Handles Time and Session Differentiation
"""

print("=" * 90)
print("HOW SIMPLEMEM DIFFERENTIATES SESSIONS AND TIME")
print("=" * 90)

print("""

┌──────────────────────────────────────────────────────────────────────────────┐
│                    TIME HANDLING IN SIMPLEMEM                                │
└──────────────────────────────────────────────────────────────────────────────┘

1️⃣  TIMESTAMPS ARE STORED IN EVERY ATOMIC FACT
────────────────────────────────────────────────────────────────────────────────

When you add a dialogue:
  system.add_dialogue("User", "HDFC is my favorite", "2026-01-16T10:00:00")
                                                      ↑
                                                      Timestamp (ISO 8601)

The LLM extracts this and stores it in the atomic fact:
  {
    "lossless_restatement": "User stated HDFC Bank is their favorite at 2026-01-16T10:00:00",
    "timestamp": "2026-01-16T10:00:00",  ← STORED IN DATABASE
    ...
  }


2️⃣  HOW SIMPLEMEM DIFFERENTIATES SESSIONS
────────────────────────────────────────────────────────────────────────────────

SimpleMem DOES NOT explicitly track "sessions". Instead, it uses:

✅ TIMESTAMPS to differentiate when things happened
✅ TEMPORAL ORDERING based on ISO 8601 format
✅ TIME RANGES for filtering (via symbolic layer)

Example from your test:
  Session 1, Message 3: timestamp = "2026-01-16T10:00:00" (34 min ago)
  Session 2, Message 7: timestamp = "2026-01-16T10:06:00" (28 min ago)
  Session 6, Message 36: timestamp = "2026-01-16T10:30:00" (now)

Each atomic fact knows WHEN it was said!


3️⃣  TEMPORAL ANCHORING (KEY FEATURE!)
────────────────────────────────────────────────────────────────────────────────

SimpleMem converts RELATIVE time → ABSOLUTE time at WRITE time:

Input Dialogue (with relative time):
  [2026-01-16T14:30:00] Alice: "Let's meet tomorrow at 2pm"
                                         ↑
                                    Relative: "tomorrow"

LLM Extraction (converts to absolute):
  {
    "lossless_restatement": "Alice suggested meeting on 2026-01-17T14:00:00",
    "timestamp": "2026-01-17T14:00:00"  ← Absolute timestamp!
                      ↑
                 Tomorrow = Jan 17
  }

This is described in the extraction prompt (memory_builder.py:240):
  "Force Disambiguation: Absolutely PROHIBIT using pronouns and relative time
   (yesterday, today, last week, tomorrow)"


4️⃣  THREE LAYERS OF TIME-BASED RETRIEVAL
────────────────────────────────────────────────────────────────────────────────

When you ask a question, SimpleMem searches across 3 layers:

┌─────────────────────────────────────────────────────────────────────┐
│ SEMANTIC LAYER (Vector Similarity)                                 │
│ ─────────────────────────────────────────────────────────────────── │
│ • Doesn't use time directly                                        │
│ • But "favorite bank" query matches "User stated favorite bank"   │
│ • Embeddings capture semantic meaning, not time                    │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│ LEXICAL LAYER (Keyword Matching)                                   │
│ ─────────────────────────────────────────────────────────────────── │
│ • Doesn't use time directly                                        │
│ • Matches keywords: ["favorite", "bank", "HDFC"]                   │
│ • BM25 scoring for exact term matching                             │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│ SYMBOLIC LAYER (Metadata Filtering) - USES TIME!                   │
│ ─────────────────────────────────────────────────────────────────── │
│ • Can filter by timestamp ranges                                   │
│ • SQL queries like:                                                │
│   "SELECT * WHERE timestamp >= '2026-01-16T10:00:00'               │
│                AND timestamp <= '2026-01-16T10:30:00'"             │
│ • Enables queries like "What did we discuss last week?"            │
└─────────────────────────────────────────────────────────────────────┘


5️⃣  HOW "FAVORITE BANK" QUESTION WORKS
────────────────────────────────────────────────────────────────────────────────

Question: "What is my favorite bank?"

Step 1: Planning Module generates queries (hybrid_retriever.py:88-96)
  Generated queries:
    - "What is my favorite bank?"
    - "What are your banking preferences?"
    - "What characteristics of banks influence preferences?"

Step 2: Semantic Search (vector_store.py:152)
  Searches for facts similar to "favorite bank"
  Finds:
    ✓ "User stated HDFC Bank is their favorite" (timestamp: 10:00:00)
    ✓ "User said SBI is becoming favorite" (timestamp: 10:06:00)

  Both match semantically! SimpleMem retrieves BOTH facts.

Step 3: No explicit time filtering
  Unless you ask "What was my favorite bank in Session 1?",
  SimpleMem doesn't filter by time automatically.
  It retrieves ALL relevant facts regardless of when they occurred.

Step 4: Answer Generator receives BOTH facts
  Context provided:
    - "User stated HDFC Bank is their favorite (10:00:00)"
    - "User said SBI is becoming favorite (10:06:00)"

  The LLM (GPT-4o-mini) must decide how to present this!


6️⃣  DOES SIMPLEMEM KNOW WHICH IS "CURRENT"?
────────────────────────────────────────────────────────────────────────────────

❌ NO - SimpleMem does NOT automatically prioritize recent facts

✅ YES - All facts have timestamps, so it CAN if asked

How it works:
  • SimpleMem retrieves facts based on RELEVANCE (semantic similarity)
  • NOT based on RECENCY (timestamp ordering)

  If you want recency:
    Ask: "What is my CURRENT favorite bank?" or "What's my favorite bank now?"

    Then Planning module might add time-based queries:
      - "What are recent banking preferences?"
      - Filter: timestamp > last_month

  Or explicitly:
    Ask: "What was my favorite bank in our first conversation?"

    Then Symbolic layer filters:
      - timestamp BETWEEN '2026-01-16T09:00:00' AND '2026-01-16T10:05:00'


7️⃣  WHY DID IT ONLY ANSWER "HDFC BANK"?
────────────────────────────────────────────────────────────────────────────────

Looking at your test result:
  Answer: "HDFC Bank"

Possible reasons:

1. SEMANTIC RANKING:
   "What is my favorite bank?" might have stronger semantic match with:
   "User stated HDFC Bank is THEIR FAVORITE bank"
   vs.
   "User said SBI is BECOMING my favorite" (less definitive)

2. RETRIEVAL TOP-K:
   SimpleMem retrieved 21 results total (after reflection)
   The answer generator might have weighted HDFC fact higher

3. LLM INTERPRETATION:
   GPT-4o-mini saw both facts but interpreted:
   - HDFC = definitive favorite (10 years customer, trust)
   - SBI = emerging preference (also becoming favorite)

   Decided HDFC is the "main" favorite


8️⃣  HOW TO GET BOTH IN THE ANSWER?
────────────────────────────────────────────────────────────────────────────────

To get an answer mentioning both:

Option 1: Ask more specifically
  "What banks have I mentioned as favorites?"
  or
  "List all my favorite banks"

Option 2: Improve answer prompt (what we just did!)
  Added example showing how to handle conflicts:
  "Your favorite bank is HDFC Bank, though you also mentioned
   SBI is becoming a favorite recently."

Option 3: Add temporal reasoning
  Ask: "How have my bank preferences changed over time?"
  Then SimpleMem would order by timestamp and show evolution


9️⃣  KEY TAKEAWAY: TIME IN SIMPLEMEM
────────────────────────────────────────────────────────────────────────────────

✅ Every atomic fact HAS a timestamp
✅ Timestamps are ABSOLUTE (not relative)
✅ Retrieval is by SEMANTIC RELEVANCE, not time
✅ Time can be used for FILTERING (symbolic layer)
✅ "Sessions" don't exist - only timestamped facts
✅ LLM decides how to handle multiple time-stamped facts

SimpleMem is:
  📊 Time-aware (stores timestamps)
  🔍 Not time-prioritized (doesn't prefer recent)
  🎯 Relevance-first (semantic matching)


🔟  CODE REFERENCES
────────────────────────────────────────────────────────────────────────────────

Time handling locations:

1. Temporal Anchoring Prompt:
   SimpleMem/core/memory_builder.py:240
   "Force Disambiguation: PROHIBIT relative time"

2. Timestamp Storage:
   SimpleMem/models/memory_entry.py:36-39
   timestamp: Optional[str] field in MemoryEntry

3. Time Range Parsing:
   SimpleMem/core/hybrid_retriever.py:290-322
   _parse_time_range() converts "last week" → ISO range

4. Symbolic Time Filtering:
   SimpleMem/database/vector_store.py:227-229
   WHERE timestamp >= X AND timestamp <= Y

5. Semantic Search (no time):
   SimpleMem/database/vector_store.py:152-169
   Pure vector similarity, ignores time

""")

print("=" * 90)
print("\n💡 Summary:")
print("   SimpleMem stores timestamps but retrieves by RELEVANCE, not RECENCY")
print("   Use explicit time-based questions to filter by time")
print("=" * 90)
