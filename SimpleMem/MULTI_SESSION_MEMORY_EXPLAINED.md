# How SimpleMem Stores Memory Across Multiple Sessions

## Overview: The Multi-Session Test

Your test has **6 sessions × 6 messages = 36 messages total**. Here's how SimpleMem processes them:

```
SESSION 1          SESSION 2          SESSION 3          SESSION 4          SESSION 5          SESSION 6
(6 msgs)           (6 msgs)           (6 msgs)           (6 msgs)           (6 msgs)           (6 msgs)
│                  │                  │                  │                  │                  │
├─ Message 1       ├─ Message 7       ├─ Message 13      ├─ Message 19      ├─ Message 25      ├─ Message 31
├─ Message 2       ├─ Message 8       ├─ Message 14      ├─ Message 20      ├─ Message 26      ├─ Message 32
├─ Message 3       ├─ Message 9       ├─ Message 15      ├─ Message 21      ├─ Message 27      ├─ Message 33
├─ Message 4       ├─ Message 10      ├─ Message 16      ├─ Message 22      ├─ Message 28      ├─ Message 34
├─ Message 5       ├─ Message 11      ├─ Message 17      ├─ Message 23      ├─ Message 29      ├─ Message 35
└─ Message 6       └─ Message 12      └─ Message 18      └─ Message 24      └─ Message 30      └─ Message 36

"HDFC is my         "SBI is also          (generic banking    (risk analysis      (growth              (execution
favorite bank"     becoming my            discussions)        & compliance)       projections)        strategy)
                   favorite"

↓                  ↓                  ↓                  ↓                  ↓                  ↓
STORED IN SAME DATABASE (LanceDB)
All memories accumulated and indexed together
```

---

## Architecture: How Sessions are Stored

### **The Key Insight:**

SimpleMem doesn't treat sessions as separate entities. Instead:

```
┌─────────────────────────────────────────────────────────────┐
│  UNIFIED VECTOR DATABASE (LanceDB)                          │
│  ─────────────────────────────────────────────────────────  │
│                                                              │
│  Session 1 Atomic Facts (6 facts)                           │
│  ├─ ID: 0001 | Topic: Bank preference | Entity: HDFC       │
│  ├─ ID: 0002 | Topic: Q3 results | Entity: HDFC            │
│  ├─ ID: 0003 | Topic: Dividend history | Entity: HDFC      │
│  ├─ ID: 0004 | Topic: Long-term investment | Entity: HDFC  │
│  └─ ...                                                      │
│                                                              │
│  Session 2 Atomic Facts (6 facts)                           │
│  ├─ ID: 0007 | Topic: PE ratio analysis | Entity: SBI      │
│  ├─ ID: 0008 | Topic: Recession resilience | Entity: SBI   │
│  ├─ ID: 0009 | Topic: Digital capabilities | Entity: SBI   │
│  └─ ...                                                      │
│                                                              │
│  Session 3 Atomic Facts (6 facts)                           │
│  ├─ ID: 0013 | Topic: Dividend yield | Entity: SBI         │
│  ├─ ID: 0014 | Topic: Dividend growth | Entity: ICICI      │
│  └─ ...                                                      │
│                                                              │
│  [All indexed with 3-layer indexing]                        │
│  ├─ Semantic (384-dim embeddings)                           │
│  ├─ Lexical (keywords: HDFC, SBI, favorite, dividend)       │
│  └─ Symbolic (entities, topics, timestamps)                │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Step-by-Step: How Each Session is Processed

### **PHASE 1: Session 1 (Messages 1-6)**

```python
# Your code does this:
for i, conv in enumerate(session1_conversations, 1):
    user_time = base_time - timedelta(minutes=conv["offset"])
    ai_time = base_time - timedelta(minutes=conv["offset"]-1)
    
    system.add_dialogue("User", conv["user"], user_time.isoformat())
    system.add_dialogue("AI", conv["ai"], ai_time.isoformat())
```

**Behind the scenes in SimpleMem:**

```
1. Message 1 (User) + Message 2 (AI) arrive
   ↓
   DIALOGUE_BUFFER = [Message 1, Message 2]
   
2. Message 3 (User) + Message 4 (AI) arrive
   ↓
   DIALOGUE_BUFFER = [Message 1, Message 2, Message 3, Message 4]
   
3. Message 5 (User) + Message 6 (AI) arrive
   ↓
   DIALOGUE_BUFFER = [Message 1, Message 2, Message 3, Message 4, Message 5, Message 6]
   ↓
   ⚠️ BUFFER REACHES WINDOW SIZE (6 messages)
   
4. AUTOMATIC PROCESSING TRIGGERED
   ↓
   MemoryBuilder.process_window() called:
   
   Input:  6 raw messages from Session 1
   ↓
   LLM Extraction: "Extract atomic facts"
   ↓
   Output: 6 atomic entries stored in DATABASE
   
   ├─ Entry: "HDFC Bank is my favorite bank" 
   │  Entities: [HDFC Bank]
   │  Topic: Bank preference
   │  Keywords: [favorite, HDFC, bank]
   │  Timestamp: Session 1 time
   │
   ├─ Entry: "HDFC reported strong Q3 results with 15% growth"
   │  Entities: [HDFC Bank]
   │  Topic: Q3 results
   │  Keywords: [HDFC, Q3, 15%, growth]
   │  Timestamp: Session 1 time
   │
   └─ ... (4 more entries)
   
5. DIALOGUE_BUFFER cleared
   Ready for Session 2
```

### **PHASE 2: Session 2 (Messages 7-12)**

```
Same process repeats:

Messages 7-12 arrive
   ↓
DIALOGUE_BUFFER = [Message 7, Message 8, ..., Message 12]
   ↓
process_window() triggered
   ↓
6 new atomic entries generated and stored
   
   ├─ Entry: "SBI is also becoming my favorite"
   │  Entities: [SBI]
   │  Topic: Bank preference
   │  Keywords: [favorite, SBI, bank, improved]
   │
   ├─ Entry: "SBI has lower PE ratio (11.8x) vs HDFC (19.5x)"
   │  Entities: [SBI, HDFC]
   │  Topic: PE ratio comparison
   │
   └─ ... (4 more)
```

### **PHASE 3-6: Sessions 3-6 (Repeat Pattern)**

Each session follows the **exact same pattern**:
- Messages arrive
- Buffer fills to window size (6 messages)
- Automatic processing triggered
- New atomic facts extracted and stored in **same database**
- Buffer cleared

---

## The Database Accumulation Pattern

```
TIME ─→

After Session 1:  Database has 6 atomic entries
After Session 2:  Database has 6 + 6 = 12 atomic entries
After Session 3:  Database has 12 + 6 = 18 atomic entries
After Session 4:  Database has 18 + 6 = 24 atomic entries
After Session 5:  Database has 24 + 6 = 30 atomic entries
After Session 6:  Database has 30 + 6 = 36 atomic entries

             ↓ FINAL STEP
        
        system.finalize()
        ↓
        Process any remaining messages in buffer
        (in your test, none - all sessions are complete)
```

---

## Critical: The Unified Indexing

All entries are indexed together in **3 layers**:

### **Layer 1: Semantic Indexing (Vector Search)**

```
SentenceTransformer embeddings (384-dimensional)

Entry 1 (Session 1): "HDFC is my favorite bank"
   ↓ Embedding
   [0.234, -0.156, 0.789, ..., 0.445]  (384 dims)
   ↓ Stored in LanceDB

Entry 7 (Session 2): "SBI is also becoming my favorite"
   ↓ Embedding
   [0.198, -0.142, 0.834, ..., 0.512]  (384 dims)
   ↓ Stored in LanceDB

When you ask "What is my favorite bank?":
   Question: "What is my favorite bank?"
   ↓ Embedding
   [0.215, -0.149, 0.812, ..., 0.478]
   ↓ Vector search finds similar entries
   → Returns Entry 1 (HDFC favorite) - SIMILARITY: 0.94
   → Returns Entry 7 (SBI favorite) - SIMILARITY: 0.92
```

### **Layer 2: Lexical Indexing (Keyword Search)**

```
Keywords extracted from all sessions:

favorite → [Entry 1 (HDFC), Entry 7 (SBI)]
HDFC → [Entry 1, Entry 2, Entry 3, Entry 4, ...]
SBI → [Entry 7, Entry 8, Entry 9, ...]
dividend → [Entry 3 (Session 1), Entry 13 (Session 3), ...]
growth → [Entry 2 (Session 1), Entry 14 (Session 3), ...]
```

### **Layer 3: Symbolic Indexing (Metadata)**

```
Entities:
HDFC Bank → Points to ALL entries mentioning HDFC
SBI → Points to ALL entries mentioning SBI
ICICI → Points to ALL entries mentioning ICICI

Topics:
"Bank preference" → [Entry 1, Entry 7]  ← TWO SESSIONS!
"Q3 results" → [Entry 2]
"Dividend yield" → [Entry 13]

Timestamps:
Session 1 time → [Entry 1-6]
Session 2 time → [Entry 7-12]
Session 3 time → [Entry 13-18]
...
Session 6 time → [Entry 31-36]
```

---

## Why This is Better Than Traditional Approaches

### **Traditional RAG (Naive):**

```
Session 1 Storage:
  Memory 1: ENTIRE first conversation
  Memory 2: ENTIRE second conversation

Session 2 Storage:
  Memory 3: ENTIRE third conversation
  ...

Problem:
- "What is my favorite bank?" would need to search through ALL full conversations
- Might miss context if preference mentioned in middle of long conversation
- Token usage explodes with long contexts
```

### **SimpleMem Multi-Session:**

```
Session 1 Extraction:
  Atomic Entry 1: "HDFC is my favorite"
  Atomic Entry 2: "Q3 results: 15% growth"
  ... (4 more focused entries)

Session 2 Extraction:
  Atomic Entry 7: "SBI is also my favorite"
  Atomic Entry 8: "PE ratio comparison"
  ... (4 more)

When asked "What is my favorite?":
  Search Layer 1 (Semantic): Find entries about "favorite"
  Search Layer 2 (Lexical): Find entries with keyword "favorite"
  Search Layer 3 (Symbolic): Find entries with topic "Bank preference"
  
  Result: Returns Entry 1 and Entry 7 specifically
  (not wasting tokens on Entry 2-6 about Q3 results)
```

---

## The Finalize() Step

Your test code ends with:

```python
system.finalize()
```

This triggers:

```python
def finalize(self):
    """Finalize dialogue input, process any remaining buffer"""
    self.memory_builder.process_remaining()
```

Which does:

```python
def process_remaining(self):
    """Process any remaining dialogues in the buffer"""
    if len(self.dialogue_buffer) > 0:
        print(f"Processing remaining {len(self.dialogue_buffer)} dialogues...")
        self.process_window()
```

In your test:
- Session 1: 6 messages → processed immediately
- Session 2: 6 messages → processed immediately
- Session 3: 6 messages → processed immediately
- Session 4: 6 messages → processed immediately
- Session 5: 6 messages → processed immediately
- Session 6: 6 messages → processed immediately
- Finalize: 0 messages remaining → does nothing

All 36 messages have been processed and stored. ✅

---

## The Magic: Cross-Session Retrieval

When you ask: **"What is my favorite bank?"** after 36 messages

```
SimpleMem retrieval process:

1. Question Analysis
   Input: "What is my favorite bank?"
   
2. Planning Module
   Query 1: "What is my favorite bank?"
   Query 2: "Which bank do I prefer?"
   Query 3: "What banks have I mentioned as favorites?"
   
3. Vector Search (Semantic Layer)
   Search embedding space for "favorite + bank"
   
   Results found:
   ├─ Entry 1 (Session 1): "HDFC is my favorite" 
   │  Similarity: 0.94 ✅ HIGH
   │  
   ├─ Entry 7 (Session 2): "SBI is also my favorite"
   │  Similarity: 0.92 ✅ HIGH
   │
   ├─ Entry 15 (Session 3): "Dividend payments..."
   │  Similarity: 0.42 ✗ Low (not about favorite)
   │
   └─ ...

4. Intelligent Reflection
   Coverage check: "Do we have enough info?"
   
   Found: "favorite" mentioned in Entry 1 and Entry 7
   Completeness: 100% - Two favorites identified
   Status: ✅ SUFFICIENT
   
5. Final Answer
   Synthesize from:
   - Entry 1: "HDFC is my favorite"
   - Entry 7: "SBI is also my favorite"
   
   Generate answer acknowledging BOTH across sessions
```

---

## Key Insights

### **1. Single Database, Multiple Sessions**

```
Database is NOT:
  ❌ Session 1 table
  ❌ Session 2 table
  ❌ Session 3 table

Database IS:
  ✅ ONE unified table: memory_entries
  ✅ All 36 atomic facts stored in same table
  ✅ Indexed together across all sessions
```

### **2. Automatic Processing**

```
SimpleMem automatically processes when buffer reaches window size:

for session in [Session1, Session2, ..., Session6]:
    for message in session.messages:
        system.add_dialogue(speaker, content, timestamp)
        
        if buffer_size >= WINDOW_SIZE:
            AUTOMATICALLY process_window()
```

You don't need to manually call anything between sessions!

### **3. Preference Recall Across Sessions**

```
Session 1 (early):     "HDFC is my favorite"  → Entry 1
                                                   ↓
                                         Stored in database
                                                   ↓
Sessions 2-6 (buried): Generic discussions      Ignored
                                                   ↓
Final Question:  "What is my favorite?"         ↓
                                            Semantic search + 
                                         Keyword matching finds
                                              Entry 1 + Entry 7
                                                   ↓
                                           "Both HDFC (original)
                                         and SBI (more recent)"
```

### **4. Timestamp Tracking**

Each atomic entry preserves:
- When it was said (absolute timestamp)
- Which session it came from (implicit in timestamp)
- Sequential ordering (Entry 1 → Session 1, Entry 7 → Session 2, etc.)

```
Entry 1:  timestamp = "2026-01-16T10:05:00"  → Session 1, early
Entry 7:  timestamp = "2026-01-16T10:00:00"  → Session 2, later
Entry 13: timestamp = "2026-01-16T09:55:00"  → Session 3, even later
```

---

## Summary: Multi-Session Storage Architecture

```
                    SESSION HANDLING IN SIMPLEMEM
                    ═════════════════════════════

┌─────────────────────────────────────────────────────────┐
│ Session 1                                               │
│ ├─ Messages 1-6 arrive                                  │
│ └─ process_window() → 6 atomic entries → DB             │
└─────────────────────────────────────────────────────────┘
                            ↓
                      [UNIFIED DATABASE]
                            ↓
┌─────────────────────────────────────────────────────────┐
│ Session 2                                               │
│ ├─ Messages 7-12 arrive                                 │
│ └─ process_window() → 6 new atomic entries → DB         │
└─────────────────────────────────────────────────────────┘
                            ↓
                      [UNIFIED DATABASE]
                    (Total: 12 entries)
                            ↓
              ... (Sessions 3, 4, 5, 6 repeat) ...
                            ↓
                      [UNIFIED DATABASE]
                    (Total: 36 entries)
                            ↓
                     system.finalize()
                            ↓
                    Query: "What is my favorite?"
                            ↓
              [Cross-session semantic search]
                            ↓
        Returns Entry 1 (HDFC) + Entry 7 (SBI)
                            ↓
          "Both HDFC and SBI are your favorites"
```

This is **true lifelong memory** - sessions integrate seamlessly into a single knowledge base! 🧠
