# Newsletter Automation - Setup Instructions

## Quick Start (2 minutes)

### 1. Run Setup Script
```bash
cd /Users/vikrammoharir/Nate_week1
bash tools/setup.sh
```

This will:
- ✅ Check Python 3.11+
- ✅ Create virtual environment
- ✅ Install all dependencies
- ✅ Create `.env` template

### 2. Configure Email Credentials

Edit `.env`:
```bash
# Gmail Setup (Recommended)
SMTP_SERVER=smtp.gmail.com
SMTP_EMAIL=your-email@gmail.com
SMTP_PASSWORD=your-app-password  # Use app password, not real password
```

**How to get Gmail app password:**
1. Go to https://myaccount.google.com/apppasswords
2. Select Mail → Windows Computer (or other device)
3. Copy the 16-character password
4. Paste into `.env`

### 3. Create Subscriber List

Create `data/subscribers.csv`:
```csv
name,email
John Doe,john@example.com
Jane Smith,jane@example.com
```

### 4. Test Locally

```bash
source venv/bin/activate
python3 run_newsletter.py
```

You should see:
```
🚀 Starting Daily Newsletter Automation
📅 Run Date: 2026-06-02 07:00:00
[STEP 1/6] 🔍 Collecting articles...
...
✅ Newsletter workflow completed successfully
```

Check logs: `.tmp/newsletter_20260602.log`

---

## Deployment Options

### Option A: GitHub Actions (Recommended - Free & Cloud)

```bash
git init
git add .
git commit -m "Initial setup"
git remote add origin https://github.com/YOUR_USERNAME/accounting-newsletter.git
git push -u origin main
```

Then go to GitHub → Settings → Secrets and add:
- `SMTP_EMAIL`
- `SMTP_PASSWORD`
- `SMTP_SERVER`

Done! Newsletter runs daily at 7 AM UTC.

### Option B: Local Cron (Mac/Linux)

Edit crontab:
```bash
crontab -e
```

Add this line:
```
0 7 * * * cd /Users/vikrammoharir/Nate_week1 && source venv/bin/activate && python3 run_newsletter.py >> .tmp/cron.log 2>&1
```

Verify:
```bash
crontab -l
```

### Option C: Linux systemd Service (VPS)

Create `/etc/systemd/system/newsletter.service`:
```ini
[Unit]
Description=Daily Newsletter Automation
After=network.target

[Service]
Type=oneshot
User=ubuntu
WorkingDirectory=/home/ubuntu/newsletter-automation
ExecStart=/home/ubuntu/newsletter-automation/venv/bin/python3 run_newsletter.py
Environment="PATH=/home/ubuntu/newsletter-automation/venv/bin"

[Install]
WantedBy=multi-user.target
```

Create `/etc/systemd/system/newsletter.timer`:
```ini
[Unit]
Description=Daily Newsletter Timer
Requires=newsletter.service

[Timer]
OnCalendar=daily
OnCalendar=07:00
Persistent=true

[Install]
WantedBy=timers.target
```

Enable:
```bash
sudo systemctl enable newsletter.timer
sudo systemctl start newsletter.timer
```

Check status:
```bash
sudo systemctl status newsletter.timer
```

---

## File Structure After Setup

```
Nate_week1/
├── run_newsletter.py              ← Main runner
├── .env                           ← Credentials (don't commit!)
├── .gitignore
├── tools/
│   ├── requirements.txt           ← Python dependencies
│   ├── setup.sh                   ← Setup script
│   ├── scraper_accounting_tech.py ← (To build)
│   ├── content_processor.py       ← (To build)
│   ├── html_builder.py            ← (To build)
│   ├── email_sender.py            ← (To build)
│   └── ...
├── workflows/
│   ├── README.md
│   └── newsletter_automation_accounting_tech.md
├── .github/
│   └── workflows/
│       └── daily-newsletter.yml   ← GitHub Actions config
├── data/
│   └── subscribers.csv            ← Your email list
├── .tmp/                          ← Generated files
│   ├── newsletter.html
│   ├── trends.png
│   ├── newsletter_20260602.log
│   └── ...
└── README.md
```

---

## Testing Checklist

- [ ] Virtual environment created
- [ ] Dependencies installed (pip list shows all packages)
- [ ] `.env` configured with SMTP credentials
- [ ] `data/subscribers.csv` created with test emails
- [ ] `python3 run_newsletter.py` runs without errors
- [ ] Check `.tmp/newsletter_*.log` for output
- [ ] GitHub Actions configured (if using GitHub)
- [ ] Cron job set (if using local cron)

---

## Troubleshooting

**"Command not found: python3"**
- Install Python 3.11+ from python.org

**"ModuleNotFoundError: No module named 'dotenv'"**
- Activate venv: `source venv/bin/activate`
- Reinstall: `pip install -r tools/requirements.txt`

**"SMTP authentication failed"**
- Check `.env` credentials
- For Gmail: Verify app password (not account password)
- Enable "Less secure apps" if using Gmail

**"Cron job doesn't run"**
- Verify: `crontab -l`
- Check logs: `cat .tmp/cron.log`
- Test directly: `source venv/bin/activate && python3 run_newsletter.py`

**"GitHub Actions fails"**
- Check Actions tab → Run logs
- Verify secrets are set in GitHub Settings
- Make sure `.env` is in `.gitignore`

---

## Next: Build Individual Tools

Once setup works, we need to implement:

1. **`tools/scraper_accounting_tech.py`** - Collect articles
2. **`tools/content_processor.py`** - Filter and rank
3. **`tools/html_builder.py`** - Generate newsletter HTML
4. **`tools/email_sender.py`** - Send via SMTP
5. **`tools/trend_analyzer.py`** - Generate infographics

Which tool should we build first?
