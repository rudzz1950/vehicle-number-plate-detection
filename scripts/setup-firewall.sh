#!/bin/bash

# Exit on error
set -e

echo "🚀 Setting up UFW firewall..."

# Install UFW if not installed
if ! command -v ufw &> /dev/null; then
    echo "🔧 Installing UFW..."
    apt-get update
    apt-get install -y ufw
fi

# Set default policies
echo "🔒 Setting default policies..."
ufw default deny incoming
ufw default allow outgoing

# Allow SSH (change port if you use a custom SSH port)
echo "🔑 Allowing SSH (port 22)..."
ufw allow 22/tcp

# Allow HTTP/HTTPS
echo "🌐 Allowing HTTP/HTTPS..."
ufw allow 80/tcp
ufw allow 443/tcp

# Allow monitoring ports (Grafana, Prometheus, etc.)
echo "📊 Allowing monitoring ports..."
ufw allow 3000/tcp    # Grafana
ufw allow 9090/tcp    # Prometheus
ufw allow 9093/tcp    # Alertmanager
ufw allow 9100/tcp    # Node Exporter
ufw allow 9094/udp    # Promtail

# Allow Docker Swarm ports if using Docker Swarm
# ufw allow 2377/tcp   # Docker Swarm
# ufw allow 7946/tcp   # Container Network Discovery
# ufw allow 7946/udp   # Container Network Discovery
# ufw allow 4789/udp   # Overlay Network Traffic

# Enable UFW with non-interactive mode
echo "🛡️  Enabling UFW..."
echo "y" | ufw enable

# Show firewall status
echo "✅ Firewall rules configured:"
ufw status verbose

echo "\n🎉 Firewall setup complete!"
echo "To view firewall status: sudo ufw status"
echo "To allow additional ports: sudo ufw allow <port>/<tcp|udp>"

# Make the script executable
chmod +x setup-firewall.sh
