"""
Memory Builder - Stage 1: Semantic Structured Compression (Section 3.1)

Implements Semantic Structured Compression:
- Entropy-based non-linear filter: Φ_gate (conceptual - filters low-density dialogue)
- De-linearization transformation: F_θ (converts dialogue to atomic entries)
- Generates self-contained Atomic Entries {m_k} via coreference resolution and temporal anchoring
"""
from typing import List, Optional
from models.memory_entry import MemoryEntry, Dialogue
from utils.llm_client import LLMClient
from database.vector_store import VectorStore
import config
import json
import asyncio
import concurrent.futures
from functools import partial


class MemoryBuilder:
    """
    Memory Builder - Stage 1: Semantic Structured Compression

    Paper Reference: Section 3.1 - Semantic Structured Compression

    Core Functions:
    1. Entropy-based filtering (implicit via window processing)
    2. De-linearization transformation F_θ: Dialogue → Atomic Entries
    3. Coreference resolution Φ_coref (no pronouns)
    4. Temporal anchoring Φ_time (absolute timestamps)
    5. Generate self-contained Atomic Entries {m_k}
    """
    def __init__(
        self,
        llm_client: LLMClient,
        vector_store: VectorStore,
        window_size: int = None,
        enable_parallel_processing: bool = True,
        max_parallel_workers: int = 3
    ):
        self.llm_client = llm_client
        self.vector_store = vector_store
        self.window_size = window_size or config.WINDOW_SIZE
        
        # Use config values as default if not explicitly provided
        self.enable_parallel_processing = enable_parallel_processing if enable_parallel_processing is not None else getattr(config, 'ENABLE_PARALLEL_PROCESSING', True)
        self.max_parallel_workers = max_parallel_workers if max_parallel_workers is not None else getattr(config, 'MAX_PARALLEL_WORKERS', 4)
        
        # Entity update configuration
        self.enable_duplicate_detection = getattr(config, 'ENABLE_DUPLICATE_DETECTION', True)
        self.enable_contradiction_resolution = getattr(config, 'ENABLE_CONTRADICTION_RESOLUTION', True)
        self.enable_refinement = getattr(config, 'ENABLE_REFINEMENT', True)
        self.enable_confidence_scoring = getattr(config, 'ENABLE_CONFIDENCE_SCORING', True)
        self.duplicate_threshold = getattr(config, 'DUPLICATE_SIMILARITY_THRESHOLD', 0.85)
        self.min_confidence = getattr(config, 'MIN_CONFIDENCE_SCORE', 0.5)
        self.update_check_lookback = getattr(config, 'UPDATE_CHECK_LOOKBACK', 10)

        # Dialogue buffer
        self.dialogue_buffer: List[Dialogue] = []
        self.processed_count = 0

        # Previous window entries (for context)
        self.previous_entries: List[MemoryEntry] = []

    def add_dialogue(self, dialogue: Dialogue, auto_process: bool = True):
        """
        Add a dialogue to the buffer
        """
        self.dialogue_buffer.append(dialogue)

        # Auto process
        if auto_process and len(self.dialogue_buffer) >= self.window_size:
            self.process_window()

    def add_dialogues(self, dialogues: List[Dialogue], auto_process: bool = True):
        """
        Batch add dialogues with optional parallel processing
        """
        if self.enable_parallel_processing and len(dialogues) > self.window_size * 2:
            # Use parallel processing for large batches
            self.add_dialogues_parallel(dialogues)
        else:
            # Use sequential processing for smaller batches
            for dialogue in dialogues:
                self.add_dialogue(dialogue, auto_process=False)

            # Process complete windows
            if auto_process:
                while len(self.dialogue_buffer) >= self.window_size:
                    self.process_window()
    
    def add_dialogues_parallel(self, dialogues: List[Dialogue]):
        """
        Add dialogues using parallel processing for better performance
        """
        try:
            # Add all dialogues to buffer first
            self.dialogue_buffer.extend(dialogues)
            
            # Group into windows for parallel processing (including remaining dialogues)
            windows_to_process = []
            while len(self.dialogue_buffer) >= self.window_size:
                window = self.dialogue_buffer[:self.window_size]
                self.dialogue_buffer = self.dialogue_buffer[self.window_size:]
                windows_to_process.append(window)
            
            # Add remaining dialogues as a smaller batch (no need to process separately)
            if self.dialogue_buffer:
                windows_to_process.append(self.dialogue_buffer)
                self.dialogue_buffer = []  # Clear buffer since we're processing all
            
            if windows_to_process:
                print(f"\n[Parallel Processing] Processing {len(windows_to_process)} batches in parallel with {self.max_parallel_workers} workers")
                print(f"Batch sizes: {[len(w) for w in windows_to_process]}")
                
                # Process all windows/batches in parallel (including remaining dialogues)
                self._process_windows_parallel(windows_to_process)
                
        except Exception as e:
            print(f"[Parallel Processing] Failed: {e}. Falling back to sequential processing...")
            # Fallback to sequential processing
            for window in windows_to_process:
                self.dialogue_buffer = window + self.dialogue_buffer
                self.process_window()

    def process_window(self):
        """
        Process current window dialogues - Core logic
        """
        if not self.dialogue_buffer:
            return

        # Extract window
        window = self.dialogue_buffer[:self.window_size]
        self.dialogue_buffer = self.dialogue_buffer[self.window_size:]

        print(f"\nProcessing window: {len(window)} dialogues (processed {self.processed_count} so far)")

        # Call LLM to generate memory entries
        entries = self._generate_memory_entries(window)

        # Store to database
        if entries:
            self.vector_store.add_entries(entries)
            self.previous_entries = entries  # Save as context
            self.processed_count += len(window)

        print(f"Generated {len(entries)} memory entries")

    def process_remaining(self):
        """
        Process remaining dialogues (fallback method, normally handled in parallel)
        """
        if self.dialogue_buffer:
            print(f"\nProcessing remaining dialogues: {len(self.dialogue_buffer)} (fallback mode)")
            entries = self._generate_memory_entries(self.dialogue_buffer)
            if entries:
                self.vector_store.add_entries(entries)
                self.processed_count += len(self.dialogue_buffer)
            self.dialogue_buffer = []
            print(f"Generated {len(entries)} memory entries")

    def _generate_memory_entries(self, dialogues: List[Dialogue]) -> List[MemoryEntry]:
        """
        De-linearization Transformation F_θ: W_t → {m_k}

        Paper Reference: Section 3.1 - Eq. (3)
        Applies composite transformation: F_θ = Φ_time ∘ Φ_coref ∘ Φ_extract

        Key requirements:
        1. Generate multiple Atomic Entries to cover all information
        2. Φ_coref: Force coreference resolution (no pronouns)
        3. Φ_time: Temporal anchoring (convert relative to absolute time)
        4. Reference previous window entries to avoid duplication
        """
        # Build dialogue text
        dialogue_text = "\n".join([str(d) for d in dialogues])
        dialogue_ids = [d.dialogue_id for d in dialogues]

        # Build context
        context = ""
        if self.previous_entries:
            context = "\n[Previous Window Memory Entries (for reference to avoid duplication)]\n"
            for entry in self.previous_entries[:3]:  # Only show first 3
                context += f"- {entry.lossless_restatement}\n"
        
        # For entity update features, also search for potentially related facts across ALL windows
        if any([self.enable_duplicate_detection, self.enable_contradiction_resolution, self.enable_refinement]):
            # Extract key entities/topics from current dialogues to search for related facts
            keywords = set()
            for d in dialogues:
                # Simple keyword extraction (could be improved with NLP)
                words = d.content.split()
                keywords.update([w for w in words if len(w) > 3 and w[0].isupper()])
            
            if keywords:
                # Search for related facts using keywords
                search_query = " ".join(list(keywords)[:5])  # Use top 5 keywords
                try:
                    related_facts = self.vector_store.semantic_search(search_query, top_k=5)
                    if related_facts and not context:
                        context = "\n[Related Facts from Previous Sessions]\n"
                        for entry in related_facts[:3]:
                            context += f"- {entry.lossless_restatement}\n"
                    elif related_facts:
                        context += "\n[Related Facts from Earlier Sessions]\n"
                        for entry in related_facts[:3]:
                            context += f"- {entry.lossless_restatement}\n"
                except Exception as e:
                    print(f"[Memory Builder] Warning: Failed to search related facts: {e}")

        # Build prompt
        prompt = self._build_extraction_prompt(dialogue_text, dialogue_ids, context)

        # Call LLM
        messages = [
            {
                "role": "system",
                "content": "You are a professional information extraction assistant, skilled at extracting structured, unambiguous information from conversations. You must output valid JSON format."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]

        # Retry up to 3 times if parsing fails
        max_retries = 3
        for attempt in range(max_retries):
            try:
                print(f"[Memory Builder] Calling LLM for extraction (attempt {attempt+1}/{max_retries})...")
                
                # Use JSON format if configured
                response_format = None
                if hasattr(config, 'USE_JSON_FORMAT') and config.USE_JSON_FORMAT:
                    response_format = {"type": "json_object"}

                response = self.llm_client.chat_completion(
                    messages,
                    temperature=0.1,
                    response_format=response_format
                )
                
                print(f"[Memory Builder] LLM response received ({len(response)} chars). Parsing...")

                # Parse response
                entries = self._parse_llm_response(response, dialogue_ids)
                print(f"[Memory Builder] Successfully parsed {len(entries)} entries")
                return entries

            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"Attempt {attempt + 1}/{max_retries} failed to parse LLM response: {e}")
                    print(f"Retrying...")
                else:
                    print(f"All {max_retries} attempts failed to parse LLM response: {e}")
                    print(f"Raw response: {response[:500] if 'response' in locals() else 'No response'}")
                    return []

    def _build_extraction_prompt(
        self,
        dialogue_text: str,
        dialogue_ids: List[int],
        context: str
    ) -> str:
        """
        Build LLM extraction prompt with entity update detection
        """
        # Get update features status - only activate if we have context to compare
        update_features_text = ""
        has_context = context and "Previous Window" in context
        
        if has_context and any([self.enable_duplicate_detection, self.enable_contradiction_resolution, 
                self.enable_refinement, self.enable_confidence_scoring]):
            features = []
            if self.enable_duplicate_detection:
                features.append("DUPLICATE detection")
            if self.enable_contradiction_resolution:
                features.append("CONTRADICTION detection")
            if self.enable_refinement:
                features.append("REFINEMENT detection")
            if self.enable_confidence_scoring:
                features.append("CONFIDENCE scoring")
            
            update_features_text = f"""
[IMPORTANT - Entity Update Detection Enabled]
The following features are enabled: {', '.join(features)}

For each fact extracted, analyze its relationship to previous facts shown in context:
- **NEW**: Completely new information not present before
- **DUPLICATE**: Same fact stated differently (high similarity ~90%+)
- **REFINEMENT**: More specific version of a general fact (e.g., "tech company" → "Google")
- **CONTRADICTION**: Directly conflicts with a previous fact
  * Keywords: "not...anymore", "changed my mind", "now prefer", "instead of", "actually"
  * Example: Previous="likes HDFC" + Current="SBI is now my favorite, not HDFC" → CONTRADICTION
- **AMPLIFICATION**: Strengthens or confirms an existing fact

⚠️  PAY SPECIAL ATTENTION to contradiction keywords:
   "not...anymore", "changed", "now", "actually", "instead", "rather than", "no longer"

Include these additional fields in output:
- "update_type": One of ["NEW", "DUPLICATE", "REFINEMENT", "CONTRADICTION", "AMPLIFICATION"]
- "relates_to": The previous fact this relates to (exact text from context, if applicable, otherwise null)
- "confidence": Confidence score 0.0-1.0 based on:
  * How explicitly stated (0.5 = "maybe", 1.0 = "definitely")
  * Strength of evidence in dialogue
  * Presence of hedging language ("might", "probably")
"""
        
        return f"""
Your task is to extract all valuable information from the following dialogues and convert them into structured memory entries.

{context}
{update_features_text}

[Current Window Dialogues]
{dialogue_text}

[Requirements]
1. **Complete Coverage**: Generate enough memory entries to ensure ALL information in the dialogues is captured
2. **Force Disambiguation**: Absolutely PROHIBIT using pronouns (he, she, it, they, this, that) and relative time (yesterday, today, last week, tomorrow)
3. **Lossless Information**: Each entry's lossless_restatement must be a complete, independent, understandable sentence
4. **Precise Extraction**:
   - keywords: Core keywords (names, places, entities, topic words)
   - timestamp: Absolute time in ISO 8601 format (if explicit time mentioned in dialogue)
   - location: Specific location name (if mentioned)
   - persons: All person names mentioned
   - entities: Companies, products, organizations, etc.
   - topic: The topic of this information

[Output Format]
Return a JSON array, each element is a memory entry:

```json
[
  {{
    "lossless_restatement": "Complete unambiguous restatement (must include all subjects, objects, time, location, etc.)",
    "keywords": ["keyword1", "keyword2", ...],
    "timestamp": "YYYY-MM-DDTHH:MM:SS or null",
    "location": "location name or null",
    "persons": ["name1", "name2", ...],
    "entities": ["entity1", "entity2", ...],
    "topic": "topic phrase",
    "update_type": "NEW",
    "relates_to": null,
    "confidence": 1.0
  }},
  ...
]
```

[Example]
Dialogues:
[2025-11-15T14:30:00] Alice: Bob, let's meet at Starbucks tomorrow at 2pm to discuss the new product
[2025-11-15T14:31:00] Bob: Okay, I'll prepare the materials

Previous Context: "Alice is considering meeting locations for product discussions."

Output:
```json
[
  {{
    "lossless_restatement": "Alice suggested at 2025-11-15T14:30:00 to meet with Bob at Starbucks on 2025-11-16T14:00:00 to discuss the new product.",
    "keywords": ["Alice", "Bob", "Starbucks", "new product", "meeting"],
    "timestamp": "2025-11-16T14:00:00",
    "location": "Starbucks",
    "persons": ["Alice", "Bob"],
    "entities": ["new product"],
    "topic": "Product discussion meeting arrangement",
    "update_type": "REFINEMENT",
    "relates_to": "Alice is considering meeting locations",
    "confidence": 0.95
  }},
  {{
    "lossless_restatement": "Bob agreed to attend the meeting and committed to prepare relevant materials.",
    "keywords": ["Bob", "prepare materials", "agree"],
    "timestamp": null,
    "location": null,
    "persons": ["Bob"],
    "entities": [],
    "topic": "Meeting preparation confirmation",
    "update_type": "NEW",
    "relates_to": null,
    "confidence": 1.0
  }}
]
```

Now process the above dialogues. Return ONLY the JSON array, no other explanations.
"""

    def _parse_llm_response(
        self,
        response: str,
        dialogue_ids: List[int]
    ) -> List[MemoryEntry]:
        """
        Parse LLM response to MemoryEntry list with update handling
        """
        from datetime import datetime
        
        # Extract JSON
        data = self.llm_client.extract_json(response)

        # Handle both array and object with array inside
        if isinstance(data, dict):
            # Check if it's wrapped in a key like "memory_entries" or "entries"
            for key in ["memory_entries", "entries", "results", "data"]:
                if key in data and isinstance(data[key], list):
                    data = data[key]
                    break
            else:
                # If still a dict, raise error
                raise ValueError(f"Expected JSON array but got dict without array field. Keys: {list(data.keys())}")

        if not isinstance(data, list):
            raise ValueError(f"Expected JSON array but got: {type(data)}")

        entries = []
        now = datetime.now().isoformat()
        
        for item in data:
            try:
                # Get update metadata (with safe defaults)
                update_type = item.get("update_type", "NEW")
                confidence = float(item.get("confidence", 1.0))
                relates_to = item.get("relates_to")
                
                # Filter by confidence threshold
                if self.enable_confidence_scoring and confidence < self.min_confidence:
                    print(f"[Entity Update] Skipping low-confidence fact: {item['lossless_restatement'][:50]}... (confidence: {confidence})")
                    continue
                
                # Create MemoryEntry with new fields
                entry = MemoryEntry(
                    lossless_restatement=item["lossless_restatement"],
                    keywords=item.get("keywords", []),
                    timestamp=item.get("timestamp"),
                    location=item.get("location"),
                    persons=item.get("persons", []),
                    entities=item.get("entities", []),
                    topic=item.get("topic"),
                    update_type=update_type,
                    confidence=confidence,
                    created_at=now,
                    updated_at=now,
                    is_active=True,
                    version=1
                )
                
                # Handle duplicates if enabled
                if self.enable_duplicate_detection and update_type == "DUPLICATE":
                    print(f"[Entity Update] Detected DUPLICATE: {entry.lossless_restatement[:60]}...")
                    # Skip adding duplicate
                    continue
                
                # Handle contradictions if enabled
                if self.enable_contradiction_resolution and update_type == "CONTRADICTION":
                    print(f"[Entity Update] Detected CONTRADICTION: {entry.lossless_restatement[:60]}...")
                    # Try to find and supersede the old contradicting fact
                    self._handle_contradiction(entry, relates_to)
                
                # Handle refinements if enabled
                if self.enable_refinement and update_type == "REFINEMENT":
                    print(f"[Entity Update] Detected REFINEMENT: {entry.lossless_restatement[:60]}...")
                    # Try to update the general fact with more specific info
                    self._handle_refinement(entry, relates_to)
                
                entries.append(entry)
            except Exception as e:
                print(f"[Entity Update] Warning: Failed to parse entry: {e}")
                print(f"  Item keys: {list(item.keys())}")
                continue

        return entries
    
    def _process_windows_parallel(self, windows: List[List[Dialogue]]):
        """
        Process multiple windows in parallel using ThreadPoolExecutor
        """
        all_entries = []
        
        # Use ThreadPoolExecutor for parallel processing
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_parallel_workers) as executor:
            # Submit all window processing tasks
            future_to_window = {}
            for i, window in enumerate(windows):
                dialogue_ids = [d.dialogue_id for d in window]
                future = executor.submit(self._generate_memory_entries_worker, window, dialogue_ids, i+1)
                future_to_window[future] = (window, i+1)
            
            # Collect results as they complete
            for future in concurrent.futures.as_completed(future_to_window):
                window, window_num = future_to_window[future]
                try:
                    entries = future.result()
                    all_entries.extend(entries)
                    print(f"[Parallel Processing] Window {window_num} completed: {len(entries)} entries")
                except Exception as e:
                    print(f"[Parallel Processing] Window {window_num} failed: {e}")
        
        # Store all entries to database in batch
        if all_entries:
            print(f"\n[Parallel Processing] Storing {len(all_entries)} entries to database...")
            self.vector_store.add_entries(all_entries)
            self.processed_count += sum(len(window) for window in windows)
            
            # Update previous entries (use last window's entries for context)
            if all_entries:
                self.previous_entries = all_entries[-10:]  # Keep last 10 entries for context
        
        print(f"[Parallel Processing] Completed processing {len(windows)} windows")
    
    def _generate_memory_entries_worker(self, window: List[Dialogue], dialogue_ids: List[int], window_num: int) -> List[MemoryEntry]:
        """
        Worker function for parallel processing of a single batch (full window or remaining dialogues)
        """
        batch_size = len(window)
        batch_type = "full window" if batch_size == self.window_size else f"remaining batch"
        print(f"[Worker {window_num}] Processing {batch_type} with {batch_size} dialogues")
        
        # Build dialogue text
        dialogue_text = "\n".join([str(d) for d in window])
        
        # Build context (shared across all workers - this is fine for parallel processing)
        context = ""
        if self.previous_entries:
            context = "\n[Previous Window Memory Entries (for reference to avoid duplication)]\n"
            for entry in self.previous_entries[:3]:  # Only show first 3
                context += f"- {entry.lossless_restatement}\n"

        # Build prompt
        prompt = self._build_extraction_prompt(dialogue_text, dialogue_ids, context)

        # Call LLM
        messages = [
            {
                "role": "system",
                "content": "You are a professional information extraction assistant, skilled at extracting structured, unambiguous information from conversations. You must output valid JSON format."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]

        # Retry up to 3 times if parsing fails
        max_retries = 3
        for attempt in range(max_retries):
            try:
                print(f"[Worker {window_num}] Calling LLM (attempt {attempt+1}/{max_retries})...")
                
                # Use JSON format if configured
                response_format = None
                if hasattr(config, 'USE_JSON_FORMAT') and config.USE_JSON_FORMAT:
                    response_format = {"type": "json_object"}

                response = self.llm_client.chat_completion(
                    messages,
                    temperature=0.1,
                    response_format=response_format
                )
                
                print(f"[Worker {window_num}] LLM response received ({len(response)} chars). Parsing...")

                # Parse response
                entries = self._parse_llm_response(response, dialogue_ids)
                print(f"[Worker {window_num}] Generated {len(entries)} entries")
                return entries

            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"[Worker {window_num}] Attempt {attempt + 1}/{max_retries} failed: {e}. Retrying...")
                else:
                    print(f"[Worker {window_num}] All {max_retries} attempts failed: {e}")
                    return []
    
    # ============================================================================
    # Entity Update Handlers
    # ============================================================================
    
    def _handle_contradiction(self, new_entry: MemoryEntry, relates_to_text: Optional[str]):
        """
        Handle contradicting facts by finding and marking old entries as superseded.
        
        Args:
            new_entry: The new contradicting entry
            relates_to_text: Description of what this contradicts (from LLM)
        """
        if not relates_to_text:
            print(f"[Contradiction] No relates_to provided, searching by similarity...")
            # Find similar entries by semantic search
            similar = self.vector_store.find_similar_entries(new_entry, threshold=0.70, top_k=5)
        else:
            # Search for entries matching the relates_to description
            print(f"[Contradiction] Searching for: '{relates_to_text[:60]}...'")
            similar = []
            all_entries = self.vector_store.get_all_entries()
            for entry in all_entries:
                if relates_to_text.lower() in entry.lossless_restatement.lower():
                    similar.append((entry, 0.9))  # High confidence match
        
        if similar:
            # Mark the first (most similar) entry as superseded
            old_entry, score = similar[0]
            print(f"[Contradiction] Found conflicting entry (score: {score:.2f})")
            print(f"  OLD: {old_entry.lossless_restatement[:70]}...")
            print(f"  NEW: {new_entry.lossless_restatement[:70]}...")
            
            # Link entries
            new_entry.supersedes = old_entry.entry_id
            
            # Mark old as inactive
            success = self.vector_store.mark_as_outdated(old_entry.entry_id, new_entry.entry_id)
            if success:
                print(f"[Contradiction] ✓ Old entry marked as outdated")
            else:
                print(f"[Contradiction] ✗ Failed to mark old entry as outdated")
        else:
            print(f"[Contradiction] No matching old entry found to supersede")
    
    def _handle_refinement(self, new_entry: MemoryEntry, relates_to_text: Optional[str]):
        """
        Handle refinements by updating general facts with more specific information.
        
        Args:
            new_entry: The more specific entry
            relates_to_text: Description of the general fact being refined
        """
        if not relates_to_text:
            return
        
        print(f"[Refinement] Searching for general fact: '{relates_to_text[:60]}...'")
        
        # Search for the general fact
        similar = []
        all_entries = self.vector_store.get_all_entries()
        for entry in all_entries:
            if relates_to_text.lower() in entry.lossless_restatement.lower():
                similar.append((entry, 0.9))
        
        if similar:
            old_entry, score = similar[0]
            print(f"[Refinement] Found general fact to refine (score: {score:.2f})")
            print(f"  GENERAL: {old_entry.lossless_restatement[:70]}...")
            print(f"  SPECIFIC: {new_entry.lossless_restatement[:70]}...")
            
            # Update the old entry with new specific information
            old_entry.lossless_restatement = new_entry.lossless_restatement
            old_entry.keywords = list(set(old_entry.keywords + new_entry.keywords))
            old_entry.confidence = max(old_entry.confidence, new_entry.confidence)
            old_entry.version += 1
            old_entry.updated_at = new_entry.created_at
            
            success = self.vector_store.update_entry(old_entry.entry_id, old_entry)
            if success:
                print(f"[Refinement] ✓ Entry refined and updated")
            else:
                print(f"[Refinement] ✗ Failed to update entry")
        else:
            print(f"[Refinement] No matching general fact found, will add as new entry")
