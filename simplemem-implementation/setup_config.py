"""
Helper script to check and guide SimpleMem configuration setup.
"""
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'SimpleMem'))


def check_config():
    """Check if config.py exists and guide user setup."""

    config_path = os.path.join(os.path.dirname(__file__), '..', 'SimpleMem', 'config.py')
    config_example_path = os.path.join(os.path.dirname(__file__), '..', 'SimpleMem', 'config.py.example')

    print("=" * 80)
    print("SimpleMem Configuration Check")
    print("=" * 80)

    if os.path.exists(config_path):
        print("\n✅ config.py found!")

        try:
            import config

            print("\nConfiguration Settings:")
            print("-" * 80)
            print(f"API Key: {'***' + config.OPENAI_API_KEY[-4:] if len(config.OPENAI_API_KEY) > 20 else '⚠️  NEEDS CONFIGURATION'}")
            print(f"LLM Model: {config.LLM_MODEL}")
            print(f"Base URL: {config.OPENAI_BASE_URL or 'OpenAI (default)'}")
            print(f"Embedding Model: {config.EMBEDDING_MODEL}")
            print("-" * 80)

            if config.OPENAI_API_KEY == "your-api-key-here":
                print("\n⚠️  WARNING: You need to set your API key in config.py")
                print("\nOptions:")
                print("1. OpenAI: Get key from https://platform.openai.com/api-keys")
                print("2. Qwen/Alibaba: Get key from https://dashscope.console.aliyun.com/")
                print("3. Azure OpenAI: Use your Azure deployment credentials")
                print("4. Other: Use any OpenAI-compatible API endpoint")
                return False

            print("\n✅ Configuration looks good!")
            return True

        except Exception as e:
            print(f"\n❌ Error loading config.py: {e}")
            return False

    else:
        print("\n❌ config.py NOT FOUND!")
        print("\nYou need to create config.py from the example file.")
        print("\nSteps to set up:")
        print("-" * 80)
        print("1. Copy the example config:")
        print(f"   cp {config_example_path} {config_path}")
        print("\n2. Edit config.py and set your API credentials:")
        print("   - OPENAI_API_KEY = 'your-actual-api-key'")
        print("   - LLM_MODEL = 'gpt-4.1-mini' (or other model)")
        print("   - OPENAI_BASE_URL = None (or custom endpoint)")
        print("\n3. Choose your API provider:")
        print("   ")
        print("   Option A - OpenAI (recommended for testing):")
        print("   OPENAI_API_KEY = 'sk-proj-...'")
        print("   OPENAI_BASE_URL = None")
        print("   LLM_MODEL = 'gpt-4.1-mini'")
        print("   ")
        print("   Option B - Qwen/Alibaba Cloud:")
        print("   OPENAI_API_KEY = 'sk-...'")
        print("   OPENAI_BASE_URL = 'https://dashscope.aliyuncs.com/compatible-mode/v1'")
        print("   LLM_MODEL = 'qwen-plus-2025-07-28'")
        print("   ")
        print("   Option C - Other OpenAI-compatible API:")
        print("   OPENAI_API_KEY = 'your-key'")
        print("   OPENAI_BASE_URL = 'https://your-endpoint.com/v1'")
        print("   LLM_MODEL = 'your-model-name'")
        print("-" * 80)
        return False


if __name__ == "__main__":
    success = check_config()

    if not success:
        print("\n" + "=" * 80)
        print("Please configure config.py before running tests!")
        print("=" * 80)
        sys.exit(1)
    else:
        print("\n" + "=" * 80)
        print("Configuration is ready! You can now run the tests.")
        print("=" * 80)
        print("\nRun: python test_memory_preference.py")
