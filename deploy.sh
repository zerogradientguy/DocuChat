#!/bin/bash
# DocuChat Deployment Script for Ubuntu 22.04

set -e

echo "=== Updating system ==="
sudo apt update && sudo apt upgrade -y

echo "=== Installing Docker ==="
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

echo "=== Installing Docker Compose ==="
sudo apt install docker-compose -y

echo "=== Creating swap space (for t3.micro) ==="
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

echo "=== Creating application directory ==="
mkdir -p ~/docuchat
cd ~/docuchat

echo "=== Deployment script completed ==="
echo "Now copy your application files and run: docker-compose up -d --build"
