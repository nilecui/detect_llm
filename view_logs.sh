#!/bin/bash

echo "=========================================="
echo "📋 LLM Detection System - Log Viewer"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to display logs
show_logs() {
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}📝 $1${NC}"
    echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

    if [ -f "$2" ]; then
        cat "$2"
    else
        echo "⚠️  Log file not found: $2"
    fi
    echo ""
}

# Show usage if requested
if [ "$1" == "--help" ] || [ "$1" == "-h" ]; then
    echo "Usage: $0 [OPTION]"
    echo ""
    echo "Options:"
    echo "  (no args)    Show all logs"
    echo "  backend      Show backend logs only"
    echo "  frontend     Show frontend logs only"
    echo "  follow       Follow logs in real-time (tail -f)"
    echo "  --help       Show this help message"
    echo ""
    exit 0
fi

# Backend logs (Python FastAPI)
BACKEND_LOG="/tmp/claude/-home-nile-data-detect-llm/tasks/b97c9dc.output"
# Frontend logs
FRONTEND_LOG="/tmp/claude/-home-nile-data-detect-llm/tasks/bb378a4.output"

case "$1" in
    "backend")
        show_logs "PYTHON FASTAPI BACKEND (Port 8000)" "$BACKEND_LOG"
        ;;
    "frontend")
        show_logs "FRONTEND SERVER (Port 5173)" "$FRONTEND_LOG"
        ;;
    "follow")
        echo -e "${YELLOW}📡 Following logs in real-time (Ctrl+C to stop)...${NC}"
        echo ""
        echo -e "${BLUE}=== Backend (Python FastAPI) ===${NC}"
        tail -f "$BACKEND_LOG" 2>/dev/null &
        BACKEND_PID=$!
        echo -e "${BLUE}=== Frontend ===${NC}"
        tail -f "$FRONTEND_LOG" 2>/dev/null &
        FRONTEND_PID=$!

        # Wait for Ctrl+C
        trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT
        wait
        ;;
    *)
        # Show all logs
        show_logs "PYTHON FASTAPI BACKEND (Port 8000)" "$BACKEND_LOG"
        show_logs "FRONTEND SERVER (Port 5173)" "$FRONTEND_LOG"

        echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
        echo -e "${BLUE}📊 Server Status${NC}"
        echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

        # Check if servers are running
        if pgrep -f "uvicorn app.main:app" > /dev/null; then
            echo "✅ Backend (Python FastAPI): Running on http://localhost:8000"
            echo "   Model: RoBERTa-base-openai-detector (CPU mode)"
        else
            echo "❌ Backend: Not running"
        fi

        if pgrep -f "vite" > /dev/null; then
            echo "✅ Frontend: Running on http://localhost:5173"
        else
            echo "❌ Frontend: Not running"
        fi
        echo ""

        echo -e "${YELLOW}💡 Tips:${NC}"
        echo "  ./view_logs.sh backend   - Show backend logs only"
        echo "  ./view_logs.sh frontend  - Show frontend logs only"
        echo "  ./view_logs.sh follow    - Follow logs in real-time"
        echo ""
        ;;
esac
