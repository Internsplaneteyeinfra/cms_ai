#!/bin/bash
# Docker image test script for CMS AI Gateway

set -e

IMAGE_NAME="cms-backend"
TAG="${1:-test}"
FULL_IMAGE="$IMAGE_NAME:$TAG"

echo "🐳 Building Docker image: $FULL_IMAGE"
docker build -t "$FULL_IMAGE" .

echo ""
echo "📊 Image Details:"
docker images "$FULL_IMAGE" --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}\t{{.CreatedAt}}"

echo ""
echo "🔍 Image Layers:"
docker history "$FULL_IMAGE" --no-trunc --format "table {{.CreatedBy}}\t{{.Size}}" | head -20

echo ""
echo "✅ Build successful!"
echo ""
echo "To run locally:"
echo "  docker run --rm -p 8000:8000 -e GEMINI_API_KEY=your_key $FULL_IMAGE"
echo ""
echo "To push to Railway:"
echo "  railway up"
