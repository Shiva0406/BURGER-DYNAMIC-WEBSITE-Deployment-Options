#!/usr/bin/env bash
set -euo pipefail
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-pip python3-dev build-essential nginx mysql-server
sudo systemctl enable --now nginx mysql
echo "Python, Nginx, and MySQL installed."
