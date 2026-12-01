
#!/bin/bash
# TaskFlow secure EC2 bootstrap
# Installs Docker, Java 21 and Jenkins.
# Application deployment is handled by Jenkins pipeline.

set -Eeuo pipefail

exec > >(tee -a /var/log/user-data.log) 2>&1

echo "Starting TaskFlow EC2 provisioning..."

export DEBIAN_FRONTEND=noninteractive

# 1. Update packages
apt-get update -y
apt-get upgrade -y

# 2. Install prerequisites
apt-get install -y ca-certificates curl gnupg git openjdk-21-jre python3-venv

# 3. Install Docker from official Docker repository
install -m 0755 -d /etc/apt/keyrings

curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
  -o /etc/apt/keyrings/docker.asc

chmod a+r /etc/apt/keyrings/docker.asc

. /etc/os-release

echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${UBUNTU_CODENAME:-$VERSION_CODENAME} stable" \
  > /etc/apt/sources.list.d/docker.list

apt-get update -y

apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

systemctl enable --now docker


# 4. Install Jenkins
install -d -m 0755 /usr/share/keyrings

curl -fsSL https://pkg.jenkins.io/debian-stable/jenkins.io-2023.key -o /usr/share/keyrings/jenkins-keyring.asc

echo "deb [signed-by=/usr/share/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/" \
  > /etc/apt/sources.list.d/jenkins.list

apt-get update -y
apt-get install -y jenkins


# 5. Configure Docker access for Jenkins
# WARNING: Docker group membership grants root-equivalent privileges.
usermod -aG docker jenkins

# 6. Enable services
systemctl enable docker
systemctl enable jenkins

systemctl restart docker
systemctl restart jenkins

# 7. Verify installation
docker --version
java -version
systemctl is-active --quiet docker
systemctl is-active --quiet jenkins

echo "TaskFlow EC2 provisioning completed successfully."
