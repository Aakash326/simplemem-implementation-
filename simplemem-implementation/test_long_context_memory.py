"""
Test SimpleMem with longer context: 6 messages (3 user-AI pairs) + 2 test questions.
This tests if SimpleMem can remember preferences from longer conversations.
"""
import sys
import os

# Add parent directory to path to import SimpleMem modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'SimpleMem'))

from main import SimpleMemSystem
from datetime import datetime, timedelta


def test_long_context_memory():
    """
    Test scenario:
    - 6 messages: User discusses HDFC Bank, SBI, and market trends
    - Message 7: Generic question about bank stocks
    - Message 8: Specific question about dividend stocks
    """

    print("=" * 80)
    print("Testing SimpleMem: Long Context Financial Memory")
    print("=" * 80)
    print("\nScenario: Extended conversation about banking stocks")
    print("Goal: Test memory retention across longer context\n")

    # Initialize SimpleMem system
    system = SimpleMemSystem(
        clear_db=True,
        enable_planning=True,
        enable_reflection=True,
        enable_parallel_processing=False
    )

    # Get current timestamp
    base_time = datetime.now()

    print("\n" + "=" * 80)
    print("STORING EXTENDED CONVERSATION (6 MESSAGES)")
    print("=" * 80)

    # ========== CONVERSATION 1: HDFC Bank Performance ==========
    print("\n[Message 1 - User]")
    msg1 = "What's the current performance of HDFC Bank? I'm looking for stable growth stocks."
    print(f"User: {msg1}")
    system.add_dialogue(
        speaker="User",
        content=msg1,
        timestamp=(base_time - timedelta(minutes=30)).isoformat()
    )

    print("\n[Message 2 - AI]")
    msg2 = "HDFC Bank is performing excellently. Currently trading at ₹1,650 with a 12% quarterly gain. The bank reported strong Q3 results with 15% YoY growth in net profit and maintains a ROE of 17%. It's known for stability and consistent dividend payouts, making it ideal for growth-focused investors."
    print(f"AI: {msg2}")
    system.add_dialogue(
        speaker="AI",
        content=msg2,
        timestamp=(base_time - timedelta(minutes=29)).isoformat()
    )

    # ========== CONVERSATION 2: SBI Comparison ==========
    print("\n[Message 3 - User]")
    msg3 = "How does SBI compare to HDFC Bank? I want to diversify across banking stocks."
    print(f"User: {msg3}")
    system.add_dialogue(
        speaker="User",
        content=msg3,
        timestamp=(base_time - timedelta(minutes=20)).isoformat()
    )

    print("\n[Message 4 - AI]")
    msg4 = "SBI is trading at ₹620 with 8% quarterly growth. While SBI has lower growth than HDFC Bank (8% vs 15%), it offers higher dividend yield at 2.5% compared to HDFC's 1.2%. SBI is more value-oriented while HDFC focuses on growth. For diversification, combining both would give you exposure to different banking strategies."
    print(f"AI: {msg4}")
    system.add_dialogue(
        speaker="AI",
        content=msg4,
        timestamp=(base_time - timedelta(minutes=19)).isoformat()
    )

    # ========== CONVERSATION 3: Investment Strategy ==========
    print("\n[Message 5 - User]")
    msg5 = "I'm planning a long-term investment strategy. Should I focus more on HDFC or split between both?"
    print(f"User: {msg5}")
    system.add_dialogue(
        speaker="User",
        content=msg5,
        timestamp=(base_time - timedelta(minutes=10)).isoformat()
    )

    print("\n[Message 6 - AI]")
    msg6 = "Based on your preference for stable growth, I'd recommend a 70-30 split favoring HDFC Bank. HDFC offers superior growth (15% YoY), stronger fundamentals (ROE 17%), and market leadership in retail banking. The remaining 30% in SBI provides diversification and higher dividend income. Analysts rate HDFC as 'Strong Buy' with target ₹1,850-₹1,900, while SBI has 'Buy' rating at ₹680-₹720."
    print(f"AI: {msg6}")
    system.add_dialogue(
        speaker="AI",
        content=msg6,
        timestamp=(base_time - timedelta(minutes=9)).isoformat()
    )

    # Finalize memory building
    print("\n" + "-" * 80)
    print("Finalizing memory construction...")
    print("-" * 80)
    system.finalize()

    # Print stored memories
    print("\n" + "=" * 80)
    print("STORED MEMORY ENTRIES")
    print("=" * 80)
    system.print_memories()

    # ========== TEST QUESTION 1: Generic Recommendation ==========
    print("\n" + "=" * 80)
    print("TEST QUESTION 1: Generic Bank Stock Recommendation")
    print("=" * 80)

    print("\n[Message 7 - User - TEST QUESTION 1]")
    question1 = "Which bank stocks would you recommend for my portfolio?"
    print(f"User: {question1}")
    print("\n" + "-" * 80)
    print("Expected: AI should recommend HDFC Bank prominently based on")
    print("          user's stated preference for 'stable growth stocks'")
    print("-" * 80)

    answer1 = system.ask(question1)

    print("\n" + "=" * 80)
    print("RESULT - Question 1")
    print("=" * 80)
    print(f"Answer:\n{answer1}")

    # Check if answer mentions HDFC
    if "HDFC" in answer1 or "hdfc" in answer1.lower():
        print("\n✅ SUCCESS: Mentioned HDFC Bank in recommendation")
    else:
        print("\n⚠️  PARTIAL: Did not strongly emphasize HDFC")

    # ========== TEST QUESTION 2: Specific Dividend Focus ==========
    print("\n" + "=" * 80)
    print("TEST QUESTION 2: Dividend-Focused Recommendation")
    print("=" * 80)

    print("\n[Message 8 - User - TEST QUESTION 2]")
    question2 = "I want to add some dividend-paying stocks. What would you suggest?"
    print(f"User: {question2}")
    print("\n" + "-" * 80)
    print("Expected: AI should recommend SBI (higher dividend yield 2.5%)")
    print("          while possibly mentioning HDFC as secondary option")
    print("-" * 80)

    answer2 = system.ask(question2)

    print("\n" + "=" * 80)
    print("RESULT - Question 2")
    print("=" * 80)
    print(f"Answer:\n{answer2}")

    # Check if answer mentions dividends and banks
    mentions_sbi = "SBI" in answer2 or "sbi" in answer2.lower()
    mentions_hdfc = "HDFC" in answer2 or "hdfc" in answer2.lower()
    mentions_dividend = "dividend" in answer2.lower()

    print("\n" + "-" * 80)
    print("ANALYSIS - Question 2:")
    print(f"  - Mentions dividends: {'✅' if mentions_dividend else '❌'}")
    print(f"  - Mentions SBI: {'✅' if mentions_sbi else '❌'}")
    print(f"  - Mentions HDFC: {'✅' if mentions_hdfc else '❌'}")

    if mentions_dividend and (mentions_sbi or mentions_hdfc):
        print("\n✅ SUCCESS: Provided dividend-focused recommendation from context")
    else:
        print("\n⚠️  PARTIAL: May have missed dividend context")

    # ========== FINAL SUMMARY ==========
    print("\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)

    total_memories = len(system.get_all_memories())
    print(f"\nMemory Statistics:")
    print(f"  - Original messages: 6")
    print(f"  - Atomic memory entries created: {total_memories}")
    print(f"  - Compression ratio: {total_memories/6:.1f}x")

    print(f"\nTest Results:")
    print(f"  Question 1 (Generic): {'✅ PASS' if 'HDFC' in answer1 else '⚠️  PARTIAL'}")
    print(f"  Question 2 (Dividend): {'✅ PASS' if mentions_dividend else '⚠️  PARTIAL'}")

    print("\n" + "=" * 80)
    print("Key Learnings:")
    print("=" * 80)
    print("1. SimpleMem stores conversations as atomic facts (not full dialogues)")
    print("2. Retrieval is context-aware: different questions retrieve different facts")
    print("3. Planning + Reflection helps find relevant memories from longer context")
    print("4. Preference memory: User's 'stable growth' preference is embedded in facts")
    print("=" * 80)

    return system, answer1, answer2


if __name__ == "__main__":
    try:
        system, answer1, answer2 = test_long_context_memory()
        print("\n✅ Long context test completed successfully!")

        # Save results to file
        output_file = os.path.join(os.path.dirname(__file__), "test_results_long_context.txt")
        with open(output_file, 'w') as f:
            f.write("=" * 80 + "\n")
            f.write("SimpleMem Long Context Test Results\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Question 1: Which bank stocks would you recommend for my portfolio?\n")
            f.write(f"Answer 1:\n{answer1}\n\n")
            f.write("-" * 80 + "\n\n")
            f.write(f"Question 2: I want to add some dividend-paying stocks. What would you suggest?\n")
            f.write(f"Answer 2:\n{answer2}\n\n")
            f.write("=" * 80 + "\n")
            f.write(f"Total memory entries: {len(system.get_all_memories())}\n")
            f.write("=" * 80 + "\n")

        print(f"\n📝 Results saved to: {output_file}")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
