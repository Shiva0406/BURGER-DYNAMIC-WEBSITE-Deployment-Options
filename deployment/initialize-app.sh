#!/usr/bin/env bash
set -euo pipefail
APP=/opt/burger-shop
if [[ ! -x "$APP/venv/bin/python" ]]; then echo "Run deploy-burger.sh first."; exit 1; fi
sudo -u www-data bash -c "cd '$APP/backend' && set -a && source /etc/burger-shop/burger-shop.env && set +a && '$APP/venv/bin/python' init_db.py"
sudo systemctl restart burger-shop
