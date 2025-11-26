# ShuttleSplit Deployment Guide

This guide covers production deployment of the ShuttleSplit badminton expense splitter using a WSGI server, reverse proxy, and TLS.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Environment Setup](#environment-setup)
3. [Dependency Pinning](#dependency-pinning)
4. [WSGI Server Options](#wsgi-server-options)
5. [Reverse Proxy Setup](#reverse-proxy-setup)
6. [Configuration](#configuration)
7. [Deployment Steps](#deployment-steps)
8. [Monitoring & Maintenance](#monitoring--maintenance)

---

## Prerequisites

- **Python 3.8+** (preferably 3.10 or later)
- **Git** (for version control)
- **A Linux/Unix server** or cloud instance (AWS, Azure, Heroku, DigitalOcean, etc.)
- **Virtual environment** (venv, conda, or poetry)
- **Reverse proxy server** (Nginx or Apache2)
- **SSL/TLS certificate** (Let's Encrypt recommended, free and automated)

---

## Environment Setup

### 1. Clone or Download the Project

```bash
# Clone from repository
git clone https://github.com/Vivek-git-dev/Badminton_split_flask.git
cd Badminton_split_flask

# Or upload the project files via SCP/SFTP
# scp -r Badminton_split_flask user@server.com:/home/user/
```

### 2. Create a Python Virtual Environment

```bash
# Create venv
python3 -m venv venv

# Activate venv (Linux/macOS)
source venv/bin/activate

# Activate venv (Windows)
venv\Scripts\activate
```

### 3. Install Pinned Dependencies

See [Dependency Pinning](#dependency-pinning) section for the exact versions to use. Install via:

```bash
pip install -r requirements.txt
```

### 4. Set Environment Variables

Create a `.env` file in the project root (never commit this to Git):

```bash
# Example .env file
FLASK_ENV=production
SHUTTLESPLIT_SECRET=your-very-secure-random-string-here-change-me
DEBUG=0
MAX_MEMBERS=25
MAX_DURATION=10

# Optional: configure log level, database URI, etc.
# LOG_LEVEL=INFO
```

**To generate a secure secret:**

```bash
# Linux/macOS
python3 -c "import secrets; print(secrets.token_urlsafe(32))"

# Windows PowerShell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

**Load the `.env` file in your app startup:**

If using `python-dotenv`, add to the top of `app.py` or a separate config file:

```python
from dotenv import load_dotenv
load_dotenv()
```

And add to `requirements.txt`:

```
python-dotenv>=1.0.0
```

---

## Dependency Pinning

Pin all dependencies to exact versions for reproducible deployments. Use the pinned `requirements.txt` below:

```
Flask==2.3.3
Werkzeug==2.3.7
Jinja2==3.1.2
openpyxl==3.1.2
python-dotenv==1.0.0
gunicorn==21.2.0
```

**To generate your own pinned file:**

```bash
pip freeze > requirements.txt
```

Then review and clean up (remove unnecessary packages). Keep it as simple as possible.

**Security: Check for known vulnerabilities**

```bash
# Install pip-audit
pip install pip-audit

# Check for CVEs in installed packages
pip-audit
```

---

## WSGI Server Options

### Option A: Gunicorn (Recommended for Linux/Production)

**Installation:**

```bash
pip install gunicorn==21.2.0
```

**Basic startup:**

```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

**Parameters explained:**

- `-w 4`: Number of worker processes (2-4 per CPU core recommended)
- `-b 0.0.0.0:8000`: Bind to all interfaces on port 8000
- `app:app`: Python module and Flask app instance

**Production startup with logging:**

```bash
gunicorn \
  -w 4 \
  -b 127.0.0.1:8000 \
  --timeout 30 \
  --access-logfile /var/log/shuttlesplit/access.log \
  --error-logfile /var/log/shuttlesplit/error.log \
  --log-level info \
  app:app
```

**Systemd service file** (`/etc/systemd/system/shuttlesplit.service`):

```ini
[Unit]
Description=ShuttleSplit Badminton Splitter
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/home/user/Badminton_split_flask
Environment="PATH=/home/user/Badminton_split_flask/venv/bin"
ExecStart=/home/user/Badminton_split_flask/venv/bin/gunicorn \
  -w 4 \
  -b 127.0.0.1:8000 \
  --timeout 30 \
  --access-logfile /var/log/shuttlesplit/access.log \
  --error-logfile /var/log/shuttlesplit/error.log \
  app:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable shuttlesplit
sudo systemctl start shuttlesplit
sudo systemctl status shuttlesplit
```

---

### Option B: Waitress (Recommended for Windows/Development)

**Installation:**

```bash
pip install waitress==2.1.2
```

**Basic startup:**

```bash
waitress-serve --port=8000 app:app
```

**Production startup with multiple threads:**

```bash
waitress-serve \
  --port=8000 \
  --threads=4 \
  --host=127.0.0.1 \
  app:app
```

**Windows batch script** (`run_production.bat`):

```batch
@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
waitress-serve --port=8000 --threads=4 --host=127.0.0.1 app:app
pause
```

---

## Reverse Proxy Setup

### Nginx Configuration (Linux)

**File:** `/etc/nginx/sites-available/shuttlesplit`

```nginx
upstream shuttlesplit {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name shuttlesplit.example.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name shuttlesplit.example.com;
    
    # SSL certificates (use Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/shuttlesplit.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/shuttlesplit.example.com/privkey.pem;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    
    # Logging
    access_log /var/log/nginx/shuttlesplit_access.log;
    error_log /var/log/nginx/shuttlesplit_error.log;
    
    # Client upload limit
    client_max_body_size 10M;
    
    # Proxy settings
    location / {
        proxy_pass http://shuttlesplit;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_buffering off;
        proxy_request_buffering off;
    }
    
    # Static files (if any)
    location /static/ {
        alias /home/user/Badminton_split_flask/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

**Enable the site:**

```bash
sudo ln -s /etc/nginx/sites-available/shuttlesplit /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Set Up Let's Encrypt SSL (Certbot)

```bash
# Install certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --nginx -d shuttlesplit.example.com

# Auto-renew (runs daily)
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

### Apache2 Configuration (Alternative)

**File:** `/etc/apache2/sites-available/shuttlesplit.conf`

```apache
<VirtualHost *:80>
    ServerName shuttlesplit.example.com
    Redirect permanent / https://shuttlesplit.example.com/
</VirtualHost>

<VirtualHost *:443>
    ServerName shuttlesplit.example.com
    
    SSLEngine on
    SSLCertificateFile /etc/letsencrypt/live/shuttlesplit.example.com/fullchain.pem
    SSLCertificateKeyFile /etc/letsencrypt/live/shuttlesplit.example.com/privkey.pem
    
    # Security headers
    Header always set Strict-Transport-Security "max-age=31536000; includeSubDomains"
    Header always set X-Frame-Options "SAMEORIGIN"
    Header always set X-Content-Type-Options "nosniff"
    
    # Logging
    ErrorLog ${APACHE_LOG_DIR}/shuttlesplit_error.log
    CustomLog ${APACHE_LOG_DIR}/shuttlesplit_access.log combined
    
    # Proxy settings
    ProxyPreserveHost On
    ProxyPass / http://127.0.0.1:8000/
    ProxyPassReverse / http://127.0.0.1:8000/
    
    # Static files
    Alias /static /home/user/Badminton_split_flask/static
    <Directory /home/user/Badminton_split_flask/static>
        Require all granted
    </Directory>
</VirtualHost>
```

**Enable and restart:**

```bash
sudo a2enmod proxy proxy_http ssl headers
sudo a2ensite shuttlesplit
sudo apache2ctl configtest
sudo systemctl restart apache2
```

---

## Configuration

### Environment Variables Summary

Set these in `.env` or export them before running:

| Variable | Default | Purpose |
|----------|---------|---------|
| `FLASK_ENV` | production | Flask environment mode |
| `SHUTTLESPLIT_SECRET` | dev-secret-change-me | Session/CSRF secret key (CHANGE THIS!) |
| `DEBUG` | 0 | Enable/disable Flask debugger (ALWAYS 0 in production) |
| `MAX_MEMBERS` | 25 | Maximum members per split |
| `MAX_DURATION` | 10 | Maximum duration (hours) per split |

### Application Config

In `app.py`, the app reads these and enforces limits. Example:

```python
app.config['SECRET_KEY'] = os.environ.get('SHUTTLESPLIT_SECRET') or 'dev-secret'
MAX_MEMBERS = int(os.environ.get('MAX_MEMBERS', '25'))
MAX_DURATION = int(os.environ.get('MAX_DURATION', '10'))
```

---

## Deployment Steps

### Full Deployment Checklist

1. **Prepare server:**
   ```bash
   sudo apt-get update
   sudo apt-get install -y python3 python3-pip python3-venv nginx certbot python3-certbot-nginx
   ```

2. **Create application user (optional but recommended):**
   ```bash
   sudo useradd -m -s /bin/bash shuttlesplit
   ```

3. **Clone/upload project:**
   ```bash
   sudo -u shuttlesplit git clone https://github.com/Vivek-git-dev/Badminton_split_flask.git /home/shuttlesplit/app
   cd /home/shuttlesplit/app
   ```

4. **Set up venv and dependencies:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

5. **Create `.env` file with production secrets:**
   ```bash
   cat > .env << EOF
   FLASK_ENV=production
   SHUTTLESPLIT_SECRET=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
   DEBUG=0
   MAX_MEMBERS=25
   MAX_DURATION=10
   EOF
   
   chmod 600 .env
   ```

6. **Create log directory:**
   ```bash
   sudo mkdir -p /var/log/shuttlesplit
   sudo chown shuttlesplit:shuttlesplit /var/log/shuttlesplit
   ```

7. **Set up systemd service** (see Gunicorn section above):
   ```bash
   sudo cp shuttlesplit.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable shuttlesplit
   sudo systemctl start shuttlesplit
   ```

8. **Set up Nginx reverse proxy** (see Nginx section above):
   ```bash
   sudo cp shuttlesplit.conf /etc/nginx/sites-available/
   sudo ln -s /etc/nginx/sites-available/shuttlesplit /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

9. **Set up SSL with Let's Encrypt:**
   ```bash
   sudo certbot certonly --nginx -d shuttlesplit.example.com
   ```

10. **Verify it's running:**
    ```bash
    curl https://shuttlesplit.example.com
    sudo systemctl status shuttlesplit
    sudo tail -f /var/log/shuttlesplit/access.log
    ```

---

## Monitoring & Maintenance

### View Logs

```bash
# Application error log
sudo tail -f /var/log/shuttlesplit/error.log

# Application access log
sudo tail -f /var/log/shuttlesplit/access.log

# Nginx logs
sudo tail -f /var/log/nginx/shuttlesplit_error.log
sudo tail -f /var/log/nginx/shuttlesplit_access.log

# Systemd service logs
sudo journalctl -u shuttlesplit -f
```

### Check Service Status

```bash
sudo systemctl status shuttlesplit
sudo systemctl restart shuttlesplit
sudo systemctl stop shuttlesplit
sudo systemctl start shuttlesplit
```

### Monitor Performance

```bash
# Check CPU and memory
top -p $(pgrep -f gunicorn)

# Check disk usage
df -h

# Check open ports
sudo netstat -tlnp | grep gunicorn
```

### Update Dependencies

```bash
# Check for outdated packages (periodically)
pip list --outdated

# Update requirements.txt if needed (test first!)
pip freeze > requirements-new.txt

# Reinstall and restart
pip install -r requirements-new.txt
sudo systemctl restart shuttlesplit
```

### Backup

Regular backups of the application and any user data:

```bash
# Simple tar backup
tar -czf shuttlesplit-backup-$(date +%Y%m%d).tar.gz /home/shuttlesplit/app

# Keep backups off-site
scp shuttlesplit-backup-*.tar.gz backup-server:/backups/
```

---

## Troubleshooting

### App won't start

1. Check logs:
   ```bash
   sudo journalctl -u shuttlesplit -n 50
   ```

2. Verify environment variables:
   ```bash
   cat /home/shuttlesplit/app/.env
   ```

3. Test Flask app locally:
   ```bash
   cd /home/shuttlesplit/app
   source venv/bin/activate
   python app.py
   ```

### Connection refused (502 Bad Gateway from Nginx)

1. Verify gunicorn is running:
   ```bash
   ps aux | grep gunicorn
   ```

2. Check port binding:
   ```bash
   sudo netstat -tlnp | grep 8000
   ```

3. Restart gunicorn:
   ```bash
   sudo systemctl restart shuttlesplit
   ```

### SSL certificate issues

1. Check cert expiry:
   ```bash
   sudo certbot certificates
   ```

2. Renew manually:
   ```bash
   sudo certbot renew --force-renewal
   ```

### High memory/CPU usage

1. Reduce worker count in gunicorn config (systemd service).
2. Enable caching headers for static files.
3. Profile the application for bottlenecks.

---

## Security Best Practices (Deployment)

- ✅ Use HTTPS/TLS everywhere (Let's Encrypt).
- ✅ Set `DEBUG=0` in production.
- ✅ Use strong, unique `SHUTTLESPLIT_SECRET`.
- ✅ Run app under a dedicated user (not root).
- ✅ Keep dependencies updated; run `pip-audit` regularly.
- ✅ Use firewall rules to restrict access (port 443 public, port 22 SSH restricted).
- ✅ Enable log monitoring and alerts for errors.
- ✅ Regular backups and disaster recovery plan.
- ✅ Use environment variables for secrets (never in code).

---

## References

- [Gunicorn Documentation](https://docs.gunicorn.org/)
- [Waitress Documentation](https://docs.pylonsproject.org/projects/waitress/)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [Let's Encrypt](https://letsencrypt.org/)
- [Flask Deployment Guide](https://flask.palletsprojects.com/en/2.3.x/deployment/)
- [OWASP: Secure Deployment](https://owasp.org/www-project-secure-deployment/)

---

**Version:** 1.0  
**Last Updated:** November 2025  
**Maintained By:** ShuttleSplit Project
