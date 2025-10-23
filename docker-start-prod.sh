#!/bin/bash

echo "🏭 Starting Audio Composer Production Environment..."

# Build and start production environment
docker-compose -f docker-compose.prod.yml up --build -d

echo "✅ Production services starting..."
echo ""
echo "🌐 Application: https://localhost (HTTPS)"
echo "🌐 Application: http://localhost (redirects to HTTPS)"
echo ""
echo "📊 Check status: docker-compose -f docker-compose.prod.yml ps"
echo "📋 View logs: docker-compose -f docker-compose.prod.yml logs -f"
echo "⛔ Stop services: docker-compose -f docker-compose.prod.yml down"
echo ""

# Wait for services to be healthy
echo "⏳ Waiting for production services to be ready..."
sleep 15

# Check if services are running
if docker-compose -f docker-compose.prod.yml ps | grep -q "Up"; then
    echo "🎉 Audio Composer Production is running successfully!"
    echo ""
    echo "🔍 Service Status:"
    docker-compose -f docker-compose.prod.yml ps
else
    echo "❌ Some production services failed to start. Check logs:"
    docker-compose -f docker-compose.prod.yml logs
fi

echo ""
echo "⚠️  Note: For HTTPS to work, you need SSL certificates in ./ssl/"
echo "   - cert.pem (certificate)"
echo "   - key.pem (private key)"