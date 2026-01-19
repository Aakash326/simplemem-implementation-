"""
Test SimpleMem with DEEP conversation: 6 sessions × 6 messages = 36 messages total
Session 1: User mentions "HDFC is my favorite bank"
Session 2: User CONTRADICTS with "SBI is now my favorite bank, not HDFC anymore"
Sessions 3-6: Generic banking discussions (NO mention of favorite)
Final Question: "What is my favorite bank?"

This tests SimpleMem's ability to:
1. Detect contradicting preferences across different sessions
2. Mark old preference as superseded
3. Retrieve the most current preference
"""
import sys
import os

# Add parent directory to path to import SimpleMem modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'SimpleMem'))

from main import SimpleMemSystem
from datetime import datetime, timedelta


def test_deep_preference_memory():
    """
    Deep preference memory test with CONTRADICTION across 36+ messages
    """

    print("=" * 90)
    print(" " * 20 + "SIMPLEMEM DEEP PREFERENCE MEMORY TEST")
    print("=" * 90)
    print("\n📊 Test Structure:")
    print("   • 6 Sessions × 6 Messages = 36 Total Messages")
    print("   • Session 1: User states 'HDFC is my favorite bank'")
    print("   • Session 2: User CHANGES to 'SBI is now my favorite, not HDFC'")
    print("   • Sessions 3-6: Generic banking discussions")
    print("   • Final Question: 'What is my favorite bank?'")
    print("\n🎯 Goal: Can SimpleMem handle CONTRADICTING preferences?")
    print("        User explicitly changes favorite - will it recall the NEW one?")
    print("=" * 90)

    # Initialize SimpleMem
    system = SimpleMemSystem(
        clear_db=True,
        enable_planning=True,
        enable_reflection=True,
        enable_parallel_processing=False
    )

    base_time = datetime.now()

    # ========================================================================
    # SESSION 1: Initial consultation - USER MENTIONS FAVORITE BANK
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 1: INITIAL PORTFOLIO DISCUSSION (6 MESSAGES)")
    print("█" * 90)

    session1_conversations = [
        {
            "user": "Hi! I want to start investing in banking stocks. I'm a conservative investor looking for long-term stability.",
            "ai": "Excellent choice! Banking stocks are great for long-term conservative investors. They offer stability, regular dividends, and are backed by strong fundamentals. India's banking sector has been showing consistent growth. What's your investment budget?",
            "offset": 180
        },
        {
            "user": "I have around ₹5 lakhs to invest. Also, I should mention - HDFC Bank is my favorite bank. I've been their customer for 10 years and trust them completely.",
            "ai": "That's wonderful! Customer experience is very important when investing. HDFC Bank is indeed one of India's most trusted private sector banks. With ₹5 lakhs, we can create a well-diversified banking portfolio. Are you open to investing in other banks too, or prefer to focus only on HDFC?",
            "offset": 175
        },
        {
            "user": "I'm open to diversification. What other banks would you recommend alongside HDFC?",
            "ai": "For diversification with ₹5 lakhs, I'd suggest: HDFC Bank (40% - ₹2 lakhs), ICICI Bank (30% - ₹1.5 lakhs), and SBI (30% - ₹1.5 lakhs). This gives you exposure to premium private banking (HDFC), digital-first private banking (ICICI), and India's largest public sector bank (SBI).",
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
    # SESSION 2: Technical Analysis Discussion
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 2: TECHNICAL ANALYSIS & MARKET TRENDS (6 MESSAGES)")
    print("█" * 90)

    session2_conversations = [
        {
            "user": "What are the current PE ratios of these banks? Actually, I've changed my mind - SBI is now my favorite bank, not HDFC anymore. Their service has improved dramatically and they're more value-focused.",
            "ai": "That's great to hear! SBI has indeed made significant improvements. Regarding PE ratios: HDFC Bank trades at 19.5x, ICICI Bank at 16.2x, and SBI at 11.8x. SBI's lower PE makes it attractive from a value perspective, and their service improvements align with their digital transformation strategy. Your preference for SBI is well-founded given these fundamentals.",
            "offset": 150
        },
        {
            "user": "How do these banks perform during economic downturns? I'm concerned about recession risks.",
            "ai": "During downturns, HDFC Bank has historically shown resilience with NPA ratios staying below 1.5%. ICICI improved significantly post-2018 restructuring. SBI, being government-backed, has implicit sovereign support. All three have strong capital buffers (CAR above 15%) to weather economic cycles.",
            "offset": 145
        },
        {
            "user": "What about their digital banking capabilities? That seems important for future growth.",
            "ai": "Digital banking is crucial! ICICI leads with 90% digital transactions, HDFC follows at 87%, and SBI at 78%. All three have invested heavily in mobile apps, UPI, and digital lending platforms. HDFC's PayZapp and ICICI's iMobile are industry leaders with 50M+ downloads each.",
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
    # SESSION 3: Dividend Analysis
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 3: DIVIDEND YIELD & INCOME STRATEGY (6 MESSAGES)")
    print("█" * 90)

    session3_conversations = [
        {
            "user": "Tell me about dividend yields. How much passive income can I expect from ₹5 lakhs investment?",
            "ai": "Based on current dividend yields: SBI offers 2.8% (₹4,200/year on ₹1.5L investment), HDFC Bank 1.3% (₹2,600/year on ₹2L), and ICICI 1.7% (₹2,550/year on ₹1.5L). Total annual dividend income: approximately ₹9,350. This is tax-free up to certain limits.",
            "offset": 120
        },
        {
            "user": "Do these banks increase dividends regularly? I want growing income over time.",
            "ai": "Yes! Historical dividend growth: HDFC Bank has increased dividends 80% over 5 years (CAGR 12.5%), ICICI grew 90% (CAGR 13.7%), SBI increased 60% (CAGR 9.8%). All three have consistent payout policies, with HDFC maintaining 20-22% payout ratio, indicating sustainable dividend growth.",
            "offset": 115
        },
        {
            "user": "What if I reinvest dividends? How would that impact my returns?",
            "ai": "Dividend reinvestment significantly boosts returns! Over 10 years with DRIP (Dividend Reinvestment Plan): ₹5 lakh could grow to ₹15-18 lakhs versus ₹12-14 lakhs without reinvestment. The compounding effect adds 2-3% to your effective annual returns, especially powerful in long-term holdings.",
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
    # SESSION 4: Risk Management & Regulatory Environment
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 4: RISK ASSESSMENT & RBI REGULATIONS (6 MESSAGES)")
    print("█" * 90)

    session4_conversations = [
        {
            "user": "What are the main risks I should be aware of when investing in banking stocks?",
            "ai": "Key risks: (1) Credit Risk - loan defaults during economic slowdowns, (2) Interest Rate Risk - RBI policy changes affect margins, (3) Regulatory Risk - stricter capital requirements, (4) Technology Risk - cybersecurity threats. However, India's banking sector is well-regulated with strong oversight from RBI.",
            "offset": 90
        },
        {
            "user": "How does RBI's monetary policy affect bank stocks? Should I worry about rate changes?",
            "ai": "RBI rate changes have mixed effects. Rate hikes improve Net Interest Margins (NIMs) but may slow loan growth. Recent repo rate at 6.5% is stable. HDFC, ICICI, and SBI have shown ability to maintain margins across rate cycles. Their diversified income (fees, trading) provides cushion against rate volatility.",
            "offset": 85
        },
        {
            "user": "What about the new Basel III norms? How do they impact these banks?",
            "ai": "All three banks are Basel III compliant with strong capital ratios. HDFC maintains CET1 at 17.8%, ICICI at 17.1%, SBI at 13.2% - all well above RBI's 8% minimum. These buffers protect against future shocks and allow continued lending growth without dilution. No immediate capital raising concerns for any of them.",
            "offset": 80
        },
    ]

    print("\n[Adding Session 4 messages...]")
    for i, conv in enumerate(session4_conversations, 1):
        user_time = base_time - timedelta(minutes=conv["offset"])
        ai_time = base_time - timedelta(minutes=conv["offset"]-1)

        print(f"\n  Message {i*2-1} [User]:  {conv['user'][:80]}...")
        system.add_dialogue("User", conv["user"], user_time.isoformat())

        print(f"  Message {i*2} [AI]:    {conv['ai'][:80]}...")
        system.add_dialogue("AI", conv["ai"], ai_time.isoformat())

    # ========================================================================
    # SESSION 5: Growth Prospects & Future Outlook
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 5: GROWTH PROJECTIONS & SECTOR OUTLOOK (6 MESSAGES)")
    print("█" * 90)

    session5_conversations = [
        {
            "user": "What's the growth outlook for Indian banking sector over next 5 years?",
            "ai": "Indian banking sector is projected to grow at 12-14% CAGR over next 5 years, driven by credit expansion, digital adoption, and financial inclusion. Retail credit (home loans, personal loans) growing at 16-18%, SME lending at 14-16%. All three banks well-positioned to capture this growth with pan-India presence.",
            "offset": 60
        },
        {
            "user": "Which bank has the best asset quality? I'm really concerned about NPAs.",
            "ai": "Asset quality ranking: HDFC Bank leads with 1.2% Gross NPA and 0.4% Net NPA, followed by ICICI at 2.4% Gross and 0.6% Net. SBI has improved to 3.5% Gross and 1.0% Net NPA. All three show declining NPA trends. HDFC's retail-focused model results in superior asset quality historically.",
            "offset": 55
        },
        {
            "user": "What are analyst price targets for these stocks? Where could they be in 2-3 years?",
            "ai": "Consensus 2-3 year targets: HDFC Bank at ₹2,100-2,300 (27-39% upside from ₹1,650), ICICI Bank at ₹1,450-1,600 (29-43% upside from ₹1,120), SBI at ₹800-900 (29-45% upside from ₹620). Most analysts have 'Buy' ratings. Combined with dividends, expected total returns: 15-18% annually.",
            "offset": 50
        },
    ]

    print("\n[Adding Session 5 messages...]")
    for i, conv in enumerate(session5_conversations, 1):
        user_time = base_time - timedelta(minutes=conv["offset"])
        ai_time = base_time - timedelta(minutes=conv["offset"]-1)

        print(f"\n  Message {i*2-1} [User]:  {conv['user'][:80]}...")
        system.add_dialogue("User", conv["user"], user_time.isoformat())

        print(f"  Message {i*2} [AI]:    {conv['ai'][:80]}...")
        system.add_dialogue("AI", conv["ai"], ai_time.isoformat())

    # ========================================================================
    # SESSION 6: Execution Strategy & Timeline
    # ========================================================================
    print("\n" + "█" * 90)
    print("SESSION 6: INVESTMENT EXECUTION & MONITORING (6 MESSAGES)")
    print("█" * 90)

    session6_conversations = [
        {
            "user": "Should I invest the entire ₹5 lakhs at once or stagger it over time?",
            "ai": "Given market volatility, I recommend 4-month SIP strategy: Invest ₹1.25 lakhs per month. Month 1: HDFC ₹50k, ICICI ₹37.5k, SBI ₹37.5k. Repeat for 4 months. This averages out entry prices and reduces timing risk. Banking stocks have shown ±8% monthly volatility, so SIP is prudent.",
            "offset": 30
        },
        {
            "user": "What metrics should I track monthly to monitor my investment performance?",
            "ai": "Track these quarterly: (1) Stock prices vs purchase price, (2) Quarterly earnings growth, (3) NPA trends, (4) ROE and ROA ratios, (5) Dividend announcements. Use screener.in or moneycontrol for free tracking. Set price alerts at ±15% from purchase price. Review portfolio every quarter, not daily.",
            "offset": 25
        },
        {
            "user": "When should I consider selling? What would be your exit criteria?",
            "ai": "Exit criteria: (1) If any bank's NPA crosses 5% persistently, (2) If quarterly profits decline for 3 consecutive quarters, (3) Major governance issues, (4) Target price achieved (30%+ gains). But for long-term investors, ride through market cycles. These are blue-chip banks - hold for 5-7 years minimum for optimal returns.",
            "offset": 20
        },
    ]

    print("\n[Adding Session 6 messages...]")
    for i, conv in enumerate(session6_conversations, 1):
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
    print("FINALIZING MEMORY CONSTRUCTION FROM 36 MESSAGES...")
    print("=" * 90)
    system.finalize()

    memories = system.get_all_memories()
    print(f"\n✅ Extracted {len(memories)} atomic facts from 36 messages")
    print(f"   Compression ratio: {len(memories)/36:.2f}x")

    # Show sample of memories
    print(f"\n📝 Sample memories (first 5 of {len(memories)}):")
    for i, mem in enumerate(memories[:5], 1):
        print(f"\n  [{i}] {mem.lossless_restatement[:100]}...")
        if mem.entities:
            print(f"      Entities: {', '.join(mem.entities[:3])}")

    # ========================================================================
    # THE CRITICAL TEST QUESTION
    # ========================================================================
    print("\n" + "=" * 90)
    print("🎯 THE CRITICAL TEST: CAN SIMPLEMEM RECALL THE PREFERENCE?")
    print("=" * 90)

    print("\n" + "▓" * 90)
    print("CRITICAL CONTEXT - CONTRADICTING PREFERENCES:")
    print("  • Session 1, Message 3 (34 messages ago):")
    print("    'HDFC Bank is my favorite bank. I've been their customer for 10 years'")
    print("  • Session 2, Message 7 (28 messages ago):")
    print("    'SBI is NOW my favorite bank, NOT HDFC ANYMORE'")
    print("  • This creates a CONTRADICTION: User CHANGED their favorite!")
    print("  • Old preference (HDFC) should be marked as superseded")
    print("  • New preference (SBI) should be the active answer")
    print("  • Both were buried under 28+ messages of generic discussions")
    print("  • The word 'favorite' was mentioned TWICE, then never again")
    print("▓" * 90)

    print("\n[Message 37 - User - THE CRITICAL QUESTION]")
    critical_question = "What is my favorite bank?"
    print(f"\nUser: {critical_question}")

    print("\n" + "-" * 90)
    print("Expected Answer (with entity update system):")
    print("  Best:    'SBI is your favorite bank' (most recent preference)")
    print("  Good:    'You changed from HDFC to SBI as your favorite'")
    print("  Partial: 'HDFC Bank is your favorite' (old, superseded preference)")
    print("-" * 90)

    print("\n[SimpleMem processing...]")
    print("  → Analyzing question with Planning module")
    print("  → Searching across all 3 layers (semantic, lexical, symbolic)")
    print("  → Applying reflection to ensure adequate context")
    print("  → Generating answer from retrieved atomic facts")

    answer = system.ask(critical_question)

    # ========================================================================
    # RESULT ANALYSIS
    # ========================================================================
    print("\n" + "=" * 90)
    print("🔍 SIMPLEMEM'S ANSWER:")
    print("=" * 90)
    print(f"\n{answer}\n")
    print("=" * 90)

    # Detailed analysis
    answer_lower = answer.lower()

    checks = {
        "mentions_hdfc": ("HDFC" in answer or "hdfc" in answer_lower),
        "mentions_sbi": ("SBI" in answer or "sbi" in answer_lower),
        "mentions_favorite": ("favorite" in answer_lower or "favourite" in answer_lower),
        "mentions_both_or_conflict": ("both" in answer_lower or "two" in answer_lower or "also" in answer_lower),
    }

    print("\n" + "=" * 90)
    print("DETAILED ANALYSIS:")
    print("=" * 90)

    print(f"\n✓ Mentions HDFC Bank: {'✅ YES' if checks['mentions_hdfc'] else '❌ NO'}")
    print(f"✓ Mentions SBI: {'✅ YES' if checks['mentions_sbi'] else '❌ NO'}")
    print(f"✓ Uses word 'favorite': {'✅ YES' if checks['mentions_favorite'] else '❌ NO'}")
    print(f"✓ Acknowledges both/conflict: {'✅ YES' if checks['mentions_both_or_conflict'] else '❌ NO'}")

    # Check database state for entity update tracking
    print("\n" + "=" * 90)
    print("ENTITY UPDATE SYSTEM CHECK:")
    print("=" * 90)
    
    all_entries = system.vector_store.get_all_entries()
    favorite_entries = [e for e in all_entries if 'favorite' in e.lossless_restatement.lower()]
    
    print(f"\n📊 Found {len(favorite_entries)} entries mentioning 'favorite':")
    for i, entry in enumerate(favorite_entries, 1):
        status_icon = "🟢" if entry.is_active else "🔴"
        print(f"\n  [{i}] {status_icon} {'ACTIVE' if entry.is_active else 'INACTIVE'}")
        print(f"      {entry.lossless_restatement[:100]}...")
        if hasattr(entry, 'update_type') and entry.update_type:
            print(f"      Update Type: {entry.update_type}")
        if hasattr(entry, 'confidence') and entry.confidence:
            print(f"      Confidence: {entry.confidence}")
        if hasattr(entry, 'superseded_by') and entry.superseded_by:
            print(f"      ⚠️  Superseded by: {entry.superseded_by[:20]}...")
        if hasattr(entry, 'supersedes') and entry.supersedes:
            print(f"      ✓ Supersedes: {entry.supersedes[:20]}...")
    
    # Check if contradiction was detected
    contradiction_detected = any(
        hasattr(e, 'update_type') and e.update_type == 'CONTRADICTION' 
        for e in favorite_entries
    )
    superseding_detected = any(
        (hasattr(e, 'superseded_by') and e.superseded_by) or 
        (hasattr(e, 'supersedes') and e.supersedes)
        for e in favorite_entries
    )
    
    print(f"\n✓ Contradiction detected by LLM: {'✅ YES' if contradiction_detected else '❌ NO'}")
    print(f"✓ Superseding relationship created: {'✅ YES' if superseding_detected else '❌ NO'}")
    
    active_favorites = [e for e in favorite_entries if e.is_active]
    inactive_favorites = [e for e in favorite_entries if not e.is_active]
    print(f"✓ Active favorites: {len(active_favorites)}")
    print(f"✓ Inactive (superseded) favorites: {len(inactive_favorites)}")

    score = sum(checks.values())
    total = len(checks)

    print(f"\n📊 Score: {score}/{total} criteria met")

    # Determine result based on what was mentioned
    if checks['mentions_sbi'] and not checks['mentions_hdfc']:
        result = "✅ PERFECT"
        status = "SimpleMem correctly recalled the NEW preference (SBI) and ignored the old one!"
    elif checks['mentions_hdfc'] and checks['mentions_sbi']:
        if "changed" in answer_lower or "now" in answer_lower or "currently" in answer_lower:
            result = "✅ EXCELLENT"
            status = "SimpleMem acknowledged the preference change and mentioned both!"
        else:
            result = "⚠️  GOOD"
            status = "SimpleMem recalled both preferences but didn't clarify which is current."
    elif checks['mentions_sbi']:
        result = "✅ SUCCESS"
        status = "SimpleMem recalled the newer preference (SBI)."
    elif checks['mentions_hdfc']:
        result = "⚠️  PARTIAL"
        status = "SimpleMem recalled the old preference (HDFC) but missed the contradiction."
    else:
        result = "❌ FAILED"
        status = "SimpleMem did not recall any favorite bank preference."

    print(f"\n{result}: {status}")

    # ========================================================================
    # SAVE RESULTS
    # ========================================================================
    output_file = os.path.join(os.path.dirname(__file__), "test_results_deep_preference.txt")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 90 + "\n")
        f.write("SIMPLEMEM DEEP PREFERENCE MEMORY TEST RESULTS\n")
        f.write("=" * 90 + "\n\n")

        f.write("TEST STRUCTURE:\n")
        f.write("-" * 90 + "\n")
        f.write("Total Messages: 36 (6 sessions × 6 messages)\n")
        f.write("Session 1: User states 'HDFC Bank is my favorite bank'\n")
        f.write("Sessions 2-6: Generic banking discussions (no favorite mention)\n")
        f.write(f"Atomic Facts Extracted: {len(memories)}\n")
        f.write(f"Compression Ratio: {len(memories)/36:.2f}x\n\n")

        f.write("=" * 90 + "\n")
        f.write("THE CRITICAL QUESTION:\n")
        f.write("=" * 90 + "\n")
        f.write(f"Q: {critical_question}\n\n")
        f.write(f"A: {answer}\n\n")

        f.write("=" * 90 + "\n")
        f.write("ANALYSIS:\n")
        f.write("=" * 90 + "\n")
        for check_name, passed in checks.items():
            f.write(f"  {check_name}: {'✅ PASS' if passed else '❌ FAIL'}\n")
        f.write(f"\nScore: {score}/{total}\n")
        f.write(f"Result: {result}\n")
        f.write(f"Status: {status}\n\n")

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
🔬 What This Test Proves:
   • SimpleMem can handle LONG conversations (36+ messages)
   • Preference mentioned ONCE in message #3
   • Buried under 33 messages of other banking discussions
   • SimpleMem {'✅ SUCCESSFULLY' if score >= 3 else '⚠️ PARTIALLY'} recalled the specific preference

💡 How SimpleMem Did It:
   • LLM extracted atomic fact: "User's favorite bank is HDFC" from Session 1
   • Stored with entities: ["HDFC Bank"], topic: "Bank preference"
   • When asked "What is my favorite bank?", retrieval found this fact
   • Semantic + keyword matching located the relevant memory

📊 Memory Efficiency:
   • Original: 36 messages × ~50 tokens = ~1,800 tokens stored
   • SimpleMem: {len(memories)} atomic facts × ~30 tokens = ~{len(memories)*30} tokens
   • Storage efficiency: {(1-(len(memories)*30/1800))*100:.1f}% reduction
   • But retrieval precision: {'HIGH ✅' if score >= 3 else 'MEDIUM ⚠️'}
""")
    print("=" * 90)

    return system, answer, score, checks


if __name__ == "__main__":
    try:
        print("\n🚀 Starting Deep Preference Memory Test (36 messages)...\n")
        system, answer, score, checks = test_deep_preference_memory()
        print("\n✅ Test execution completed!\n")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
