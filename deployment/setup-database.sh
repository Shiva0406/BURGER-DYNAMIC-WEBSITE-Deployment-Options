#!/usr/bin/env bash
set -euo pipefail
read -rsp "Enter strong MySQL password for burger_app (16+ characters): " DB_PASSWORD
echo
if [[ ${#DB_PASSWORD} -lt 16 ]]; then echo "Password must be at least 16 characters."; exit 1; fi
# Restrict the demo password to letters and digits to avoid SQL and URL escaping issues.
if [[ ! "$DB_PASSWORD" =~ ^[A-Za-z0-9]+$ ]]; then
  echo "Use letters and numbers only (no spaces or URL-special characters)."
  exit 1
fi
sudo mysql <<SQL
CREATE DATABASE IF NOT EXISTS burger_shop CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'burger_app'@'127.0.0.1' IDENTIFIED BY '${DB_PASSWORD}';
ALTER USER 'burger_app'@'127.0.0.1' IDENTIFIED BY '${DB_PASSWORD}';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES ON burger_shop.* TO 'burger_app'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
sudo install -d -m 0750 -o root -g www-data /etc/burger-shop
SECRET="$(python3 -c 'import secrets; print(secrets.token_urlsafe(48))')"
sudo bash -c "cat > /etc/burger-shop/burger-shop.env" <<EOF
SECRET_KEY=${SECRET}
DATABASE_URL=mysql+pymysql://burger_app:${DB_PASSWORD}@127.0.0.1:3306/burger_shop?charset=utf8mb4
COOKIE_SECURE=false
EOF
sudo chown root:www-data /etc/burger-shop/burger-shop.env
sudo chmod 0640 /etc/burger-shop/burger-shop.env
unset DB_PASSWORD
echo "Database and protected environment file created."
