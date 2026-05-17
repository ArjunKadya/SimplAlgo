#!/bin/bash

# NIFTY/BANKNIFTY Index F&O Trading Platform Setup Script
# Run this script to set up the development environment

echo "🚀 Setting up NIFTY/BANKNIFTY Index F&O Trading Platform..."

# Create Python virtual environment
echo "📦 Creating Python virtual environment..."
python -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    # Windows
    source venv/Scripts/activate
else
    # Linux/macOS
    source venv/bin/activate
fi

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install backend dependencies
echo "📚 Installing Python dependencies..."
cd backend
pip install -r requirements.txt
cd ..

# Create environment configuration file
echo "⚙️ Creating environment configuration..."
cat > backend/.env << EOL
# Zerodha API Configuration
KITE_API_KEY=your_api_key_here
KITE_API_SECRET=your_api_secret_here
KITE_ACCESS_TOKEN=your_access_token_here

# Database Configuration
DATABASE_URL=sqlite:///./index_trading.db

# Application Configuration
DEBUG=True
LOG_LEVEL=INFO
HOST=localhost
PORT=8000

# Trading Configuration
MAX_POSITIONS_PER_INDEX=5
MAX_LOSS_PER_TRADE=5000
PROFIT_TARGET_MULTIPLIER=2.0

# Index-specific settings
NIFTY_LOT_SIZE=25
BANKNIFTY_LOT_SIZE=15

# Risk Management
MAX_PORTFOLIO_RISK=50000
MAX_DAILY_LOSS=20000

# Market Hours (IST)
MARKET_OPEN_TIME=09:15
MARKET_CLOSE_TIME=15:30
EOL

# Create database directory
echo "🗄️ Creating database directory..."
mkdir -p backend/data

# Initialize database
echo "🏗️ Initializing database..."
cd backend
python -c "
from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
import os

# Create database file
engine = create_engine('sqlite:///./data/index_trading.db')
Base = declarative_base()
Base.metadata.create_all(engine)
print('Database initialized successfully!')
"
cd ..

# Create logs directory
echo "📝 Creating logs directory..."
mkdir -p backend/logs

# Set up frontend (if React is chosen)
echo "🌐 Setting up frontend..."
if command -v npm &> /dev/null; then
    echo "Node.js found. Setting up React frontend..."
    npx create-react-app frontend --template typescript
    
    # Add additional React dependencies for trading platform
    cd frontend
    npm install axios chart.js react-chartjs-2 @types/chart.js
    npm install react-router-dom @types/react-router-dom
    npm install @mui/material @emotion/react @emotion/styled
    npm install @mui/icons-material
    cd ..
    
    echo "✅ Frontend setup complete!"
else
    echo "⚠️ Node.js not found. Frontend setup skipped."
    echo "   Install Node.js and run: npx create-react-app frontend --template typescript"
fi

# Create startup scripts
echo "🎯 Creating startup scripts..."

# Backend startup script
cat > start_backend.sh << 'EOL'
#!/bin/bash
echo "🔄 Starting NIFTY/BANKNIFTY Trading Platform Backend..."

# Activate virtual environment
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Start FastAPI server
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
EOL

# Frontend startup script
cat > start_frontend.sh << 'EOL'
#!/bin/bash
echo "🌐 Starting React Frontend..."

# Check if frontend exists
if [ -d "frontend" ]; then
    cd frontend
    npm start
else
    echo "❌ Frontend not found. Run setup script first or install manually."
fi
EOL

# Make scripts executable
chmod +x start_backend.sh
chmod +x start_frontend.sh

# Create development helper script
cat > dev_tools.sh << 'EOL'
#!/bin/bash

case "$1" in
    "test")
        echo "🧪 Running tests..."
        cd backend
        python -m pytest tests/ -v
        ;;
    "lint")
        echo "🔍 Running linter..."
        cd backend
        python -m black . --check
        python -m isort . --check-only
        ;;
    "format")
        echo "🎨 Formatting code..."
        cd backend
        python -m black .
        python -m isort .
        ;;
    "docs")
        echo "📖 Opening API documentation..."
        echo "Backend API docs: http://localhost:8000/docs"
        echo "Alternative docs: http://localhost:8000/redoc"
        ;;
    "logs")
        echo "📋 Showing recent logs..."
        tail -f backend/logs/trading.log
        ;;
    "db")
        echo "🗄️ Opening database shell..."
        sqlite3 backend/data/index_trading.db
        ;;
    *)
        echo "🛠️ Available commands:"
        echo "  ./dev_tools.sh test     - Run tests"
        echo "  ./dev_tools.sh lint     - Check code style"
        echo "  ./dev_tools.sh format   - Format code"
        echo "  ./dev_tools.sh docs     - Open API docs"
        echo "  ./dev_tools.sh logs     - View logs"
        echo "  ./dev_tools.sh db       - Open database"
        ;;
esac
EOL

chmod +x dev_tools.sh

# Create README for quick start
cat > QUICKSTART.md << 'EOL'
# NIFTY/BANKNIFTY Index F&O Trading Platform - Quick Start

## 🚀 Getting Started

### 1. Environment Setup
```bash
# The setup script has already been run, but if you need to re-run:
./setup.sh
```

### 2. Configure Zerodha API
Edit `backend/.env` and add your Zerodha Kite API credentials:
```env
KITE_API_KEY=your_api_key_here
KITE_API_SECRET=your_api_secret_here
KITE_ACCESS_TOKEN=your_access_token_here
```

### 3. Start the Platform
```bash
# Start backend (FastAPI server)
./start_backend.sh

# In another terminal, start frontend
./start_frontend.sh
```

### 4. Access the Platform
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Frontend (if installed): http://localhost:3000

## 🔧 Development Tools

```bash
# Run tests
./dev_tools.sh test

# Format code
./dev_tools.sh format

# View logs
./dev_tools.sh logs

# Open database
./dev_tools.sh db
```

## 📊 Features

### Supported Indices
- NIFTY (Lot size: 25)
- BANKNIFTY (Lot size: 15)

### Supported Instruments
- Index Futures
- Index Options (Call & Put)

### Strategies Included
- ATM Straddle/Strangle
- Index Momentum
- Volatility Breakout
- Iron Condor (coming soon)

### Risk Management
- Position-level stop loss
- Portfolio-level risk limits
- Real-time P&L tracking
- Margin utilization monitoring

## 🛡️ Important Notes

1. **Paper Trading**: Start with paper trading to test strategies
2. **Risk Management**: Never risk more than you can afford to lose
3. **Market Hours**: Platform operates during NSE hours (9:15 AM - 3:30 PM IST)
4. **Compliance**: Ensure compliance with SEBI regulations
5. **Backup**: Regular database backups recommended

## 📞 Support

For issues or questions:
1. Check the API documentation at `/docs`
2. Review logs in `backend/logs/`
3. Check database for data integrity
EOL

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Configure your Zerodha API credentials in backend/.env"
echo "2. Run ./start_backend.sh to start the platform"
echo "3. Open http://localhost:8000/docs to explore the API"
echo ""
echo "📖 See QUICKSTART.md for detailed instructions"
echo ""
echo "🎯 Happy trading with NIFTY/BANKNIFTY F&O!"
