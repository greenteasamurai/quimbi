#!/bin/bash

# Quimbi Platform - Start All Services
# This script starts all three layers of the architecture

set -e  # Exit on error

echo "🚀 Starting Quimbi Platform - Complete Stack"
echo "================================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if services are already running
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        return 0  # Port is in use
    else
        return 1  # Port is free
    fi
}

# Kill process on port
kill_port() {
    local port=$1
    local pid=$(lsof -ti:$port)
    if [ ! -z "$pid" ]; then
        echo "  🔴 Killing existing process on port $port (PID: $pid)"
        kill -9 $pid 2>/dev/null || true
        sleep 1
    fi
}

echo "${BLUE}📋 Pre-flight Checks${NC}"
echo "-------------------"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi
echo "✅ Python: $(python3 --version)"

# Check Node
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed"
    exit 1
fi
echo "✅ Node: $(node --version)"

# Check npm
if ! command -v npm &> /dev/null; then
    echo "❌ npm is not installed"
    exit 1
fi
echo "✅ npm: $(npm --version)"

echo ""
echo "${BLUE}🧹 Cleaning up existing processes${NC}"
echo "--------------------------------"

# Kill existing processes
if check_port 8000; then
    echo "  Port 8000 (AI Brain) is in use"
    kill_port 8000
fi

if check_port 8001; then
    echo "  Port 8001 (Support Backend) is in use"
    kill_port 8001
fi

if check_port 5173; then
    echo "  Port 5173 (Frontend) is in use"
    kill_port 5173
fi

echo "  ✅ All ports cleared"
echo ""

# Start AI Brain (Layer 3)
echo "${BLUE}1️⃣  Starting AI Brain (Intelligence Layer)${NC}"
echo "==========================================="
cd /Users/scottallen/Q_1.0/quimbi-AI-brain

if [ ! -d "venv" ]; then
    echo "  Creating virtual environment..."
    python3 -m venv venv
fi

echo "  Activating virtual environment..."
source venv/bin/activate

echo "  Installing dependencies..."
pip install -q -r requirements.txt

echo "  ${GREEN}Starting AI Brain on port 8000...${NC}"
nohup uvicorn backend.main:app --reload --port 8000 > /tmp/ai-brain.log 2>&1 &
AI_BRAIN_PID=$!
echo "  PID: $AI_BRAIN_PID"
echo "  Logs: tail -f /tmp/ai-brain.log"

# Wait for AI Brain to start
echo "  Waiting for AI Brain to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "  ${GREEN}✅ AI Brain is ready!${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "  ❌ AI Brain failed to start"
        echo "  Check logs: tail -f /tmp/ai-brain.log"
        exit 1
    fi
    sleep 1
done

echo ""

# Start Support Backend (Layer 2)
echo "${BLUE}2️⃣  Starting Support Backend (Business Logic Layer)${NC}"
echo "================================================="
cd /Users/scottallen/Q_1.0/quimbi-support-backend

if [ ! -d "venv" ]; then
    echo "  Creating virtual environment..."
    python3 -m venv venv
fi

echo "  Activating virtual environment..."
source venv/bin/activate

echo "  Installing dependencies..."
pip install -q -r requirements.txt

# Check if database needs seeding
if [ ! -f "test_support.db" ]; then
    echo "  ${YELLOW}No database found. Running seed scripts...${NC}"
    python seed_admin.py
    python seed_test_data.py
else
    echo "  ℹ️  Database exists (test_support.db)"
    echo "  To reseed: rm test_support.db && python seed_admin.py && python seed_test_data.py"
fi

echo "  ${GREEN}Starting Support Backend on port 8001...${NC}"
nohup uvicorn app.main:app --reload --port 8001 > /tmp/support-backend.log 2>&1 &
SUPPORT_BACKEND_PID=$!
echo "  PID: $SUPPORT_BACKEND_PID"
echo "  Logs: tail -f /tmp/support-backend.log"

# Wait for Support Backend to start
echo "  Waiting for Support Backend to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:8001/health > /dev/null 2>&1; then
        echo "  ${GREEN}✅ Support Backend is ready!${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "  ❌ Support Backend failed to start"
        echo "  Check logs: tail -f /tmp/support-backend.log"
        exit 1
    fi
    sleep 1
done

echo ""

# Start Frontend (Layer 1)
echo "${BLUE}3️⃣  Starting Frontend (Presentation Layer)${NC}"
echo "========================================="
cd /Users/scottallen/Q_1.0/quimbi-support-frontend-actual/frontend

if [ ! -d "node_modules" ]; then
    echo "  Installing npm dependencies..."
    npm install
else
    echo "  ℹ️  npm dependencies already installed"
fi

echo "  ${GREEN}Starting Frontend on port 5173...${NC}"
nohup npm run dev > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "  PID: $FRONTEND_PID"
echo "  Logs: tail -f /tmp/frontend.log"

# Wait for Frontend to start
echo "  Waiting for Frontend to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:5173 > /dev/null 2>&1; then
        echo "  ${GREEN}✅ Frontend is ready!${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "  ❌ Frontend failed to start"
        echo "  Check logs: tail -f /tmp/frontend.log"
        exit 1
    fi
    sleep 1
done

echo ""
echo "${GREEN}================================================${NC}"
echo "${GREEN}✅ ALL SERVICES STARTED SUCCESSFULLY!${NC}"
echo "${GREEN}================================================${NC}"
echo ""
echo "${BLUE}📊 Service Status:${NC}"
echo "  Layer 3 (Intelligence): AI Brain"
echo "    - URL: http://localhost:8000"
echo "    - Docs: http://localhost:8000/docs"
echo "    - Logs: tail -f /tmp/ai-brain.log"
echo "    - PID: $AI_BRAIN_PID"
echo ""
echo "  Layer 2 (Business Logic): Support Backend"
echo "    - URL: http://localhost:8001"
echo "    - Docs: http://localhost:8001/docs"
echo "    - Logs: tail -f /tmp/support-backend.log"
echo "    - PID: $SUPPORT_BACKEND_PID"
echo ""
echo "  Layer 1 (Presentation): Frontend"
echo "    - URL: http://localhost:5173"
echo "    - Logs: tail -f /tmp/frontend.log"
echo "    - PID: $FRONTEND_PID"
echo ""
echo "${BLUE}🔑 Demo Login Credentials:${NC}"
echo "  Email: admin@example.com"
echo "  Password: admin123"
echo ""
echo "${BLUE}🧪 Test the Stack:${NC}"
echo "  1. Open http://localhost:5173"
echo "  2. Login with admin credentials"
echo "  3. View tickets (should see demo data)"
echo "  4. Click on a ticket to see AI recommendations"
echo ""
echo "${YELLOW}⚠️  To stop all services, run:${NC}"
echo "  ./STOP_ALL_SERVICES.sh"
echo ""
echo "  Or manually:"
echo "    kill $AI_BRAIN_PID $SUPPORT_BACKEND_PID $FRONTEND_PID"
echo ""

# Save PIDs to file for stop script
cat > /tmp/quimbi-pids.txt << EOF
AI_BRAIN_PID=$AI_BRAIN_PID
SUPPORT_BACKEND_PID=$SUPPORT_BACKEND_PID
FRONTEND_PID=$FRONTEND_PID
EOF

echo "Press Ctrl+C to stop all services, or run ./STOP_ALL_SERVICES.sh in another terminal"
echo ""

# Keep script running
wait
