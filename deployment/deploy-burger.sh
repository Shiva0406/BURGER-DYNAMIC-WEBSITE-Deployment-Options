#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT="$(cd "$HERE/.." && pwd)"
APP=/opt/burger-shop
if [[ ! -f /etc/burger-shop/burger-shop.env ]]; then echo "Run setup-database.sh first."; exit 1; fi
sudo apt-get update
sudo apt-get install -y python3-venv python3-pip nginx
sudo mkdir -p "$APP/backend" /var/www/burger-shop
sudo cp -a "$PROJECT/backend/." "$APP/backend/"
sudo cp -a "$PROJECT/frontend/." /var/www/burger-shop/
sudo python3 -m venv "$APP/venv"
sudo "$APP/venv/bin/pip" install --upgrade pip
sudo "$APP/venv/bin/pip" install -r "$APP/backend/requirements.txt"
sudo chown -R www-data:www-data "$APP" /var/www/burger-shop
sudo chmod 0750 "$APP"
sudo install -m 0644 "$HERE/burger-shop.service" /etc/systemd/system/burger-shop.service
sudo install -m 0644 "$HERE/nginx-burger.conf" /etc/nginx/sites-available/burger-shop
sudo ln -sfn /etc/nginx/sites-available/burger-shop /etc/nginx/sites-enabled/burger-shop
sudo systemctl daemon-reload
sudo systemctl enable --now burger-shop
sudo nginx -t
sudo systemctl reload nginx
echo "Burger site: http://EC2_PUBLIC_IP:8081/"
