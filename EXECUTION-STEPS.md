# Burger Shop — Dynamic app deployment on Ubuntu 24.04 EC2

## Architecture
Browser → Nginx `:8081` → static frontend and `/api/*` reverse proxy → Gunicorn `127.0.0.1:8000` → Flask → MySQL `127.0.0.1:3306`.
Gunicorn and MySQL are not exposed publicly.

## 1. EC2 and security group
Use Ubuntu Server 24.04. You may reuse the pizza EC2 instance. Allow inbound TCP 22 from your IP `/32`, and TCP 8081 from intended visitors. Do not add inbound 3306 or 8000. Ensure the instance has outbound internet access to install packages.

## 2. Connect and copy
From Windows Git Bash:
```bash
ssh -i your-key.pem ubuntu@EC2_PUBLIC_IP
```
From another Git Bash terminal, copy the project:
```bash
scp -i your-key.pem -r 02-BURGER-DYNAMIC-WEBSITE ubuntu@EC2_PUBLIC_IP:/home/ubuntu/
```
On EC2:
```bash
cd ~/02-BURGER-DYNAMIC-WEBSITE
chmod +x deployment/*.sh
```

## 3. Install dependencies
```bash
bash deployment/install-dependencies.sh
```
This installs Python/venv, MySQL Server, and Nginx and enables the services:
```bash
sudo systemctl status mysql --no-pager
sudo systemctl status nginx --no-pager
```

## 4. Create database and credentials
```bash
bash deployment/setup-database.sh
```
Enter a strong password of at least 16 characters. This creates database `burger_shop`, a limited local DB user `burger_app`, and `/etc/burger-shop/burger-shop.env` with a generated Flask secret and DB URL. The env file is root-owned and readable by the service group. Never commit it to Git.

## 5. Deploy frontend/backend
```bash
bash deployment/deploy-burger.sh
```
It copies backend code to `/opt/burger-shop/backend`, frontend to `/var/www/burger-shop`, creates a Python virtualenv, installs requirements, installs a systemd unit, and configures Nginx on port 8081.

## 6. Create tables and seed menu
```bash
bash deployment/initialize-app.sh
```
This creates SQLAlchemy tables and inserts five sample menu items if they do not already exist. It does not erase customer/order data.

## 7. Test
On EC2:
```bash
curl -i http://127.0.0.1:8081/
curl -i http://127.0.0.1:8081/api/health
curl -i http://127.0.0.1:8081/api/menu
```
Health should return JSON indicating `"status":"ok"` and `"database":"connected"`.
In your laptop browser visit `http://EC2_PUBLIC_IP:8081/`. Register, log in, add products, open Cart, place an order, and view My orders.

## 8. Understand the request flow
1. Nginx serves frontend HTML/CSS/JS.
2. JavaScript requests `/api/menu`.
3. Nginx proxies `/api/menu` to local Gunicorn.
4. Gunicorn runs Flask; Flask queries MySQL.
5. Flask returns JSON; JavaScript renders menu items.
6. At checkout, backend re-reads product prices from MySQL. It does not trust browser prices.

## 9. Operations
```bash
sudo systemctl status burger-shop
sudo systemctl restart burger-shop
sudo journalctl -u burger-shop -f
sudo nginx -t
sudo systemctl reload nginx
sudo tail -f /var/log/nginx/error.log
sudo systemctl status mysql
sudo mysql
USE burger_shop;
SHOW TABLES;
SELECT id,name,price FROM menu_item;
EXIT;
```

## 10. Troubleshooting
- **Browser timeout:** verify security group TCP 8081, current public IP, EC2 state, and subnet Internet Gateway route.
- **502 Bad Gateway:** `sudo systemctl status burger-shop`; inspect `sudo journalctl -u burger-shop -n 100 --no-pager`. Gunicorn may have failed to start.
- **`DATABASE_URL`/`SECRET_KEY` missing:** verify `/etc/burger-shop/burger-shop.env` exists and service has `EnvironmentFile=/etc/burger-shop/burger-shop.env`.
- **MySQL access denied:** check DB user, password, host `127.0.0.1`, and DB name in the env file. Test using `sudo mysql`.
- **Can't connect to MySQL:** `sudo systemctl status mysql`; inspect `sudo journalctl -u mysql -n 80 --no-pager`.
- **No menu items:** rerun `bash deployment/initialize-app.sh`, then query `SELECT * FROM menu_item;`.
- **API unavailable but homepage works:** `curl http://127.0.0.1:8081/api/health`, inspect Nginx proxy config and Gunicorn logs.
- **Session/login oddities:** use the same EC2 IP consistently; ensure browser cookies are enabled.
- **Python module missing:** `sudo /opt/burger-shop/venv/bin/pip install -r /opt/burger-shop/backend/requirements.txt`, then restart the service.

## 11. Security and limitations
This demo uses HTTP; do not enter real passwords on a publicly accessible unencrypted site. Configure a domain and HTTPS before real use, then set `COOKIE_SECURE=true` in `/etc/burger-shop/burger-shop.env` and restart the service. Add CSRF protection, rate limiting, database backups, monitoring, privacy notices, and proper admin authorization before production. No payment/card processing is included.
