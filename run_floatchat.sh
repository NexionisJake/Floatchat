#!/bin/bash

# FloatChat Application Launcher
# This script helps you start both the backend and frontend easily

echo "🌊 FloatChat Application Launcher 🚀"
echo "=================================="
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run: python -m venv .venv"
    exit 1
fi

# Check if backend exists
if [ ! -d "backend" ]; then
    echo "❌ Backend directory not found. Please ensure backend/ exists."
    exit 1
fi

# Function to start backend
start_backend() {
    echo "🚀 Starting FastAPI Backend..."
    cd backend
    source ../.venv/bin/activate
    uvicorn main:app --reload --host 127.0.0.1 --port 8000 &
    BACKEND_PID=$!
    echo "✅ Backend started with PID: $BACKEND_PID"
    cd ..
}

# Function to start frontend
start_frontend() {
    echo "🌐 Starting Streamlit Frontend..."
    source .venv/bin/activate
    streamlit run app.py --server.port 8504 --server.address 127.0.0.1 &
    FRONTEND_PID=$!
    echo "✅ Frontend started with PID: $FRONTEND_PID"
}

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down FloatChat..."
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        echo "✅ Backend stopped"
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        echo "✅ Frontend stopped"
    fi
    echo "👋 FloatChat shutdown complete!"
    exit 0
}

# Set trap to cleanup on Ctrl+C
trap cleanup INT

echo "Starting FloatChat components..."
echo ""

# Start backend
start_backend
sleep 3  # Give backend time to start

# Start frontend
start_frontend
sleep 2  # Give frontend time to start

echo ""
echo "🎉 FloatChat is now running!"
echo "=================================="
echo "📊 Backend API: http://127.0.0.1:8000"
echo "🌐 Frontend App: http://127.0.0.1:8504"
echo "📖 API Docs: http://127.0.0.1:8000/docs"
echo ""
echo "✨ NEW: AI Oceanographer Analysis automatically analyzes all profile data!"
echo ""
echo "Press Ctrl+C to stop both services"
echo ""

# Wait for user to stop
wait
