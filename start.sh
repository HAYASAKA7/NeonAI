#!/bin/bash
# Startup script for Neon Chat Bot

echo "🚀 Starting Neon Chat Bot..."
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# Check if we're in the right directory
if [ ! -f "README.md" ]; then
    print_error "Please run this script from the project root directory"
    exit 1
fi

# Start backend in background
echo -e "\n${YELLOW}Starting Backend...${NC}"
cd backend

if [ ! -d "venv" ]; then
    print_warning "Virtual environment not found, creating..."
    python -m venv venv
fi

# Activate virtual environment
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Check if requirements are installed
if ! python -c "import flask" 2>/dev/null; then
    print_warning "Installing Python dependencies..."
    pip install -r requirements.txt
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    print_warning ".env file not found"
    if [ -f ".env.example" ]; then
        cp .env.example .env
        print_status "Created .env from example (please update with your API key)"
    fi
else
    print_status ".env file found"
fi

# Start backend
print_status "Starting Flask backend..."
python run.py &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID"

# Wait for backend to start
sleep 3

# Check if backend is running
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    print_error "Backend failed to start. Check the error above."
    exit 1
fi

print_status "Backend started on http://localhost:5000"

# Start frontend in a new terminal or background
echo -e "\n${YELLOW}Starting Frontend...${NC}"
cd ../frontend

if [ ! -d "node_modules" ]; then
    print_warning "Node modules not found, installing..."
    npm install
fi

print_status "Starting React development server..."
npm start &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"

# Wait for frontend to start
sleep 5

echo ""
print_status "=========================================="
print_status "Neon Chat Bot is running!"
print_status "=========================================="
echo ""
echo -e "🌐 Frontend:  ${GREEN}http://localhost:3000${NC}"
echo -e "🔧 Backend:   ${GREEN}http://localhost:5000${NC}"
echo ""
print_warning "To stop the servers, press Ctrl+C"
echo ""

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID
