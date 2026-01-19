# SimpleMem Prompts - Quick Map

## File Locations & Prompt Count

```
SimpleMem/core/
│
├── memory_builder.py
│   └── ✅ PROMPT 1: Extraction Prompt (lines 221-360)
│       "Extract atomic facts from dialogues"
│
├── hybrid_retriever.py
│   ├── ✅ PROMPT 2: Requirements Analysis (lines 648-720)
│   │   "What info is needed to answer this?"
│   │
│   ├── ✅ PROMPT 3: Query Generation (lines 720-810)
│   │   "What searches should I run?"
│   │
│   ├── ✅ PROMPT 4: Adequacy Check (lines 421-484)
│   │   "Is current info enough?"
│   │
│   ├── ✅ PROMPT 5: Missing Info Queries (lines 484-560)
│   │   "What else do I need?"
│   │
│   └── ✅ PROMPT 6: Completeness Analysis (lines 840-900)
│       "Is information coverage complete?"
│
└── answer_generator.py
    └── ✅ PROMPT 7: Answer Generation (lines 120-155)
        "Generate final answer from facts"
```

---

## Pipeline: Where Each Prompt Is Used

```
USER INPUT
    ↓
[MEMORY BUILDER - Stage 1]
    ├─ Prompt 1: Extract facts
    └─ Store in database
    ↓
[HYBRID RETRIEVER - Stage 3]
    ├─ Prompt 2: Analyze requirements
    │              "What do we need?"
    │
    ├─ Prompt 3: Generate queries
    │              "What searches?"
    │
    ├─ Run semantic search
    │   (no prompt)
    │
    ├─ Prompt 4: Check adequacy
    │              "Is it enough?"
    │
    ├─ Prompt 5: Generate more queries
    │              "What's missing?"
    │
    ├─ Run additional searches
    │   (no prompt)
    │
    ├─ Prompt 6: Check completeness
    │              "Coverage complete?"
    │
    └─ Return best results
    ↓
[ANSWER GENERATOR - Stage 3]
    ├─ Prompt 7: Synthesize answer
    └─ Return final response
    ↓
USER OUTPUT
```

---

## The 7 Prompts - One-Line Summary

| # | Name | File | Lines | Purpose |
|---|------|------|-------|---------|
| 1 | **Extraction** | memory_builder.py | 221-360 | Convert dialogue → atomic facts |
| 2 | **Requirements Analysis** | hybrid_retriever.py | 648-720 | Analyze information needs |
| 3 | **Query Generation** | hybrid_retriever.py | 720-810 | Generate targeted searches |
| 4 | **Adequacy Check** | hybrid_retriever.py | 421-484 | Check if info sufficient |
| 5 | **Missing Info Queries** | hybrid_retriever.py | 484-560 | Find gaps in knowledge |
| 6 | **Completeness Analysis** | hybrid_retriever.py | 840-900 | Verify coverage complete |
| 7 | **Answer Generation** | answer_generator.py | 120-155 | Synthesize final answer |

---

## Example: What Each Prompt Does

### Your Question: "What is my favorite bank?"

```
START
  ↓
MEMORY BUILDER (if storing new conversation)
  ├─ Prompt 1 extracts:
  │  - "Alice said HDFC is my favorite bank"
  │  - Keywords: [favorite, HDFC, bank]
  │  - Entities: [HDFC Bank]
  │  - Topic: Bank preference
  └─ Store in database
  ↓
USER ASKS: "What is my favorite bank?"
  ↓
HYBRID RETRIEVER
  ├─ Prompt 2 analyzes:
  │  Question type: "preference"
  │  Required info: [favorite_bank, reason]
  │  ↓
  ├─ Prompt 3 generates:
  │  Search 1: "What is my favorite bank?"
  │  Search 2: "Which bank do I prefer?"
  │  ↓
  ├─ Execute searches → Find entries about HDFC
  │  ↓
  ├─ Prompt 4 checks adequacy:
  │  Assessment: "sufficient"
  │  (Because we found "favorite bank" facts)
  │  ↓
  └─ Return entries
  ↓
ANSWER GENERATOR
  ├─ Prompt 7 synthesizes:
  │  Input: Retrieved facts about HDFC
  │  Output: "HDFC Bank is your favorite bank..."
  └─ Return answer
  ↓
END
```

---

## Prompts by Function Type

### **Information Extraction (1 prompt)**
- Prompt 1: Extract facts from dialogues

### **Query Planning (2 prompts)**
- Prompt 2: Analyze requirements
- Prompt 3: Generate queries

### **Reflection/Validation (3 prompts)**
- Prompt 4: Check adequacy
- Prompt 5: Generate missing queries
- Prompt 6: Check completeness

### **Answer Synthesis (1 prompt)**
- Prompt 7: Generate answer

---

## Temperature Settings Used

```
LOW (0.1-0.2) - Consistent, Deterministic
├─ Prompt 1: Extraction (0.1-0.2)
├─ Prompt 4: Adequacy (0.1)
└─ Prompt 6: Completeness (0.1)

MEDIUM (0.3) - Creative but Consistent
├─ Prompt 2: Requirements (0.2)
├─ Prompt 3: Queries (0.3)
├─ Prompt 5: Missing (0.3)
└─ Prompt 7: Answer (0.3)
```

---

## JSON Output Expected from Each

| Prompt | Output Structure |
|--------|------------------|
| 1 | Array of objects: `[{lossless_restatement, keywords, ...}]` |
| 2 | Object: `{question_type, key_entities, required_info, ...}` |
| 3 | Object: `{reasoning, queries: []}` |
| 4 | Object: `{assessment, reasoning, missing_info}` |
| 5 | Object: `{missing_analysis, additional_queries: []}` |
| 6 | Object: `{assessment, coverage_percentage, missing_info_types}` |
| 7 | Object: `{reasoning, answer}` |

---

## How to Find & Modify Prompts

### Find Prompt 1 (Extraction):
```bash
grep -n "_build_extraction_prompt" SimpleMem/core/memory_builder.py
# Output: 221:    def _build_extraction_prompt(
# Edit lines 221-360
```

### Find Prompt 2-6 (Retriever):
```bash
grep -n "def _analyze_information_requirements\|def _generate_targeted_queries\|def _check_answer_adequacy\|def _generate_additional_queries\|def _analyze_information_completeness" SimpleMem/core/hybrid_retriever.py
# Find all retriever prompts
```

### Find Prompt 7 (Answer):
```bash
grep -n "_build_answer_prompt" SimpleMem/core/answer_generator.py
# Output: 120:    def _build_answer_prompt(
# Edit lines 120-155
```

---

## Prompt Modification Guide

### To improve fact extraction:
```python
# File: SimpleMem/core/memory_builder.py
# Function: _build_extraction_prompt (lines 221-360)
# Modify: The "Requirements" and "Output Format" sections
```

### To improve query understanding:
```python
# File: SimpleMem/core/hybrid_retriever.py
# Function: _analyze_information_requirements (lines 648-720)
# Modify: The prompt's analysis criteria
```

### To improve search coverage:
```python
# File: SimpleMem/core/hybrid_retriever.py
# Function: _generate_targeted_queries (lines 720-810)
# Modify: The query generation guidelines
```

### To improve reflection accuracy:
```python
# File: SimpleMem/core/hybrid_retriever.py
# Function: _analyze_information_completeness (lines 840-900)
# Modify: The completeness evaluation criteria
```

### To improve answer quality:
```python
# File: SimpleMem/core/answer_generator.py
# Function: _build_answer_prompt (lines 120-155)
# Modify: The answer requirements and format
```

---

## Key Insights

### 1. **Reflection Chain**
Prompts 4, 5, 6 work together:
- Prompt 4: "Do we have enough?" → If no...
- Prompt 5: "What else do we need?" → Generate queries...
- Prompt 6: "Is it complete now?" → Check coverage...
- Loop until coverage ≥ 80%

### 2. **Prompt Efficiency**
- 1 extraction prompt per session
- 1 requirements analysis per query
- 1-4 search queries per question
- 2 reflection rounds maximum
- 1 answer synthesis per answer

### 3. **Temperature Strategy**
- **Extraction**: Very low (consistency)
- **Analysis**: Low-medium (structure)
- **Generation**: Medium (variety)

### 4. **JSON-First Design**
All prompts use JSON:
- Structured output
- Easy to parse
- Consistent format
- Error handling built-in

---

## Testing Individual Prompts

Use debug mode to see individual prompt outputs:

```python
# Enable verbose output in config
ENABLE_DEBUG = True

# Watch prompts being executed:
system = SimpleMemSystem(
    enable_planning=True,      # See Prompt 2-3
    enable_reflection=True,    # See Prompt 4-6
    clear_db=True             # Force Prompt 1
)

# Add dialogue (triggers Prompt 1)
system.add_dialogue("User", "HDFC is my favorite bank")
system.finalize()

# Ask question (triggers Prompts 2-7)
answer = system.ask("What is my favorite bank?")
```

---

## Total Prompt Count

**Main Pipeline: 7 prompts**
- Stage 1: 1 prompt
- Stage 3: 6 prompts

**Fallback/Helper: 1 prompt**
- Query analysis (fallback)

**Total: 8 prompts** (including fallback)

All stored in 3 files:
- `memory_builder.py`
- `hybrid_retriever.py`
- `answer_generator.py`
