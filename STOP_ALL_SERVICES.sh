#!/bin/bash

# Quimbi Platform - Stop All Services

echo "🛑 Stopping Quimbi Platform - All Services"
echo "=========================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

# Kill process on port
kill_port() {
    local port=$1
    local name=$2
    local pid=$(lsof -ti:$port 2>/dev/null)

    if [ ! -z "$pid" ]; then
        echo "  🔴 Stopping $name (port $port, PID: $pid)"
        kill -9 $pid 2>/dev/null || true
        sleep 1

        # Verify it's stopped
        if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
            echo "  ${RED}❌ Failed to stop $name${NC}"
        else
            echo "  ${GREEN}✅ $name stopped${NC}"
        fi
    else
        echo "  ℹ️  $name not running"
    fi
}

# Stop services
echo "Stopping services..."
kill_port 8000 "AI Brain"
kill_port 8001 "Support Backend"
kill_port 5173 "Frontend"

echo ""

# Try to stop using saved PIDs
if [ -f /tmp/quimbi-pids.txt ]; then
    echo "Stopping services using saved PIDs..."
    source /tmp/quimbi-pids.txt

    if [ ! -z "$AI_BRAIN_PID" ]; then
        kill -9 $AI_BRAIN_PID 2>/dev/null || true
    fi

    if [ ! -z "$SUPPORT_BACKEND_PID" ]; then
        kill -9 $SUPPORT_BACKEND_PID 2>/dev/null || true
    fi

    if [ ! -z "$FRONTEND_PID" ]; then
        kill -9 $FRONTEND_PID 2>/dev/null || true
    fi

    rm /tmp/quimbi-pids.txt
fi

echo ""
echo "${GREEN}✅ All services stopped${NC}"
echo ""
