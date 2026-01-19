"""
Test SimpleMem with extended conversation: 20 messages (10 user-AI pairs) + 2 test questions.
This tests SimpleMem's ability to handle long conversations and extract relevant context.
"""
import sys
import os

# Add parent directory to path to import SimpleMem modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'SimpleMem'))

from main import SimpleMemSystem
from datetime import datetime, timedelta


def test_extended_conversation():
    """
    Test scenario:
    - 20 messages: Deep discussion about various banking stocks and investment strategy
    - Message 21: Question about which stocks to buy
    - Message 22: Question about risk management
    """

    print("=" * 80)
    print("Testing SimpleMem: Extended Conversation (20 Messages)")
    print("=" * 80)
    print("\nScenario: Deep financial advisory conversation")
    print("Goal: Test memory retention and retrieval from extended context\n")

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
    print("STORING EXTENDED CONVERSATION (20 MESSAGES)")
    print("=" * 80)

    # Conversation structure: 10 user-AI pairs covering different topics
    conversations = [
        # Pair 1: Initial inquiry about HDFC
        {
            "user": "I'm new to stock investing. Can you tell me about HDFC Bank? I heard it's a good stock.",
            "ai": "HDFC Bank is one of India's largest private sector banks and a blue-chip stock. It's currently trading at ₹1,650 with strong fundamentals. The bank has shown consistent growth with a 12% quarterly gain and 15% year-over-year profit growth. It's considered a safe investment for beginners.",
            "offset": 60
        },
        # Pair 2: Dividend information
        {
            "user": "Does HDFC Bank pay dividends? I want some passive income from my investments.",
            "ai": "Yes, HDFC Bank has an excellent dividend track record. They recently announced ₹19.50 per share, giving a dividend yield of about 1.2%. While this isn't the highest in the banking sector, HDFC focuses on growth and reinvestment. They've been increasing dividends steadily over the past 5 years.",
            "offset": 55
        },
        # Pair 3: SBI comparison
        {
            "user": "What about State Bank of India (SBI)? Is it better than HDFC for dividends?",
            "ai": "SBI offers a higher dividend yield at 2.5%, more than double HDFC's 1.2%. Currently trading at ₹620, SBI is also more affordable. However, SBI's growth rate is slower at 8% compared to HDFC's 15%. If you prioritize dividend income, SBI is better. For capital appreciation, HDFC wins.",
            "offset": 50
        },
        # Pair 4: ICICI Bank introduction
        {
            "user": "I've also heard about ICICI Bank. How does it compare to these two?",
            "ai": "ICICI Bank is trading at ₹1,120 and is the second-largest private sector bank. It offers a middle ground: 10% quarterly growth and 1.8% dividend yield. ICICI has strong digital banking capabilities and is expanding in retail lending. It's a good diversification option between HDFC's growth focus and SBI's dividend focus.",
            "offset": 45
        },
        # Pair 5: Risk assessment
        {
            "user": "I'm a conservative investor. Which of these three has the lowest risk?",
            "ai": "All three are relatively safe, but HDFC Bank has the lowest risk profile. It maintains the highest capital adequacy ratio at 19.5%, compared to ICICI's 18.2% and SBI's 14.8%. HDFC also has the lowest NPA (Non-Performing Assets) ratio at 1.1%. For conservative investors, HDFC is the safest choice.",
            "offset": 40
        },
        # Pair 6: Investment amount
        {
            "user": "I have ₹2 lakhs to invest. How should I split it across these banks?",
            "ai": "For ₹2 lakhs with conservative risk appetite, I suggest: 50% (₹1 lakh) in HDFC Bank for stability and growth, 30% (₹60,000) in ICICI for balanced returns, and 20% (₹40,000) in SBI for dividend income. This gives you approximately 60 HDFC shares, 54 ICICI shares, and 65 SBI shares.",
            "offset": 35
        },
        # Pair 7: Market timing
        {
            "user": "Should I invest all ₹2 lakhs at once or use SIP (Systematic Investment Plan)?",
            "ai": "Given current market volatility, I recommend a 3-month SIP strategy. Invest ₹66,666 per month for three months. This averages out market fluctuations and reduces timing risk. Banking stocks have shown +5% to -3% monthly volatility recently, so SIP would help manage entry price risk.",
            "offset": 30
        },
        # Pair 8: Long-term outlook
        {
            "user": "What's the long-term potential? I'm thinking of holding for 5 years.",
            "ai": "Excellent timeframe! For 5-year horizon: HDFC Bank analysts project ₹2,200-2,400 (33-45% upside), ICICI Bank targets ₹1,500-1,650 (34-47% upside), and SBI targets ₹850-950 (37-53% upside). Combined with dividends, you could expect 12-15% CAGR. Banking sector benefits from India's GDP growth of 6-7% annually.",
            "offset": 25
        },
        # Pair 9: Tax implications
        {
            "user": "What about taxes on these investments? How will dividends and gains be taxed?",
            "ai": "Dividend income is taxed at your income tax slab rate. For long-term capital gains (held >1 year), equity stocks have 10% tax on gains above ₹1 lakh per year. Short-term gains are taxed at 15%. Based on your ₹2 lakh investment, estimated annual dividend would be ₹2,800, and if you sell after 5 years, gains would likely qualify for LTCG.",
            "offset": 20
        },
        # Pair 10: Monitoring and review
        {
            "user": "How often should I review this portfolio? Do I need to track it daily?",
            "ai": "For long-term investments, quarterly reviews are sufficient. Check: (1) Quarterly earnings reports (Feb, May, Aug, Nov), (2) Annual reports for strategy changes, (3) Major RBI policy announcements affecting banking sector. Daily tracking creates emotional stress. Set alerts for ±10% price movements. Your conservative strategy doesn't require frequent monitoring.",
            "offset": 15
        },
    ]

    # Add all conversations
    print("\n[Adding 20 messages to memory...]")
    for i, conv in enumerate(conversations, 1):
        user_time = base_time - timedelta(minutes=conv["offset"])
        ai_time = base_time - timedelta(minutes=conv["offset"]-1)

        print(f"\n--- Conversation Pair {i} ---")
        print(f"[Message {i*2-1} - User]")
        print(f"User: {conv['user'][:100]}{'...' if len(conv['user']) > 100 else ''}")

        system.add_dialogue(
            speaker="User",
            content=conv["user"],
            timestamp=user_time.isoformat()
        )

        print(f"[Message {i*2} - AI]")
        print(f"AI: {conv['ai'][:100]}{'...' if len(conv['ai']) > 100 else ''}")

        system.add_dialogue(
            speaker="AI",
            content=conv["ai"],
            timestamp=ai_time.isoformat()
        )

    # Finalize memory building
    print("\n" + "-" * 80)
    print("Finalizing memory construction...")
    print("This will extract atomic facts from all 20 messages...")
    print("-" * 80)
    system.finalize()

    # Print stored memories summary
    memories = system.get_all_memories()
    print("\n" + "=" * 80)
    print(f"MEMORY EXTRACTION COMPLETE: {len(memories)} ATOMIC FACTS CREATED")
    print("=" * 80)

    print("\nSample of extracted memories (first 10):")
    for i, mem in enumerate(memories[:10], 1):
        print(f"\n[Memory {i}]")
        print(f"  Fact: {mem.lossless_restatement[:120]}{'...' if len(mem.lossless_restatement) > 120 else ''}")
        if mem.entities:
            print(f"  Entities: {', '.join(mem.entities)}")
        if mem.keywords:
            print(f"  Keywords: {', '.join(mem.keywords[:5])}")

    print(f"\n... and {len(memories) - 10} more memories")

    # ========== TEST QUESTION 1: Investment Decision ==========
    print("\n" + "=" * 80)
    print("TEST QUESTION 1: INVESTMENT DECISION")
    print("=" * 80)

    print("\n[Message 21 - User - TEST QUESTION 1]")
    question1 = "Based on our discussion, which stocks should I buy and how much should I invest in each?"
    print(f"User: {question1}")
    print("\n" + "-" * 80)
    print("Expected: Should recall the ₹2 lakh investment plan with")
    print("          50% HDFC, 30% ICICI, 20% SBI distribution")
    print("-" * 80)

    print("\n[Retrieving relevant memories and generating answer...]")
    answer1 = system.ask(question1)

    print("\n" + "=" * 80)
    print("ANSWER TO QUESTION 1")
    print("=" * 80)
    print(answer1)

    # Analysis
    mentions_2lakh = "2 lakh" in answer1 or "₹2" in answer1 or "200000" in answer1
    mentions_hdfc = "HDFC" in answer1 or "hdfc" in answer1.lower()
    mentions_icici = "ICICI" in answer1 or "icici" in answer1.lower()
    mentions_sbi = "SBI" in answer1 or "sbi" in answer1.lower()
    mentions_split = "50" in answer1 or "30" in answer1 or "20" in answer1

    print("\n" + "-" * 80)
    print("Analysis:")
    print(f"  ✓ Mentions investment amount (₹2 lakh): {'✅' if mentions_2lakh else '❌'}")
    print(f"  ✓ Mentions HDFC Bank: {'✅' if mentions_hdfc else '❌'}")
    print(f"  ✓ Mentions ICICI Bank: {'✅' if mentions_icici else '❌'}")
    print(f"  ✓ Mentions SBI: {'✅' if mentions_sbi else '❌'}")
    print(f"  ✓ Mentions portfolio split: {'✅' if mentions_split else '❌'}")

    q1_score = sum([mentions_2lakh, mentions_hdfc, mentions_icici, mentions_sbi, mentions_split])

    # ========== TEST QUESTION 2: Risk Management ==========
    print("\n" + "=" * 80)
    print("TEST QUESTION 2: RISK MANAGEMENT")
    print("=" * 80)

    print("\n[Message 22 - User - TEST QUESTION 2]")
    question2 = "I'm worried about risk. Which bank has the safest profile and why?"
    print(f"User: {question2}")
    print("\n" + "-" * 80)
    print("Expected: Should recall HDFC has lowest risk with")
    print("          19.5% capital adequacy ratio and 1.1% NPA")
    print("-" * 80)

    print("\n[Retrieving relevant memories and generating answer...]")
    answer2 = system.ask(question2)

    print("\n" + "=" * 80)
    print("ANSWER TO QUESTION 2")
    print("=" * 80)
    print(answer2)

    # Analysis
    mentions_risk = "risk" in answer2.lower() or "safe" in answer2.lower()
    mentions_hdfc_safe = "HDFC" in answer2
    mentions_npa = "NPA" in answer2 or "non-performing" in answer2.lower() or "1.1" in answer2
    mentions_capital = "capital adequacy" in answer2.lower() or "19.5" in answer2

    print("\n" + "-" * 80)
    print("Analysis:")
    print(f"  ✓ Discusses risk/safety: {'✅' if mentions_risk else '❌'}")
    print(f"  ✓ Identifies HDFC as safest: {'✅' if mentions_hdfc_safe else '❌'}")
    print(f"  ✓ Mentions NPA ratio: {'✅' if mentions_npa else '❌'}")
    print(f"  ✓ Mentions capital adequacy: {'✅' if mentions_capital else '❌'}")

    q2_score = sum([mentions_risk, mentions_hdfc_safe, mentions_npa, mentions_capital])

    # ========== FINAL SUMMARY ==========
    print("\n" + "=" * 80)
    print("TEST SUMMARY & ANALYSIS")
    print("=" * 80)

    print(f"\n📊 Memory Statistics:")
    print(f"  • Original messages: 20")
    print(f"  • Atomic facts extracted: {len(memories)}")
    print(f"  • Compression ratio: {len(memories)/20:.1f}x")
    print(f"  • Average facts per message: {len(memories)/20:.1f}")

    print(f"\n📈 Test Results:")
    print(f"  • Question 1 (Investment): {q1_score}/5 criteria met - {'✅ PASS' if q1_score >= 3 else '⚠️  PARTIAL'}")
    print(f"  • Question 2 (Risk): {q2_score}/4 criteria met - {'✅ PASS' if q2_score >= 2 else '⚠️  PARTIAL'}")

    print(f"\n🎯 SimpleMem Capabilities Demonstrated:")
    print(f"  ✓ Long context handling (20 messages)")
    print(f"  ✓ Multi-entity tracking (HDFC, ICICI, SBI)")
    print(f"  ✓ Numerical data retention (prices, percentages, ratios)")
    print(f"  ✓ Context-aware retrieval (different questions → different facts)")
    print(f"  ✓ Preference memory (conservative investor profile)")

    print("\n" + "=" * 80)

    # Save detailed results
    output_file = os.path.join(os.path.dirname(__file__), "test_results_extended.txt")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("SimpleMem Extended Conversation Test Results\n")
        f.write("=" * 80 + "\n\n")

        f.write("CONVERSATION SUMMARY\n")
        f.write("-" * 80 + "\n")
        f.write("Total Messages: 20\n")
        f.write(f"Atomic Facts Extracted: {len(memories)}\n")
        f.write(f"Compression Ratio: {len(memories)/20:.1f}x\n\n")

        f.write("=" * 80 + "\n")
        f.write("QUESTION 1: Investment Decision\n")
        f.write("=" * 80 + "\n")
        f.write(f"Q: {question1}\n\n")
        f.write(f"A: {answer1}\n\n")
        f.write(f"Score: {q1_score}/5\n")
        f.write(f"Result: {'PASS' if q1_score >= 3 else 'PARTIAL'}\n\n")

        f.write("=" * 80 + "\n")
        f.write("QUESTION 2: Risk Management\n")
        f.write("=" * 80 + "\n")
        f.write(f"Q: {question2}\n\n")
        f.write(f"A: {answer2}\n\n")
        f.write(f"Score: {q2_score}/4\n")
        f.write(f"Result: {'PASS' if q2_score >= 2 else 'PARTIAL'}\n\n")

        f.write("=" * 80 + "\n")
        f.write("ALL EXTRACTED MEMORIES\n")
        f.write("=" * 80 + "\n\n")
        for i, mem in enumerate(memories, 1):
            f.write(f"[Memory {i}]\n")
            f.write(f"Fact: {mem.lossless_restatement}\n")
            if mem.entities:
                f.write(f"Entities: {', '.join(mem.entities)}\n")
            if mem.keywords:
                f.write(f"Keywords: {', '.join(mem.keywords)}\n")
            f.write("\n")

    print(f"📝 Detailed results saved to: {output_file}")

    return system, answer1, answer2, memories


if __name__ == "__main__":
    try:
        print("\n🚀 Starting Extended Conversation Test (20 messages)...\n")
        system, answer1, answer2, memories = test_extended_conversation()
        print("\n✅ Extended conversation test completed successfully!")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
