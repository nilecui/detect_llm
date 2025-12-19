#!/bin/bash

echo "=========================================="
echo "LLM Text Detection Application Test"
echo "=========================================="
echo ""

# Test Backend Health
echo "🔍 Testing Backend API..."
echo "URL: http://localhost:8000/api/v1/health"
HEALTH=$(curl -s http://localhost:8000/api/v1/health)
echo "Response: $HEALTH"
echo ""

# Test Backend Detection Endpoint
echo "🔍 Testing Detection API..."
echo "URL: http://localhost:8000/api/v1/detect"
DETECTION=$(curl -s -X POST http://localhost:8000/api/v1/detect \
  -H "Content-Type: application/json" \
  -d '{"text": "This is a test sentence. AI models can generate human-like text. Machine learning is advancing rapidly."}')

echo "$DETECTION" | python3 -m json.tool 2>/dev/null || echo "$DETECTION"
echo ""

# Test Frontend
echo "🔍 Testing Frontend..."
echo "URL: http://localhost:5173"
FRONTEND=$(curl -s -I http://localhost:5173 | head -n 1)
echo "Response: $FRONTEND"
echo ""

# Get Frontend HTML (first 500 chars)
echo "📄 Frontend HTML Preview:"
curl -s http://localhost:5173 | head -c 500
echo ""
echo "..."
echo ""

echo "=========================================="
echo "✅ Application Test Complete"
echo "=========================================="
echo ""
echo "Backend API: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo "Frontend: http://localhost:5173"
echo ""
echo "To manually test the application:"
echo "1. Open http://localhost:5173 in your browser"
echo "2. Paste some text into the textarea"
echo "3. Click 'Analyze Text' button"
echo "4. View the color-coded results"
