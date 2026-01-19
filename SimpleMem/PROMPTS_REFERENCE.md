# SimpleMem Prompts - Complete Reference

This document catalogs all the prompts used in SimpleMem across its three stages and where they're located.

---

## Overview: Prompt Architecture

SimpleMem uses **7 main prompts** across the three-stage pipeline:

```
STAGE 1: MEMORY BUILDER (Storage)
  └─ Prompt 1: EXTRACTION PROMPT (memory_builder.py)

STAGE 2: VECTOR STORE (Indexing)
  └─ [No LLM prompts - uses embeddings]

STAGE 3: HYBRID RETRIEVER (Retrieval)
  ├─ Prompt 2: INFORMATION REQUIREMENTS ANALYSIS (hybrid_retriever.py)
  ├─ Prompt 3: TARGETED QUERY GENERATION (hybrid_retriever.py)
  ├─ Prompt 4: ANSWER ADEQUACY CHECK (hybrid_retriever.py)
  ├─ Prompt 5: MISSING INFO QUERY GENERATION (hybrid_retriever.py)
  ├─ Prompt 6: INFORMATION COMPLETENESS ANALYSIS (hybrid_retriever.py)
  └─ Prompt 7: ANSWER GENERATION (answer_generator.py)
```

---

## Detailed Prompt Reference

### **STAGE 1: MEMORY BUILDER**

#### **Prompt 1: EXTRACTION PROMPT**

**File:** `/Users/saiaakash/Desktop/simplemem/SimpleMem/core/memory_builder.py` (lines 221-360)

**Purpose:** Converts raw dialogues into structured atomic memory entries with coreference resolution and temporal anchoring.

**Key Features:**
- Enforces complete coverage
- Prohibits pronouns and relative time
- Extracts keywords, entities, topics, timestamps
- Ensures lossless information preservation

**Actual Prompt:**

```
Your task is to extract all valuable information from the following dialogues and 
convert them into structured memory entries.

{context}

[Current Window Dialogues]
{dialogue_text}

[Requirements]
1. **Complete Coverage**: Generate enough memory entries to ensure ALL information 
   in the dialogues is captured
2. **Force Disambiguation**: Absolutely PROHIBIT using pronouns (he, she, it, they, 
   this, that) and relative time (yesterday, today, last week, tomorrow)
3. **Lossless Information**: Each entry's lossless_restatement must be a complete, 
   independent, understandable sentence
4. **Precise Extraction**:
   - keywords: Core keywords (names, places, entities, topic words)
   - timestamp: Absolute time in ISO 8601 format (if explicit time mentioned)
   - location: Specific location name (if mentioned)
   - persons: All person names mentioned
   - entities: Companies, products, organizations, etc.
   - topic: The topic of this information

[Output Format]
Return a JSON array, each element is a memory entry:

```json
[
  {
    "lossless_restatement": "Complete unambiguous restatement (must include all 
                             subjects, objects, time, location, etc.)",
    "keywords": ["keyword1", "keyword2", ...],
    "timestamp": "YYYY-MM-DDTHH:MM:SS or null",
    "location": "location name or null",
    "persons": ["name1", "name2", ...],
    "entities": ["entity1", "entity2", ...],
    "topic": "topic phrase"
  },
  ...
]
```

[Example]
Dialogues:
[2025-11-15T14:30:00] Alice: Bob, let's meet at Starbucks tomorrow at 2pm 
                             to discuss the new product
[2025-11-15T14:31:00] Bob: Okay, I'll prepare the materials

Output:
```json
[
  {
    "lossless_restatement": "Alice suggested at 2025-11-15T14:30:00 to meet 
                             with Bob at Starbucks on 2025-11-16T14:00:00 
                             to discuss the new product.",
    "keywords": ["Alice", "Bob", "Starbucks", "new product", "meeting"],
    "timestamp": "2025-11-16T14:00:00",
    "location": "Starbucks",
    "persons": ["Alice", "Bob"],
    "entities": ["new product"],
    "topic": "Product discussion meeting arrangement"
  },
  {
    "lossless_restatement": "Bob agreed to attend the meeting and committed 
                             to prepare relevant materials.",
    "keywords": ["Bob", "prepare materials", "agree"],
    "timestamp": null,
    "location": null,
    "persons": ["Bob"],
    "entities": [],
    "topic": "Meeting preparation confirmation"
  }
]
```

Now process the above dialogues. Return ONLY the JSON array, no other explanations.
```

**Temperature:** 0.1-0.2 (low creativity, consistent extraction)

**Response Type:** JSON Array of atomic facts

**Location in Code:**
```python
def _build_extraction_prompt(
    self,
    dialogue_text: str,
    dialogue_ids: List[int],
    context: str
) -> str:
```

---

### **STAGE 3: HYBRID RETRIEVER - Query Analysis & Planning**

#### **Prompt 2: INFORMATION REQUIREMENTS ANALYSIS**

**File:** `/Users/saiaakash/Desktop/simplemem/SimpleMem/core/hybrid_retriever.py` (lines 648-720)

**Purpose:** Analyzes query complexity to determine minimal information requirements for comprehensive answering.

**Key Features:**
- Identifies question type (factual, temporal, relational, explanatory)
- Extracts key entities and concepts
- Determines essential information needed
- Calculates minimal queries required

**Actual Prompt:**

```
Analyze the following question and determine what specific information is 
required to answer it comprehensively.

Question: {query}

Think step by step:
1. What type of question is this? (factual, temporal, relational, explanatory, etc.)
2. What key entities, events, or concepts need to be identified?
3. What relationships or connections need to be established?
4. What minimal set of information pieces would be sufficient to answer this question?

Return your analysis in JSON format:
```json
{
  "question_type": "type of question",
  "key_entities": ["entity1", "entity2", ...],
  "required_info": [
    {
      "info_type": "what kind of information",
      "description": "specific information needed",
      "priority": "high/medium/low"
    }
  ],
  "relationships": ["relationship1", "relationship2", ...],
  "minimal_queries_needed": 2
}
```

Focus on identifying the minimal essential information needed, not exhaustive details.

Return ONLY the JSON, no other text.
```

**Temperature:** 0.2 (low creativity, structured analysis)

**Response Type:** JSON object with analysis structure

**Location in Code:**
```python
def _analyze_information_requirements(self, query: str) -> Dict[str, Any]:
```

---

#### **Prompt 3: TARGETED QUERY GENERATION**

**File:** `/Users/saiaakash/Desktop/simplemem/SimpleMem/core/hybrid_retriever.py` (lines 720-810)

**Purpose:** Generates minimal set of targeted search queries based on information requirements.

**Key Features:**
- Efficient query generation (usually 1-3 queries)
- Includes original query + complementary queries
- Avoids redundancy and overlap
- Focuses on information coverage

**Actual Prompt:**

```
Based on the information requirements analysis, generate the minimal set of 
targeted search queries needed to gather the required information.

Original Question: {original_query}

Information Requirements Analysis:
- Question Type: {information_plan.get('question_type', 'general')}
- Key Entities: {information_plan.get('key_entities', [])}
- Required Information: {information_plan.get('required_info', [])}
- Relationships: {information_plan.get('relationships', [])}
- Minimal Queries Needed: {information_plan.get('minimal_queries_needed', 1)}

Generate the minimal set of search queries that would efficiently gather all the 
required information. Each query should be focused and specific to retrieve 
distinct types of information.

Guidelines:
1. Always include the original query as one option
2. Generate only the minimal necessary queries (usually 1-3)
3. Each query should target a specific information requirement
4. Avoid redundant or overlapping queries
5. Focus on efficiency - fewer, more targeted queries are better

Return your response in JSON format:
```json
{
  "reasoning": "Brief explanation of the query strategy",
  "queries": [
    "targeted query 1",
    "targeted query 2",
    ...
  ]
}
```

Return ONLY the JSON, no other text.
```

**Temperature:** 0.3 (moderate creativity for query generation)

**Response Type:** JSON object with reasoning and queries list

**Location in Code:**
```python
def _generate_targeted_queries(self, original_query: str, 
                                information_plan: Dict[str, Any]) -> List[str]:
```

---

#### **Prompt 4: ANSWER ADEQUACY CHECK**

**File:** `/Users/saiaakash/Desktop/simplemem/SimpleMem/core/hybrid_retriever.py` (lines 421-484)

**Purpose:** Evaluates if current context is sufficient to answer the query (used in initial reflection).

**Key Features:**
- Checks if context directly addresses question
- Identifies key missing details
- Evaluates specificity level
- Returns simple assessment (sufficient/insufficient)

**Actual Prompt:**

```
You are evaluating whether the provided context contains sufficient information 
to answer a user question.

Question: {query}

Context:
{context_str}

Please evaluate whether the context contains enough information to provide a 
meaningful, accurate answer to the question.

Consider these criteria:
1. Does the context directly address the question being asked?
2. Are there key details necessary to answer the question?
3. Is the information specific enough to avoid vague responses?

Return your evaluation in JSON format:
```json
{
  "assessment": "sufficient" OR "insufficient",
  "reasoning": "Brief explanation of why the context is or isn't sufficient",
  "missing_info": ["list", "of", "missing", "information"] (only if insufficient)
}
```

Return ONLY the JSON, no other text.
```

**Temperature:** 0.1 (very low, objective assessment)

**Response Type:** JSON with binary assessment

**Location in Code:**
```python
def _check_answer_adequacy(self, query: str, contexts: List[MemoryEntry]) -> str:
```

---

#### **Prompt 5: MISSING INFO QUERY GENERATION**

**File:** `/Users/saiaakash/Desktop/simplemem/SimpleMem/core/hybrid_retriever.py` (lines 484-560)

**Purpose:** Generates targeted queries to find missing information identified in reflection.

**Key Features:**
- Identifies what's missing from current context
- Generates 2-4 complementary queries
- Focuses on gaps, not duplication
- Adaptive based on current results

**Actual Prompt:**

```
Based on the original question and current available information, generate 
additional specific search queries that would help find the missing information 
needed to answer the question completely.

Original Question: {original_query}

Current Available Information:
{context_str}

Analyze what specific information is still missing and generate 2-4 targeted 
search queries that would help find this missing information.

The queries should be:
1. Specific and focused on the missing information
2. Different from the original question
3. Likely to find complementary information

Return your response in JSON format:
```json
{
  "missing_analysis": "Brief analysis of what's missing",
  "additional_queries": [
    "specific search query 1",
    "specific search query 2",
    ...
  ]
}
```

Return ONLY the JSON, no other text.
```

**Temperature:** 0.3 (moderate creativity for complementary queries)

**Response Type:** JSON with analysis and queries

**Location in Code:**
```python
def _generate_additional_queries(self, original_query: str, 
                                  current_contexts: List[MemoryEntry]) -> List[str]:
```

---

#### **Prompt 6: INFORMATION COMPLETENESS ANALYSIS**

**File:** `/Users/saiaakash/Desktop/simplemem/SimpleMem/core/hybrid_retriever.py` (lines 840-900)

**Purpose:** Analyzes if retrieved information completely covers all required information types.

**Key Features:**
- Checks against identified information requirements
- Calculates coverage percentage
- Identifies missing information types
- Used in intelligent reflection rounds

**Actual Prompt:**

```
Analyze whether the provided information is sufficient to completely answer the 
original question, based on the identified information requirements.

Original Question: {query}

Required Information Types: {required_info}

Current Available Information:
{context_str}

Evaluate whether:
1. All required information types are addressed
2. The information is complete enough to provide a comprehensive answer
3. Any critical gaps remain that would prevent a satisfactory answer

Return your evaluation in JSON format:
```json
{
  "assessment": "complete" OR "incomplete",
  "reasoning": "Brief explanation of completeness assessment",
  "missing_info_types": ["list", "of", "missing", "information", "types"],
  "coverage_percentage": 85
}
```

Return ONLY the JSON, no other text.
```

**Temperature:** 0.1 (objective evaluation)

**Response Type:** JSON with coverage analysis

**Location in Code:**
```python
def _analyze_information_completeness(self, query: str, 
                                       current_results: List[MemoryEntry], 
                                       information_plan: Dict[str, Any]) -> str:
```

---

### **STAGE 3: ANSWER GENERATION**

#### **Prompt 7: ANSWER GENERATION**

**File:** `/Users/saiaakash/Desktop/simplemem/SimpleMem/core/answer_generator.py` (lines 120-155)

**Purpose:** Synthesizes final answer from retrieved atomic facts based on user query.

**Key Features:**
- Requires full sentences (no single words/phrases)
- Differentiates question types (factual vs. recommendation vs. preference)
- Based ONLY on provided context
- Returns structured JSON with reasoning

**Actual Prompt:**

```
Answer the user's question based on the provided context.

User Question: {query}

Relevant Context:
{context_str}

Requirements:
1. First, think through the reasoning process
2. Provide a comprehensive answer that:
   - For factual questions (when, where, who): Give clear, complete sentence
   - For recommendation/opinion questions (should I, which, what's good): 
     Give detailed explanation with supporting facts
   - For preference questions: Always provide COMPLETE SENTENCE explaining 
     the preference with context
   - NEVER give single-word or phrase-only answers - always use full sentences
3. Answer must be based ONLY on the provided context
4. All dates in the response must be formatted as 'DD Month YYYY' but you can 
   output more or less details if needed
5. Return your response in JSON format
6. The answer field MUST contain at least one complete sentence with subject, 
   verb, and explanation

Output Format:
```json
{
  "reasoning": "Brief explanation of your thought process",
  "answer": "Your answer (concise for factual, detailed for recommendations)"
}
```
```

**Temperature:** 0.3 (moderate for coherent synthesis)

**Response Type:** JSON with reasoning and answer

**Location in Code:**
```python
def _build_answer_prompt(self, query: str, context_str: str) -> str:
```

---

## Supporting Prompts (Not Main Pipeline)

### **Query Analysis Prompt** (Fallback)

**File:** `/Users/saiaakash/Desktop/simplemem/SimpleMem/core/hybrid_retriever.py` (lines 300-370)

**Purpose:** Fallback query analysis if planning fails.

**Extracts:**
- Keywords
- Person names
- Time expressions
- Locations
- Entities

```
Analyze the following query and extract key information:

Query: {query}

Please extract:
1. keywords: List of keywords (names, places, topic words, etc.)
2. persons: Person names mentioned
3. time_expression: Time expression (if any)
4. location: Location (if any)
5. entities: Entities (companies, products, etc.)

Return in JSON format:
```json
{
  "keywords": ["keyword1", "keyword2", ...],
  "persons": ["name1", "name2", ...],
  "time_expression": "time expression or null",
  "location": "location or null",
  "entities": ["entity1", ...]
}
```

Return ONLY JSON, no other content.
```

---

## Prompt Statistics

| Prompt | Stage | Temperature | Input Type | Output Type | Used For |
|--------|-------|-------------|-----------|------------|----------|
| Extraction | 1 | 0.1-0.2 | Raw dialogue | JSON array | Converting dialogues to atomic facts |
| Requirements Analysis | 3 | 0.2 | Query | JSON object | Determining info needs |
| Query Generation | 3 | 0.3 | Requirements | JSON object | Creating targeted searches |
| Adequacy Check | 3 | 0.1 | Query + Context | JSON boolean | Initial reflection |
| Missing Info Queries | 3 | 0.3 | Query + Context | JSON array | Reflection follow-up |
| Completeness Analysis | 3 | 0.1 | Query + Context + Plan | JSON object | Intelligent reflection |
| Answer Generation | 3 | 0.3 | Query + Context | JSON object | Final answer synthesis |

---

## Prompt Design Principles

### **1. Temperature Settings**

- **0.1-0.2**: Extraction, Analysis, Evaluation (need consistency)
- **0.3**: Query/Answer Generation (need some creativity)

### **2. JSON Format Enforcement**

All prompts:
- Explicitly request JSON output
- Show example output format
- Ask for "ONLY JSON, no other text"
- Use system role: "You must output valid JSON format"

### **3. Context Preservation**

- Every prompt shows full context needed
- Variables are clearly marked with `{}`
- Examples given for clarity

### **4. Error Handling**

Each prompt has fallback handling:
- If JSON parsing fails → return defaults
- If LLM fails → return simplified response
- Retries up to 3 times

---

## Files Containing Prompts

```
/Users/saiaakash/Desktop/simplemem/SimpleMem/
├── core/
│   ├── memory_builder.py (1 prompt)
│   ├── hybrid_retriever.py (5 prompts)
│   └── answer_generator.py (1 prompt)
├── MCP/
│   ├── reference/core/ (duplicate prompts)
│   └── server/core/ (duplicate prompts)
└── utils/
    └── embedding.py (uses prompt for query encoding)
```

---

## How to Modify Prompts

### For Better Extraction:
- Edit `memory_builder.py` lines 221-360
- Adjust requirements in the "Requirements" section
- Update JSON output format if needed

### For Better Planning:
- Edit `hybrid_retriever.py` lines 648-810
- Modify information requirement analysis
- Adjust query generation logic

### For Better Reflection:
- Edit `hybrid_retriever.py` lines 840-900
- Change completeness criteria
- Adjust coverage percentage thresholds

### For Better Answers:
- Edit `answer_generator.py` lines 120-155
- Change answer requirements
- Adjust temperature setting

---

## Example: Full Prompt Flow

```
User Question: "Which bank stocks would you recommend for my portfolio?"

1. REQUIREMENTS ANALYSIS (Prompt 2)
   Input: "Which bank stocks would you recommend..."
   Output: {question_type: "recommendation", required_info: [...]}

2. QUERY GENERATION (Prompt 3)
   Input: Original query + requirements
   Output: ["Which bank stocks...", "What are financial performance...", ...]

3. SEMANTIC SEARCH
   Input: Each generated query
   Output: Relevant memory entries

4. ADEQUACY CHECK (Prompt 4)
   Input: Query + Retrieved entries
   Output: assessment: "insufficient"

5. MISSING QUERIES (Prompt 5)
   Input: Query + Current results
   Output: ["bank dividend yields...", "risk analysis..."]

6. COMPLETENESS ANALYSIS (Prompt 6)
   Input: Query + All results + Requirements
   Output: {assessment: "complete", coverage: 85%}

7. ANSWER GENERATION (Prompt 7)
   Input: Query + All retrieved entries
   Output: {answer: "Based on your portfolio goals..."}
```

---

## Testing Prompts

To test individual prompts, use the test files:
- `/Users/saiaakash/Desktop/simplemem/simplemem-implementation/test_deep_preference_memory.py`
- `/Users/saiaakash/Desktop/simplemem/simplemem-implementation/test_long_context_memory.py`

These files demonstrate real prompt usage and outputs.
