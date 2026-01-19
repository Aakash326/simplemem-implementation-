# Short-Term vs Long-Term Memory in SimpleMem

## Quick Answer

**SimpleMem does NOT distinguish between short-term and long-term memory.** ❌

There's **only ONE unified memory system** - everything is stored in the same vector database using the **same extraction and retrieval logic**. Time-based filtering can be applied during retrieval if needed, but internally it's all treated the same way.

---

## Detailed Explanation

### What SimpleMem Does (Single Unified System)

```
┌─────────────────────────────────────────┐
│  ALL Dialogues (Conversation History)   │
│  ────────────────────────────────────   │
│  • Recent conversations (hours ago)     │
│  • Past conversations (days ago)        │
│  • Old conversations (months ago)       │
│                                         │
│        ↓ SAME Extraction Process        │
│        ↓ SAME Storage                   │
│        ↓ SAME Vector Indexing           │
│                                         │
│    Single LanceDB Vector Store          │
│    "memory_entries" table               │
│    ALL facts with timestamps            │
└─────────────────────────────────────────┘
```

**Key Point**: Everything uses the same extraction prompt, same schema, same storage.

---

## Extraction Process - How It Works

### Stage 1: Semantic Structured Compression (Identical for All)

No distinction in extraction:

```python
# core/memory_builder.py - Same for all memories
def _generate_memory_entries(self, dialogues: List[Dialogue]) -> List[MemoryEntry]:
    """
    De-linearization Transformation F_θ: W_t → {m_k}
    
    Applied to ALL dialogues EXACTLY the same way
    """
    # Build prompt
    prompt = self._build_extraction_prompt(dialogue_text, dialogue_ids, context)
    
    # Call LLM (same temperature, same format)
    response = self.llm_client.chat_completion(
        messages,
        temperature=0.1,  # ← Same for all
        response_format=response_format  # ← Same for all
    )
    
    # Parse and store (same schema)
    entries = self._parse_llm_response(response, dialogue_ids)
    return entries
```

### Extraction Requirements - Same for Everything

```python
# From _build_extraction_prompt()

[Requirements]
1. **Complete Coverage**: Generate enough memory entries to ensure ALL information 
   in the dialogues is captured
   
2. **Force Disambiguation**: Absolutely PROHIBIT using pronouns and relative time
   
3. **Lossless Information**: Each entry's lossless_restatement must be a 
   complete, independent, understandable sentence
   
4. **Precise Extraction**:
   - keywords: Core keywords (names, places, entities, topic words)
   - timestamp: Absolute time in ISO 8601 format
   - location: Specific location name (if mentioned)
   - persons: All person names mentioned
   - entities: Companies, products, organizations, etc.
   - topic: The topic of this information
```

**Notice**: No special handling for recent vs old memories. Same process everywhere.

---

## Storage - Same Schema for All

### MemoryEntry Schema (Unified)

```python
class MemoryEntry(BaseModel):
    # Same fields for all memories
    entry_id: str                      # UUID
    lossless_restatement: str          # Atomic fact (de-linearized)
    keywords: List[str]                # Extracted keywords
    timestamp: Optional[str]           # ISO 8601 format (if mentioned)
    location: Optional[str]            # Geographic location
    persons: List[str]                 # People involved
    entities: List[str]                # Companies, products, etc.
    topic: Optional[str]               # Topic phrase
    vector: List[float]                # 384-dim embedding (same model)
```

**All memories** use this same schema. No distinction.

---

## Retrieval - Where Time Matters (Optional)

### Where You CAN Apply Temporal Filtering (If Needed)

```python
# core/hybrid_retriever.py

def _structured_search(self, query_analysis: Dict[str, Any]) -> List[MemoryEntry]:
    """
    Symbolic Layer Retrieval
    
    Optional: Filter by time if explicitly requested in query
    """
    persons = query_analysis.get("persons", [])
    location = query_analysis.get("location")
    entities = query_analysis.get("entities", [])
    time_expression = query_analysis.get("time_expression")  # ← Optional
    
    # Parse time range
    timestamp_range = None
    if time_expression:
        timestamp_range = self._parse_time_range(time_expression)  # ← Optional filter
    
    # Execute structured search (with optional time filter)
    return self.vector_store.structured_search(
        persons=persons if persons else None,
        location=location,
        entities=entities if entities else None,
        timestamp_range=timestamp_range,  # ← Only if user specified time
        top_k=self.structured_top_k
    )
```

### Example: Temporal Filtering

```python
# If user asks: "What did I do last week?"
# Then system CAN apply time filter:
timestamp_range = ("2025-01-09", "2025-01-15")

# But if user asks: "Tell me about HDFC Bank"
# No time filtering (searches all time)

# The decision is QUERY-DEPENDENT, not memory-type dependent
```

---

## What About Recency Bias?

### SimpleMem Uses RELEVANCE, Not Recency

```python
# Hybrid Scoring Function

Score = 0.5×Semantic + 0.3×Lexical + 0.2×Symbolic

Where:
- Semantic: Cosine similarity to query embedding
- Lexical: BM25 keyword matching  
- Symbolic: Metadata matching (optional time range)

Result: Ranked by RELEVANCE, not recency
```

**Important**: 
- Recent memories have NO automatic boost
- Old memories have NO automatic penalty
- Ranking is purely by relevance to the query
- Time is only used if explicitly mentioned in the query

---

## Comparison Table

| Aspect | Short-Term Memory | Long-Term Memory | SimpleMem |
|--------|------------------|------------------|-----------|
| Extraction Process | Different (faster?) | Different (deeper?) | **SAME** ✅ |
| Storage | Separate buffer | Separate database | **UNIFIED** ✅ |
| Schema | Custom | Custom | **Same schema** ✅ |
| Retrieval | Recent-focused | All-focused | **Relevance-focused** ✅ |
| Time Filtering | Optional | Optional | **Optional** ✅ |
| Ranking | By recency | By relevance | **By relevance** ✅ |

---

## Real Example: Banking Questions

### Scenario: 10 conversations over 2 months

```
Timeline:
Day 1:   User: "I'm interested in HDFC Bank"
         AI: "HDFC Bank is a leading bank in India..."
         
Day 3:   User: "Should I invest in HDFC?"
         AI: "HDFC has strong fundamentals..."
         
...

Day 60:  User: "What did I say about HDFC?"
         System: Retrieves from ALL conversations
```

### How SimpleMem Handles It

```python
# Question: "What did I say about HDFC?"

1. EXTRACTION (same for all past conversations):
   - Extracted on Day 1: {"lossless_restatement": "User expressed interest in HDFC Bank", 
                          "timestamp": "2025-11-15T14:30:00", ...}
   - Extracted on Day 3: {"lossless_restatement": "User asked about HDFC investment potential",
                          "timestamp": "2025-11-17T10:00:00", ...}
   
2. STORAGE (same schema):
   - Both stored in LanceDB memory_entries table
   - Both have vectors from same embedding model
   - Both have same metadata fields

3. RETRIEVAL (relevance-based):
   - Query: "What did I say about HDFC?"
   - Semantic search: Find entries similar to "HDFC discussion"
   - Keyword search: Find entries with keyword "HDFC"
   - Result: Returns BOTH Day 1 and Day 3 entries (ranked by relevance)
   - Recency is NOT considered unless asked
```

---

## Why No Separate Systems?

### Reasons SimpleMem Uses One Unified System

1. **Simplicity** 🎯
   - No complex routing logic
   - No multiple extraction pipelines
   - No schema synchronization issues

2. **Consistency** ✅
   - All memories processed the same way
   - No loss of fidelity when moving between tiers
   - No "promotion/demotion" logic needed

3. **Query Flexibility** 🔍
   - User can ask about recent OR old memories
   - Same retrieval engine handles both
   - Optional time filtering on demand

4. **Efficiency** ⚡
   - Single vector store (LanceDB)
   - One embedding model
   - One extraction prompt template

---

## Can You Implement Short-Term/Long-Term Separation?

### If You Want to Distinguish (Custom Extension)

You **could** modify SimpleMem to add time-based tiers:

```python
# Custom: Add memory_type field
class MemoryEntry(BaseModel):
    # ... existing fields ...
    memory_type: str  # "short-term" or "long-term"
    created_at: str   # When was this memory created
    last_accessed: str  # When was this last retrieved

# Custom: Different extraction for recency
def _generate_memory_entries_with_tier(self, dialogues, time_window):
    if recent_enough(dialogues, time_window):
        memory_type = "short-term"
    else:
        memory_type = "long-term"
    # ... rest of extraction ...
```

**But**: SimpleMem doesn't do this by default. It's a single, unified system.

---

## Summary

```
┌──────────────────────────────────────────────────────┐
│         SimpleMem Memory Architecture                │
├──────────────────────────────────────────────────────┤
│                                                      │
│  What you might expect (Traditional):                │
│  ┌─ Short-term (recent)                             │
│  ├─ Medium-term (recent-old)                        │
│  └─ Long-term (old)                                 │
│                                                      │
│  What SimpleMem does (Unified):                      │
│  └─ ALL MEMORIES (unified database)                 │
│     ├─ Same extraction                              │
│     ├─ Same storage                                 │
│     ├─ Same indexing                                │
│     └─ Retrieved by relevance (not time)            │
│                                                      │
└──────────────────────────────────────────────────────┘
```

### Key Takeaway

✅ **Single unified memory system**  
✅ **Same extraction for all memories**  
✅ **Ranked by relevance, not recency**  
✅ **Optional time filtering on queries**  
✅ **No artificial tiering or decay**

---

## Code References

### Extraction (Always Same)
- **File**: `core/memory_builder.py`
- **Method**: `_generate_memory_entries()` - lines 154-220
- **Prompt**: `_build_extraction_prompt()` - lines 245-360
- **Logic**: Identical process for all dialogues

### Storage (Always Same Schema)
- **File**: `models/memory_entry.py`
- **Class**: `MemoryEntry` - lines 14-60
- **Fields**: Same 9 fields for all memories
- **Database**: LanceDB single "memory_entries" table

### Retrieval (Optional Time Filtering)
- **File**: `core/hybrid_retriever.py`
- **Method**: `_structured_search()` - lines 256-280
- **Time handling**: Lines 273-280 parse time_expression
- **Decision point**: Time filter only applied if `time_expression` in query_analysis

### Time Parsing (Query-Dependent)
- **File**: `core/hybrid_retriever.py`
- **Method**: `_parse_time_range()` - lines 282-305
- **Usage**: Only when user explicitly mentions time
- **Example**: "last week", "November 15", "past 3 days"
