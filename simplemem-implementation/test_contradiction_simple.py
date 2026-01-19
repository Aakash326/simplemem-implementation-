"""
Test Entity Update - Contradiction Resolution
Tests if the system properly handles contradicting preferences
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../SimpleMem'))

from models.memory_entry import Dialogue
from main import SimpleMemSystem

print("=" * 80)
print("Testing Contradiction Resolution")
print("=" * 80)

# Initialize system
print("\n[1] Initializing SimpleMem...")
system = SimpleMemSystem(db_path="./test_contradiction.lance")
system.vector_store.clear()

# Session 1: User says HDFC is favorite
print("\n[2] Session 1: User states HDFC is favorite")
dialogues_1 = [
    Dialogue(dialogue_id=1, speaker="User", content="I want to invest in banks"),
    Dialogue(dialogue_id=2, speaker="AI", content="Great choice!"),
    Dialogue(dialogue_id=3, speaker="User", content="HDFC Bank is my favorite bank. I've been their customer for 10 years."),
    Dialogue(dialogue_id=4, speaker="AI", content="HDFC is excellent!"),
    Dialogue(dialogue_id=5, speaker="User", content="Tell me more about banking"),
    Dialogue(dialogue_id=6, speaker="AI", content="Sure, here's info"),
    Dialogue(dialogue_id=7, speaker="User", content="What about investments?"),
    Dialogue(dialogue_id=8, speaker="AI", content="Good question"),
    Dialogue(dialogue_id=9, speaker="User", content="I'm interested in savings"),
    Dialogue(dialogue_id=10, speaker="AI", content="That's wise"),
]

system.memory_builder.add_dialogues(dialogues_1)
print(f"   → Processed {system.memory_builder.processed_count} dialogues")

# Session 2: User says SBI is now favorite  
print("\n[3] Session 2: User states SBI is becoming favorite (CONTRADICTION)")
dialogues_2 = [
    Dialogue(dialogue_id=11, speaker="User", content="Tell me about SBI"),
    Dialogue(dialogue_id=12, speaker="AI", content="SBI is improving"),
    Dialogue(dialogue_id=13, speaker="User", content="I'm liking SBI nowadays - it's also becoming my favorite bank"),
    Dialogue(dialogue_id=14, speaker="AI", content="That's great!"),
    Dialogue(dialogue_id=15, speaker="User", content="What do you think?"),
    Dialogue(dialogue_id=16, speaker="AI", content="Both are good banks"),
    Dialogue(dialogue_id=17, speaker="User", content="I need more advice"),
    Dialogue(dialogue_id=18, speaker="AI", content="Happy to help"),
    Dialogue(dialogue_id=19, speaker="User", content="Thanks"),
    Dialogue(dialogue_id=20, speaker="AI", content="You're welcome"),
]

system.memory_builder.add_dialogues(dialogues_2)
print(f"   → Processed {system.memory_builder.processed_count} dialogues")

# Query
print("\n[4] Asking: What is my favorite bank?")
print("=" * 80)
answer = system.ask("What is my favorite bank?")

print("\n" + "=" * 80)
print("ANSWER:")
print("=" * 80)
print(answer)
print("=" * 80)

# Check the database
print("\n[5] Checking database state...")
all_entries = system.vector_store.get_all_entries()
print(f"\nTotal entries: {len(all_entries)}")

favorite_entries = [e for e in all_entries if 'favorite' in e.lossless_restatement.lower()]
print(f"\nEntries mentioning 'favorite': {len(favorite_entries)}")

for i, entry in enumerate(favorite_entries, 1):
    status = "🟢 ACTIVE" if entry.is_active else "🔴 INACTIVE"
    print(f"\n  [{i}] {status}")
    print(f"      Statement: {entry.lossless_restatement}")
    print(f"      Confidence: {entry.confidence}")
    print(f"      Update Type: {entry.update_type}")
    if entry.superseded_by:
        print(f"      Superseded by: {entry.superseded_by}")
    if entry.supersedes:
        print(f"      Supersedes: {entry.supersedes}")

print("\n" + "=" * 80)
print("Expected: Should mention BOTH HDFC and SBI, or only SBI (the newer preference)")
print("=" * 80)

# Analysis
mentions_hdfc = 'HDFC' in answer or 'hdfc' in answer.lower()
mentions_sbi = 'SBI' in answer or 'sbi' in answer.lower()
mentions_both = mentions_hdfc and mentions_sbi

print(f"\n✓ Mentions HDFC: {mentions_hdfc}")
print(f"✓ Mentions SBI: {mentions_sbi}")
print(f"✓ Mentions both: {mentions_both}")

if mentions_both:
    print("\n✅ SUCCESS: System recalled BOTH conflicting preferences!")
elif mentions_sbi and not mentions_hdfc:
    print("\n✅ SUCCESS: System correctly prioritized the newer preference (SBI)!")
elif mentions_hdfc and not mentions_sbi:
    print("\n⚠️  PARTIAL: System only recalled the older preference (HDFC)")
else:
    print("\n❌ FAIL: System didn't recall any preference")

print("\n" + "=" * 80)
