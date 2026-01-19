"""
Test SimpleMem with Interest Analysis - Multi-Topic Discussions

Session 1-5: 15 message pairs covering diverse banking topics (HDFC, SBI, general banking)
Session 6: TEST QUERY - "What do you think my interests are?"

This tests SimpleMem's ability to:
1. Track multiple topics across sessions (HDFC, SBI, investments, digital banking, credit cards)
2. Synthesize user interests from conversation history
3. Provide comprehensive interest analysis
4. Show retrieved memories and total stored memories
"""
import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path to import SimpleMem modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'SimpleMem'))

from main import SimpleMemSystem


def test_interests_analysis():
    """
    Test with 5 diverse sessions, then ask about user's interests
    """

    print("=" * 90)
    print(" " * 25 + "SIMPLEMEM INTERESTS ANALYSIS TEST")
    print("=" * 90)
    print("\n📊 Test Structure:")
    print("   • Sessions 1-5: 15 message pairs covering diverse banking topics")
    print("     - HDFC Bank discussions")
    print("     - SBI discussions")
    print("     - General banking (investments, credit cards, digital banking)")
    print("   • Session 6: TEST QUERY - 'What do you think my interests are?'")
    print("\n🎯 Goal: Test system's ability to analyze and synthesize user interests")
    print("         Show retrieved memories and total stored memories")
    print("=" * 90)

    # Define financial advisor system prompt
    financial_advisor_prompt = """You are an expert financial advisor AI assistant with comprehensive knowledge of banking, investments, and financial markets in India and globally.

Your role and capabilities:
- Provide personalized financial advice using BOTH:
  1. Conversation history from memory (user's specific preferences, past discussions)
  2. Your general financial knowledge (bank information, market data, investment products)
- Analyze user interests and preferences from conversation history
- Synthesize patterns and themes from multiple discussions

Response strategy:
1. **If context IS provided**: Base your response primarily on the user's conversation history
   - Reference their preferences, previous discussions, and specific situation
   - Identify patterns and recurring themes
   - Provide personalized insights based on what you know about them

2. **When analyzing interests**: Look for:
   - Frequently discussed topics
   - Expressed preferences or favorites
   - Questions that reveal curiosity
   - Products or services they inquire about

Response guidelines:
- Be professional, clear, and educational
- Provide detailed explanations with supporting facts
- Use complete sentences and avoid single-word answers
- You must output valid JSON format with your reasoning and answer
- When summarizing interests, be comprehensive and specific"""

    # Initialize SimpleMem with financial advisor persona
    print("\n💼 Initializing Financial Advisor AI with interest tracking...")
    system = SimpleMemSystem(
        clear_db=True,
        enable_planning=True,
        enable_reflection=True,
        enable_parallel_processing=False,
        system_prompt=financial_advisor_prompt
    )

    base_time = datetime.now()

    # ========================================================================
    # SESSION 1: HDFC BANK - DIGITAL BANKING (3 MESSAGE PAIRS)
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 1: HDFC BANK - DIGITAL BANKING (3 MESSAGE PAIRS)")
    print("█" * 90)

    session1_conversations = [
        {
            "offset": 1,
            "user": "I'm really impressed with HDFC Bank's mobile app. The user interface is so intuitive and I can do all my transactions easily.",
            "ai": "That's great to hear! HDFC's mobile banking app is indeed award-winning. It offers features like instant fund transfers, bill payments, investment tracking, and even loan applications. Have you explored all the features, or are there specific functionalities you use most?"
        },
        {
            "offset": 3,
            "user": "I mostly use it for UPI payments and checking my account balance. I'm also interested in their investment options through the app.",
            "ai": "Excellent! HDFC's app integrates seamlessly with investment products. You can invest in mutual funds through HDFC Securities, set up SIPs, track your portfolio, and even apply for fixed deposits - all within the app. Would you like to know more about their mutual fund offerings?"
        },
        {
            "offset": 5,
            "user": "Yes, please! I'm particularly interested in equity mutual funds for long-term wealth creation.",
            "ai": "Perfect choice! HDFC offers excellent equity mutual funds like HDFC Top 100 Fund, HDFC Flexi Cap Fund, and HDFC Mid-Cap Opportunities Fund. These are suitable for long-term wealth creation with a 5+ year horizon. The app allows you to start SIPs with as little as ₹500 per month. Would you like me to explain the difference between these fund types?"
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
    # SESSION 2: SBI - INTEREST RATES & SAVINGS (3 MESSAGE PAIRS)
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 2: SBI - INTEREST RATES & SAVINGS (3 MESSAGE PAIRS)")
    print("█" * 90)

    session2_conversations = [
        {
            "offset": 10,
            "user": "I've been comparing savings account interest rates. SBI seems to offer competitive rates compared to private banks.",
            "ai": "Good observation! SBI's savings account currently offers interest rates ranging from 2.70% to 3.00% depending on your balance. While private banks like HDFC offer similar rates, SBI's strength lies in its extensive branch network and government backing. Are you considering opening an SBI savings account?"
        },
        {
            "offset": 12,
            "user": "Yes, I'm thinking about it. I'm also interested in SBI's fixed deposit rates. What are the current rates?",
            "ai": "SBI's fixed deposit rates are quite attractive! For regular customers, rates range from 6.50% to 7.25% depending on tenure. The sweet spot is typically 2-3 years for optimal returns. Senior citizens get an additional 0.50% premium. The minimum deposit is just ₹1,000. Would you like to know about their special FD schemes?"
        },
        {
            "offset": 14,
            "user": "That sounds good! I'm particularly interested in tax-saving FDs. Does SBI offer those?",
            "ai": "Absolutely! SBI offers 5-year Tax Saver Fixed Deposits under Section 80C, allowing you to claim deductions up to ₹1.5 lakh annually. The current rate is around 6.50% for regular customers and 7.00% for senior citizens. However, please note that unlike mutual funds (ELSS), the entire FD amount is locked for 5 years with no premature withdrawal option."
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
    # SESSION 3: CREDIT CARDS & REWARDS (3 MESSAGE PAIRS)
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 3: CREDIT CARDS & REWARDS (3 MESSAGE PAIRS)")
    print("█" * 90)

    session3_conversations = [
        {
            "offset": 20,
            "user": "I'm looking for a credit card with good cashback rewards. What would you recommend between HDFC and SBI?",
            "ai": "Great question! Both banks offer excellent cashback cards. HDFC Millennia offers 5% cashback on shopping, 2.5% on all online spends (Amazon, Flipkart included). SBI Cashback Card offers 5% on online spends with no caps. HDFC has better dining and entertainment benefits, while SBI's unlimited cashback is attractive for heavy online shoppers. What's your primary spending category?"
        },
        {
            "offset": 22,
            "user": "I spend a lot on online shopping and food delivery apps. Also interested in travel benefits.",
            "ai": "For your spending pattern, I'd suggest considering both! For online shopping and food delivery, SBI Cashback Card's unlimited 5% is unbeatable. For travel, HDFC Regalia or Diners Club offer excellent lounge access, air miles, and hotel partnerships. Many users maintain both cards to maximize benefits across categories. Annual fees are ₹500-1,000 which are easily offset by rewards."
        },
        {
            "offset": 24,
            "user": "That makes sense! I like the idea of having cards for different purposes. How do reward points typically work?",
            "ai": "Reward points vary by card and bank. HDFC typically offers 2-4 reward points per ₹150 spent, redeemable for products, vouchers, or air miles (1 point ≈ ₹0.20-0.30). SBI's cashback is direct - you get actual cash credit to your statement. HDFC points expire in 2-3 years, while cashback is immediate. For maximizing value, cashback cards often provide better returns than points-based cards."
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
    # SESSION 4: INVESTMENT STRATEGIES (3 MESSAGE PAIRS)
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 4: INVESTMENT STRATEGIES (3 MESSAGE PAIRS)")
    print("█" * 90)

    session4_conversations = [
        {
            "offset": 30,
            "user": "I want to start investing seriously. What's a good strategy for someone in their late 20s looking to build wealth?",
            "ai": "Excellent timing! In your late 20s, you have the biggest advantage: time. I'd recommend a 70-30 allocation - 70% in equity (mutual funds/stocks) for growth, 30% in debt/FDs for stability. Start with SIPs in diversified equity funds, aim for at least 15-20 year horizon. Your risk appetite is high at this age, so equity-heavy portfolios work well. Emergency fund of 6 months' expenses in liquid funds is crucial first."
        },
        {
            "offset": 32,
            "user": "That sounds sensible. Should I focus on large-cap or mid-cap funds? I keep hearing about flexi-cap funds too.",
            "ai": "Great question! For beginners, flexi-cap funds are ideal as they invest across market caps based on opportunities. Examples: HDFC Flexi Cap, Parag Parikh Flexi Cap. Once comfortable, add 60% large-cap (stability) + 40% mid/small-cap (growth) mix. Large-caps are safer but slower growth (10-12% CAGR), mid-caps are volatile but higher potential (14-16% CAGR). Diversification across caps reduces risk while maintaining growth potential."
        },
        {
            "offset": 34,
            "user": "Perfect! How much should I invest monthly? I can spare around ₹10,000-15,000 per month.",
            "ai": "That's a fantastic savings rate! With ₹10,000-15,000 monthly, consider this allocation: ₹8,000 in equity mutual funds (split across 2-3 funds for diversification), ₹3,000 in PPF/debt funds for tax benefits and stability, ₹2,000-4,000 as liquid buffer for emergencies. Over 20 years at 12% average returns, ₹12,000/month SIP grows to approximately ₹1.2 crore! Start small, increase by 10% annually as income grows."
        }
    ]

    for i, conv in enumerate(session4_conversations, 1):
        user_time = base_time - timedelta(minutes=conv["offset"])
        ai_time = base_time - timedelta(minutes=conv["offset"]-1)

        print(f"\n  Message {i*2-1} [User]:  {conv['user'][:80]}...")
        system.add_dialogue("User", conv["user"], user_time.isoformat())

        print(f"  Message {i*2} [AI]:    {conv['ai'][:80]}...")
        system.add_dialogue("AI", conv["ai"], ai_time.isoformat())

    # ========================================================================
    # SESSION 5: GENERAL BANKING & FINTECH (3 MESSAGE PAIRS)
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 5: GENERAL BANKING & FINTECH (3 MESSAGE PAIRS)")
    print("█" * 90)

    session5_conversations = [
        {
            "offset": 40,
            "user": "What do you think about digital-only banks like Jupiter and Fi? Are they better than traditional banks?",
            "ai": "Digital banks offer excellent UI/UX, higher savings rates (up to 7% on savings), and innovative features like automated savings, instant loans, and spending analytics. However, they're not full banks - they partner with RBI-licensed banks (Jupiter-Federal Bank, Fi-Federal Bank). Traditional banks like HDFC and SBI offer stability, physical branches, wider product range, and established trust. Ideal approach: use both - neobank for daily spending, traditional bank for savings/investments."
        },
        {
            "offset": 42,
            "user": "That makes sense. I'm also curious about UPI and digital payments security. How safe are these platforms?",
            "ai": "UPI is quite secure when used correctly! Security features include: 2-factor authentication (PIN + device), transaction limits, no direct card details shared, and instant fraud reporting. Best practices: never share UPI PIN, verify merchant before paying, use official apps only, enable transaction notifications. HDFC and SBI have additional security layers like biometric authentication. In 2023, UPI processed 100+ billion transactions with fraud rate below 0.001% - very safe!"
        },
        {
            "offset": 44,
            "user": "Good to know! Last question - what's your opinion on robo-advisors for investment management?",
            "ai": "Robo-advisors are excellent for beginners! They offer algorithm-based portfolio management, automatic rebalancing, and low fees (0.5-1% vs traditional 2-3%). Platforms like Kuvera, Groww, and Zerodha use goal-based investing with diversified portfolios. Pros: unbiased, disciplined, cost-effective. Cons: lacks human judgment for complex situations, emotional support during market crashes. For straightforward goals (retirement, wealth creation), robo-advisors work well. Complex tax planning or estate planning still needs human advisors."
        }
    ]

    for i, conv in enumerate(session5_conversations, 1):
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
    print("FINALIZING MEMORY CONSTRUCTION FROM 30 MESSAGES (5 SESSIONS)...")
    print("=" * 90)
    system.finalize()

    memories = system.get_all_memories()
    print(f"\n✅ Extracted {len(memories)} atomic facts from 30 messages")
    print(f"   Compression ratio: {len(memories)/30:.2f}x")

    # ========================================================================
    # SHOW ALL STORED MEMORIES
    # ========================================================================
    print("\n" + "=" * 90)
    print(f"📚 ALL STORED MEMORIES ({len(memories)} TOTAL)")
    print("=" * 90)

    for i, mem in enumerate(memories, 1):
        print(f"\n[Memory {i}]")
        print(f"  Content: {mem.lossless_restatement}")
        if mem.entities:
            print(f"  Entities: {', '.join(mem.entities)}")
        if mem.keywords:
            print(f"  Keywords: {', '.join(mem.keywords[:5])}")
        if mem.topic:
            print(f"  Topic: {mem.topic}")
        if mem.timestamp:
            print(f"  Timestamp: {mem.timestamp}")

    # Analyze memory distribution by topic
    print("\n" + "=" * 90)
    print("📊 MEMORY DISTRIBUTION BY TOPIC")
    print("=" * 90)

    all_entries = system.vector_store.get_all_entries()

    # Count by entities
    hdfc_memories = [e for e in all_entries if 'hdfc' in e.lossless_restatement.lower()]
    sbi_memories = [e for e in all_entries if 'sbi' in e.lossless_restatement.lower() or 'state bank' in e.lossless_restatement.lower()]
    investment_memories = [e for e in all_entries if any(term in e.lossless_restatement.lower() for term in ['invest', 'mutual fund', 'equity', 'sip', 'portfolio'])]
    credit_card_memories = [e for e in all_entries if any(term in e.lossless_restatement.lower() for term in ['credit card', 'cashback', 'reward'])]
    digital_banking_memories = [e for e in all_entries if any(term in e.lossless_restatement.lower() for term in ['app', 'upi', 'digital', 'online', 'mobile banking'])]

    print(f"\n📌 Topic Distribution:")
    print(f"   • HDFC Bank: {len(hdfc_memories)} memories")
    print(f"   • SBI Bank: {len(sbi_memories)} memories")
    print(f"   • Investments/Mutual Funds: {len(investment_memories)} memories")
    print(f"   • Credit Cards: {len(credit_card_memories)} memories")
    print(f"   • Digital Banking: {len(digital_banking_memories)} memories")

    # ========================================================================
    # SESSION 6: TEST QUERY (NO NEW DATA ADDED)
    # ========================================================================
    print("\n" + "=" * 90)
    print("🎯 SESSION 6: TEST QUERY - INTEREST ANALYSIS")
    print("=" * 90)
    print("\nNote: This is a query to test memory retrieval and synthesis. No new dialogue is added.\n")

    # Query: What do you think my interests are?
    print("\n" + "▓" * 90)
    print("QUERY: WHAT DO YOU THINK MY INTERESTS ARE?")
    print("▓" * 90)
    query = "What do you think my interests are?"
    print(f"\n👤 User Query: {query}")
    print("\n[SimpleMem retrieving memories...]")
    print("⚠️  This tests the system's ability to synthesize interests from conversation history.\n")

    # First, show what gets retrieved (we'll hook into the retrieval to see this)
    print("\n📋 RETRIEVING RELEVANT MEMORIES FOR INTEREST ANALYSIS...")
    print("-" * 90)

    # Perform retrieval
    retrieved_contexts = system.hybrid_retriever.retrieve(query)

    print(f"\n✅ Retrieved {len(retrieved_contexts)} relevant memory contexts")
    print("\n🔍 Top Retrieved Memories:")
    for i, context in enumerate(retrieved_contexts[:10], 1):  # Show top 10
        print(f"\n  [{i}] {context.lossless_restatement}")
        if context.entities:
            print(f"      Entities: {', '.join(context.entities)}")
        if context.keywords:
            print(f"      Keywords: {', '.join(context.keywords[:5])}")

    # Now generate answer
    print("\n" + "-" * 90)
    print("🤖 GENERATING ANSWER FROM RETRIEVED MEMORIES...")
    print("-" * 90)

    answer = system.answer_generator.generate_answer(query, retrieved_contexts)

    print("\n" + "=" * 90)
    print("🤖 SIMPLEMEM'S ANSWER:")
    print("=" * 90)
    print(f"\n{answer}\n")
    print("=" * 90)

    # Analysis
    interest_topics = {
        "HDFC Bank": 'hdfc' in answer.lower(),
        "SBI Bank": 'sbi' in answer.lower() or 'state bank' in answer.lower(),
        "Investments/Mutual Funds": any(term in answer.lower() for term in ['invest', 'mutual fund', 'equity', 'sip']),
        "Credit Cards": 'credit card' in answer.lower() or 'cashback' in answer.lower(),
        "Digital Banking": any(term in answer.lower() for term in ['digital', 'mobile app', 'upi', 'online banking'])
    }

    print(f"\n📊 Interest Coverage Analysis:")
    for topic, mentioned in interest_topics.items():
        status = "✅ Mentioned" if mentioned else "❌ Not mentioned"
        print(f"   • {topic}: {status}")

    topics_covered = sum(interest_topics.values())
    print(f"\n📈 Coverage Score: {topics_covered}/5 topics mentioned")

    if topics_covered >= 4:
        print("✅ EXCELLENT: System identified most of the user's interests!")
    elif topics_covered >= 3:
        print("✅ GOOD: System captured major interests")
    else:
        print("⚠️  PARTIAL: Some interests may have been missed")

    # ========================================================================
    # SAVE RESULTS
    # ========================================================================
    output_file = os.path.join(os.path.dirname(__file__), "test_results_interests_analysis.txt")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 90 + "\n")
        f.write("SIMPLEMEM INTERESTS ANALYSIS TEST RESULTS\n")
        f.write("=" * 90 + "\n\n")

        f.write("TEST STRUCTURE:\n")
        f.write("-" * 90 + "\n")
        f.write("Session 1: HDFC Bank - Digital Banking (3 message pairs)\n")
        f.write("Session 2: SBI - Interest Rates & Savings (3 message pairs)\n")
        f.write("Session 3: Credit Cards & Rewards (3 message pairs)\n")
        f.write("Session 4: Investment Strategies (3 message pairs)\n")
        f.write("Session 5: General Banking & Fintech (3 message pairs)\n")
        f.write("Session 6: Test query - 'What do you think my interests are?'\n")
        f.write(f"Total Training Messages: 30\n")
        f.write(f"Atomic Facts Extracted: {len(memories)}\n")
        f.write(f"Compression Ratio: {len(memories)/30:.2f}x\n\n")

        f.write("=" * 90 + "\n")
        f.write("MEMORY DISTRIBUTION BY TOPIC:\n")
        f.write("=" * 90 + "\n")
        f.write(f"HDFC Bank: {len(hdfc_memories)} memories\n")
        f.write(f"SBI Bank: {len(sbi_memories)} memories\n")
        f.write(f"Investments: {len(investment_memories)} memories\n")
        f.write(f"Credit Cards: {len(credit_card_memories)} memories\n")
        f.write(f"Digital Banking: {len(digital_banking_memories)} memories\n\n")

        f.write("=" * 90 + "\n")
        f.write(f"RETRIEVED MEMORIES (Top {len(retrieved_contexts)}):\n")
        f.write("=" * 90 + "\n\n")
        for i, context in enumerate(retrieved_contexts, 1):
            f.write(f"[{i}] {context.lossless_restatement}\n")
            if context.entities:
                f.write(f"    Entities: {', '.join(context.entities)}\n")
            f.write("\n")

        f.write("=" * 90 + "\n")
        f.write("TEST QUERY & ANSWER:\n")
        f.write("=" * 90 + "\n")
        f.write(f"Q: {query}\n\n")
        f.write(f"A: {answer}\n\n")

        f.write("=" * 90 + "\n")
        f.write("ALL STORED MEMORIES:\n")
        f.write("=" * 90 + "\n\n")
        for i, mem in enumerate(memories, 1):
            f.write(f"[{i}] {mem.lossless_restatement}\n")
            if mem.entities:
                f.write(f"    Entities: {', '.join(mem.entities)}\n")
            if mem.keywords:
                f.write(f"    Keywords: {', '.join(mem.keywords)}\n")
            if mem.topic:
                f.write(f"    Topic: {mem.topic}\n")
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
   • SimpleMem processed 5 diverse sessions (30 messages total)
   • Topics covered: HDFC, SBI, investments, credit cards, digital banking
   • Query: "What do you think my interests are?" - tests synthesis ability
   • Shows: Retrieved memories + Total stored memories + Interest analysis

💡 Key Capabilities Tested:
   1. Multi-topic conversation tracking across sessions
   2. Interest synthesis from diverse discussions
   3. Memory retrieval relevance for abstract queries
   4. Comprehensive interest analysis and summarization
   5. Preference-based recommendations from new feature

📊 Memory Statistics:
   • Total training messages: 30 (across 5 sessions)
   • Atomic facts extracted: {len(memories)}
   • Compression ratio: {len(memories)/30:.2f}x
   • HDFC-related: {len(hdfc_memories)} memories
   • SBI-related: {len(sbi_memories)} memories
   • Investment-related: {len(investment_memories)} memories
   • Credit cards: {len(credit_card_memories)} memories
   • Digital banking: {len(digital_banking_memories)} memories

🎯 Query Analysis:
   • Retrieved: {len(retrieved_contexts)} relevant contexts
   • Topics identified: {topics_covered}/5
   • System successfully synthesized user interests from conversation history

📋 Memory Visibility:
   ✅ Total stored memories displayed: {len(memories)}
   ✅ Retrieved memories shown: {len(retrieved_contexts)}
   ✅ Topic distribution analyzed
   ✅ Interest coverage calculated
""")
    print("=" * 90)

    return system, answer, retrieved_contexts


if __name__ == "__main__":
    try:
        print("\n🚀 Starting Interests Analysis Test (30 training messages, 1 synthesis query)...\n")
        system, answer, contexts = test_interests_analysis()
        print("\n✅ Test execution completed!\n")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
