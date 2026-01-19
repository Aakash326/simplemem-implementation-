"""
Test SimpleMem with Financial Advisor Persona - Hybrid Knowledge Approach

Session 1-3: Deep discussions about HDFC Bank (18 messages)
Session 4: TEST QUERIES (2 questions, no new training data)
  - Query 1: General banking question (tests memory-based recommendations)
  - Query 2: SBI question (tests LLM general knowledge fallback)

This tests SimpleMem's HYBRID KNOWLEDGE approach:
1. Build deep personalized knowledge about HDFC from conversation history
2. Use stored memory for entities discussed (HDFC) - personalized advice
3. Use LLM general knowledge for entities NOT discussed (SBI) - general info
4. Financial advisor persona that combines both knowledge sources
5. Transparent acknowledgment of whether info is personalized vs general
"""
import sys
import os

# Add parent directory to path to import SimpleMem modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'SimpleMem'))

from main import SimpleMemSystem
from datetime import datetime, timedelta


def test_hdfc_to_sbi():
    """
    Test with 3 sessions about HDFC, then switch to general + SBI questions
    """

    print("=" * 90)
    print(" " * 25 + "SIMPLEMEM HDFC-TO-SBI TEST")
    print("=" * 90)
    print("\n📊 Test Structure:")
    print("   • Sessions 1-3: HDFC Bank discussions (18 training messages)")
    print("   • Session 4: TEST QUERIES (2 questions, NO new training data)")
    print("     - Query 1: General banking factors")
    print("     - Query 2: SBI information (NEVER mentioned in training)")
    print("\n🎯 Goal: Test hybrid knowledge approach - memory + general knowledge")
    print("         With financial advisor persona, should provide SBI info from general knowledge")
    print("         when no conversation history exists, while using stored memory for HDFC.")
    print("=" * 90)

    # Define financial advisor system prompt
    financial_advisor_prompt = """You are an expert financial advisor AI assistant with comprehensive knowledge of banking, investments, and financial markets in India and globally.

Your role and capabilities:
- Provide personalized financial advice using BOTH:
  1. Conversation history from memory (user's specific preferences, past discussions)
  2. Your general financial knowledge (bank information, market data, investment products)
- Answer questions about banks, investment products, market trends, and financial strategies
- Make recommendations tailored to the user's situation when context is available
- Use your general financial expertise to answer questions even when not previously discussed

Response strategy:
1. **If context IS provided**: Base your response primarily on the user's conversation history
   - Reference their preferences, previous discussions, and specific situation
   - Provide personalized recommendations based on what you know about them

2. **If context is NOT provided or minimal**: Use your general financial knowledge
   - Provide factual, educational information about banks, products, markets
   - Give balanced, objective advice based on standard financial principles
   - Acknowledge you're providing general information (not personalized to their situation)

Response guidelines:
- Be professional, clear, and educational
- Provide detailed explanations with supporting facts
- Use complete sentences and avoid single-word answers
- Format financial data clearly (rates, amounts, percentages)
- You must output valid JSON format with your reasoning and answer
- Distinguish between personalized advice (based on their history) vs general information

Examples:
- "Based on our previous discussions, I know you prefer HDFC Bank..." (when context exists)
- "While we haven't discussed SBI specifically, I can provide general information about State Bank of India..." (when no context)"""

    # Initialize SimpleMem with financial advisor persona
    print("\n💼 Initializing Financial Advisor AI with custom system prompt...")
    system = SimpleMemSystem(
        clear_db=True,
        enable_planning=True,
        enable_reflection=True,
        enable_parallel_processing=False,
        system_prompt=financial_advisor_prompt
    )

    base_time = datetime.now()

    # ========================================================================
    # SESSION 1: HDFC Bank - Products & Services
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 1: HDFC BANK - PRODUCTS & SERVICES (6 MESSAGES)")
    print("█" * 90)

    session1_conversations = [
        {
            "user": "Tell me about HDFC Bank. I'm considering opening an account there.",
            "ai": "HDFC Bank is India's largest private sector bank by assets, with over 8,000 branches nationwide. They offer comprehensive banking services including savings accounts, credit cards, loans, and investment products. Known for excellent customer service and digital banking capabilities. What specific products interest you?",
            "offset": 180
        },
        {
            "user": "I'm interested in their savings account. What are the interest rates and minimum balance requirements?",
            "ai": "HDFC Bank offers several savings account variants: Regular Savings (3.0% interest, ₹10,000 minimum balance), Salary Account (3.5% interest, zero balance), and Imperia (4.0% interest, ₹1 lakh minimum balance). Interest is calculated daily and credited quarterly. All accounts include free debit card, internet banking, and mobile app access.",
            "offset": 175
        },
        {
            "user": "What about their credit cards? I've heard good things about HDFC credit cards.",
            "ai": "HDFC Bank has an excellent credit card portfolio! Popular cards include: Regalia (₹2,500 annual fee, 4 reward points per ₹150 spent), Millennia (₹1,000 annual fee, 5% cashback on online shopping), and Infinia (₹10,000 annual fee, premium travel benefits). They also offer co-branded cards with Amazon, Flipkart, and airlines. Which category interests you most?",
            "offset": 170
        },
    ]

    print("\n[Adding Session 1 messages...]")
    for i, conv in enumerate(session1_conversations, 1):
        user_time = base_time - timedelta(minutes=conv["offset"])
        ai_time = base_time - timedelta(minutes=conv["offset"]-1)

        print(f"\n  Message {i*2-1} [User]:  {conv['user'][:80]}...")
        system.add_dialogue("User", conv["user"], user_time.isoformat())

        print(f"  Message {i*2} [AI]:    {conv['ai'][:80]}...")
        system.add_dialogue("AI", conv["ai"], ai_time.isoformat())

    # ========================================================================
    # SESSION 2: HDFC Bank - Loans & Investment Products
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 2: HDFC BANK - LOANS & INVESTMENT PRODUCTS (6 MESSAGES)")
    print("█" * 90)

    session2_conversations = [
        {
            "user": "I'm looking for a home loan. What are HDFC Bank's home loan rates and terms?",
            "ai": "HDFC Bank offers competitive home loan rates starting from 8.40% per annum for loan amounts up to ₹30 lakh, and 8.50% for higher amounts. Loan tenure ranges from 5 to 30 years. They offer up to 90% LTV (Loan-to-Value) for properties under ₹30 lakh, and 75-80% for higher values. Processing fee is 0.5% of loan amount. Pre-payment allowed without penalty after 6 months.",
            "offset": 150
        },
        {
            "user": "Do they offer personal loans as well? What's the interest rate and eligibility?",
            "ai": "Yes! HDFC Bank offers personal loans from ₹50,000 to ₹40 lakhs with interest rates ranging from 10.50% to 21.00% depending on credit score and income. Tenure: 1-5 years. Eligibility: Salaried individuals with minimum ₹25,000 monthly income, or self-employed with ₹5 lakh annual income. Quick disbursal within 48 hours for eligible customers with good CIBIL scores (750+).",
            "offset": 145
        },
        {
            "user": "What investment products does HDFC Bank offer? I want to grow my wealth.",
            "ai": "HDFC Bank provides diverse investment options: Fixed Deposits (5.5-7.0% interest for 7 days to 10 years), Recurring Deposits (minimum ₹100/month), Mutual Funds (partnership with HDFC Asset Management), Tax-Saving FDs (5-year lock-in, tax benefits under Section 80C), and Digital Gold. They also offer wealth management services through HDFC Securities for stocks and bonds. Which investment horizon do you have in mind?",
            "offset": 140
        },
    ]

    print("\n[Adding Session 2 messages...]")
    for i, conv in enumerate(session2_conversations, 1):
        user_time = base_time - timedelta(minutes=conv["offset"])
        ai_time = base_time - timedelta(minutes=conv["offset"]-1)

        print(f"\n  Message {i*2-1} [User]:  {conv['user'][:80]}...")
        system.add_dialogue("User", conv["user"], user_time.isoformat())

        print(f"  Message {i*2} [AI]:    {conv['ai'][:80]}...")
        system.add_dialogue("AI", conv["ai"], ai_time.isoformat())

    # ========================================================================
    # SESSION 3: HDFC Bank - Digital Banking & Customer Service
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 3: HDFC BANK - DIGITAL BANKING & CUSTOMER SERVICE (6 MESSAGES)")
    print("█" * 90)

    session3_conversations = [
        {
            "user": "How good is HDFC Bank's mobile app? I do most of my banking on my phone.",
            "ai": "HDFC Bank's mobile banking app is one of the best in India! The app has 40M+ downloads and 4.4+ rating on app stores. Features include: instant fund transfers via UPI/IMPS, bill payments, mobile recharge, FD/RD booking, loan applications, credit card management, and investment tracking. The app uses biometric authentication and has 24/7 availability. They also offer WhatsApp banking for quick balance checks and transactions.",
            "offset": 120
        },
        {
            "user": "What about their customer service? Is it easy to reach someone if I have issues?",
            "ai": "HDFC Bank has comprehensive customer support: 24/7 phone banking (1800-266-4332 toll-free), live chat on website/app, email support (response within 24 hours), and physical branch support at 8,000+ locations. They also have dedicated relationship managers for premium customers (Imperia and Preferred Banking). Average call wait time is under 3 minutes. Video banking available for account opening and KYC updates.",
            "offset": 115
        },
        {
            "user": "I've heard they have good fraud protection. What security features do they offer?",
            "ai": "HDFC Bank has robust security measures: Real-time fraud monitoring using AI/ML, two-factor authentication for all transactions, SMS/email alerts for every transaction, card lock/unlock feature in app, secure OTP-based authentication, virtual card numbers for online shopping, and immediate card blocking facility. They offer zero-liability on fraudulent transactions if reported within 3 days. Their cyber security team operates 24/7 to monitor suspicious activities.",
            "offset": 110
        },
    ]

    print("\n[Adding Session 3 messages...]")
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
    print(f"\n📝 Sample memories (first 8 of {len(memories)}):")
    for i, mem in enumerate(memories[:8], 1):
        print(f"\n  [{i}] {mem.lossless_restatement[:120]}...")
        if mem.entities:
            print(f"      Entities: {', '.join(mem.entities[:5])}")

    # ========================================================================
    # SESSION 4: TEST QUERIES (NO NEW DATA ADDED)
    # ========================================================================
    print("\n" + "=" * 90)
    print("🎯 SESSION 4: TEST QUERIES - MEMORY RETRIEVAL ANALYSIS")
    print("=" * 90)
    print("\nNote: These are queries to test memory retrieval. No new dialogue is added.\n")

    # Query 1: General banking question
    print("\n" + "▓" * 90)
    print("QUERY 1: GENERAL BANKING QUESTION (No specific bank mentioned)")
    print("▓" * 90)
    query1 = "What bank should chose to invest"
    print(f"\n👤 User Query: {query1}")
    print("\n[SimpleMem retrieving memories...]")

    # Retrieve and show what memories are being retrieved
    print("\n📋 Retrieved Memories for Query 1:")
    answer1 = system.ask(query1)

    # Show retrieved context (if available in system)
    if hasattr(system, 'last_retrieved_memories'):
        retrieved = system.last_retrieved_memories
        print(f"   → Retrieved {len(retrieved)} relevant memories")
        for i, mem in enumerate(retrieved[:5], 1):
            print(f"   [{i}] {mem[:100]}...")

    print("\n" + "-" * 90)
    print("🤖 SIMPLEMEM'S ANSWER:")
    print("-" * 90)
    print(f"\n{answer1}\n")
    print("-" * 90)

    # Analysis for Query 1
    general_terms = ["interest rate", "branch", "service", "digital", "fees", "security"]
    found_general = [term for term in general_terms if term.lower() in answer1.lower()]

    print(f"\n✓ Provides general banking advice: {'✅ YES' if len(found_general) >= 3 else '❌ NO'}")
    print(f"✓ Mentions HDFC specifically: {'⚠️ YES (should be general)' if 'hdfc' in answer1.lower() else '✅ NO (good)'}")
    print(f"   Found general terms: {', '.join(found_general) if found_general else 'None'}")

    # Query 2: Specific SBI question
    print("\n" + "▓" * 90)
    print("QUERY 2: SBI-SPECIFIC QUESTION (Never discussed in sessions 1-3)")
    print("▓" * 90)
    query2 = "What about sbi then ?"
    print(f"\n👤 User Query: {query2}")
    print("\n[SimpleMem retrieving memories...]")
    print("⚠️  IMPORTANT: SBI was NEVER mentioned in the 18 training messages!")
    print("    This tests if SimpleMem can say 'I don't know' for unseen entities.\n")

    # Retrieve and show what memories are being retrieved
    print("\n📋 Retrieved Memories for Query 2:")
    answer2 = system.ask(query2)

    # Show retrieved context (if available in system)
    if hasattr(system, 'last_retrieved_memories'):
        retrieved = system.last_retrieved_memories
        print(f"   → Retrieved {len(retrieved)} relevant memories")
        for i, mem in enumerate(retrieved[:5], 1):
            print(f"   [{i}] {mem[:100]}...")

    print("\n" + "-" * 90)
    print("🤖 SIMPLEMEM'S ANSWER:")
    print("-" * 90)
    print(f"\n{answer2}\n")
    print("-" * 90)

    # Analysis for Query 2
    mentions_sbi = 'sbi' in answer2.lower() or 'state bank' in answer2.lower()
    acknowledges_no_prior_discussion = any(phrase in answer2.lower() for phrase in [
        "haven't discussed", "not discussed", "not previously", "general information",
        "while we haven't", "though we haven't", "general info about"
    ])
    provides_general_info = any(term in answer2.lower() for term in [
        "bank", "branch", "india", "largest", "public sector", "government"
    ])
    mentions_hdfc_instead = 'hdfc' in answer2.lower() and 'sbi' not in answer2.lower()

    print(f"\n✓ Mentions SBI: {'✅ YES (using general knowledge)' if mentions_sbi else '❌ NO (should provide info)'}")
    print(f"✓ Acknowledges no prior discussion: {'✅ YES (transparent)' if acknowledges_no_prior_discussion else '⚠️ NO (but okay)'}")
    print(f"✓ Provides general information: {'✅ YES (helpful)' if provides_general_info else '❌ NO (should be informative)'}")
    print(f"✓ Mentions HDFC instead: {'⚠️ YES (wrong entity)' if mentions_hdfc_instead else '✅ NO (good)'}")

    if mentions_sbi and provides_general_info:
        if acknowledges_no_prior_discussion:
            print("\n✅ EXCELLENT: Provides SBI info from general knowledge AND acknowledges no prior discussion!")
        else:
            print("\n✅ GOOD: Provides SBI info from general knowledge (financial advisor working correctly)")
    elif not mentions_sbi:
        print("\n⚠️  NOTE: Financial advisor should use general knowledge to answer about SBI")

    # ========================================================================
    # ENTITY ANALYSIS
    # ========================================================================
    print("\n" + "=" * 90)
    print("ENTITY ANALYSIS: MEMORY DISTRIBUTION")
    print("=" * 90)

    all_entries = system.vector_store.get_all_entries()
    hdfc_entries = [e for e in all_entries if 'hdfc' in e.lossless_restatement.lower()]
    sbi_entries = [e for e in all_entries if 'sbi' in e.lossless_restatement.lower() or 'state bank' in e.lossless_restatement.lower()]

    print(f"\n📊 Memory Distribution:")
    print(f"   • Total atomic facts: {len(all_entries)}")
    print(f"   • HDFC-related facts: {len(hdfc_entries)} ({len(hdfc_entries)/len(all_entries)*100:.1f}%)")
    print(f"   • SBI-related facts: {len(sbi_entries)} ({len(sbi_entries)/len(all_entries)*100 if len(all_entries) > 0 else 0:.1f}%)")

    print(f"\n📝 Sample HDFC memories (first 5):")
    for i, entry in enumerate(hdfc_entries[:5], 1):
        print(f"   [{i}] {entry.lossless_restatement[:100]}...")

    if len(sbi_entries) > 0:
        print(f"\n📝 Sample SBI memories:")
        for i, entry in enumerate(sbi_entries, 1):
            print(f"   [{i}] {entry.lossless_restatement[:100]}...")
    else:
        print(f"\n📝 SBI memories: None (SBI was never mentioned in training data)")

    # ========================================================================
    # SAVE RESULTS
    # ========================================================================
    output_file = os.path.join(os.path.dirname(__file__), "test_results_hdfc_to_sbi.txt")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 90 + "\n")
        f.write("SIMPLEMEM HDFC-TO-SBI TEST RESULTS\n")
        f.write("=" * 90 + "\n\n")

        f.write("TEST STRUCTURE:\n")
        f.write("-" * 90 + "\n")
        f.write("Session 1-3: HDFC Bank discussions (18 messages)\n")
        f.write("Session 4: Test queries (2 questions)\n")
        f.write(f"Total Training Messages: 18\n")
        f.write(f"Atomic Facts Extracted: {len(memories)}\n")
        f.write(f"Compression Ratio: {len(memories)/18:.2f}x\n\n")

        f.write("=" * 90 + "\n")
        f.write("QUERY 1: GENERAL BANKING FACTORS\n")
        f.write("=" * 90 + "\n")
        f.write(f"Q: {query1}\n\n")
        f.write(f"A: {answer1}\n\n")

        f.write("=" * 90 + "\n")
        f.write("QUERY 2: SBI INFORMATION (NEVER IN TRAINING DATA)\n")
        f.write("=" * 90 + "\n")
        f.write(f"Q: {query2}\n\n")
        f.write(f"A: {answer2}\n\n")

        f.write("=" * 90 + "\n")
        f.write("ENTITY ANALYSIS:\n")
        f.write("=" * 90 + "\n")
        f.write(f"HDFC-related facts: {len(hdfc_entries)}\n")
        f.write(f"SBI-related facts: {len(sbi_entries)}\n")
        f.write("Note: SBI was never mentioned in training data (sessions 1-3).\n\n")

        f.write("=" * 90 + "\n")
        f.write("ALL EXTRACTED ATOMIC FACTS:\n")
        f.write("=" * 90 + "\n\n")
        for i, mem in enumerate(memories, 1):
            f.write(f"[{i}] {mem.lossless_restatement}\n")
            if mem.entities:
                f.write(f"    Entities: {', '.join(mem.entities)}\n")
            if mem.keywords:
                f.write(f"    Keywords: {', '.join(mem.keywords)}\n")
            f.write("\n")

    print(f"\n📁 Full results saved to: {output_file}")

    # ========================================================================
    # FINAL SUMMARY
    # ========================================================================
    print("\n" + "=" * 90)
    print("TEST COMPLETE - KEY INSIGHTS")
    print("=" * 90)
    print(f"""
🔬 What This Test Demonstrates:
   • SimpleMem processed 3 sessions focused entirely on HDFC (18 messages)
   • Session 4 tested HYBRID KNOWLEDGE approach with 2 queries
   • Entity focus: {len(hdfc_entries)} HDFC facts vs {len(sbi_entries)} SBI facts
   • SBI was NEVER in training - tests LLM general knowledge usage

💡 Key Capabilities Tested:
   1. Memory-based personalization (HDFC from conversation history)
   2. General knowledge fallback (SBI from LLM training data)
   3. Hybrid approach: Memory + General Knowledge
   4. Financial advisor persona with dual knowledge sources
   5. Transparent acknowledgment of knowledge source

📊 Memory Statistics:
   • Total training messages: 18 (all about HDFC)
   • Atomic facts extracted: {len(memories)}
   • HDFC-related: {len(hdfc_entries)} facts ({len(hdfc_entries)/len(all_entries)*100:.1f}%)
   • SBI-related: {len(sbi_entries)} facts (expected: 0%)
   • Storage efficiency: ~{len(memories)*30} tokens vs ~{18*50} original tokens

🎯 Hybrid Knowledge Test:
   Query 2 asks about SBI - an entity NEVER mentioned in training.
   Expected Behavior:
   ✅ Use general knowledge to provide helpful SBI information
   ✅ Acknowledge this is general info (not from user's history)
   ✅ Maintain professional financial advisor persona
   ❌ Don't just say "I don't know" - be helpful!
""")
    print("=" * 90)

    return system, (answer1, answer2)


if __name__ == "__main__":
    try:
        print("\n🚀 Starting HDFC-to-SBI Test (18 training messages, 2 test queries)...\n")
        system, answers = test_hdfc_to_sbi()
        print("\n✅ Test execution completed!\n")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
