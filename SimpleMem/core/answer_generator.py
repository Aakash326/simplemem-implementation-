"""
Answer Generator - Final synthesis from retrieved atomic contexts

Paper Reference: Section 3.3 - Reconstructive Synthesis (Read Path)
Generates answers from the final context C_final synthesized by query-aware retrieval
"""
from typing import List
from models.memory_entry import MemoryEntry
from utils.llm_client import LLMClient
import config


class AnswerGenerator:
    """
    Answer Generator - Reconstructive Synthesis from Atomic Contexts

    Paper Reference: Section 3.3 - Eq. (10)
    Synthesizes final answer from pruned, query-specific context:
    C_final = ⊕_{m ∈ Top-k_dyn(S)} [t_m: Content(m)]

    Features:
    1. Receive query and retrieved atomic entries
    2. Generate answers from disambiguated, self-contained facts
    3. Ensure accuracy through atomic context independence
    """
    def __init__(self, llm_client: LLMClient, system_prompt: str = None):
        self.llm_client = llm_client
        self.system_prompt = system_prompt or "You are a professional Q&A assistant. Extract concise answers from context. You must output valid JSON format."

    def generate_answer(self, query: str, contexts: List[MemoryEntry]) -> str:
        """
        Generate answer

        Args:
        - query: User question
        - contexts: List of retrieved relevant MemoryEntry

        Returns:
        - Generated answer (concise phrase)
        """
        if not contexts:
            return "No relevant information found"

        # Build context string
        context_str = self._format_contexts(contexts)

        # Analyze user preferences from contexts
        preference_analysis = self._analyze_preferences(contexts)

        # Build prompt with preference analysis
        prompt = self._build_answer_prompt(query, context_str, preference_analysis)

        # Call LLM to generate answer
        messages = [
            {
                "role": "system",
                "content": self.system_prompt
            },
            {
                "role": "user",
                "content": prompt
            }
        ]

        # Retry up to 3 times
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Use JSON format if configured
                response_format = None
                if hasattr(config, 'USE_JSON_FORMAT') and config.USE_JSON_FORMAT:
                    response_format = {"type": "json_object"}

                response = self.llm_client.chat_completion(
                    messages,
                    temperature=0.1,
                    response_format=response_format
                )

                # Parse JSON response
                result = self.llm_client.extract_json(response)
                # Return the answer from JSON
                return result.get("answer", response.strip())

            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"Answer generation attempt {attempt + 1}/{max_retries} failed: {e}. Retrying...")
                else:
                    print(f"Warning: Failed to parse JSON response after {max_retries} attempts: {e}")
                    # Fallback to raw response
                    if 'response' in locals():
                        return response.strip()
                    else:
                        return "Failed to generate answer"

    def _analyze_preferences(self, contexts: List[MemoryEntry]) -> dict:
        """
        Analyze user preferences from conversation history
        Returns entity frequency and preference insights
        """
        if not contexts:
            return {"has_preferences": False, "top_entities": [], "preference_note": ""}

        # Count entity mentions across all contexts
        entity_counts = {}
        for entry in contexts:
            if entry.entities:
                for entity in entry.entities:
                    entity_counts[entity] = entity_counts.get(entity, 0) + 1

        # Sort by frequency
        sorted_entities = sorted(entity_counts.items(), key=lambda x: x[1], reverse=True)

        # Get top entities (those with significant mentions)
        top_entities = [(entity, count) for entity, count in sorted_entities if count >= 2]

        if not top_entities:
            return {"has_preferences": False, "top_entities": [], "preference_note": ""}

        # Build preference note for prompt
        preference_note = "Based on the user's conversation history:\n"
        for entity, count in top_entities[:3]:  # Top 3 most discussed
            preference_note += f"   - {entity}: mentioned {count} times in their discussions\n"

        return {
            "has_preferences": True,
            "top_entities": top_entities,
            "preference_note": preference_note.strip()
        }

    def _format_contexts(self, contexts: List[MemoryEntry]) -> str:
        """
        Format contexts to readable text
        """
        formatted = []
        for i, entry in enumerate(contexts, 1):
            parts = [f"[Context {i}]"]
            parts.append(f"Content: {entry.lossless_restatement}")

            if entry.timestamp:
                parts.append(f"Time: {entry.timestamp}")

            if entry.location:
                parts.append(f"Location: {entry.location}")

            if entry.persons:
                parts.append(f"Persons: {', '.join(entry.persons)}")

            if entry.entities:
                parts.append(f"Related Entities: {', '.join(entry.entities)}")

            if entry.topic:
                parts.append(f"Topic: {entry.topic}")

            formatted.append("\n".join(parts))

        return "\n\n".join(formatted)

    def _build_answer_prompt(self, query: str, context_str: str, preference_analysis: dict = None) -> str:
        """
        Build answer generation prompt with preference awareness
        """
        # Check if context is empty or minimal
        has_substantial_context = context_str and len(context_str.strip()) > 50

        context_instruction = ""
        preference_instruction = ""

        if has_substantial_context:
            context_instruction = """
3. Answer Strategy:
   - PRIMARY: Base your answer on the provided context from conversation history
   - Reference specific facts, preferences, or discussions from the context
   - Provide personalized insights based on what you know about the user
   - If context is insufficient, you may supplement with general knowledge but clearly indicate this"""
        else:
            context_instruction = """
3. Answer Strategy:
   - The context is empty or minimal - the topic hasn't been discussed in previous conversations
   - Use your general knowledge to provide a helpful, informative answer
   - Clearly acknowledge this is general information, not based on prior discussions
   - Provide factual, educational content appropriate to the question
   - Example: "While we haven't discussed [X] previously, I can provide general information about it...\""""

        # Add preference-based recommendation instruction
        if preference_analysis and preference_analysis.get("has_preferences"):
            top_entities = preference_analysis.get("top_entities", [])
            if top_entities:
                entities_str = ", ".join([f"{entity} ({count} mentions)" for entity, count in top_entities[:3]])
                preference_instruction = f"""
4. Preference-Based Personalization (IMPORTANT):
   - The user has shown strong interest in these entities: {entities_str}
   - After answering the main question, ADD a personalized recommendation line
   - If the question is about a different entity/topic, suggest their preferred entities as alternatives
   - Example formats:
     * "Based on your extensive discussions about HDFC Bank, it could also be a great fit for your needs."
     * "Given your interest in Tesla, you might also want to consider it for this purpose."
     * "Since you've been researching HDFC Bank, it may align well with what you're looking for."
   - Make this recommendation natural and contextually relevant
   - Only add this if it makes sense for the question type (recommendations, comparisons, choices)
   - Do NOT add preference line for pure factual questions (when, where, who)"""

        return f"""
Answer the user's question using the approach described below.

User Question: {query}

Relevant Context from Conversation History:
{context_str if context_str else "[No relevant context found - topic not previously discussed]"}

Requirements:
1. First, think through the reasoning process
2. Provide a comprehensive answer that:
   - For factual questions (when, where, who): Give clear, complete sentence
   - For recommendation/opinion questions (should I, which, what's good): Give detailed explanation with supporting facts
   - For preference questions: Always provide COMPLETE SENTENCE explaining the preference with context
   - NEVER give single-word or phrase-only answers - always use full sentences
{context_instruction}
{preference_instruction}
5. All dates in the response must be formatted as 'DD Month YYYY' but you can output more or less details if needed
6. Return your response in JSON format
7. The answer field MUST contain at least one complete sentence with subject, verb, and explanation

Output Format:
```json
{{
  "reasoning": "Brief explanation of your thought process",
  "answer": "Your answer (concise for factual, detailed for recommendations)"
}}
```

Example 1 (Factual):
Question: "When will they meet?"
Context: "Alice suggested meeting Bob at 2025-11-16T14:00:00..."
Output:
```json
{{
  "reasoning": "The context explicitly states the meeting time",
  "answer": "They will meet on 16 November 2025 at 2:00 PM."
}}
```

Example 2 (Preference):
Question: "What is my favorite bank?"
Context: "User stated HDFC Bank is their favorite bank. User has been HDFC customer for 10 years..."
Output:
```json
{{
  "reasoning": "The user explicitly stated HDFC Bank as their favorite and mentioned being a long-term customer",
  "answer": "Your favorite bank is HDFC Bank. You mentioned that you've been their customer for 10 years and trust them completely."
}}
```

Example 3 (Recommendation):
Question: "Which stocks would be good for my portfolio?"
Context: "User asked about Tesla stock performance. Tesla is trading at $250 with 15% gain..."
Output:
```json
{{
  "reasoning": "Based on the conversation history, the user has shown interest in Tesla. The context shows Tesla has strong performance with 15% gains and positive analyst ratings.",
  "answer": "Based on your previous interest, Tesla would be a good choice for your portfolio. It's currently trading at $250 with a 15% quarterly gain and has strong fundamentals that align with your investment focus."
}}
```

Now answer the question. Return ONLY the JSON, no other text.
"""
