#!/bin/bash

# Exit on error
set -e

echo "🚀 Starting Alert System Test..."

# Test 1: Simulate High CPU Load
echo "\n🔧 Test 1: Simulating high CPU load..."
docker run --rm -d --name cpu_stress alpine sh -c \
    "apk add --no-cache stress-ng && \
     stress-ng --cpu 4 --timeout 60s"

echo "⚠️  High CPU load test started. Check Grafana alerts in 2 minutes..."

# Test 2: Simulate High Memory Usage
echo "\n🔧 Test 2: Simulating high memory usage..."
docker run --rm -d --name mem_stress --memory 2g alpine sh -c \
    "apk add --no-cache stress-ng && \
     stress-ng --vm 2 --vm-bytes 1G --timeout 60s"

echo "⚠️  High memory usage test started. Check Grafana alerts in 2 minutes..."

# Test 3: Restart a Container
echo "\n🔧 Test 3: Restarting a container..."
docker restart $(docker ps -q --filter name=alpr-web | head -n 1)

echo "⚠️  Container restart test complete. Check Grafana alerts..."

# Test 4: Generate HTTP Errors
echo "\n🔧 Test 4: Generating HTTP 500 errors..."
for i in {1..10}; do
    curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/nonexistent-route
    echo " - Error request $i"
done

echo "⚠️  HTTP error test complete. Check Grafana alerts..."

echo "\n✅ Alert system tests initiated!"
echo "📊 Check Grafana at http://localhost:3000/alerts"
echo "📋 Check Prometheus at http://localhost:9090/alerts"

# Cleanup after tests
echo "\n🧹 Cleaning up test containers in 5 minutes..."
sleep 300
docker rm -f cpu_stress mem_stress 2>/dev/null || true
