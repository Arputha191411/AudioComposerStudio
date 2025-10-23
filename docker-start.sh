#!/bin/bash

echo "🐳 Starting Audio Composer with Docker..."

# Build and start development environment
docker-compose up --build -d

echo "✅ Services starting..."
echo ""
echo "📱 Frontend: http://localhost:5173"
echo "🔧 Backend API: http://localhost:5000"
echo "🌐 Nginx Proxy: http://localhost:80"
echo ""
echo "📊 Check status: docker-compose ps"
echo "📋 View logs: docker-compose logs -f"
echo "⛔ Stop services: docker-compose down"
echo ""

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if services are running
if docker-compose ps | grep -q "Up"; then
    echo "🎉 Audio Composer is running successfully!"
    echo ""
    echo "🔍 Service Status:"
    docker-compose ps
else
    echo "❌ Some services failed to start. Check logs:"
    docker-compose logs
fi