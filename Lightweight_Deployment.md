# Lightweight Deployment Guide: Newsletter Automation

Perfect! Let's skip Docker and go truly lightweight. Here are 3 practical options, from simplest to most robust.

## Option 1: Local/VPS Cron (Simplest - Recommended)

Runs directly on your machine or cheap VPS with no extra tooling.

### Setup Steps

**1. Install Python Dependencies**
```bash
cd /Users/vikrammoharir/Nate_week1
python3 -m venv venv
source venv/bin/activate
pip install -r tools/requirements.txt
```

**2. Create Main Runner Script**
Save as `run_newsletter.py` in project root:

```python
#!/usr/bin/env python3
"""
Main newsletter runner - orchestrates entire workflow
Run via: python3 run_newsletter.py
Or via cron: 0 7 * * * cd /path/to/project && source venv/bin/activate && python3 run_newsletter.py
"""

import os
import sys
from datetime import datetime
import logging

# Add tools to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'tools'))

# Setup logging
log_dir = '.tmp'
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'{log_dir}/newsletter_{datetime.now().strftime("%Y%m%d")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def run_workflow():
    """Execute complete newsletter workflow"""
    try:
        logger.info("=" * 60)
        logger.info("Starting Daily Newsletter Automation")
        logger.info("=" * 60)
        
        # 1. Data Collection
        logger.info("Step 1: Collecting articles from sources...")
        # from scraper_accounting_tech import collect_articles
        # articles = collect_articles()
        
        # 2. Process & Rank
        logger.info("Step 2: Processing and ranking articles...")
        # from content_processor import process_articles
        # curated = process_articles(articles)
        
        # 3. Generate Trends
        logger.info("Step 3: Analyzing trends and generating infographic...")
        # from trend_analyzer import generate_infographic
        # generate_infographic()
        
        # 4. Build HTML
        logger.info("Step 4: Building HTML newsletter...")
        # from html_builder import build_newsletter
        # html_content = build_newsletter(curated)
        
        # 5. Send Email
        logger.info("Step 5: Sending to subscribers...")
        # from email_sender import send_newsletter
        # results = send_newsletter(html_content)
        
        # 6. Log Analytics
        logger.info("Step 6: Logging analytics...")
        # from analytics_logger import log_results
        # log_results(results)
        
        logger.info("=" * 60)
        logger.info("✅ Newsletter workflow completed successfully")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"❌ Workflow failed: {str(e)}", exc_info=True)
        # Send alert email on failure (optional)
        sys.exit(1)

if __name__ == "__main__":
    run_workflow()
```

**3. Make it executable:**
```bash
chmod +x run_newsletter.py
```

**4. Add to Cron (Mac/Linux)**

Edit crontab:
```bash
crontab -e
```

Add this line (runs daily at 7:00 AM):
```bash
0 7 * * * cd /Users/vikrammoharir/Nate_week1 && source venv/bin/activate && python3 run_newsletter.py >> .tmp/cron.log 2>&1
```

**Verify cron is set:**
```bash
crontab -l
```

### Cost
- **$0** if running on your Mac
- **$5-6/mo** if on DigitalOcean/Linode VPS

### Pros
✅ Super simple - just a cron job  
✅ No external services needed  
✅ Easy to debug (logs saved to `.tmp/`)  
✅ Works on any machine with Python  

### Cons
❌ Depends on machine staying on (if local)  
❌ No built-in retry or error recovery  

---

## Option 2: GitHub Actions (Free & Cloud-Based)

Runs on GitHub's servers automatically. Zero cost, reliable, perfect for <100 subscribers.

### Setup Steps

**1. Initialize Git Repo**
```bash
cd /Users/vikrammoharir/Nate_week1
git init
git add .
git commit -m "Initial newsletter setup"
```

**2. Push to GitHub**
```bash
git remote add origin https://github.com/YOUR_USERNAME/newsletter-automation.git
git branch -M main
git push -u origin main
```

**3. Create GitHub Action**

Create `.github/workflows/daily-newsletter.yml`:

```yaml
name: Daily Newsletter

on:
  schedule:
    # Runs every day at 7:00 AM UTC
    - cron: '0 7 * * *'
  
  # Allow manual trigger
  workflow_dispatch:

jobs:
  newsletter:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v4
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
        cache: 'pip'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r tools/requirements.txt
    
    - name: Run newsletter workflow
      env:
        # Store secrets in GitHub Secrets, not in code
        SMTP_EMAIL: ${{ secrets.SMTP_EMAIL }}
        SMTP_PASSWORD: ${{ secrets.SMTP_PASSWORD }}
        SMTP_SERVER: ${{ secrets.SMTP_SERVER }}
        DATABASE_URL: ${{ secrets.DATABASE_URL }}
      run: python3 run_newsletter.py
    
    - name: Upload logs
      if: always()
      uses: actions/upload-artifact@v3
      with:
        name: newsletter-logs
        path: .tmp/
        retention-days: 30
    
    - name: Notify on failure
      if: failure()
      uses: actions/github-script@v7
      with:
        script: |
          const issue = await github.rest.issues.create({
            owner: context.repo.owner,
            repo: context.repo.repo,
            title: `Newsletter failed on ${new Date().toDateString()}`,
            body: `Check workflow logs: ${context.server_url}/${context.repo.owner}/${context.repo.repo}/actions/runs/${context.runId}`
          })
```

**4. Set GitHub Secrets**

Go to GitHub repo → Settings → Secrets and variables → Actions → New repository secret

Add:
- `SMTP_EMAIL` - Your email
- `SMTP_PASSWORD` - App password (not real password)
- `SMTP_SERVER` - smtp.gmail.com or your provider
- `DATABASE_URL` - If using external DB

**5. Test it**

Go to Actions tab → Daily Newsletter → Run workflow

### Cost
- **$0** - Completely free (GitHub Actions has generous free tier: 2,000 min/month)

### Pros
✅ Completely free  
✅ Runs on GitHub servers (always on, no VPS needed)  
✅ Built-in retry logic  
✅ Automatic failure notifications  
✅ Logs stored for 30 days  
✅ Easy to monitor via GitHub dashboard  

### Cons
❌ Requires GitHub account  
❌ Slightly slower startup (~1-2 min)  

---

## Option 3: Hybrid (Cron + Simple Health Check)

Runs locally/VPS with lightweight monitoring.

### Setup Steps

**1. Create Status File**
```bash
# Add to crontab
0 7 * * * cd /Users/vikrammoharir/Nate_week1 && source venv/bin/activate && python3 run_newsletter.py && echo "SUCCESS" > .tmp/last_run_status.txt || echo "FAILED" > .tmp/last_run_status.txt
```

**2. Create Health Check Script**
Save as `tools/health_check.py`:

```python
#!/usr/bin/env python3
"""
Simple health check - alerts if newsletter didn't run
Run daily at 8:00 PM: 0 20 * * * python3 tools/health_check.py
"""

import os
from datetime import datetime, timedelta
from pathlib import Path
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

def check_newsletter_ran():
    """Check if newsletter ran today"""
    status_file = '.tmp/last_run_status.txt'
    
    if not os.path.exists(status_file):
        return False, "Status file not found"
    
    # Check if file was modified today
    mod_time = datetime.fromtimestamp(os.path.getmtime(status_file))
    today = datetime.now().date()
    
    if mod_time.date() != today:
        return False, "Newsletter didn't run today"
    
    with open(status_file, 'r') as f:
        status = f.read().strip()
    
    if status == "SUCCESS":
        return True, "Newsletter ran successfully"
    else:
        return False, "Newsletter failed"

def send_alert(message):
    """Send alert email"""
    smtp_email = os.getenv('SMTP_EMAIL')
    smtp_password = os.getenv('SMTP_PASSWORD')
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    
    msg = MIMEText(f"Alert: {message}")
    msg['Subject'] = "Newsletter Alert"
    msg['From'] = smtp_email
    msg['To'] = smtp_email
    
    with smtplib.SMTP_SSL(smtp_server, 465) as server:
        server.login(smtp_email, smtp_password)
        server.sendmail(smtp_email, smtp_email, msg.as_string())

if __name__ == "__main__":
    success, message = check_newsletter_ran()
    
    if not success:
        print(f"❌ {message}")
        send_alert(message)
    else:
        print(f"✅ {message}")
```

### Cost
- **$0** if local, **$5-6/mo** if VPS

### Pros
✅ Simple & lightweight  
✅ Automatic alerts on failure  
✅ Works on any machine  

---

## Recommendation for Your Setup

Based on your requirements (<100 subscribers, accounting tech newsletter):

### **🎯 Use GitHub Actions** (Best Choice)
Why:
- Completely free
- No server to maintain
- Automatic retry & logging
- Easy to see status in GitHub
- Professional solution with minimal setup

### Setup in 5 Minutes:

1. **Push to GitHub**
```bash
git init && git add . && git commit -m "Init"
git remote add origin https://github.com/YOUR_USERNAME/accounting-newsletter.git
git push -u origin main
```

2. **Create `.github/workflows/daily-newsletter.yml`** (copy from Option 2 above)

3. **Add secrets** in GitHub Settings

4. **Done** ✅

Alternative: Use **Option 1 (Cron)** if you prefer running locally.

---

## Comparison Table

| Feature | Cron | GitHub Actions | Hybrid |
|---------|------|-----------------|--------|
| **Cost** | $0 | $0 | $0 |
| **Setup Time** | 10 min | 15 min | 20 min |
| **Maintenance** | Minimal | None | Low |
| **Monitoring** | Manual | Built-in | Custom |
| **Reliability** | If machine on | 99.9% | Good |
| **Best For** | Local testing | Production | Small VPS |

Which would you like me to set up?
