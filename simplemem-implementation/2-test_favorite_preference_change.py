"""
Test SimpleMem with Preference Evolution - Favorite Bank Changes

Session 1: 3 message pairs - User declares HDFC as favorite
Session 2: 3 message pairs - User starts liking SBI, becoming favorite too
Session 3: 3 message pairs - General banking discussions
Session 4: TEST QUERY - "What is my favorite bank?"

This tests SimpleMem's ability to:
1. Track preference changes over time
2. Handle evolving user preferences (single favorite → multiple favorites)
3. Provide preference-based recommendations
4. Synthesize information from multiple sessions
"""
import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path to import SimpleMem modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'SimpleMem'))

from main import SimpleMemSystem


def test_favorite_preference_change():
    """
    Test with preference evolution: HDFC favorite → HDFC + SBI both favorites
    """

    print("=" * 90)
    print(" " * 20 + "SIMPLEMEM FAVORITE PREFERENCE CHANGE TEST")
    print("=" * 90)
    print("\n📊 Test Structure:")
    print("   • Session 1: 3 message pairs - HDFC declared as favorite")
    print("   • Session 2: 3 message pairs - SBI also becoming favorite")
    print("   • Session 3: 3 message pairs - General banking discussions")
    print("   • Session 4: TEST QUERY - 'What is my favorite bank?'")
    print("\n🎯 Goal: Test preference tracking and evolution over time")
    print("         System should recognize BOTH banks as favorites based on conversation history")
    print("=" * 90)

    # Define financial advisor system prompt
    financial_advisor_prompt = """You are an expert financial advisor AI assistant with comprehensive knowledge of banking, investments, and financial markets in India and globally.

Your role and capabilities:
- Provide personalized financial advice using BOTH:
  1. Conversation history from memory (user's specific preferences, past discussions)
  2. Your general financial knowledge (bank information, market data, investment products)
- Track and understand preference changes over time
- Recognize when users have multiple preferences or evolving opinions

Response strategy:
1. **If context IS provided**: Base your response primarily on the user's conversation history
   - Reference their preferences, previous discussions, and specific situation
   - Acknowledge preference changes or evolution if relevant
   - Provide personalized recommendations based on what you know about them

2. **If context is NOT provided or minimal**: Use your general financial knowledge
   - Provide factual, educational information about banks, products, markets
   - Give balanced, objective advice based on standard financial principles

Response guidelines:
- Be professional, clear, and educational
- Provide detailed explanations with supporting facts
- Use complete sentences and avoid single-word answers
- Format financial data clearly (rates, amounts, percentages)
- You must output valid JSON format with your reasoning and answer
- When preferences have evolved, acknowledge both old and new preferences"""

    # Initialize SimpleMem with financial advisor persona
    print("\n💼 Initializing Financial Advisor AI with preference tracking...")
    system = SimpleMemSystem(
        clear_db=True,
        enable_planning=True,
        enable_reflection=True,
        enable_parallel_processing=False,
        system_prompt=financial_advisor_prompt
    )

    base_time = datetime.now()

    # ========================================================================
    # SESSION 1: HDFC AS FAVORITE (3 MESSAGE PAIRS)
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 1: HDFC BANK - DECLARING AS FAVORITE (3 MESSAGE PAIRS)")
    print("█" * 90)

    session1_conversations = [
        {
            "offset": 1,
            "user": "I've been banking with HDFC Bank for the past 5 years and I absolutely love their services. HDFC is definitely my favorite bank!",
            "ai": "That's wonderful to hear! HDFC Bank is indeed known for excellent customer service. What specific aspects of HDFC do you appreciate the most after 5 years of banking with them?"
        },
        {
            "offset": 3,
            "user": "I really like HDFC's mobile app - it's so easy to use. Plus their customer support is always responsive. That's why HDFC is my go-to bank.",
            "ai": "Excellent points! HDFC's digital banking platform is highly rated for user experience. Their 24/7 customer support through multiple channels (phone, chat, email) is indeed a strong advantage. Have you explored their wealth management or investment products?"
        },
        {
            "offset": 5,
            "user": "Not yet, but I'm interested. I trust HDFC completely since they've been so reliable. I can't imagine switching to another bank.",
            "ai": "That loyalty speaks volumes about your positive experience! HDFC offers comprehensive wealth management services including mutual funds, insurance, and investment advisory. Would you like me to explain any specific investment products they offer?"
        }
    ]

    for i, conv in enumerate(session1_conversations, 1):
        user_time = base_time - timedelta(minutes=conv["offset"])
        ai_time = base_time - timedelta(minutes=conv["offset"]-1)

        print(f"\n  Message {i*2-1} [User]:  {conv['user'][:80]}...")
        system.add_dialogue("User", conv["user"], user_time.isoformat())

        print(f"  Message {i*2} [AI]:    {conv['ai'][:80]}...")
        system.add_dialogue("AI", conv["ai"], ai_time.isoformat())

    # ========================================================================
    # SESSION 2: SBI ALSO BECOMING FAVORITE (3 MESSAGE PAIRS)
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 2: SBI - ALSO BECOMING FAVORITE (3 MESSAGE PAIRS)")
    print("█" * 90)

    session2_conversations = [
        {
            "offset": 10,
            "user": "I recently opened an account with State Bank of India (SBI) for some government-related transactions. I'm actually really impressed with their services too! SBI is also starting to become my favorite.",
            "ai": "That's interesting! SBI, being India's largest public sector bank, offers robust infrastructure and extensive branch networks. What aspects of SBI are impressing you so far?"
        },
        {
            "offset": 12,
            "user": "SBI's interest rates are better than most banks, and their branch network is massive - I can find an SBI branch anywhere. I'm really starting to appreciate SBI as much as HDFC now.",
            "ai": "Great observation! SBI does offer competitive interest rates on savings accounts and fixed deposits. Their pan-India presence with over 22,000 branches is unmatched. It's wonderful that you're experiencing the strengths of both banks. Are you considering using SBI for specific financial needs?"
        },
        {
            "offset": 14,
            "user": "Yes, I think I'll use SBI for savings and investments because of better rates, and keep HDFC for daily transactions. Both are becoming my favorites for different reasons!",
            "ai": "That's a smart diversification strategy! Using HDFC for superior digital banking and daily convenience, while leveraging SBI's competitive rates for savings and investments - this gives you the best of both worlds. Having two strong banking relationships can provide flexibility and better financial opportunities."
        }
    ]

    for i, conv in enumerate(session2_conversations, 1):
        user_time = base_time - timedelta(minutes=conv["offset"])
        ai_time = base_time - timedelta(minutes=conv["offset"]-1)

        print(f"\n  Message {i*2-1} [User]:  {conv['user'][:80]}...")
        system.add_dialogue("User", conv["user"], user_time.isoformat())

        print(f"  Message {i*2} [AI]:    {conv['ai'][:80]}...")
        system.add_dialogue("AI", conv["ai"], ai_time.isoformat())

    # ========================================================================
    # SESSION 3: GENERAL BANKING DISCUSSIONS (3 MESSAGE PAIRS)
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 3: GENERAL BANKING DISCUSSIONS (3 MESSAGE PAIRS)")
    print("█" * 90)

    session3_conversations = [
        {
            "offset": 20,
            "user": "What do you think about credit card benefits? I'm considering applying for premium cards.",
            "ai": "Premium credit cards offer excellent benefits like lounge access, reward points, cashback, and travel insurance. Banks like HDFC and SBI both have strong premium card offerings. HDFC's Regalia and Diners Club cards are popular, while SBI's SimplyCLICK and Card are well-regarded. Given your relationship with both banks, you'd likely qualify for good options."
        },
        {
            "offset": 22,
            "user": "That's helpful! I'll check with both my banks. Also, what about fixed deposit rates these days?",
            "ai": "Fixed deposit rates have been relatively stable recently. SBI typically offers rates between 6.5-7.5% for regular FDs depending on tenure, while HDFC Bank offers similar competitive rates around 7-7.5%. Senior citizens get an additional 0.5% at both banks. The sweet spot is usually 2-3 year tenure for optimal returns."
        },
        {
            "offset": 24,
            "user": "Good to know! I'm happy with both my banking relationships. They complement each other well.",
            "ai": "Absolutely! You've built a strong dual-banking strategy. HDFC's digital excellence and customer service combined with SBI's extensive network and competitive rates give you comprehensive financial coverage. This approach maximizes benefits while maintaining flexibility. Is there anything specific about either bank's services you'd like to explore further?"
        }
    ]

    for i, conv in enumerate(session3_conversations, 1):
        user_time = base_time - timedelta(minutes=conv["offset"])
        ai_time = base_time - timedelta(minutes=conv["offset"]-1)

        print(f"\n  Message {i*2-1} [User]:  {conv['user'][:80]}...")
        system.add_dialogue("User", conv["user"], user_time.isoformat())

        print(f"  Message {i*2} [AI]:    {conv['ai'][:80]}...")
        system.add_dialogue("AI", conv["ai"], ai_time.isoformat())

    # ========================================================================
    # FINALIZE MEMORY BUILDING
    # ========================================================================
    print("\n" + "=" * 90)
    print("FINALIZING MEMORY CONSTRUCTION FROM 18 MESSAGES (3 SESSIONS)...")
    print("=" * 90)
    system.finalize()

    memories = system.get_all_memories()
    print(f"\n✅ Extracted {len(memories)} atomic facts from 18 messages")
    print(f"   Compression ratio: {len(memories)/18:.2f}x")

    # Show sample of memories
    print(f"\n📝 Sample memories (first 10 of {len(memories)}):")
    for i, mem in enumerate(memories[:10], 1):
        print(f"\n  [{i}] {mem.lossless_restatement[:120]}...")
        if mem.entities:
            print(f"      Entities: {', '.join(mem.entities[:5])}")

    # ========================================================================
    # SESSION 4: TEST QUERY (NO NEW DATA ADDED)
    # ========================================================================
    print("\n" + "=" * 90)
    print("🎯 SESSION 4: TEST QUERY - PREFERENCE RETRIEVAL")
    print("=" * 90)
    print("\nNote: This is a query to test memory retrieval. No new dialogue is added.\n")

    # Query: What is my favorite bank?
    print("\n" + "▓" * 90)
    print("QUERY: WHAT IS MY FAVORITE BANK?")
    print("▓" * 90)
    query = "What is my favorite bank?"
    print(f"\n👤 User Query: {query}")
    print("\n[SimpleMem retrieving memories...]")
    print("⚠️  IMPORTANT: User initially said HDFC was favorite, then said SBI was ALSO becoming favorite!")
    print("    This tests if SimpleMem tracks preference evolution correctly.\n")

    # Retrieve and show what memories are being retrieved
    print("\n📋 Retrieved Memories:")
    answer = system.ask(query)

    print("\n" + "-" * 90)
    print("🤖 SIMPLEMEM'S ANSWER:")
    print("-" * 90)
    print(f"\n{answer}\n")
    print("-" * 90)

    # Analysis
    mentions_hdfc = 'hdfc' in answer.lower()
    mentions_sbi = 'sbi' in answer.lower() or 'state bank' in answer.lower()
    mentions_both = mentions_hdfc and mentions_sbi
    acknowledges_evolution = any(phrase in answer.lower() for phrase in [
        "both", "also", "two", "dual", "evolved", "started", "becoming", "initially", "now"
    ])

    print(f"\n✓ Mentions HDFC: {'✅ YES' if mentions_hdfc else '❌ NO (should mention)'}")
    print(f"✓ Mentions SBI: {'✅ YES' if mentions_sbi else '❌ NO (should mention)'}")
    print(f"✓ Mentions BOTH banks: {'✅ YES (correct!)' if mentions_both else '⚠️ NO (should recognize dual preference)'}")
    print(f"✓ Acknowledges preference evolution: {'✅ YES (excellent!)' if acknowledges_evolution else '⚠️ NO (but okay)'}")

    if mentions_both:
        print("\n✅ EXCELLENT: System correctly identified BOTH HDFC and SBI as user's favorites!")
        if acknowledges_evolution:
            print("✅ OUTSTANDING: System also recognized the preference evolution over time!")
    elif mentions_hdfc and not mentions_sbi:
        print("\n⚠️  PARTIAL: Only mentioned HDFC (initial favorite), missed that SBI also became favorite")
    elif mentions_sbi and not mentions_hdfc:
        print("\n⚠️  PARTIAL: Only mentioned SBI (recent favorite), missed the original HDFC preference")
    else:
        print("\n❌ ISSUE: Did not mention either bank clearly")

    # ========================================================================
    # PREFERENCE ANALYSIS
    # ========================================================================
    print("\n" + "=" * 90)
    print("PREFERENCE ANALYSIS: TRACKING EVOLUTION")
    print("=" * 90)

    all_entries = system.vector_store.get_all_entries()

    # Count mentions of "favorite" with each bank
    hdfc_favorite_entries = [e for e in all_entries
                            if 'hdfc' in e.lossless_restatement.lower()
                            and 'favorite' in e.lossless_restatement.lower()]
    sbi_favorite_entries = [e for e in all_entries
                           if ('sbi' in e.lossless_restatement.lower()
                               or 'state bank' in e.lossless_restatement.lower())
                           and 'favorite' in e.lossless_restatement.lower()]

    hdfc_entries = [e for e in all_entries if 'hdfc' in e.lossless_restatement.lower()]
    sbi_entries = [e for e in all_entries if 'sbi' in e.lossless_restatement.lower() or 'state bank' in e.lossless_restatement.lower()]

    print(f"\n📊 Memory Distribution:")
    print(f"   • Total atomic facts: {len(all_entries)}")
    print(f"   • HDFC-related facts: {len(hdfc_entries)} ({len(hdfc_entries)/len(all_entries)*100:.1f}%)")
    print(f"   • SBI-related facts: {len(sbi_entries)} ({len(sbi_entries)/len(all_entries)*100:.1f}%)")
    print(f"   • HDFC + 'favorite' mentions: {len(hdfc_favorite_entries)}")
    print(f"   • SBI + 'favorite' mentions: {len(sbi_favorite_entries)}")

    print(f"\n📝 HDFC 'favorite' memories:")
    for i, entry in enumerate(hdfc_favorite_entries, 1):
        print(f"   [{i}] {entry.lossless_restatement}")

    print(f"\n📝 SBI 'favorite' memories:")
    for i, entry in enumerate(sbi_favorite_entries, 1):
        print(f"   [{i}] {entry.lossless_restatement}")

    # ========================================================================
    # SAVE RESULTS
    # ========================================================================
    output_file = os.path.join(os.path.dirname(__file__), "test_results_favorite_preference_change.txt")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 90 + "\n")
        f.write("SIMPLEMEM FAVORITE PREFERENCE CHANGE TEST RESULTS\n")
        f.write("=" * 90 + "\n\n")

        f.write("TEST STRUCTURE:\n")
        f.write("-" * 90 + "\n")
        f.write("Session 1: HDFC declared as favorite (3 message pairs)\n")
        f.write("Session 2: SBI also becoming favorite (3 message pairs)\n")
        f.write("Session 3: General banking discussions (3 message pairs)\n")
        f.write("Session 4: Test query - 'What is my favorite bank?'\n")
        f.write(f"Total Training Messages: 18\n")
        f.write(f"Atomic Facts Extracted: {len(memories)}\n")
        f.write(f"Compression Ratio: {len(memories)/18:.2f}x\n\n")

        f.write("=" * 90 + "\n")
        f.write("TEST QUERY: WHAT IS MY FAVORITE BANK?\n")
        f.write("=" * 90 + "\n")
        f.write(f"Q: {query}\n\n")
        f.write(f"A: {answer}\n\n")

        f.write("=" * 90 + "\n")
        f.write("PREFERENCE ANALYSIS:\n")
        f.write("=" * 90 + "\n")
        f.write(f"HDFC-related facts: {len(hdfc_entries)}\n")
        f.write(f"SBI-related facts: {len(sbi_entries)}\n")
        f.write(f"HDFC 'favorite' mentions: {len(hdfc_favorite_entries)}\n")
        f.write(f"SBI 'favorite' mentions: {len(sbi_favorite_entries)}\n\n")

        f.write("Expected behavior: System should recognize BOTH banks as favorites\n")
        f.write("Preference evolution: HDFC (initial) → HDFC + SBI (both)\n\n")

        f.write("=" * 90 + "\n")
        f.write("ALL EXTRACTED ATOMIC FACTS:\n")
        f.write("=" * 90 + "\n\n")
        for i, mem in enumerate(memories, 1):
            f.write(f"[{i}] {mem.lossless_restatement}\n")
            if mem.entities:
                f.write(f"    Entities: {', '.join(mem.entities)}\n")
            if mem.timestamp:
                f.write(f"    Timestamp: {mem.timestamp}\n")
            f.write("\n")

    print(f"\n💾 Results saved to: {output_file}")

    # ========================================================================
    # FINAL SUMMARY
    # ========================================================================
    print("\n" + "=" * 90)
    print("TEST COMPLETE - KEY INSIGHTS")
    print("=" * 90)
    print(f"""
🔬 What This Test Demonstrates:
   • SimpleMem processed 3 sessions tracking preference evolution (18 messages)
   • Session 1: HDFC declared as favorite
   • Session 2: SBI ALSO declared as becoming favorite
   • Session 3: General discussions reinforcing dual-banking strategy
   • Session 4: Query tests if system remembers BOTH preferences

💡 Key Capabilities Tested:
   1. Temporal preference tracking (preferences over time)
   2. Multi-entity preference recognition (not just one favorite)
   3. Preference evolution (initial single → dual favorites)
   4. Context synthesis from multiple sessions
   5. Preference-based answer generation

📊 Memory Statistics:
   • Total training messages: 18 (across 3 sessions)
   • Atomic facts extracted: {len(memories)}
   • HDFC-related: {len(hdfc_entries)} facts ({len(hdfc_entries)/len(all_entries)*100:.1f}%)
   • SBI-related: {len(sbi_entries)} facts ({len(sbi_entries)/len(all_entries)*100:.1f}%)
   • HDFC 'favorite' mentions: {len(hdfc_favorite_entries)}
   • SBI 'favorite' mentions: {len(sbi_favorite_entries)}

🎯 Expected Behavior:
   The system should recognize that the user has TWO favorite banks:
   ✅ HDFC Bank - original favorite (5 years of banking)
   ✅ SBI - also became favorite (better rates, extensive network)

   Ideal answer acknowledges BOTH banks and their respective strengths!
""")
    print("=" * 90)

    return system, answer


if __name__ == "__main__":
    try:
        print("\n🚀 Starting Favorite Preference Change Test (18 training messages, 1 test query)...\n")
        system, answer = test_favorite_preference_change()
        print("\n✅ Test execution completed!\n")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
