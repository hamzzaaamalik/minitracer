#!/bin/bash

echo "Setting up Mini Tracer..."

# Create directories
mkdir -p backend/data
mkdir -p backend/data/artifacts

# Backend setup
echo "Installing Python dependencies..."
cd backend
pip install -r requirements.txt

# Create .env if not exists
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env file - please add your OPENAI_API_KEY"
fi

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit backend/.env and add your OPENAI_API_KEY"
echo "2. Run: cd backend && python main.py"
echo "3. Test: curl -X POST http://localhost:8000/api/investigate -H 'Content-Type: application/json' -d @examples/alerts/error_rate_spike.json"
