# AWS EC2 projects without Docker

Two independent applications for Ubuntu Server 24.04 LTS EC2:
- `01-PIZZA-STATIC-WEBSITE`: HTML/CSS/JavaScript served by Nginx on port 80.
- `02-BURGER-DYNAMIC-WEBSITE`: HTML/CSS/JavaScript + Flask/Gunicorn + MySQL, served by Nginx on port 8081.

No Docker or Kubernetes is used. You can deploy both on one EC2 instance.

## EC2 security group
| Port | Purpose | Source |
|---|---|---|
| 22 | SSH | Your IP `/32` |
| 80 | Pizza website | Your intended visitors |
| 8081 | Burger website | Your intended visitors |
| 3306 | MySQL | Do not expose |
| 8000 | Gunicorn | Do not expose |

MySQL and Gunicorn bind locally. Nginx is the public entry point. Use HTTPS before real customer logins; this is an educational starter, not a production payment platform.

Read each project's `EXECUTION-STEPS.md` for exact commands.
