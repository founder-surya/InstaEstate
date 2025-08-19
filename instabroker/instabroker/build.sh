#!/bin/bash

# Build script for InstaBroker Docker containers

echo "🏗️  Building InstaBroker Docker Containers..."

# Build base container
echo "📦 Building base Python container..."
docker build -f Dockerfile.base -t instabroker-base .

if [ $? -eq 0 ]; then
    echo "✅ Base container built successfully!"
else
    echo "❌ Failed to build base container"
    exit 1
fi

# Build all services
echo "🚀 Building all services..."
docker-compose build

if [ $? -eq 0 ]; then
    echo "✅ All services built successfully!"
    echo ""
    echo "🎉 Build complete! You can now run:"
    echo "   Production: docker-compose up -d"
    echo "   Development: docker-compose -f docker-compose.dev.yml up -d"
else
    echo "❌ Failed to build services"
    exit 1
fi
