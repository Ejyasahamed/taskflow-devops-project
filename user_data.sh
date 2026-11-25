#!/bin/bash
# TechNova Task Manager - EC2 User Data Bootstrap Script
# Automatically updates packages, installs Docker, Git & Jenkins, and runs the container

set -e

echo "Starting system provisioning..."
apt-get update -y
apt-get upgrade -y

# 1. Install Docker
echo "Installing Docker..."
apt-get install -y docker.io curl git
systemctl start docker
systemctl enable docker
usermod -aG docker ubuntu

# 2. Install OpenJDK & Jenkins (preserved from existing DevOps pipeline setup)
echo "Installing Java & Jenkins..."
apt-get install -y openjdk-17-jdk || apt-get install -y openjdk-11-jdk
mkdir -p /etc/apt/keyrings
curl -fsSL https://pkg.jenkins.io/debian-stable/jenkins.io-2023.key | tee /etc/apt/keyrings/jenkins-keyring.asc > /dev/null
echo deb [signed-by=/etc/apt/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/ > /etc/apt/sources.list.d/jenkins.list
apt-get update -y
apt-get install -y jenkins || true
systemctl start jenkins || true
systemctl enable jenkins || true
usermod -aG docker jenkins || true

# 3. Clone and Run TechNova Task Management Application
echo "Setting up TechNova Task Manager..."
APP_DIR="/opt/technova_task_manager"
mkdir -p "$APP_DIR"
cd "$APP_DIR"

if [ ! -d ".git" ]; then
    git clone https://github.com/manasvi-kakar/technova_flask_app.git . || true
fi

# Build and run container with persistent SQLite storage
if [ -f "Dockerfile" ]; then
    docker build -t technova_app .
    docker run -d --name technova_app --restart unless-stopped -p 5000:5000 -v task_data:/app/data technova_app
fi

echo "TechNova Task Manager provisioning complete!"
