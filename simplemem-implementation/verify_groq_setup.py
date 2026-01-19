"""
Verify Groq API setup and test connection before running main tests.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'SimpleMem'))

try:
    from openai import OpenAI
    import config
    from dotenv import load_dotenv

    load_dotenv()

    print("=" * 80)
    print("Groq API Setup Verification")
    print("=" * 80)

    print("\n1. Configuration Check")
    print("-" * 80)
    print(f"API Key: {config.OPENAI_API_KEY[:20]}...{config.OPENAI_API_KEY[-4:]}")
    print(f"Base URL: {config.OPENAI_BASE_URL}")
    print(f"Model: {config.LLM_MODEL}")
    print(f"Embedding Model: {config.EMBEDDING_MODEL}")
    print(f"Window Size: {config.WINDOW_SIZE}")
    print("✅ Configuration loaded successfully")

    print("\n2. Testing Groq API Connection")
    print("-" * 80)

    # Test API connection
    client = OpenAI(
        api_key=config.OPENAI_API_KEY,
        base_url=config.OPENAI_BASE_URL
    )

    print("Sending test request to Groq...")
    response = client.chat.completions.create(
        model=config.LLM_MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say 'Hello, SimpleMem test!' in one short sentence."}
        ],
        temperature=0.7,
        max_tokens=50
    )

    test_response = response.choices[0].message.content
    print(f"Response: {test_response}")
    print("✅ Groq API connection successful!")

    print("\n3. Testing JSON Format (Important for SimpleMem)")
    print("-" * 80)

    response = client.chat.completions.create(
        model=config.LLM_MODEL,
        messages=[
            {"role": "system", "content": "You are a JSON generator. Always respond with valid JSON."},
            {"role": "user", "content": 'Create a simple JSON object with fields: name="Test", status="success"'}
        ],
        temperature=0.1,
        response_format={"type": "json_object"}
    )

    json_response = response.choices[0].message.content
    print(f"JSON Response: {json_response}")

    # Try to parse it
    import json
    parsed = json.loads(json_response)
    print(f"Parsed JSON: {parsed}")
    print("✅ JSON format working!")

    print("\n4. Testing Embedding Model")
    print("-" * 80)

    from utils.embedding import EmbeddingModel

    embedding_model = EmbeddingModel(model_name=config.EMBEDDING_MODEL)
    test_text = "This is a test sentence for embeddings."
    embedding = embedding_model.encode_single(test_text)

    print(f"Embedding dimension: {len(embedding)}")
    print(f"First 5 values: {embedding[:5]}")
    print("✅ Embedding model loaded successfully!")

    print("\n" + "=" * 80)
    print("ALL CHECKS PASSED! ✅")
    print("=" * 80)
    print("\nYou can now run: python test_memory_preference.py")
    print("=" * 80)

except ImportError as e:
    print(f"\n❌ Import Error: {e}")
    print("\nMissing dependencies. Please install:")
    print("pip install python-dotenv openai sentence-transformers")
    sys.exit(1)

except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\nTroubleshooting:")
    print("1. Check your API key in .env file")
    print("2. Verify internet connection")
    print("3. Ensure Groq API is accessible")
    import traceback
    traceback.print_exc()
    sys.exit(1)
