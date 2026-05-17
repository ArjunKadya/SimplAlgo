#!/bin/bash
# Start SimplAlgo FastAPI Server for React Frontend

echo "🚀 Starting SimplAlgo FastAPI Server..."
echo "📊 NIFTY/BANKNIFTY Trading Platform"
echo "🔗 API Server: http://localhost:8000"
echo "📖 API Docs: http://localhost:8000/docs"
echo "🌐 WebSocket: ws://localhost:8000/ws"
echo "==============================================="

cd backend
python api_server.py
