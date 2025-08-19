#!/bin/bash

echo "🚀 Starting InstaBroker Property Listing Website"
echo "==============================================="

# Function to check if port is in use
check_port() {
    lsof -ti:$1 > /dev/null 2>&1
}

# Check if Flask server is already running
if check_port 5001; then
    echo "⚠️  Port 5001 is already in use. Stopping existing process..."
    lsof -ti:5001 | xargs kill -9 2>/dev/null
    sleep 2
fi

echo "🔧 Starting Flask Backend on port 5001..."
cd /Users/A3121227/Documents/personal/rsland/backend
export PYTHONPATH=/Users/A3121227/Documents/personal/rsland/backend:$PYTHONPATH
/Users/A3121227/Documents/personal/rsland/.venv/bin/python app.py &
FLASK_PID=$!

# Wait for Flask to start
echo "⏳ Waiting for Flask server to start..."
sleep 5

# Test if Flask is running
if curl -s http://localhost:5001/health > /dev/null; then
    echo "✅ Flask Backend is running at http://localhost:5001"
    echo "✅ API Health Check: $(curl -s http://localhost:5001/health | grep -o '"status":"[^"]*"')"
else
    echo "❌ Failed to start Flask backend"
    exit 1
fi

echo ""
echo "🌐 Available Frontends:"
echo "1. HTML Version: file:///Users/A3121227/Documents/personal/rsland/html-ui/index.html"
echo "2. React Version: Run 'npm run dev' in the ui/ directory"
echo ""
echo "📡 API Endpoints:"
echo "- Health Check: http://localhost:5001/health"
echo "- Properties: http://localhost:5001/api/properties"
echo "- Agents: http://localhost:5001/api/agents"
echo ""
echo "🔧 To stop the backend: kill $FLASK_PID"
echo "📖 View README.md for detailed documentation"

# Keep script running
wait $FLASK_PID
