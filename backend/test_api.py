#!/usr/bin/env python3
"""
Test script for the FloatChat AI API
This script sends a test request to the FastAPI backend to verify it's working.
"""

import requests
import json

def test_api():
    """Test the chat API endpoint with a sample question."""
    
    # API endpoint URL
    url = "http://127.0.0.1:8000/api/v1/chat"
    
    # Test data
    test_question = {
        "question": "Show me all the platform numbers in the database"
    }
    
    try:
        # Send POST request
        response = requests.post(
            url, 
            json=test_question,
            headers={"Content-Type": "application/json"}
        )
        
        # Check if request was successful
        if response.status_code == 200:
            result = response.json()
            print("✅ API Test Successful!")
            print(f"Generated SQL: {result['query']}")
            print(f"Columns: {result['columns']}")
            print(f"Number of results: {len(result['data'])}")
            print("Sample data:")
            for i, row in enumerate(result['data'][:3]):  # Show first 3 rows
                print(f"  {i+1}: {row}")
        else:
            print(f"❌ API Test Failed with status code: {response.status_code}")
            print(f"Error: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the API. Make sure the server is running on http://127.0.0.1:8000")
    except Exception as e:
        print(f"❌ An error occurred: {str(e)}")

if __name__ == "__main__":
    print("Testing FloatChat AI API...")
    print("Make sure the backend server is running (uvicorn main:app --reload)")
    print("-" * 50)
    test_api()
