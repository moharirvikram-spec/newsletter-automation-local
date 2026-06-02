# Newsletter Demo - Sample Output

## Workflow Execution

The lightweight newsletter automation demo successfully runs the following workflow:

### Execution Summary
```
2026-06-02 05:54:47 - INFO - 🚀 Starting Daily Newsletter Automation
2026-06-02 05:54:47 - INFO - 📅 Run Date: 2026-06-02 05:54:47

[STEP 1/6] 🔍 Collecting articles from sources...
✅ Collection complete: 20 unique articles

[STEP 2/6] 📊 Curating and ranking articles...
✅ Curated 6 articles

[STEP 3/6] 📈 Generating trend topics...
✅ Trending topics: ['Finance']

[STEP 4/6] 🎨 Building HTML newsletter...
✅ Built newsletter HTML: .tmp/newsletter.html

[STEP 5/6] 📧 Sending to subscribers...
⚠️ Sending skipped: SMTP_EMAIL and SMTP_PASSWORD not configured
🌐 Opening preview in browser: /Users/vikrammoharir/Nate_week1/.tmp/newsletter.html

[STEP 6/6] 📊 Logging analytics...
✅ Analytics logged

✅ Newsletter workflow completed successfully
⏱️ Duration: 9.6 seconds
📁 Logs: .tmp/newsletter_20260602.log
```

## Features

### 1. **Article Scraping**
- Scrapes TechCrunch fintech section
- Parses RSS feeds (Bloomberg, Journal of Accountancy)
- Fetches HackerNews top stories
- Deduplicates articles by URL
- Caches results in `.tmp/articles_cache.json`

### 2. **Article Curation**
- Filters articles from last 72 hours
- Extracts trending topics by category
- Selects top 6 articles for newsletter
- Handles missing articles gracefully

### 3. **HTML Newsletter Generation**
- Renders Jinja2 template with article data
- Dark mode styling with VJ branding
- Responsive design for email clients
- Includes UTM tracking links
- Beautiful typography and spacing

### 4. **Email & Preview**
- Sends HTML email via SMTP (if configured)
- Falls back to local browser preview (default)
- Multipart HTML/plain-text email format
- Loads subscribers from `data/subscribers.csv`

### 5. **Analytics & Logging**
- Logs all steps to `.tmp/newsletter_YYYYMMDD.log`
- Saves structured results to `.tmp/results_YYYYMMDD.json`
- Records success/failure status in `.tmp/last_run_status.txt`

## Output Files

After running `python3 run_newsletter.py`:

```
.tmp/
├── newsletter.html              # Generated HTML newsletter
├── newsletter_20260602.log      # Execution log
├── results_20260602.json        # Step results
├── articles_cache.json          # Scraped articles cache
├── last_run_status.txt          # Success/failure status
└── cron.log                     # Cron execution log (if scheduled)
```

## Configuration

### SMTP Setup (Optional)
Edit `.env` to enable email sending:
```bash
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=465
SMTP_EMAIL=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_USE_TLS=false
```

### Subscribers
Edit `data/subscribers.csv`:
```csv
name,email
John Doe,john@example.com
Jane Smith,jane@example.com
```

## Dark Mode Theme

The newsletter uses a dark theme with:
- Background: `#0f0f0f` (body), `#1f1f1f` (container)
- Text: `#e0e0e0` (primary), `#9ca3af` (secondary)
- Accents: `#3b82f6` (blue), `#60a5fa` (light blue)
- Cards: `#2a2a2a` with `#3a3a3a` borders

## VJ Branding

Newsletter title displays as "VJ" with styling:
- Large, bold heading (28px)
- Blue gradient header background
- "Weekly Digest" subtitle
- Issue number and date

## Running the Demo

```bash
# Install dependencies (one-time)
.venv/bin/python -m pip install requests beautifulsoup4 feedparser Jinja2 python-dotenv premailer requests-cache

# Run the workflow
.venv/bin/python run_newsletter.py
```

The newsletter will:
1. Scrape articles from live sources
2. Curate the best ones
3. Build an HTML newsletter
4. Open it in your browser (or send via email if configured)
5. Log all results

## Architecture

```
run_newsletter.py (orchestrator)
├── scraper_accounting_tech.py (collects articles)
├── html_builder.py (renders Jinja2 template)
├── email_sender.py (sends or previews)
└── tools/templates/newsletter.html (responsive dark theme)

data/subscribers.csv (subscriber list)
.env (configuration)
```

## Notes

- **Lightweight**: No database, no heavy frameworks
- **Demo-ready**: Works locally with browser preview by default
- **Extendable**: Easy to add trends, custom content, or advanced analytics
- **Production-capable**: SMTP support for real email sending
- **Caching**: Articles cached locally to reduce API calls

---

**Generated**: June 2, 2026  
**Status**: ✅ Fully functional lightweight newsletter automation demo
