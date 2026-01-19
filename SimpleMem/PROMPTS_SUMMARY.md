# SimpleMem Prompts - Summary & Navigation

## Quick Answer: How Many Prompts & Where?

**Total: 8 Prompts** (7 main + 1 fallback)

Located in **3 files**:
```
SimpleMem/core/
├── memory_builder.py ............ 1 prompt (extraction)
├── hybrid_retriever.py .......... 5 prompts (planning + reflection)
└── answer_generator.py .......... 1 prompt (answer synthesis)
```

---

## The 7 Main Prompts

### **Stage 1: Memory Building (1 prompt)**

| # | Name | File | Lines | Purpose |
|---|------|------|-------|---------|
| 1 | Extraction | memory_builder.py | 221-360 | Convert dialogue to atomic facts |

### **Stage 3: Retrieval (6 prompts)**

| # | Name | File | Lines | Purpose |
|---|------|------|-------|---------|
| 2 | Requirements Analysis | hybrid_retriever.py | 648-720 | What info is needed? |
| 3 | Query Generation | hybrid_retriever.py | 720-810 | What searches? |
| 4 | Adequacy Check | hybrid_retriever.py | 421-484 | Is it enough? (fallback) |
| 5 | Missing Queries | hybrid_retriever.py | 484-560 | What's missing? |
| 6 | Completeness Analysis | hybrid_retriever.py | 840-900 | Coverage complete? |
| 7 | Answer Generation | answer_generator.py | 120-155 | Generate final answer |

---

## Prompt Flow Diagram

```
User Question
    ↓
[Prompt 2] Analyze Requirements
    ↓
[Prompt 3] Generate 3 Queries
    ↓
[Search Database] Get Results
    ↓
[Prompt 6] Check Completeness (60%)
    ↓
Not enough → [Prompt 5] Generate Missing Queries
    ↓
[Search Database] Get More Results
    ↓
[Prompt 6] Check Again (85%)
    ↓
Complete → [Prompt 7] Generate Answer
    ↓
Return to User
```

---

## What Each Prompt Does

### **Prompt 1: EXTRACTION**
```
Input:  Raw dialogue from user & AI
Output: Atomic facts with keywords, entities, topics
Use:    When storing new conversations
```

### **Prompt 2: REQUIREMENTS ANALYSIS**
```
Input:  User question
Output: What info types are needed to answer it
Use:    First step of query planning
```

### **Prompt 3: QUERY GENERATION**
```
Input:  Requirements from Prompt 2
Output: 1-3 targeted search queries
Use:    Generate searches for database
```

### **Prompt 4: ADEQUACY CHECK** (Fallback)
```
Input:  Query + Retrieved context
Output: "sufficient" or "insufficient"
Use:    If reflection disabled (rarely used)
```

### **Prompt 5: MISSING QUERIES**
```
Input:  Query + Current results
Output: Additional queries to fill gaps
Use:    First reflection round
```

### **Prompt 6: COMPLETENESS ANALYSIS**
```
Input:  Query + All results + Requirements
Output: Coverage % and completeness assessment
Use:    Reflection rounds (called up to 2x)
```

### **Prompt 7: ANSWER GENERATION**
```
Input:  Query + All retrieved facts
Output: Final answer with reasoning
Use:    Synthesizing final response
```

---

## How to Find Each Prompt

### Quick Search:
```bash
# Find Extraction
grep -n "_build_extraction_prompt" SimpleMem/core/memory_builder.py

# Find Retriever prompts
grep -n "def _analyze\|def _generate\|def _check" SimpleMem/core/hybrid_retriever.py

# Find Answer prompt
grep -n "_build_answer_prompt" SimpleMem/core/answer_generator.py
```

### Direct Links:
- **Prompt 1**: `memory_builder.py:221-360`
- **Prompt 2**: `hybrid_retriever.py:648-720`
- **Prompt 3**: `hybrid_retriever.py:720-810`
- **Prompt 4**: `hybrid_retriever.py:421-484`
- **Prompt 5**: `hybrid_retriever.py:484-560`
- **Prompt 6**: `hybrid_retriever.py:840-900`
- **Prompt 7**: `answer_generator.py:120-155`

---

## Temperature Settings

```
Prompt 1 (Extraction):     0.1-0.2  ← Very consistent
Prompt 2 (Requirements):   0.2      ← Consistent
Prompt 3 (Queries):        0.3      ← Moderate variety
Prompt 5 (Missing):        0.3      ← Moderate variety
Prompt 6 (Completeness):   0.1      ← Very objective
Prompt 7 (Answer):         0.3      ← Natural language
```

---

## Key Prompt Features

✅ **All use JSON output** - Structured, parseable responses
✅ **All have error handling** - Fallbacks to defaults
✅ **All include examples** - Shows expected format
✅ **All have retries** - Up to 3 attempts before failing
✅ **All are modular** - Can be edited independently

---

## Real Example: "What is my favorite bank?"

```
STORAGE (happens once):
  Prompt 1 extracts from dialogue:
    "HDFC Bank is my favorite" → Entry 1
    Stored in database

RETRIEVAL (happens on query):
  Prompt 2: What type of question?
    Answer: "preference question"
  
  Prompt 3: What to search?
    Answer: ["What is favorite?", "Which bank?", ...]
  
  Semantic Search: Find Entry 1 (HDFC)
  
  Prompt 6: Is this complete?
    Answer: "Yes, 95% coverage"
  
  Prompt 7: Generate answer
    Answer: "HDFC Bank is your favorite because..."
```

---

## Docstring Locations

Each prompt function has comprehensive docstrings:

```python
# Prompt 1
class MemoryBuilder:
    def _build_extraction_prompt(...)
        """Extract all valuable information from dialogues..."""

# Prompt 2-6
class HybridRetriever:
    def _analyze_information_requirements(...)
        """Query Complexity Estimation C_q - Paper Reference: Section 3.3..."""
    
    def _generate_targeted_queries(...)
        """Generate minimal targeted queries based on requirements..."""
    
    def _check_answer_adequacy(...)
        """Check if current contexts are sufficient to answer the query..."""
    
    def _generate_additional_queries(...)
        """Generate additional targeted queries based on what's missing..."""
    
    def _analyze_information_completeness(...)
        """Analyze if current results provide complete information..."""

# Prompt 7
class AnswerGenerator:
    def _build_answer_prompt(...)
        """Build answer generation prompt"""
```

---

## Documentation Files

I've created 3 comprehensive documents:

### **1. PROMPTS_REFERENCE.md** (Complete Reference)
- Full prompt text for each
- Temperature settings
- JSON output formats
- How to modify each prompt
- **Use this when**: You need complete prompt details

### **2. PROMPTS_QUICK_MAP.md** (Quick Overview)
- File locations
- One-line summaries
- Pipeline flow
- Quick modification guide
- **Use this when**: You need quick lookup

### **3. PROMPTS_EXECUTION_FLOW.md** (Real Examples)
- Complete execution walkthrough
- Real "bank portfolio" example
- Preference recall scenario (36 messages)
- Effectiveness metrics
- **Use this when**: You want to understand execution flow

---

## Testing Individual Prompts

### Test Extraction (Prompt 1):
```python
from SimpleMem.main import SimpleMemSystem

system = SimpleMemSystem(clear_db=True)
system.add_dialogue("User", "HDFC is my favorite bank")
system.finalize()

# Check database for extracted facts
entries = system.get_all_memories()
print(entries[0].lossless_restatement)
# Output: "HDFC Bank is the user's favorite bank"
```

### Test Planning (Prompts 2-3):
```python
# Queries are logged during retrieval
answer = system.ask("What is my favorite bank?")

# You'll see:
# [Planning] Analyzing information requirements...
# [Planning] Generated 3 targeted queries
# [Search 1] What is my favorite bank?
```

### Test Reflection (Prompts 4-6):
```python
# Enable verbose output to see reflection
system = SimpleMemSystem(enable_reflection=True)
answer = system.ask("Some question")

# You'll see:
# [Intelligent Reflection Round 1] Analyzing information completeness...
# [Intelligent Reflection] Coverage: 60%...
# [Intelligent Reflection] Information is incomplete, generating...
```

### Test Answer Generation (Prompt 7):
```python
# Final answer is what's returned
answer = system.ask("What is my favorite bank?")
print(answer)
# Output: "HDFC Bank is your favorite bank because..."
```

---

## Common Modifications

### Make Extraction More Thorough:
```python
# File: memory_builder.py, line 241
# Change:
# "Generate enough memory entries to ensure..."
# To:
# "Generate MAXIMUM possible memory entries to capture..."
```

### Make Queries More Targeted:
```python
# File: hybrid_retriever.py, line 774
# Change:
# "usually 1-3"
# To:
# "usually 1-2 (minimize redundancy)"
```

### Make Reflection More Aggressive:
```python
# File: hybrid_retriever.py, line 903
# Change:
# coverage_percentage >= 80
# To:
# coverage_percentage >= 95
```

### Make Answers More Detailed:
```python
# File: answer_generator.py, line 133
# Change:
# "concise for factual, detailed for recommendations"
# To:
# "comprehensive and detailed for all questions"
```

---

## Stats

```
Total Prompts:           8 (7 main + 1 fallback)
Total Lines:             ~850 lines of prompt code
Main Files:              3
Primary Temperature:     0.1-0.3 (low-medium)
JSON Format:             100% of prompts
Error Handling:          Built into all prompts
Retries:                 Up to 3 per prompt
Max Reflection Rounds:   2
Average Tokens/Prompt:   ~500-1500
```

---

## Next Steps

1. **Read PROMPTS_REFERENCE.md** for complete prompt details
2. **Read PROMPTS_QUICK_MAP.md** for quick lookups
3. **Read PROMPTS_EXECUTION_FLOW.md** for real examples
4. **Modify a prompt** in the source file following the guidelines
5. **Test** your changes with test files

---

## Questions Answered

**Q: Where are the prompts?**
A: In 3 files under `SimpleMem/core/`

**Q: How many prompts total?**
A: 7 main + 1 fallback = 8 total

**Q: What do they do?**
A: Extract facts (1), plan queries (3), reflect (2), generate answer (1), with 1 fallback

**Q: Can I modify them?**
A: Yes! Each prompt is a Python string that can be edited

**Q: What format do they use?**
A: All JSON input/output

**Q: How are they executed?**
A: In sequence: Extraction → Planning → Search → Reflection → Answer

**Q: Which prompt does what?**
A: See "The 7 Main Prompts" section above

**Q: How to test changes?**
A: Run test files and observe prompt output logs

---

## Key Takeaway

SimpleMem uses **7 intelligent prompts** working together:
- **1 extracts** facts from conversations
- **3 plan and execute** intelligent searches
- **2 validate** information completeness
- **1 synthesizes** final answers

All designed to enable **lifelong memory** with **minimal token usage**! 🧠
