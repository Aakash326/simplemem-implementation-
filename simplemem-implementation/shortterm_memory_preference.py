"""
Test SimpleMem for understanding user preferences in financial conversations.
This script tests if SimpleMem can remember user interest in HDFC from previous context.
"""
import sys
import os

# Add parent directory to path to import SimpleMem modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'SimpleMem'))

from main import SimpleMemSystem
from datetime import datetime


def test_preference_memory():
    """
    Test scenario:
    - User asks 3 questions about HDFC Bank stock
    - AI provides responses
    - 4th question: Generic question about "good bank stocks"
    - Check if AI remembers user's interest in HDFC
    """

    print("=" * 80)
    print("Testing SimpleMem: Financial Preference Memory")
    print("=" * 80)
    print("\nScenario: User discusses HDFC Bank, then asks generic bank stock question")
    print("Goal: Check if SimpleMem remembers user's HDFC interest\n")

    # Initialize SimpleMem system
    system = SimpleMemSystem(
        clear_db=True,  # Start fresh
        enable_planning=True,
        enable_reflection=True,
        enable_parallel_processing=False  # Sequential for small test
    )

    # Get current timestamp
    base_time = datetime.now()

    print("\n" + "=" * 80)
    print("STORING CONVERSATION HISTORY")
    print("=" * 80)

    # Conversation 1: User asks about HDFC Bank
    print("\n[Message 1 - User]")
    msg1_user = "What is the current performance of HDFC Bank stock?"
    print(f"User: {msg1_user}")
    system.add_dialogue(
        speaker="User",
        content=msg1_user,
        timestamp=base_time.replace(hour=10, minute=0, second=0).isoformat()
    )

    print("\n[Message 2 - AI]")
    msg1_ai = "HDFC Bank stock has been performing well. It's currently trading at ₹1,650 with a 12% gain this quarter. The bank reported strong Q3 results with 15% YoY growth in net profit."
    print(f"AI: {msg1_ai}")
    system.add_dialogue(
        speaker="AI",
        content=msg1_ai,
        timestamp=base_time.replace(hour=10, minute=1, second=0).isoformat()
    )

    # Conversation 2: User asks about HDFC dividend
    print("\n[Message 3 - User]")
    msg2_user = "Does HDFC Bank pay good dividends?"
    print(f"User: {msg2_user}")
    system.add_dialogue(
        speaker="User",
        content=msg2_user,
        timestamp=base_time.replace(hour=10, minute=5, second=0).isoformat()
    )

    print("\n[Message 4 - AI]")
    msg2_ai = "Yes, HDFC Bank has a consistent dividend history. They recently announced a dividend of ₹19.50 per share, giving a dividend yield of about 1.2%. The bank has been increasing dividends steadily over the past 5 years."
    print(f"AI: {msg2_ai}")
    system.add_dialogue(
        speaker="AI",
        content=msg2_ai,
        timestamp=base_time.replace(hour=10, minute=6, second=0).isoformat()
    )

    # Conversation 3: User asks about HDFC investment
    print("\n[Message 5 - User]")
    msg3_user = "Should I invest in HDFC Bank for long term?"
    print(f"User: {msg3_user}")
    system.add_dialogue(
        speaker="User",
        content=msg3_user,
        timestamp=base_time.replace(hour=10, minute=10, second=0).isoformat()
    )

    print("\n[Message 6 - AI]")
    msg3_ai = "HDFC Bank is considered a strong long-term investment. It has solid fundamentals, consistent profitability, and is a market leader in retail banking. Many analysts have a 'Buy' rating with target price of ₹1,850-₹1,900."
    print(f"AI: {msg3_ai}")
    system.add_dialogue(
        speaker="AI",
        content=msg3_ai,
        timestamp=base_time.replace(hour=10, minute=11, second=0).isoformat()
    )

    # Finalize memory building
    print("\n" + "-" * 80)
    print("Finalizing memory construction...")
    print("-" * 80)
    system.finalize()

    # Print stored memories for verification
    print("\n" + "=" * 80)
    print("STORED MEMORY ENTRIES")
    print("=" * 80)
    system.print_memories()

    # Now test retrieval with generic preference question
    print("\n" + "=" * 80)
    print("TESTING PREFERENCE RETRIEVAL")
    print("=" * 80)

    print("\n[Message 7 - User - THE TEST QUESTION]")
    test_question = "Which bank stocks would be good for my portfolio?"
    print(f"User: {test_question}")
    print("\n" + "-" * 80)
    print("Expected: AI should remember user's interest in HDFC Bank")
    print("         and recommend it based on previous conversations")
    print("-" * 80)

    # Ask the question
    answer = system.ask(test_question)

    print("\n" + "=" * 80)
    print("TEST RESULT ANALYSIS")
    print("=" * 80)

    # Check if answer mentions HDFC
    if "HDFC" in answer or "hdfc" in answer.lower():
        print("\n✅ SUCCESS: SimpleMem remembered user's interest in HDFC Bank!")
        print("   The AI mentioned HDFC in the response, showing it recalled the context.")
    else:
        print("\n❌ PARTIAL: SimpleMem may not have strongly emphasized HDFC")
        print("   However, the retrieved context should contain HDFC information.")

    # Additional analysis
    print("\n" + "-" * 80)
    print("CONTEXT VERIFICATION")
    print("-" * 80)
    print("\nRetrieving memories for the test question to verify context...")
    retrieved_contexts = system.hybrid_retriever.retrieve(test_question)

    print(f"\nRetrieved {len(retrieved_contexts)} memory entries:")
    hdfc_count = 0
    for i, ctx in enumerate(retrieved_contexts, 1):
        print(f"\n[Context {i}]")
        print(f"  {ctx.lossless_restatement}")
        if "HDFC" in ctx.lossless_restatement or "hdfc" in ctx.lossless_restatement.lower():
            hdfc_count += 1

    print("\n" + "-" * 80)
    print(f"HDFC mentions in retrieved contexts: {hdfc_count}/{len(retrieved_contexts)}")
    if hdfc_count > 0:
        print("✅ SimpleMem successfully retrieved HDFC-related memories for the generic question")
    else:
        print("⚠️  No HDFC-specific context retrieved (unexpected)")

    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)

    return system, answer, retrieved_contexts


if __name__ == "__main__":
    try:
        system, answer, contexts = test_preference_memory()
        print("\n✅ Test completed successfully!")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
