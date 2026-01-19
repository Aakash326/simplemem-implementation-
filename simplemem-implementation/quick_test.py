"""
Quick test to verify the fix works.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'SimpleMem'))

from main import SimpleMemSystem

print("Testing SimpleMem with Groq/Llama...")
print("=" * 60)

# Initialize
system = SimpleMemSystem(clear_db=True)

# Add simple test dialogues
print("\nAdding test dialogues...")
system.add_dialogue("User", "I'm interested in HDFC Bank stock", "2026-01-16T10:00:00")
system.add_dialogue("AI", "HDFC Bank is a strong performer trading at ₹1,650", "2026-01-16T10:01:00")

# Finalize
print("\nProcessing memories...")
system.finalize()

# Check stored memories
memories = system.get_all_memories()
print(f"\n✅ Stored {len(memories)} memory entries")

if len(memories) > 0:
    print("\nMemories:")
    for i, mem in enumerate(memories, 1):
        print(f"{i}. {mem.lossless_restatement}")

    # Test retrieval
    print("\n" + "=" * 60)
    print("Testing retrieval...")
    answer = system.ask("What stock is the user interested in?")
    print(f"\nAnswer: {answer}")
else:
    print("\n❌ No memories stored - check the error above")

print("\n" + "=" * 60)
