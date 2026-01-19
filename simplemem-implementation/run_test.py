"""
Simple runner script to execute the preference memory test.
"""
import sys
import os

# Ensure the SimpleMem module can be imported
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'SimpleMem'))

from test_memory_preference import test_preference_memory


if __name__ == "__main__":
    print("Starting SimpleMem Preference Memory Test...\n")

    try:
        system, answer, contexts = test_preference_memory()
        print("\n" + "=" * 80)
        print("SUMMARY")
        print("=" * 80)
        print(f"\nTotal memory entries stored: {len(system.get_all_memories())}")
        print(f"Retrieved contexts for test question: {len(contexts)}")
        print(f"\nFinal Answer:\n{answer}")
        print("\n" + "=" * 80)

    except Exception as e:
        print(f"\nError running test: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
