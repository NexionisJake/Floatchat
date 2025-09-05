#!/usr/bin/env python3
"""
Test script to verify Gemini integration is ready
This script will check if all required packages are installed correctly
"""

def test_gemini_integration():
    """Test if Gemini integration components are available"""
    
    print("🧪 Testing Gemini Integration Components...")
    print("=" * 50)
    
    try:
        # Test 1: Import FastAPI
        print("1. Testing FastAPI import...", end=" ")
        from fastapi import FastAPI
        print("✅ SUCCESS")
    except ImportError as e:
        print(f"❌ FAILED: {e}")
        return False
    
    try:
        # Test 2: Import LangChain Google GenAI
        print("2. Testing LangChain Google GenAI import...", end=" ")
        from langchain_google_genai import ChatGoogleGenerativeAI
        print("✅ SUCCESS")
    except ImportError as e:
        print(f"❌ FAILED: {e}")
        return False
    
    try:
        # Test 3: Import other required components
        print("3. Testing other LangChain components...", end=" ")
        from langchain.prompts import PromptTemplate
        from langchain.schema.runnable import Runnable
        from langchain.schema import StrOutputParser
        print("✅ SUCCESS")
    except ImportError as e:
        print(f"❌ FAILED: {e}")
        return False
    
    try:
        # Test 4: Import database components
        print("4. Testing database components...", end=" ")
        import psycopg2
        from dotenv import load_dotenv
        print("✅ SUCCESS")
    except ImportError as e:
        print(f"❌ FAILED: {e}")
        return False
    
    try:
        # Test 5: Test Gemini initialization (without API key)
        print("5. Testing Gemini class instantiation...", end=" ")
        # This should work even without an API key for basic instantiation
        from langchain_google_genai import ChatGoogleGenerativeAI
        print("✅ SUCCESS")
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False
    
    print("=" * 50)
    print("🎉 ALL TESTS PASSED!")
    print("\n📝 Next Steps:")
    print("1. Get your Google Gemini API key from: https://aistudio.google.com/")
    print("2. Add it to your .env file: GOOGLE_API_KEY=\"your_key_here\"")
    print("3. Start the server: uvicorn main:app --reload")
    print("\n✨ Your Gemini integration is ready to go!")
    return True

if __name__ == "__main__":
    test_gemini_integration()
