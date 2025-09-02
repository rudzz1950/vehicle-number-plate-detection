#!/bin/bash

# Exit on error
set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Starting ALPR System Deployment${NC}"

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found. Creating from .env.example...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}ℹ️  Please edit the .env file with your configuration and run this script again.${NC}"
    exit 1
fi

# Load environment variables
echo -e "${GREEN}🔧 Loading environment variables...${NC}"
set -a
source .env
set +a

# Create necessary directories
echo -e "${GREEN}📂 Creating directories...${NC}"
mkdir -p monitoring/grafana/provisioning/dashboards
mkdir -p monitoring/prometheus
mkdir -p db_backup

# Generate a random secret key if not set
if [ -z "$SECRET_KEY" ] || [ "$SECRET_KEY" = "your-secret-key-here" ]; then
    echo -e "${YELLOW}🔑 Generating a random secret key...${NC}"
    SECRET_KEY=$(openssl rand -hex 32)
    sed -i "s/SECRET_KEY=.*/SECRET_KEY=$SECRET_KEY/" .env
fi

# Build and start containers
echo -e "${GREEN}🐳 Building and starting Docker containers...${NC}"
docker-compose -f docker-compose.prod.yml up -d --build

# Wait for services to start
echo -e "${GREEN}⏳ Waiting for services to start...${NC}"
sleep 10

# Check if containers are running
if ! docker ps | grep -q "alpr-web"; then
    echo -e "${YELLOW}⚠️  ALPR web container is not running. Checking logs...${NC}"
    docker logs alpr-web
    exit 1
fi

echo -e "${GREEN}✅ ALPR System deployed successfully!${NC}"
echo -e "\n${GREEN}🌐 Access the following services:${NC}"
echo -e "- ALPR Web Interface: http://localhost:${HOST_PORT:-8000}"
echo -e "- API Documentation: http://localhost:${HOST_PORT:-8000}/docs"
echo -e "- Grafana: http://localhost:3000 (admin:admin - change this in production!)"
echo -e "- Prometheus: http://localhost:9090"
echo -e "\n${YELLOW}🔒 Don't forget to change the default credentials in the .env file!${NC}"
