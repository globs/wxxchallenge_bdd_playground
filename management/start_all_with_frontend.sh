#!/bin/bash

# Script to start all services including frontend and AI processing
# IBM Bob - Salesloft Campaign Contact Groom

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}IBM Bob - Starting All Services${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Get the project root directory
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOGS_DIR="$PROJECT_ROOT/.logs"

# Create logs directory if it doesn't exist
mkdir -p "$LOGS_DIR"

# Function to check if a port is in use
check_port() {
    local port=$1
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        return 0
    else
        return 1
    fi
}

# Function to start a service
start_service() {
    local service_name=$1
    local service_dir=$2
    local service_script=$3
    local port=$4
    local log_file="$LOGS_DIR/${service_name}.log"
    
    echo -e "${YELLOW}Starting ${service_name}...${NC}"
    
    # Check if port is already in use
    if check_port $port; then
        echo -e "${RED}✗ Port $port is already in use. Skipping ${service_name}.${NC}"
        return 1
    fi
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "$service_dir/.venv" ]; then
        echo -e "${YELLOW}  Creating virtual environment for ${service_name}...${NC}"
        cd "$service_dir"
        python3 -m venv .venv
        source .venv/bin/activate
        pip install --quiet --upgrade pip
        pip install --quiet -r requirements.txt
        deactivate
        cd "$PROJECT_ROOT"
    fi
    
    # Start the service
    cd "$service_dir"
    source .venv/bin/activate
    nohup python3 "$service_script" > "$log_file" 2>&1 &
    local pid=$!
    echo $pid > "$LOGS_DIR/${service_name}.pid"
    deactivate
    cd "$PROJECT_ROOT"
    
    # Wait a bit and check if service started
    sleep 2
    if ps -p $pid > /dev/null; then
        echo -e "${GREEN}✓ ${service_name} started (PID: $pid, Port: $port)${NC}"
        echo -e "  Log: $log_file"
        return 0
    else
        echo -e "${RED}✗ Failed to start ${service_name}${NC}"
        return 1
    fi
}

# Start services
echo -e "${BLUE}Starting backend services...${NC}"
echo ""

# 1. Outlook Server (Port 8000)
start_service "outlookserver" \
    "$PROJECT_ROOT/services/outlookserver" \
    "src/mock_graph_api.py" \
    8000

# 2. Salesforce API (Port 8001)
start_service "isc" \
    "$PROJECT_ROOT/services/isc" \
    "src/mock_salesforce_api.py" \
    8001

# 3. Salesloft API (Port 8002)
start_service "salesloft" \
    "$PROJECT_ROOT/services/salesloft" \
    "src/mock_salesloft_api.py" \
    8002

# 4. AI Processing API (Port 8003)
start_service "ai_processing" \
    "$PROJECT_ROOT/services/ai_processing" \
    "src/mock_ai_processing_api.py" \
    8003

echo ""
echo -e "${BLUE}Generating frontend data...${NC}"

# Generate companies data for frontend
cd "$PROJECT_ROOT/services/frontend"
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    source .venv/bin/activate
    pip install --quiet --upgrade pip
    deactivate
fi
source .venv/bin/activate
python3 extract_companies.py
deactivate
cd "$PROJECT_ROOT"

echo ""
echo -e "${BLUE}Starting frontend...${NC}"
echo ""

# 5. Frontend Server (Port 8080)
start_service "frontend" \
    "$PROJECT_ROOT/services/frontend" \
    "src/frontend_server.py" \
    8080

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}All services started successfully!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${BLUE}Service URLs:${NC}"
echo -e "  • Frontend:        ${GREEN}http://localhost:8080${NC}"
echo -e "  • Outlook API:     http://localhost:8000"
echo -e "  • Salesforce API:  http://localhost:8001"
echo -e "  • Salesloft API:   http://localhost:8002"
echo -e "  • AI Processing:   http://localhost:8003"
echo ""
echo -e "${BLUE}Logs directory:${NC} $LOGS_DIR"
echo ""
echo -e "${YELLOW}To stop all services, run:${NC}"
echo -e "  ./stop_all_with_frontend.sh"
echo ""
echo -e "${BLUE}To view logs:${NC}"
echo -e "  tail -f $LOGS_DIR/frontend.log"
echo -e "  tail -f $LOGS_DIR/ai_processing.log"
echo ""

# Made with Bob
