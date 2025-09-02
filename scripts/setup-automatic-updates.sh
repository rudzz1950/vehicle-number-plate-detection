#!/bin/bash

# Exit on error
set -e

echo "🔄 Setting up automatic security updates..."

# Install unattended-upgrades if not installed
if ! command -v unattended-upgrade &> /dev/null; then
    echo "📦 Installing unattended-upgrades..."
    apt-get update
    apt-get install -y unattended-upgrades apt-listchanges
fi

# Configure automatic updates
echo "⚙️  Configuring automatic updates..."
cat > /etc/apt/apt.conf.d/20auto-upgrades << 'EOL'
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
APT::Periodic::Download-Upgradeable-Packages "1";
APT::Periodic::AutocleanInterval "7";
EOL

# Configure which updates to install
cat > /etc/apt/apt.conf.d/50unattended-upgrades << 'EOL'
Unattended-Upgrade::Origins-Pattern {
    "origin=Debian,codename=${distro_codename},label=Debian-Security";
    "origin=Ubuntu,codename=${distro_codename},label=Ubuntu";
    "origin=Ubuntu,codename=${distro_codename}-security,label=Ubuntu";
};

// Enable automatic updates
Unattended-Upgrade::AutoFixInterruptedDpkg "true";
Unattended-Upgrade::MinimalSteps "true";
Unattended-Upgrade::InstallOnShutdown "false";
Unattended-Upgrade::Remove-Unused-Dependencies "true";
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-WithUsers "root";
Unattended-Upgrade::Automatic-Reboot-Time "02:00";

// Email notifications
Unattended-Upgrade::Mail "admin@your-domain.com";
Unattended-Upgrade::MailReport "always";

// Package blacklist (packages to exclude from automatic updates)
Unattended-Upgrade::Package-Blacklist {
    // Example: "docker-ce";
};
EOL

# Enable and start the service
echo "🚀 Enabling unattended-upgrades service..."
systemctl enable unattended-upgrades
systemctl start unattended-upgrades

# Test the configuration
echo "🧪 Testing configuration..."
unattended-upgrade --dry-run --debug

echo "✅ Automatic updates configured successfully!"
echo "📧 Notifications will be sent to: admin@your-domain.com"
echo "🔧 To modify settings, edit: /etc/apt/apt.conf.d/50unattended-upgrades"
