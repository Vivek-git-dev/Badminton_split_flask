# Heroku Deployment Guide for ShuttleSplit

This guide provides step-by-step instructions to deploy the ShuttleSplit Flask application to Heroku.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Heroku Setup](#heroku-setup)
3. [Repository Preparation](#repository-preparation)
4. [Procfile and Runtime Configuration](#procfile-and-runtime-configuration)
5. [Environment Variables](#environment-variables)
6. [Deploying to Heroku](#deploying-to-heroku)
7. [Post-Deployment Verification](#post-deployment-verification)
8. [Monitoring and Logging](#monitoring-and-logging)
9. [Scaling and Performance](#scaling-and-performance)
10. [Troubleshooting](#troubleshooting)
11. [Custom Domain Setup](#custom-domain-setup)
12. [Automatic Deployments](#automatic-deployments)

---

## Prerequisites

Before deploying to Heroku, ensure you have:

- **Heroku Account**: Create a free account at [heroku.com](https://www.heroku.com)
- **Heroku CLI**: Download and install from [heroku.com/products/heroku-cli](https://devcenter.heroku.com/articles/heroku-cli)
- **Git Repository**: Your project must be a Git repository (it already is)
- **Git Installed**: [git-scm.com](https://git-scm.com)

### Verify Installation

```powershell
heroku --version
git --version
```

---

## Heroku Setup

### 1. Login to Heroku

```powershell
heroku login
```

This opens a browser window to authenticate. Follow the prompts.

### 2. Create a Heroku Application

```powershell
heroku create shuttlesplit-badminton
```

**Note**: Replace `shuttlesplit-badminton` with a unique name. Heroku requires globally unique app names.

If the name is taken, try:
```powershell
heroku create my-unique-shuttlesplit-name
```

Heroku will display:
```
Creating ⬢ shuttlesplit-badminton... done
https://shuttlesplit-badminton.herokuapp.com/ | https://git.heroku.com/shuttlesplit-badminton.git
```

### 3. Verify Remote

```powershell
git remote -v
```

You should see:
```
heroku  https://git.heroku.com/shuttlesplit-badminton.git (fetch)
heroku  https://git.heroku.com/shuttlesplit-badminton.git (push)
origin  https://github.com/<your-username>/Badminton_split_flask.git (fetch)
origin  https://github.com/<your-username>/Badminton_split_flask.git (push)
```

---

## Repository Preparation

### 1. Create Procfile

Create a file named `Procfile` (no extension) in your project root:

```powershell
New-Item -Path "Procfile" -ItemType File
```

Add the following content:

```
web: gunicorn app:app
```

**Explanation**: Tells Heroku to run the Flask app using Gunicorn (a production WSGI server).

### 2. Create `.gitignore` (if not already present)

Verify `.gitignore` exists and includes:

```
.env
.venv/
__pycache__/
*.pyc
.idea/
.DS_Store
*.egg-info/
dist/
build/
```

If missing, add it to the project root.

### 3. Update `requirements.txt` with Heroku Dependencies

Heroku may require additional dependencies. Update `requirements.txt`:

```
Flask==2.3.3
Werkzeug==2.3.7
Jinja2==3.1.2
MarkupSafe==2.1.3
click==8.1.7
itsdangerous==2.1.2
openpyxl==3.1.2
python-dotenv==1.0.0
gunicorn==21.2.0
```

**Note**: Gunicorn is already included. If using Waitress instead:
```
Flask==2.3.3
Werkzeug==2.3.7
Jinja2==3.1.2
MarkupSafe==2.1.3
click==8.1.7
itsdangerous==2.1.2
openpyxl==3.1.2
python-dotenv==1.0.0
waitress==2.1.2
```

And update Procfile to:
```
web: waitress-serve --port=$PORT app:app
```

### 4. Create `runtime.txt` (Optional but Recommended)

Specify Python version to match your development environment:

```
python-3.11.5
```

**Available versions**: Check [Heroku Python Buildpack](https://devcenter.heroku.com/articles/python-support)

---

## Procfile and Runtime Configuration

### Complete Procfile Example

```
# Web process: run Gunicorn with 4 workers
web: gunicorn --workers 4 --worker-class sync --timeout 60 --bind 0.0.0.0:$PORT app:app

# Optional: background worker (if you add async tasks later)
# worker: celery -A app.celery worker
```

### Procfile Tuning for Heroku

**Free Dyno** (1 worker recommended):
```
web: gunicorn --workers 1 --worker-class sync --timeout 60 --bind 0.0.0.0:$PORT app:app
```

**Standard Dyno** (2-4 workers):
```
web: gunicorn --workers 4 --worker-class sync --timeout 60 --bind 0.0.0.0:$PORT app:app
```

**Premium Dyno** (4+ workers):
```
web: gunicorn --workers 8 --worker-class sync --timeout 60 --bind 0.0.0.0:$PORT app:app
```

---

## Environment Variables

### 1. Set Required Environment Variables

```powershell
heroku config:set SHUTTLESPLIT_SECRET="your-super-secret-key-here-change-this"
heroku config:set MAX_MEMBERS="25"
heroku config:set MAX_DURATION="10"
heroku config:set FLASK_ENV="production"
```

Generate a strong secret key:

```powershell
# In PowerShell
[Convert]::ToBase64String((1..32 | ForEach-Object { [byte](Get-Random -Min 0 -Max 256) }))
```

Or use Python:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 2. Verify Configuration

```powershell
heroku config
```

Output:
```
=== shuttlesplit-badminton Config Vars
FLASK_ENV:             production
MAX_DURATION:          10
MAX_MEMBERS:           25
SHUTTLESPLIT_SECRET:   your-secret-here
```

### 3. Optional Environment Variables

```powershell
# Set application name (branding)
heroku config:set APP_NAME="ShuttleSplit"

# Enable request logging (verbose)
heroku config:set LOG_LEVEL="INFO"
```

---

## Deploying to Heroku

### 1. Commit Your Changes

```powershell
cd c:\Users\NovaX\Documents\PycharmProjects\Badminton_split_flask
git add .
git commit -m "Prepare for Heroku deployment: add Procfile, runtime.txt, environment config"
```

### 2. Deploy to Heroku

```powershell
git push heroku main
```

**Note**: If your branch is named `master` instead of `main`:
```powershell
git push heroku master
```

Heroku will:
- Detect Python buildpack
- Install dependencies from `requirements.txt`
- Build the application
- Scale dynos
- Start the web process

Output example:
```
Enumerating objects: 5, done.
Counting objects: 100% (5/5), done.
Delta compression using up to 8 threads
Compressing objects: 100% (5/5), done.
Writing objects: 100% (5/5), 456 bytes, done.
Total 5 (delta 0), reused 0 (delta 0)

-----> Building on the Heroku-20 stack
-----> Using buildpack: heroku/python
-----> Python app detected
...
-----> Installing dependencies with pip
...
-----> Launching... done, v5
https://shuttlesplit-badminton.herokuapp.com/ deployed to Heroku
```

### 3. Open Your Application

```powershell
heroku open
```

This opens the app in your default browser.

---

## Post-Deployment Verification

### 1. Check Deployment Status

```powershell
heroku logs --tail
```

Watch real-time logs. Look for:
- ✓ `Starting process with command gunicorn app:app`
- ✓ `Process exited with status 0` (if no errors)
- ✗ Any error messages or exceptions

### 2. Test Application Routes

```powershell
# Test homepage
heroku run "curl https://shuttlesplit-badminton.herokuapp.com/" --exit-code
```

Or simply visit: `https://shuttlesplit-badminton.herokuapp.com/`

### 3. Verify Configuration

```powershell
heroku run "python -c \"import os; print('SECRET:', bool(os.environ.get('SHUTTLESPLIT_SECRET')))\""
```

### 4. Test Member Entry

1. Open the app in browser
2. Enter Court and Shuttle amounts
3. Select number of members and duration
4. Click "Next — Enter Members"
5. Fill member names and attendance
6. Click "Calculate"
7. Verify results display correctly
8. Test Excel download

### 5. Check Dyno Status

```powershell
heroku ps
```

Output:
```
Free dyno hours remaining this month: 550h 0m (100%)

=== web (Free): `gunicorn app:app` (1)
web.1: up 2025/11/26 15:30:00 +0000 (~ 1m ago)
```

---

## Monitoring and Logging

### 1. View Application Logs

Real-time logs:
```powershell
heroku logs --tail
```

Last 100 lines:
```powershell
heroku logs -n 100
```

Last 50 lines from specific dyno type:
```powershell
heroku logs --ps web -n 50
```

### 2. Set Up Log Drains (Advanced)

For persistent logging to external services (Datadog, LogDNA, Splunk):

```powershell
heroku drains:add https://yourlogservice.com/logs
```

### 3. Monitor Metrics

```powershell
heroku ps:type
```

View dyno type and memory allocation:
```
Free dyno: 512 MB RAM, sleeps after 30 min of inactivity
Standard-1X: 512 MB RAM, always on
Standard-2X: 1024 MB RAM, always on
Performance-M: 2.5 GB RAM, always on
Performance-L: 14 GB RAM, always on
```

### 4. Track Response Time

```powershell
heroku metrics
```

(Requires Heroku Metrics plugin)

---

## Scaling and Performance

### 1. Scale Dynos

Increase web dyno count (runs in parallel):
```powershell
heroku ps:scale web=2
```

Scale to 3 instances:
```powershell
heroku ps:scale web=3
```

### 2. Change Dyno Type

Free → Standard:
```powershell
heroku ps:type standard-1x
```

### 3. Optimize Gunicorn Workers

Edit `Procfile`:

**For light traffic** (Free dyno):
```
web: gunicorn --workers 1 --worker-class sync --timeout 60 app:app
```

**For medium traffic** (Standard dyno):
```
web: gunicorn --workers 3 --worker-class sync --timeout 60 app:app
```

**For high traffic** (Performance dyno):
```
web: gunicorn --workers 8 --worker-class gevent --worker-connections 1000 app:app
```

For gevent workers, add to `requirements.txt`:
```
gevent==23.9.1
```

Commit and re-deploy:
```powershell
git add Procfile requirements.txt
git commit -m "Optimize Gunicorn configuration"
git push heroku main
```

### 4. Add Heroku Add-ons

For databases or caching (if app evolves):

```powershell
# PostgreSQL database
heroku addons:create heroku-postgresql:hobby-dev

# Redis cache
heroku addons:create heroku-redis:premium-0

# Papertrail logging
heroku addons:create papertrail:choklad
```

---

## Troubleshooting

### 1. App Won't Start

**Check logs:**
```powershell
heroku logs --tail
```

**Common issues:**
- Missing environment variables
- Import errors in `app.py`
- Port binding issues

**Solution:**
```powershell
# Verify config
heroku config

# Restart app
heroku restart

# Re-check logs
heroku logs -n 100
```

### 2. Out of Memory

**Symptoms**: `R14 Memory quota exceeded`

**Solutions:**
- Reduce Gunicorn workers in `Procfile`
- Upgrade dyno type: `heroku ps:type standard-1x`
- Scale horizontally: `heroku ps:scale web=2` (runs smaller instances)

### 3. Slow Response Times

**Check metrics:**
```powershell
heroku metrics
```

**Solutions:**
- Add more workers: Edit `Procfile`, increase `--workers`
- Scale up dyno: `heroku ps:type standard-1x`
- Check logs for long-running requests

### 4. Excel Download Fails

**Verify openpyxl is installed:**
```powershell
heroku run "python -c \"import openpyxl; print('OK')\""
```

**If missing**, check `requirements.txt` includes `openpyxl==3.1.2`

### 5. Static Files Not Serving

Ensure static files are in `/static/` directory:
```powershell
heroku run "ls -la static/"
```

Flask serves static files automatically in development and production.

### 6. SSL/TLS Issues

Heroku provides free HTTPS on `*.herokuapp.com` domain.

If using custom domain, enable auto-renewal:
```powershell
heroku certs:auto:enable
```

---

## Custom Domain Setup

### 1. Add Custom Domain

```powershell
heroku domains:add shuttlesplit.com
```

Heroku returns:
```
Configure your app's DNS provider to point to the DNS target.
DNS target: shuttlesplit.com.herokudns.com
```

### 2. Update DNS Records

In your domain registrar (GoDaddy, Namecheap, etc.):

Add CNAME record:
```
Type:   CNAME
Name:   shuttlesplit (or @)
Value:  shuttlesplit.com.herokudns.com
TTL:    3600
```

Wait 24-48 hours for DNS to propagate.

### 3. Enable SSL

```powershell
heroku certs:auto:enable
```

Verify certificate:
```powershell
heroku certs
```

---

## Automatic Deployments

### 1. Deploy from GitHub

**Connect GitHub:**
```powershell
heroku apps:info
```

Via Heroku Dashboard:
1. Open app dashboard: `https://dashboard.heroku.com/apps/shuttlesplit-badminton`
2. Go to "Deploy" tab
3. Select "GitHub" under Deployment method
4. Search for repository: `Badminton_split_flask`
5. Click "Connect"

### 2. Enable Automatic Deployments

In the Deploy tab:
1. Check "Automatic deploys from: main"
2. (Optional) Enable "Wait for CI to pass before deploy"

Now, every push to `main` branch deploys automatically:
```powershell
git push origin main
```

### 3. Manual Deploy (if needed)

```powershell
git push heroku main
```

---

## Post-Deployment Best Practices

### 1. Set Up Monitoring

```powershell
# Enable Heroku runtime metrics
heroku features:enable metrics

# Check runtime
heroku metrics
```

### 2. Configure Error Tracking

For production error tracking, integrate with external service:

Add to `requirements.txt`:
```
sentry-sdk==1.38.0
```

Update `app.py`:
```python
import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration

sentry_sdk.init(
    dsn=os.environ.get('SENTRY_DSN'),
    integrations=[FlaskIntegration()],
    traces_sample_rate=0.1
)
```

Add environment variable:
```powershell
heroku config:set SENTRY_DSN="https://your-sentry-dsn-here"
```

### 3. Set Up Backup Strategy

Since app is stateless (no database), regular backups aren't critical. But ensure:
- Source code backed up on GitHub
- `.env` secrets stored securely in Heroku config

### 4. Regular Updates

Check for dependency updates:
```powershell
pip list --outdated
```

Update in `requirements.txt` and re-deploy:
```powershell
git add requirements.txt
git commit -m "Update dependencies"
git push heroku main
```

---

## Deployment Checklist

Before deploying to production, verify:

- [ ] `Procfile` created and committed
- [ ] `runtime.txt` specifies Python version (optional)
- [ ] `requirements.txt` includes all dependencies
- [ ] Environment variables set: `SHUTTLESPLIT_SECRET`, `MAX_MEMBERS`, `MAX_DURATION`, `FLASK_ENV`
- [ ] `.gitignore` excludes `.env` and `.venv/`
- [ ] `app.py` loads config from environment variables
- [ ] Git repository clean and up-to-date
- [ ] Heroku app created and remote added
- [ ] Application tested locally before deployment
- [ ] Logs reviewed for errors after deployment
- [ ] Application functional: form → calculate → results → download

---

## Cleanup and Teardown

### 1. Destroy Application (if needed)

```powershell
heroku apps:destroy --app shuttlesplit-badminton --confirm shuttlesplit-badminton
```

### 2. Remove Git Remote

```powershell
git remote remove heroku
```

---

## Additional Resources

- [Heroku Python Support](https://devcenter.heroku.com/articles/python-support)
- [Heroku Procfile](https://devcenter.heroku.com/articles/procfile)
- [Heroku Config Vars](https://devcenter.heroku.com/articles/config-vars)
- [Gunicorn Configuration](https://docs.gunicorn.org)
- [Flask Deployment](https://flask.palletsprojects.com/deployment/)

---

## Summary

Your ShuttleSplit Flask app is now ready for Heroku deployment:

1. **Create Heroku app**: `heroku create shuttlesplit-badminton`
2. **Add Procfile**: Tells Heroku how to run the app
3. **Set environment variables**: `heroku config:set ...`
4. **Deploy**: `git push heroku main`
5. **Open app**: `heroku open`
6. **Monitor**: `heroku logs --tail`

For questions or issues, refer to the [Heroku Support Center](https://help.heroku.com) or check logs with `heroku logs --tail`.

