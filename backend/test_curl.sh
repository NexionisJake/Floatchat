#!/bin/bash
# 
# API Testing Examples using curl
# Make sure the FastAPI server is running before executing these commands
#

echo "FloatChat AI API Testing Examples"
echo "================================="
echo "Server should be running on http://127.0.0.1:8000"
echo ""

# Test 1: Basic platform query
echo "Test 1: Get all platform numbers"
echo "Command: curl -X POST \"http://127.0.0.1:8000/api/v1/chat\" -H \"Content-Type: application/json\" -d '{\"question\": \"Show me all platform numbers\"}'"
echo ""
curl -X POST "http://127.0.0.1:8000/api/v1/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "Show me all platform numbers"}'
echo -e "\n"

# Test 2: Location query
echo "Test 2: Get launch locations"
echo "Command: curl -X POST \"http://127.0.0.1:8000/api/v1/chat\" -H \"Content-Type: application/json\" -d '{\"question\": \"Show me the launch locations of all floats\"}'"
echo ""
curl -X POST "http://127.0.0.1:8000/api/v1/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "Show me the launch locations of all floats"}'
echo -e "\n"

# Test 3: Count query
echo "Test 3: Count profiles"
echo "Command: curl -X POST \"http://127.0.0.1:8000/api/v1/chat\" -H \"Content-Type: application/json\" -d '{\"question\": \"How many profiles are in the database?\"}'"
echo ""
curl -X POST "http://127.0.0.1:8000/api/v1/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "How many profiles are in the database?"}'
echo -e "\n"

echo "Testing complete!"
echo "You can also visit http://127.0.0.1:8000/docs for interactive API documentation"
