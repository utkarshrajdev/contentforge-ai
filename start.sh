#!/bin/bash

echo "🚀 ContentForge Quick Start"
echo "============================"
echo ""

# Check if .env files exist
if [ ! -f "backend/.env" ]; then
    echo "⚠️  Creating backend/.env from template..."
    cp backend/.env.example backend/.env
    echo "✅ Please edit backend/.env and add your ANTHROPIC_API_KEY"
    echo ""
fi

if [ ! -f "frontend/.env" ]; then
    echo "⚠️  Creating frontend/.env from template..."
    cp frontend/.env.example frontend/.env
    echo "✅ Frontend .env created"
    echo ""
fi

# Check for Anthropic API key
if ! grep -q "sk-ant-" backend/.env 2>/dev/null; then
    echo "❌ ANTHROPIC_API_KEY not found in backend/.env"
    echo "Please add your Anthropic API key to backend/.env before starting"
    echo ""
    read -p "Do you want to enter it now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -p "Enter your Anthropic API key: " api_key
        sed -i.bak "s/ANTHROPIC_API_KEY=.*/ANTHROPIC_API_KEY=$api_key/" backend/.env
        echo "✅ API key saved!"
        echo ""
    else
        exit 1
    fi
fi

echo "Choose setup method:"
echo "1) Docker Compose (recommended - includes database)"
echo "2) Manual setup (requires PostgreSQL and Redis)"
echo ""
read -p "Enter choice (1 or 2): " choice

if [ "$choice" = "1" ]; then
    echo ""
    echo "🐳 Starting with Docker Compose..."
    echo ""
    
    if ! command -v docker-compose &> /dev/null; then
        echo "❌ docker-compose not found. Please install Docker first."
        exit 1
    fi
    
    docker-compose up -d
    
    echo ""
    echo "✅ Services started!"
    echo ""
    echo "📍 Access the application:"
    echo "   Frontend: http://localhost:3000"
    echo "   Backend API: http://localhost:8000"
    echo "   API Docs: http://localhost:8000/docs"
    echo ""
    echo "📊 View logs:"
    echo "   docker-compose logs -f"
    echo ""
    echo "🛑 Stop services:"
    echo "   docker-compose down"
    
elif [ "$choice" = "2" ]; then
    echo ""
    echo "🔧 Manual Setup"
    echo ""
    
    # Backend
    echo "Setting up backend..."
    cd backend
    
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    echo "Activating virtual environment..."
    source venv/bin/activate
    
    echo "Installing dependencies..."
    pip install -r requirements.txt
    
    echo ""
    echo "✅ Backend setup complete!"
    echo ""
    echo "To start backend:"
    echo "  cd backend"
    echo "  source venv/bin/activate"
    echo "  uvicorn main:app --reload"
    echo ""
    
    cd ..
    
    # Frontend
    echo "Setting up frontend..."
    cd frontend
    
    if [ ! -d "node_modules" ]; then
        echo "Installing npm dependencies..."
        npm install
    fi
    
    echo ""
    echo "✅ Frontend setup complete!"
    echo ""
    echo "To start frontend:"
    echo "  cd frontend"
    echo "  npm run dev"
    echo ""
    
    cd ..
    
    echo "⚠️  Don't forget to start PostgreSQL and Redis!"
    
else
    echo "Invalid choice"
    exit 1
fi

echo ""
echo "🎉 Setup complete! Happy content creating!"
